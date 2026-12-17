// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import {CVINVehicleAccountHardened} from "cvin/ERC4337/CVINVehicleAccountHardened.sol";
import {PackedUserOperation} from "cvin/ERC4337/CVINVehicleAccount.sol";
import {CVINMinimalEntryPointPM} from "cvin/ERC4337/CVINMinimalEntryPointPM.sol";
import {CVINSponsorPaymaster} from "cvin/ERC4337/CVINSponsorPaymaster.sol";
import {CVINTestStable} from "cvin/Scenarios/CVINTestStable.sol";

/// @notice Recovery handler (P12, WP 5.3). Keeps an independent model of the recovery
///         state machine (epoch = recovery nonce, approvers per proposal, arming time) and
///         flags any successful call the model says must fail.
contract RecoveryHandler is Test {
    CVINVehicleAccountHardened public account;
    uint16 internal constant T0 = 3;
    uint48 public constant TIMELOCK = 1 days;
    uint48 public constant TTL = 3 days;

    address[5] internal G;
    address[4] internal N; // candidate new owners (never guardians)

    // model
    address public modelOwner;
    uint256 public epoch;
    uint8 public gMask = 0x1f;
    uint16 public modelThreshold = T0;

    struct M {
        address newOwner;
        uint256 epoch;
        uint8 approvers;
        uint48 proposedAt;
        uint48 armedAt;
    }
    bytes32[] public ids;
    mapping(bytes32 => M) public model;

    // violations
    bool public earlyExec;      // executed before readyAt
    bool public underApproved;  // executed with < threshold distinct approvals
    bool public voidedUsed;     // a proposal from an older epoch was approved or executed
    bool public nonGuardianOk;  // a non-guardian proposed/approved
    bool public strangerOwner;  // a non-owner performed an owner action
    bool public unbackedVoid;   // the owner voided a pending recovery without a guardian-backed veto (R-4)
    uint256 public okBackedVoid; // owner voids that went through on a guardian-backed veto
    uint256 public okExec;
    uint256 public okApprove;

    constructor() {
        for (uint256 i = 0; i < 5; i++) G[i] = address(uint160(0x6000 + i));
        for (uint256 i = 0; i < 4; i++) N[i] = address(uint160(0x7000 + i));
        modelOwner = address(0x0A0A);
        address[] memory g = new address[](5);
        for (uint256 i = 0; i < 5; i++) g[i] = G[i];
        account = new CVINVehicleAccountHardened(address(0xE9), modelOwner, g, T0, TIMELOCK, TTL);
    }

    function _pop(uint8 m) internal pure returns (uint16 c) {
        while (m != 0) { c += m & 1; m >>= 1; }
    }

    function _approvedModel(bytes32 id, uint256 gi) internal {
        M storage p = model[id];
        if (p.epoch != epoch) voidedUsed = true;
        if (gMask & (uint8(1 << gi)) == 0) nonGuardianOk = true;
        p.approvers |= uint8(1 << gi);
        if (_pop(p.approvers) == modelThreshold && p.armedAt == 0) p.armedAt = uint48(block.timestamp);
        okApprove++;
    }

    function propose(uint256 gSeed, uint256 nSeed) external {
        uint256 gi = gSeed % 5;
        address no = N[nSeed % 4];
        vm.prank(G[gi]);
        try account.proposeRecovery(no) returns (bytes32 id) {
            model[id] = M(no, epoch, 0, uint48(block.timestamp), 0);
            ids.push(id);
            _approvedModel(id, gi);
        } catch {}
    }

    function approve(uint256 gSeed, uint256 idSeed) external {
        if (ids.length == 0) return;
        uint256 gi = gSeed % 5;
        bytes32 id = ids[idSeed % ids.length];
        vm.prank(G[gi]);
        try account.approveRecovery(id) { _approvedModel(id, gi); } catch {}
    }

    function execute(uint256 idSeed) external {
        if (ids.length == 0) return;
        bytes32 id = ids[idSeed % ids.length];
        try account.executeRecovery(id) {
            M storage p = model[id];
            if (p.epoch != epoch) voidedUsed = true;
            if (_pop(p.approvers) < modelThreshold) underApproved = true;
            if (p.armedAt == 0 || block.timestamp < uint256(p.armedAt) + TIMELOCK) earlyExec = true;
            epoch++;
            modelOwner = p.newOwner;
            okExec++;
        } catch {}
    }

    /// @dev True when the guardian gate must refuse an owner void: a recovery is pending and no veto is backed.
    function _gated() internal view returns (bool) {
        return account.recoveryPending() && account.vetoBackedBy(account.recoveryNonce()) == address(0);
    }

    /// @dev Record the outcome of an owner void against the gate state read before the call.
    function _voided(bool gated, bool pending) internal {
        if (gated) unbackedVoid = true;
        if (pending && !gated) okBackedVoid++;
    }

    /// @dev A guardian (or, for odd seeds, a non-guardian candidate) backs a veto of the pending recovery.
    function backVeto(uint256 gSeed) external {
        uint256 gi = gSeed % 5;
        bool isG = gMask & (uint8(1 << gi)) != 0;
        vm.prank(G[gi]);
        try account.backVeto() { if (!isG) nonGuardianOk = true; } catch {}
    }

    /// @dev Epoch-bumping owner actions fire on 1 in 6 calls so that some proposals live long enough to execute.
    ///      While a recovery is pending and unbacked the account reverts and the handler call reverts with it,
    ///      so the model is left unchanged.
    function cancel(uint256 idSeed) external {
        if (idSeed % 6 != 0) return;
        bool gated = _gated();
        bool pending = account.recoveryPending();
        vm.prank(modelOwner);
        account.cancelRecovery(bytes32(idSeed));
        _voided(gated, pending);
        epoch++;
    }

    function rotate(uint256 nSeed) external {
        if (nSeed % 6 != 0) return;
        address no = N[nSeed % 4];
        bool gated = _gated();
        bool pending = account.recoveryPending();
        vm.prank(modelOwner);
        account.transferOwnership(no);
        _voided(gated, pending);
        modelOwner = no;
        epoch++;
    }

    function setGuardians(uint8 mask, uint16 t) external {
        if (t % 6 != 0) return;
        mask &= 0x1f;
        uint16 n = _pop(mask);
        t = n == 0 ? 0 : uint16(_bound(t, 1, n));
        address[] memory g = new address[](n);
        uint256 k;
        for (uint256 i = 0; i < 5; i++) if (mask & (uint8(1 << i)) != 0) g[k++] = G[i];
        bool gated = _gated();
        bool pending = account.recoveryPending();
        vm.prank(modelOwner);
        account.setGuardians(g, t);
        _voided(gated, pending);
        gMask = mask;
        modelThreshold = t;
        epoch++;
    }

    /// @dev Guardians and candidates must never pass the owner gate.
    function strangerOwnerAction(uint256 who, uint256 nSeed) external {
        address s = who % 2 == 0 ? G[who % 5] : N[nSeed % 4];
        if (s == modelOwner) return;
        vm.startPrank(s);
        try account.cancelRecovery(bytes32(0)) { strangerOwner = true; } catch {}
        try account.transferOwnership(s) { strangerOwner = true; } catch {}
        vm.stopPrank();
    }

    function warp(uint256 dt) external {
        vm.warp(block.timestamp + _bound(dt, 0, 2 days));
    }
}

/// @notice Session-key handler: the handler is the account's EntryPoint and calls
///         validateUserOp directly (spend is recorded in validation).
contract SessionHandler is Test {
    CVINVehicleAccountHardened public account;
    CVINTestStable public token;
    uint256 internal constant OWNER_PK = 0x0111;
    uint256 internal constant KN_PK = 0x0222; // native-capped key
    uint256 internal constant KT_PK = 0x0333; // token-capped key
    uint256 internal constant BAD_PK = 0x0444;
    address public kn;
    address public kt;
    address internal constant TARGET = address(0x7A76E7);
    uint256 public constant CAP_N = 1 ether;
    uint256 public constant CAP_T = 1_000e6;

    struct KD { address key; uint256 day; }
    KD[] public touched;
    mapping(address => mapping(uint256 => uint256)) public modelSpent;
    mapping(address => mapping(uint256 => bool)) internal seen;
    bool public capBreached;
    bool public badSigAccepted;
    bool public revokedSpent;
    bool public knRevoked;
    uint256 public okSpends;

    constructor() {
        token = new CVINTestStable();
        account = new CVINVehicleAccountHardened(address(this), vm.addr(OWNER_PK), new address[](0), 0, 1 days, 2 days);
        kn = vm.addr(KN_PK);
        kt = vm.addr(KT_PK);
        _addKeys();
    }

    function _addKeys() internal {
        address[] memory tg = new address[](2);
        tg[0] = TARGET;
        tg[1] = address(token);
        bytes4[] memory sel = new bytes4[](3);
        sel[0] = bytes4(0);
        sel[1] = 0xa9059cbb;
        sel[2] = 0x095ea7b3;
        uint48 until = uint48(block.timestamp + 3650 days);
        vm.startPrank(vm.addr(OWNER_PK));
        account.addSessionKey(kn, CVINVehicleAccountHardened.SessionPolicy(tg, sel, CAP_N, until, address(0)));
        account.addSessionKey(kt, CVINVehicleAccountHardened.SessionPolicy(tg, sel, CAP_T, until, address(token)));
        vm.stopPrank();
    }

    function touchedLength() external view returns (uint256) {
        return touched.length;
    }

    function _op(uint256 pk, address key, bytes memory callData) internal returns (bool ok, uint256 vd) {
        PackedUserOperation memory op;
        op.sender = address(account);
        op.callData = callData;
        bytes32 h = keccak256(abi.encode(callData, block.timestamp, okSpends, gasleft()));
        bytes32 digest = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", h));
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(pk, digest);
        op.signature = abi.encodePacked(key, r, s, v);
        try account.validateUserOp(op, h, 0) returns (uint256 d) { ok = true; vd = d; } catch {}
    }

    function _book(address key, uint256 amount, uint256 cap) internal {
        uint256 day = block.timestamp / 1 days;
        if (!seen[key][day]) { seen[key][day] = true; touched.push(KD(key, day)); }
        modelSpent[key][day] += amount;
        if (modelSpent[key][day] > cap) capBreached = true;
        okSpends++;
    }

    function spendNative(uint256 value, bool badSig) external {
        value = _bound(value, 0, 0.6 ether);
        bytes memory cd = abi.encodeCall(account.execute, (TARGET, value, ""));
        (bool ok, uint256 vd) = _op(badSig ? BAD_PK : KN_PK, kn, cd);
        if (!ok) return;
        if (vd != 0) return;
        if (badSig) badSigAccepted = true;
        if (knRevoked) revokedSpent = true;
        _book(kn, value, CAP_N);
    }

    function spendToken(uint256 amount, bool viaApprove) external {
        amount = _bound(amount, 0, 600e6);
        bytes memory inner = viaApprove
            ? abi.encodeWithSelector(0x095ea7b3, TARGET, amount)
            : abi.encodeWithSelector(0xa9059cbb, TARGET, amount);
        bytes memory cd = abi.encodeCall(account.execute, (address(token), 0, inner));
        (bool ok, uint256 vd) = _op(KT_PK, kt, cd);
        if (ok && vd == 0) _book(kt, amount, CAP_T);
    }

    function revokeOrRestore(bool restore) external {
        vm.startPrank(vm.addr(OWNER_PK));
        if (restore) {
            vm.stopPrank();
            _addKeys();
            knRevoked = false;
            return;
        }
        account.revokeSessionKey(kn);
        vm.stopPrank();
        knRevoked = true;
    }

    function warp(uint256 dt) external {
        vm.warp(block.timestamp + _bound(dt, 0, 30 hours));
    }
}

/// @notice Paymaster handler: real CVINMinimalEntryPointPM + CVINSponsorPaymaster; the
///         handler is the sponsor. Account A starts allow-listed, account B does not.
contract PaymasterHandler is Test {
    CVINMinimalEntryPointPM public ep;
    CVINSponsorPaymaster public pm;
    CVINVehicleAccountHardened[2] public acct;
    uint256[2] internal pk = [uint256(0x0AAA), uint256(0x0BBB)];
    mapping(address => uint256) public granted;
    mapping(address => bool) public modelAllowed;
    bool public sponsoredUnlisted;
    bool public strangerSet;
    uint256 public okOps;

    constructor() {
        ep = new CVINMinimalEntryPointPM();
        pm = new CVINSponsorPaymaster(address(ep), address(this));
        for (uint256 i = 0; i < 2; i++) {
            acct[i] = new CVINVehicleAccountHardened(address(ep), vm.addr(pk[i]), new address[](0), 0, 1 days, 2 days);
        }
        _set(0, true, 2_000_000);
    }

    function _set(uint256 i, bool a, uint256 b) internal {
        pm.setSponsorship(address(acct[i]), a, b);
        modelAllowed[address(acct[i])] = a;
        granted[address(acct[i])] = a ? b : 0;
    }

    function account(uint256 i) external view returns (address) {
        return address(acct[i]);
    }

    function setSponsorship(uint256 i, bool a, uint256 b) external {
        _set(i % 2, a, _bound(b, 0, 3_000_000));
    }

    function strangerSetSponsorship(uint256 i) external {
        vm.prank(address(0xBAD));
        try pm.setSponsorship(address(acct[i % 2]), true, 1e9) { strangerSet = true; } catch {}
    }

    function op(uint256 i, uint256 vGas, uint256 cGas, uint256 pre) external {
        i = i % 2;
        address s = address(acct[i]);
        PackedUserOperation memory u;
        u.sender = s;
        u.nonce = ep.nonces(s);
        u.callData = abi.encodeCall(CVINVehicleAccountHardened.execute, (address(0xDEAD), 0, ""));
        u.accountGasLimits = bytes32((_bound(vGas, 0, 300_000) << 128) | _bound(cGas, 30_000, 300_000));
        u.preVerificationGas = _bound(pre, 0, 50_000);
        u.paymasterAndData = abi.encodePacked(address(pm));
        bytes32 h = ep.getUserOpHash(u);
        (uint8 v, bytes32 r, bytes32 ss) =
            vm.sign(pk[i], keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", h)));
        u.signature = abi.encodePacked(r, ss, v);
        bool allowedBefore = pm.allowed(s);
        try ep.handleOp(u) {
            if (!allowedBefore) sponsoredUnlisted = true;
            okOps++;
        } catch {}
    }
}

contract RecoveryInvariants is Test {
    RecoveryHandler internal r;

    function setUp() public {
        r = new RecoveryHandler();
        targetContract(address(r));
    }

    /// R1 recovery never executes before readyAt (= arming time + timelock).
    function invariant_R1_noExecBeforeReadyAt() public view { assertFalse(r.earlyExec()); }
    /// R2 never with fewer than threshold distinct guardian approvals.
    function invariant_R2_thresholdDistinctApprovals() public view { assertFalse(r.underApproved()); }
    /// R3 any owner action / veto / guardian change (and a completed recovery) voids pending proposals.
    function invariant_R3_ownerActionsVoidProposals() public view {
        assertFalse(r.voidedUsed());
        assertEq(r.account().recoveryNonce(), r.epoch());
    }
    /// R5 (ruling R-4) the owner never voids a pending recovery without a guardian-backed veto.
    function invariant_R5_vetoIsGuardianGated() public view { assertFalse(r.unbackedVoid()); }
    /// R4 only guardians approve; only the owner acts as owner; owner matches the model.
    function invariant_R4_onlyGuardiansOnlyOwner() public view {
        assertFalse(r.nonGuardianOk());
        assertFalse(r.strangerOwner());
        assertEq(r.account().owner(), r.modelOwner());
    }

    function afterInvariant() external {
        vm.writeLine("stats/recovery.csv", string.concat(vm.toString(r.okExec()), ",", vm.toString(r.okApprove())));
    }
}

contract SessionKeyInvariants is Test {
    SessionHandler internal sh;

    function setUp() public {
        sh = new SessionHandler();
        targetContract(address(sh));
    }

    /// S1 session-key spend per UTC day never exceeds the cap (and matches the model).
    function invariant_S1_dailyCap() public view {
        assertFalse(sh.capBreached());
        CVINVehicleAccountHardened a = sh.account();
        for (uint256 i = 0; i < sh.touchedLength(); i++) {
            (address k, uint256 d) = sh.touched(i);
            uint256 cap = k == sh.kn() ? sh.CAP_N() : sh.CAP_T();
            assertLe(a.spentOn(k, d), cap);
            assertEq(a.spentOn(k, d), sh.modelSpent(k, d));
        }
    }
    /// S2 a wrong signer or a revoked key never validates.
    function invariant_S2_noBadSigNoRevokedSpend() public view {
        assertFalse(sh.badSigAccepted());
        assertFalse(sh.revokedSpent());
    }

    function afterInvariant() external {
        vm.writeLine("stats/session.csv", vm.toString(sh.okSpends()));
    }
}

contract PaymasterInvariants is Test {
    PaymasterHandler internal ph;

    function setUp() public {
        ph = new PaymasterHandler();
        targetContract(address(ph));
    }

    /// P1 budget never exceeds the sponsor's grant (never negative: no underflow path), zero when delisted.
    function invariant_P1_budgetBounded() public view {
        CVINSponsorPaymaster pm = ph.pm();
        for (uint256 i = 0; i < 2; i++) {
            address a = ph.account(i);
            assertLe(pm.gasBudget(a), ph.granted(a));
            if (!pm.allowed(a)) assertEq(pm.gasBudget(a), 0);
        }
    }
    /// P2 an account not on the allow-list is never sponsored; only the sponsor edits the list.
    function invariant_P2_unlistedNeverSponsored() public view {
        assertFalse(ph.sponsoredUnlisted());
        assertFalse(ph.strangerSet());
    }

    function afterInvariant() external {
        vm.writeLine("stats/paymaster.csv", vm.toString(ph.okOps()));
    }
}
