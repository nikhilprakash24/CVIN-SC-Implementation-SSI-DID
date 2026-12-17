// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {PackedUserOperation, IAccount} from "./CVINVehicleAccount.sol";

/**
 * @title CVINVehicleAccountHardened
 * @author CVIN research project
 * @notice Representative implementation (WP 3.1, idea P8): the CVINVehicleAccount identity account with
 *         (1) m-of-n guardian recovery behind a timelock with a guardian-gated owner veto, and (2) policy-bound session keys
 *         enforced in validateUserOp. Built as a NEW contract: CVINVehicleAccount and its pinned gas numbers are
 *         unchanged.
 * @dev Recovery. A guardian proposes a new owner. The proposal id is
 *      keccak256(abi.encode(newOwner, recoveryNonce, address(this), block.chainid)), so it binds the new owner and the
 *      current recovery nonce. Each guardian approves at most once per id. When approvals reach `threshold` the
 *      timelock starts (readyAt = now + timelock). Anyone may execute in [readyAt, expiresAt), with
 *      expiresAt = proposedAt + proposalTtl fixed at proposal time. The owner vetoes with {cancelRecovery}. Every owner
 *      action that bumps `recoveryNonce` (veto, key rotation, guardian-set change, and a completed recovery) voids all
 *      pending proposals at once, because their ids no longer match the live nonce.
 *
 *      Guardian-gated veto (ruling R-4, P3.1 author decision 1). A recovery is "pending" from its proposal until its
 *      expiry or the next nonce bump ({recoveryPending}). While one is pending, the owner key alone cannot void it:
 *      the three nonce-bumping owner actions ({cancelRecovery}, {transferOwnership}, {setGuardians}) revert with
 *      "Hardened: veto needs guardian" unless a current guardian has called {backVeto} for the live nonce. All three
 *      are gated, not only cancelRecovery, because each of them voids proposals and would otherwise be an ungated
 *      veto. One guardian is enough to back a veto; with no pending recovery the owner acts alone, as before.
 *      Consequences: a thief holding the owner key cannot block recovery without a colluding guardian; an owner
 *      facing a hostile proposal needs one honest guardian; one guardian can hold up key rotation and guardian
 *      changes for up to proposalTtl by proposing, until another guardian backs the veto.
 *
 *      Session keys. A UserOperation signature of 85 bytes is key(20) || sig(65); 65 bytes is the owner path. A
 *      session-key op must call execute(target, value, data) on this account. validateUserOp decodes it and enforces:
 *      key active and not past validUntil; target in the allow-list and not this account; the 4-byte selector of
 *      `data` in the allow-list (bytes4(0) stands for empty data); and a per-UTC-day spend cap (day = timestamp / 1
 *      days). With `spendToken == address(0)` the cap counts native `value`. With a token set, `value` must be 0 and the
 *      cap counts the amount of ERC-20 transfer(to,amt) / approve(spender,amt) calls on that token. Policy breaches
 *      revert with a reason; a bad signature returns SIG_VALIDATION_FAILED (ERC-4337 convention).
 * @custom:standard ERC-4337 (Account Abstraction, v0.7 shapes) https://eips.ethereum.org/EIPS/eip-4337
 * @custom:standard EIP-191 (signed data) https://eips.ethereum.org/EIPS/eip-191
 * @custom:security While a recovery is pending the owner cannot veto, rotate the key or change guardians without one
 *                  guardian's backing, so a stolen owner key alone no longer blocks recovery. It still does with one
 *                  colluding guardian, and before any proposal exists the owner can replace the guardian set at once.
 *                  The stolen key can also still call {execute} until recovery completes (timelock).
 * @custom:security Spend is recorded in validation. The minimal EntryPoints revert the whole transaction on any failure,
 *                  so a failed execution never consumes cap; a canonical EntryPoint would keep the validation write.
 * @custom:security No EIP-2 low-s check and no v normalisation; replay protection is the EntryPoint nonce.
 * @custom:see docs/research-expansion/results/P3.1.md
 */
contract CVINVehicleAccountHardened is IAccount {
    uint256 internal constant SIG_VALIDATION_FAILED = 1;
    uint256 internal constant SIG_VALIDATION_SUCCESS = 0;
    /// @dev ERC-20 transfer(address,uint256) and approve(address,uint256).
    bytes4 internal constant ERC20_TRANSFER = 0xa9059cbb;
    bytes4 internal constant ERC20_APPROVE = 0x095ea7b3;

    /// @notice Session-key policy, as passed to {addSessionKey}.
    /// @param targets Contracts the key may call through execute.
    /// @param selectors Allowed 4-byte selectors of the inner call (bytes4(0) = empty data, a plain value transfer).
    /// @param spendCapPerDay Maximum spend per UTC day (native wei, or token units if spendToken is set).
    /// @param validUntil Unix time after which the key is rejected.
    /// @param spendToken address(0) to cap native value, or an ERC-20 whose transfer/approve amounts are capped.
    struct SessionPolicy {
        address[] targets;
        bytes4[] selectors;
        uint256 spendCapPerDay;
        uint48 validUntil;
        address spendToken;
    }

    /// @notice A pending recovery proposal.
    /// @param newOwner The key to install.
    /// @param approvals Distinct guardian approvals so far.
    /// @param proposedAt Proposal time.
    /// @param readyAt Time the timelock ends (0 until the threshold is reached).
    /// @param expiresAt Approvals and execution must happen before this time.
    struct Proposal {
        address newOwner;
        uint16 approvals;
        uint48 proposedAt;
        uint48 readyAt;
        uint48 expiresAt;
    }

    /// @notice Current signing key controlling this vehicle identity.
    address public owner;
    /// @notice Trusted entry point.
    address public immutable entryPoint;
    /// @notice Guardian approvals needed to arm a recovery.
    uint16 public threshold;
    /// @notice Expiry of the newest proposal under the live nonce (0 after a nonce bump). While
    ///         block.timestamp is below it, owner actions that void proposals need a guardian-backed veto.
    uint48 public recoveryPendingUntil;
    /// @notice Delay between reaching the threshold and execution.
    uint48 public immutable timelock;
    /// @notice Lifetime of a proposal from proposal time.
    uint48 public immutable proposalTtl;
    /// @notice Bumped by every veto, key rotation, guardian-set change and completed recovery; voids all pending proposals.
    uint256 public recoveryNonce;

    address[] private _guardians;
    /// @notice True for a current guardian.
    mapping(address => bool) public isGuardian;
    /// @notice Recovery proposals by id.
    mapping(bytes32 => Proposal) public proposals;
    /// @notice proposal id => guardian => approved.
    mapping(bytes32 => mapping(address => bool)) public approvedBy;
    /// @notice Recovery nonce => guardian that backed an owner veto under that nonce (zero = none).
    mapping(uint256 => address) public vetoBackedBy;

    mapping(address => SessionPolicy) private _sessions;
    /// @notice Session key => UTC day => amount spent.
    mapping(address => mapping(uint256 => uint256)) public spentOn;

    /// @notice Emitted at construction.
    /// @param account This account.
    /// @param owner Initial key.
    /// @param entryPoint Trusted EntryPoint.
    event VehicleAccountCreated(address indexed account, address indexed owner, address indexed entryPoint);
    /// @notice Emitted on key rotation or completed recovery.
    /// @param previousOwner Old key.
    /// @param newOwner New key.
    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);
    /// @notice Emitted when the guardian set changes.
    /// @param guardians New set.
    /// @param threshold New threshold.
    event GuardiansChanged(address[] guardians, uint16 threshold);
    /// @notice Emitted on a new proposal.
    /// @param id Proposal id.
    /// @param newOwner Proposed key.
    /// @param nonce Recovery nonce bound into the id.
    event RecoveryProposed(bytes32 indexed id, address indexed newOwner, uint256 nonce);
    /// @notice Emitted on each guardian approval.
    /// @param id Proposal id.
    /// @param guardian Approving guardian.
    /// @param approvals Approvals so far.
    event RecoveryApproved(bytes32 indexed id, address indexed guardian, uint16 approvals);
    /// @notice Emitted when the threshold is reached and the timelock starts.
    /// @param id Proposal id.
    /// @param readyAt Earliest execution time.
    event RecoveryArmed(bytes32 indexed id, uint48 readyAt);
    /// @notice Emitted when recovery executes.
    /// @param id Proposal id.
    /// @param previousOwner Replaced key.
    /// @param newOwner Installed key.
    event RecoveryExecuted(bytes32 indexed id, address indexed previousOwner, address indexed newOwner);
    /// @notice Emitted when the owner vetoes (and all pending proposals are voided).
    /// @param id The vetoed proposal id.
    event RecoveryCancelled(bytes32 indexed id);
    /// @notice Emitted when a guardian backs an owner veto for the live recovery nonce.
    /// @param nonce Recovery nonce the backing applies to.
    /// @param guardian Backing guardian.
    event VetoBacked(uint256 indexed nonce, address indexed guardian);
    /// @notice Emitted when a session key is installed or replaced.
    /// @param key Session key.
    /// @param validUntil Expiry.
    /// @param spendCapPerDay Daily cap.
    /// @param spendToken Capped token (zero = native value).
    event SessionKeyAdded(address indexed key, uint48 validUntil, uint256 spendCapPerDay, address spendToken);
    /// @notice Emitted when a session key is revoked.
    /// @param key Session key.
    event SessionKeyRevoked(address indexed key);
    /// @notice Emitted when a session key spends.
    /// @param key Session key.
    /// @param day UTC day index.
    /// @param amount Amount counted.
    /// @param spentToday Total for that day.
    event SessionSpend(address indexed key, uint256 indexed day, uint256 amount, uint256 spentToday);
    /// @notice Emitted after a successful {execute}.
    /// @param target Called address.
    /// @param value Wei forwarded.
    /// @param data Calldata.
    event Executed(address indexed target, uint256 value, bytes data);

    /// @dev Owner key (direct), the EntryPoint (validated op), or self.
    modifier onlyOwnerOrEntryPoint() {
        require(
            msg.sender == owner || msg.sender == entryPoint || msg.sender == address(this),
            "Hardened: not owner or entryPoint"
        );
        _;
    }

    /// @notice Create the vehicle identity with its guardian set.
    /// @dev Requires 1 <= threshold <= guardians.length (when guardians are given) and proposalTtl > timelock.
    /// @param _entryPoint Trusted EntryPoint.
    /// @param _owner Initial signing key.
    /// @param guardians_ Initial guardians (distinct, non-zero, not the owner).
    /// @param threshold_ Approvals needed.
    /// @param timelock_ Seconds between arming and execution.
    /// @param proposalTtl_ Seconds a proposal lives.
    constructor(
        address _entryPoint,
        address _owner,
        address[] memory guardians_,
        uint16 threshold_,
        uint48 timelock_,
        uint48 proposalTtl_
    ) {
        require(_entryPoint != address(0), "Hardened: zero entryPoint");
        require(_owner != address(0), "Hardened: zero owner");
        require(proposalTtl_ > timelock_, "Hardened: ttl <= timelock");
        entryPoint = _entryPoint;
        owner = _owner;
        timelock = timelock_;
        proposalTtl = proposalTtl_;
        _setGuardians(guardians_, threshold_);
        emit VehicleAccountCreated(address(this), _owner, _entryPoint);
    }

    /// @notice Accepts native tokens.
    receive() external payable {}

    // ============ ERC-4337 validation ============

    /// @notice Validate a user operation (owner signature, or session key plus policy).
    /// @dev EntryPoint only. 65-byte signature = owner; 85-byte = key || sig, policy-checked. Policy breaches revert.
    /// @param userOp The packed user operation.
    /// @param userOpHash Hash signed under EIP-191.
    /// @param missingAccountFunds Prefund owed (the minimal EntryPoints pass 0).
    /// @return validationData 0 on success, 1 on a signature mismatch.
    function validateUserOp(
        PackedUserOperation calldata userOp,
        bytes32 userOpHash,
        uint256 missingAccountFunds
    ) external override returns (uint256 validationData) {
        require(msg.sender == entryPoint, "Hardened: not entryPoint");
        bytes32 digest = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", userOpHash));
        bytes calldata sig = userOp.signature;
        if (sig.length == 65) {
            validationData = _recover(digest, sig) == owner ? SIG_VALIDATION_SUCCESS : SIG_VALIDATION_FAILED;
        } else if (sig.length == 85) {
            address key = address(bytes20(sig[0:20]));
            address signer = _recover(digest, sig[20:85]);
            if (signer == address(0) || signer != key) {
                validationData = SIG_VALIDATION_FAILED;
            } else {
                _enforceSessionPolicy(key, userOp.callData);
                validationData = SIG_VALIDATION_SUCCESS;
            }
        } else {
            validationData = SIG_VALIDATION_FAILED;
        }
        if (missingAccountFunds > 0) {
            (bool ok, ) = payable(msg.sender).call{value: missingAccountFunds}("");
            (ok);
        }
    }

    /// @dev Enforce the session policy of `key` on callData = execute(target, value, data); records daily spend.
    /// @param key The session key.
    /// @param callData The op's callData.
    function _enforceSessionPolicy(address key, bytes calldata callData) internal {
        SessionPolicy storage p = _sessions[key];
        require(p.validUntil != 0, "Hardened: unknown session key");
        require(block.timestamp <= p.validUntil, "Hardened: session key expired");
        require(callData.length >= 4 && bytes4(callData[0:4]) == this.execute.selector, "Hardened: session op not execute");
        (address target, uint256 value, bytes memory data) = abi.decode(callData[4:], (address, uint256, bytes));
        require(target != address(this), "Hardened: session self-call");
        require(_hasTarget(p.targets, target), "Hardened: target not allowed");
        bytes4 sel;
        if (data.length >= 4) {
            assembly {
                sel := mload(add(data, 32))
            }
        }
        require(_hasSelector(p.selectors, sel), "Hardened: selector not allowed");

        uint256 amount;
        if (p.spendToken == address(0)) {
            amount = value;
        } else {
            require(value == 0, "Hardened: native value with token cap");
            if (target == p.spendToken && (sel == ERC20_TRANSFER || sel == ERC20_APPROVE)) {
                require(data.length >= 68, "Hardened: short token call");
                assembly {
                    amount := mload(add(data, 68))
                }
            }
        }
        if (amount > 0) {
            uint256 day = block.timestamp / 1 days;
            uint256 spent = spentOn[key][day] + amount;
            require(spent <= p.spendCapPerDay, "Hardened: daily cap exceeded");
            spentOn[key][day] = spent;
            emit SessionSpend(key, day, amount, spent);
        }
    }

    function _hasTarget(address[] storage list, address t) private view returns (bool) {
        for (uint256 i = 0; i < list.length; i++) if (list[i] == t) return true;
        return false;
    }

    function _hasSelector(bytes4[] storage list, bytes4 s) private view returns (bool) {
        for (uint256 i = 0; i < list.length; i++) if (list[i] == s) return true;
        return false;
    }

    /// @dev ecrecover over a 65-byte r||s||v slice; zero on bad length.
    /// @param digest Signed digest.
    /// @param sig Signature.
    /// @return The signer, or address(0).
    function _recover(bytes32 digest, bytes calldata sig) internal pure returns (address) {
        if (sig.length != 65) return address(0);
        return ecrecover(digest, uint8(sig[64]), bytes32(sig[0:32]), bytes32(sig[32:64]));
    }

    // ============ Execution ============

    /// @notice Execute a call from this identity.
    /// @dev Owner / EntryPoint / self. Bubbles reverts. Emits {Executed}.
    /// @param target Address to call.
    /// @param value Wei to forward.
    /// @param data Calldata.
    /// @return result Callee return data.
    function execute(address target, uint256 value, bytes calldata data)
        external
        onlyOwnerOrEntryPoint
        returns (bytes memory result)
    {
        (bool success, bytes memory ret) = target.call{value: value}(data);
        if (!success) {
            assembly {
                revert(add(ret, 32), mload(ret))
            }
        }
        emit Executed(target, value, data);
        return ret;
    }

    // ============ Owner actions ============

    /// @notice Rotate the signing key; voids pending recoveries.
    /// @dev Owner / EntryPoint / self. While a recovery is pending it needs a guardian-backed veto ({backVeto}),
    ///      else it reverts "Hardened: veto needs guardian". Emits {OwnershipTransferred}.
    /// @param newOwner The new key.
    function transferOwnership(address newOwner) external onlyOwnerOrEntryPoint {
        require(newOwner != address(0), "Hardened: zero owner");
        _voidPending();
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }

    /// @notice Replace the guardian set and threshold; voids pending recoveries.
    /// @dev Owner / EntryPoint / self. While a recovery is pending it needs a guardian-backed veto ({backVeto}),
    ///      else it reverts "Hardened: veto needs guardian". Emits {GuardiansChanged}.
    /// @param guardians_ New guardians.
    /// @param threshold_ New threshold.
    function setGuardians(address[] calldata guardians_, uint16 threshold_) external onlyOwnerOrEntryPoint {
        _voidPending();
        for (uint256 i = 0; i < _guardians.length; i++) isGuardian[_guardians[i]] = false;
        delete _guardians;
        _setGuardians(guardians_, threshold_);
    }

    function _setGuardians(address[] memory g, uint16 t) private {
        require(g.length == 0 ? t == 0 : (t >= 1 && t <= g.length), "Hardened: bad threshold");
        for (uint256 i = 0; i < g.length; i++) {
            require(g[i] != address(0) && g[i] != owner, "Hardened: bad guardian");
            require(!isGuardian[g[i]], "Hardened: duplicate guardian");
            isGuardian[g[i]] = true;
            _guardians.push(g[i]);
        }
        threshold = t;
        emit GuardiansChanged(g, t);
    }

    /// @notice The current guardian set.
    /// @return The guardians.
    function guardians() external view returns (address[] memory) {
        return _guardians;
    }

    // ============ Recovery ============

    /// @notice Proposal id for `newOwner` under the live recovery nonce.
    /// @param newOwner Proposed key.
    /// @return The id.
    function proposalId(address newOwner) public view returns (bytes32) {
        return keccak256(abi.encode(newOwner, recoveryNonce, address(this), block.chainid));
    }

    /// @notice Propose a new owner; counts as the proposer's approval.
    /// @dev Guardian only. Fails if the id already exists. Emits {RecoveryProposed}.
    /// @param newOwner Proposed key.
    /// @return id The proposal id.
    function proposeRecovery(address newOwner) external returns (bytes32 id) {
        require(isGuardian[msg.sender], "Hardened: not guardian");
        require(newOwner != address(0), "Hardened: zero owner");
        id = proposalId(newOwner);
        require(proposals[id].proposedAt == 0, "Hardened: proposal exists");
        proposals[id] = Proposal({
            newOwner: newOwner,
            approvals: 0,
            proposedAt: uint48(block.timestamp),
            readyAt: 0,
            expiresAt: uint48(block.timestamp) + proposalTtl
        });
        recoveryPendingUntil = uint48(block.timestamp) + proposalTtl;
        emit RecoveryProposed(id, newOwner, recoveryNonce);
        _approve(id);
    }

    /// @notice Approve a live proposal.
    /// @dev Guardian only; once per guardian per id. Emits {RecoveryApproved}, and {RecoveryArmed} at threshold.
    /// @param id Proposal id.
    function approveRecovery(bytes32 id) external {
        require(isGuardian[msg.sender], "Hardened: not guardian");
        _approve(id);
    }

    function _approve(bytes32 id) private {
        Proposal storage p = proposals[id];
        require(p.proposedAt != 0 && id == proposalId(p.newOwner), "Hardened: no live proposal");
        require(block.timestamp < p.expiresAt, "Hardened: proposal expired");
        require(!approvedBy[id][msg.sender], "Hardened: already approved");
        approvedBy[id][msg.sender] = true;
        p.approvals += 1;
        emit RecoveryApproved(id, msg.sender, p.approvals);
        if (p.approvals == threshold && p.readyAt == 0) {
            p.readyAt = uint48(block.timestamp) + timelock;
            emit RecoveryArmed(id, p.readyAt);
        }
    }

    /// @notice Install the proposed owner once armed and the timelock has passed.
    /// @dev Anyone may call. Bumps the recovery nonce. Emits {RecoveryExecuted} and {OwnershipTransferred}.
    /// @param id Proposal id.
    function executeRecovery(bytes32 id) external {
        Proposal storage p = proposals[id];
        require(p.proposedAt != 0 && id == proposalId(p.newOwner), "Hardened: no live proposal");
        require(p.readyAt != 0, "Hardened: threshold not reached");
        require(block.timestamp >= p.readyAt, "Hardened: timelock active");
        require(block.timestamp < p.expiresAt, "Hardened: proposal expired");
        address previous = owner;
        address next = p.newOwner;
        recoveryNonce++;
        recoveryPendingUntil = 0;
        owner = next;
        emit RecoveryExecuted(id, previous, next);
        emit OwnershipTransferred(previous, next);
    }

    /// @notice Owner veto: cancel a recovery and void every pending proposal. Guardian-gated: while a recovery is
    ///         pending, a guardian must have backed the veto with {backVeto} first.
    /// @dev Owner / EntryPoint / self. Reverts "Hardened: veto needs guardian" if a recovery is pending and no
    ///      guardian backed a veto under the live nonce. Emits {RecoveryCancelled}.
    /// @param id The vetoed proposal id (for the event; the nonce bump voids all).
    function cancelRecovery(bytes32 id) external onlyOwnerOrEntryPoint {
        _voidPending();
        emit RecoveryCancelled(id);
    }

    /// @notice True while a proposal made under the live recovery nonce has not expired.
    /// @return Whether owner actions that void proposals currently need a guardian-backed veto.
    function recoveryPending() public view returns (bool) {
        return block.timestamp < recoveryPendingUntil;
    }

    /// @notice A guardian backs an owner veto of the pending recovery (ruling R-4, guardian-gated veto).
    /// @dev Guardian only ("Hardened: not guardian"); needs a pending recovery ("Hardened: no pending recovery").
    ///      The backing is bound to the live recovery nonce, so it is spent by the next nonce bump and cannot be
    ///      banked for a later proposal round. It lets the owner call {cancelRecovery}, {transferOwnership} or
    ///      {setGuardians} once; it does not cancel anything by itself. Any guardian may back, including one that
    ///      approved the proposal. Emits {VetoBacked}.
    function backVeto() external {
        require(isGuardian[msg.sender], "Hardened: not guardian");
        require(recoveryPending(), "Hardened: no pending recovery");
        vetoBackedBy[recoveryNonce] = msg.sender;
        emit VetoBacked(recoveryNonce, msg.sender);
    }

    /// @dev Gate and effect shared by the owner actions that void proposals: require a guardian-backed veto while
    ///      a recovery is pending, then bump the nonce and clear the pending window.
    function _voidPending() private {
        require(
            !recoveryPending() || vetoBackedBy[recoveryNonce] != address(0),
            "Hardened: veto needs guardian"
        );
        recoveryNonce++;
        recoveryPendingUntil = 0;
    }

    // ============ Session keys ============

    /// @notice Install (or replace) a session key with its policy.
    /// @dev Owner / EntryPoint / self (a session key cannot reach this: self-calls are refused in its policy check).
    ///      validUntil must be in the future. Emits {SessionKeyAdded}.
    /// @param key Session key address.
    /// @param policy Policy (targets, selectors, spendCapPerDay, validUntil, spendToken).
    function addSessionKey(address key, SessionPolicy calldata policy) external onlyOwnerOrEntryPoint {
        require(key != address(0) && key != owner, "Hardened: bad session key");
        require(policy.validUntil > block.timestamp, "Hardened: validUntil in past");
        require(policy.targets.length > 0, "Hardened: no targets");
        _sessions[key] = policy;
        emit SessionKeyAdded(key, policy.validUntil, policy.spendCapPerDay, policy.spendToken);
    }

    /// @notice Revoke a session key.
    /// @dev Owner / EntryPoint / self. Emits {SessionKeyRevoked}.
    /// @param key Session key.
    function revokeSessionKey(address key) external onlyOwnerOrEntryPoint {
        delete _sessions[key];
        emit SessionKeyRevoked(key);
    }

    /// @notice Read a session key's policy.
    /// @param key Session key.
    /// @return The stored policy (validUntil 0 = none).
    function sessionPolicy(address key) external view returns (SessionPolicy memory) {
        return _sessions[key];
    }

    /// @notice Remaining spend for `key` in the current UTC day.
    /// @param key Session key.
    /// @return Cap minus today's spend (0 if none).
    function remainingToday(address key) external view returns (uint256) {
        uint256 cap = _sessions[key].spendCapPerDay;
        uint256 spent = spentOn[key][block.timestamp / 1 days];
        return spent >= cap ? 0 : cap - spent;
    }
}
