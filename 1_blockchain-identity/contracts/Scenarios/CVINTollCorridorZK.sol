// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

/// @notice The snarkjs Groth16 verifier for toll_passage.circom (TollPassageGroth16Verifier).
interface ITollPassageVerifier {
    /// @notice Verify a Groth16 proof.
    /// @param a Proof point A.
    /// @param b Proof point B.
    /// @param c Proof point C.
    /// @param pub Public signals [nullifier, noteNullifier, idRoot, noteRoot, corridorId, epoch, ticketHash].
    /// @return True if the proof verifies.
    function verifyProof(
        uint256[2] calldata a, uint256[2][2] calldata b, uint256[2] calldata c, uint256[7] calldata pub
    ) external view returns (bool);
}

/**
 * @title CVINTollCorridorZK
 * @notice WP 2.1 (idea P5): an unlinkable variant of scenario X1 (CVINTollCorridor, left unchanged).
 *
 *   X1's TollPaid event names the vehicle DID, so trips link across gantries (X1 finding 2,
 *   "rotation is not unlinkability"). Here no vehicle identifier reaches the chain at a toll:
 *
 *   GROUP   The ministry (authority) inserts each endorsed vehicle's identity commitment
 *           Poseidon(secret) into a per-class Poseidon Merkle tree off chain and publishes the
 *           root here. The current and the previous root of a class are accepted; older roots
 *           are stale.
 *   CREDIT  Per-DID escrow would link trips, so payment is prepaid anonymous credit: a deposit
 *           buys k toll units for one (class, epoch) and posts k credit-note commitments
 *           Poseidon(noteSecret, 1). After the deposit window the authority publishes the root of
 *           that (class, epoch) credit tree (recomputable by anyone from CreditBought events).
 *   TOLL    The gantry relays a Groth16 proof (circuit toll_passage.circom): membership in the
 *           class tree and in the (class, epoch) credit tree, a passage nullifier
 *           Poseidon(secret, corridorId, epoch) and a note nullifier Poseidon(noteSecret, 2),
 *           bound to ticketHash (gantry, corridor, epoch, class, trip salt) as the external signal.
 *           After bindDeployment() the ticketHash also commits to this contract's address, which
 *           closes cross-deployment replay; before it (the default) it does not.
 *
 * The epoch is an authority-set counter (not block time), so committed test proofs stay valid.
 *
 * Research scaffolding: the Groth16 keys come from a single-party setup with fixed entropy and are
 * INSECURE (anyone can forge proofs). Single authority, no refund of unspent notes, no dispute window.
 */
contract CVINTollCorridorZK {
    using SafeERC20 for IERC20;

    uint256 internal constant SNARK_FIELD =
        21888242871839275222246405745257275088548364400416034343698204186575808495617; // BN254 scalar field r

    // Reason codes (0 = OK).
    /// @notice checkPassage reason code: the passage would settle.
    uint8 public constant OK = 0;
    /// @notice Reason code: caller is not an enabled gantry.
    uint8 public constant E_GANTRY = 1;
    /// @notice Reason code: no fee set for the vehicle class.
    uint8 public constant E_UNKNOWN_CLASS = 2;
    /// @notice Reason code: corridor not enabled.
    uint8 public constant E_CORRIDOR = 3;
    /// @notice Reason code: epoch is not the current epoch.
    uint8 public constant E_EPOCH = 4;
    /// @notice Reason code: identity root is neither the class's current nor previous root.
    uint8 public constant E_ID_ROOT = 5;
    /// @notice Reason code: credit root is not the published (class, epoch) root.
    uint8 public constant E_NOTE_ROOT = 6;
    /// @notice Reason code: passage nullifier already used.
    uint8 public constant E_NULLIFIER_USED = 7;
    /// @notice Reason code: credit note already spent.
    uint8 public constant E_NOTE_SPENT = 8;
    /// @notice Reason code: Groth16 proof does not verify.
    uint8 public constant E_BAD_PROOF = 9;
    /// @notice Reason code: a nullifier or the corridor id is not below the BN254 scalar field.
    uint8 public constant E_FIELD = 10;

    struct Passage {
        uint8 vehicleClass;
        uint256 corridorId;
        uint256 epoch;
        uint256 tripSalt;      // fresh per trip, chosen by the vehicle
        uint256 idRoot;
        uint256 noteRoot;
        uint256 nullifier;
        uint256 noteNullifier;
    }

    struct Proof {
        uint256[2] a;
        uint256[2][2] b;
        uint256[2] c;
    }

    /// @notice Deployer (ministry); manages gantries, corridors, fees, roots and the epoch.
    address public immutable authority;
    /// @notice Settlement stablecoin.
    IERC20 public immutable token;
    /// @notice Groth16 verifier for toll_passage.circom.
    ITollPassageVerifier public immutable verifier;

    /// @notice Authority-set epoch counter (not block time).
    uint256 public currentEpoch;
    /// @notice gantry (RSU) => enabled.
    mapping(address => bool) public isGantry;
    /// @notice corridor id => enabled.
    mapping(uint256 => bool) public corridorEnabled;
    /// @notice vehicle class => current fee in token base units.
    mapping(uint8 => uint128) public feeOf;
    /// @notice vehicle class => a fee has been set.
    mapping(uint8 => bool) public classEnabled;
    /// @notice vehicle class => current identity-group root.
    mapping(uint8 => uint256) public idRootOf;        // current identity root per class
    /// @notice vehicle class => previous identity-group root (grace for in-flight proofs).
    mapping(uint8 => uint256) public prevIdRootOf;    // previous root (grace for in-flight proofs)
    /// @notice class => epoch => published credit-tree root.
    mapping(uint8 => mapping(uint256 => uint256)) public noteRootOf;       // class => epoch => credit root
    /// @notice class => epoch => note price in token base units, locked at the first purchase.
    mapping(uint8 => mapping(uint256 => uint128)) public notePriceOf;      // price locked at first deposit
    /// @notice class => epoch => credit notes sold (next leaf index).
    mapping(uint8 => mapping(uint256 => uint256)) public notesSold;
    /// @notice passage nullifier => used.
    mapping(uint256 => bool) public nullifierUsed;     // passage nullifiers
    /// @notice note nullifier => spent.
    mapping(uint256 => bool) public noteSpent;         // note nullifiers
    /// @notice Prepaid credit not yet spent, in token base units.
    uint256 public creditPool;                         // prepaid, not yet spent
    /// @notice Spent credit not yet swept, in token base units.
    uint256 public treasury;                           // spent
    /// @notice True once the authority called {bindDeployment}: {ticketHash} then also commits to this
    /// contract's address, so a proof made for another deployment does not verify here. One-way.
    bool public deploymentBound;

    /// @notice Emitted when a gantry is enabled or disabled.
    /// @param gantry Gantry address.
    /// @param enabled New state.
    event GantrySet(address indexed gantry, bool enabled);
    /// @notice Emitted when a corridor is enabled or disabled.
    /// @param corridorId Corridor id.
    /// @param enabled New state.
    event CorridorSet(uint256 indexed corridorId, bool enabled);
    /// @notice Emitted when a class fee is set.
    /// @param vehicleClass Vehicle class.
    /// @param fee Fee in token base units.
    event FeeSet(uint8 indexed vehicleClass, uint128 fee);
    /// @notice Emitted when a class identity root is published.
    /// @param vehicleClass Vehicle class.
    /// @param root New Poseidon Merkle root.
    event IdRootSet(uint8 indexed vehicleClass, uint256 root);
    /// @notice Emitted when the epoch changes.
    /// @param epoch New epoch.
    event EpochSet(uint256 epoch);
    /// @notice Emitted when credit notes are bought (the leaves of the (class, epoch) credit tree).
    /// @param vehicleClass Vehicle class.
    /// @param epoch Epoch.
    /// @param firstIndex Leaf index of the first note.
    /// @param noteCommitments Note commitments Poseidon(noteSecret, 1), in order.
    /// @param paid Amount paid in token base units.
    event CreditBought(uint8 indexed vehicleClass, uint256 indexed epoch, uint256 firstIndex, uint256[] noteCommitments, uint256 paid);
    /// @notice Emitted when a (class, epoch) credit root is published.
    /// @param vehicleClass Vehicle class.
    /// @param epoch Epoch.
    /// @param root Credit-tree root.
    /// @param notes Notes sold for (class, epoch) at publication.
    event CreditRootSet(uint8 indexed vehicleClass, uint256 indexed epoch, uint256 root, uint256 notes);
    /// @notice Emitted when an unlinkable toll settles (no vehicle identifier).
    /// @param gantry Submitting gantry.
    /// @param vehicleClass Vehicle class.
    /// @param corridorId Corridor id.
    /// @param epoch Epoch.
    /// @param fee Fee in token base units.
    /// @param nullifier Passage nullifier.
    /// @param noteNullifier Note nullifier.
    /// @param ticketHash Proof external signal.
    event TollPaidZK(
        address indexed gantry, uint8 vehicleClass, uint256 corridorId, uint256 epoch,
        uint256 fee, uint256 nullifier, uint256 noteNullifier, uint256 ticketHash
    );
    /// @notice Emitted when the authority sweeps the treasury.
    /// @param to Recipient.
    /// @param amount Amount in token base units.
    event TreasurySwept(address indexed to, uint256 amount);
    /// @notice Emitted when the authority recovers stranded tokens (balance above creditPool + treasury).
    /// @param to Recipient.
    /// @param amount Surplus transferred, in token base units.
    event StrandedRecovered(address indexed to, uint256 amount);
    /// @notice Emitted once, when {ticketHash} becomes bound to this deployment.
    /// @param chainId The chain id committed to.
    /// @param corridor This contract's address, now part of every ticketHash.
    event DeploymentBound(uint256 chainId, address indexed corridor);

    error NotAuthority();
    error PassageRejected(uint8 code);
    error BadDeposit();
    error AlreadyBound();

    /// @notice Restricts to the authority. Reverts NotAuthority.
    modifier onlyAuthority() {
        if (msg.sender != authority) revert NotAuthority();
        _;
    }

    /// @notice The deployer becomes the authority.
    /// @param token_ Settlement stablecoin.
    /// @param verifier_ Groth16 verifier.
    constructor(address token_, address verifier_) {
        authority = msg.sender;
        token = IERC20(token_);
        verifier = ITollPassageVerifier(verifier_);
    }

    // ---------------------------------------------------------------- admin

    /// @notice Enable or disable a gantry. Authority only.
    /// @param gantry Gantry address.
    /// @param enabled New state.
    function setGantry(address gantry, bool enabled) external onlyAuthority {
        isGantry[gantry] = enabled;
        emit GantrySet(gantry, enabled);
    }

    /// @notice Enable or disable a corridor. Authority only.
    /// @param corridorId Corridor id.
    /// @param enabled New state.
    function setCorridor(uint256 corridorId, bool enabled) external onlyAuthority {
        corridorEnabled[corridorId] = enabled;
        emit CorridorSet(corridorId, enabled);
    }

    /// @notice Set (and enable) a class fee; applies to (class, epoch) pairs with no note sold yet. Authority only.
    /// @param vehicleClass Vehicle class.
    /// @param fee Fee in token base units.
    function setFee(uint8 vehicleClass, uint128 fee) external onlyAuthority {
        feeOf[vehicleClass] = fee;
        classEnabled[vehicleClass] = true;
        emit FeeSet(vehicleClass, fee);
    }

    /// @notice Publish a new identity-group root for a class (after inserting or removing members off
    /// chain); the old root stays valid as the previous root. Authority only.
    /// @param vehicleClass Vehicle class.
    /// @param root New Poseidon Merkle root.
    function setIdRoot(uint8 vehicleClass, uint256 root) external onlyAuthority {
        prevIdRootOf[vehicleClass] = idRootOf[vehicleClass];
        idRootOf[vehicleClass] = root;
        emit IdRootSet(vehicleClass, root);
    }

    /// @notice Set the current epoch. Authority only.
    /// @param epoch New epoch.
    function setEpoch(uint256 epoch) external onlyAuthority {
        currentEpoch = epoch;
        emit EpochSet(epoch);
    }

    /// @notice Publish the credit-tree root of (class, epoch). Leaves are the notes of CreditBought, in
    /// order. Authority only.
    /// @param vehicleClass Vehicle class.
    /// @param epoch Epoch.
    /// @param root Credit-tree root.
    function setCreditRoot(uint8 vehicleClass, uint256 epoch, uint256 root) external onlyAuthority {
        noteRootOf[vehicleClass][epoch] = root;
        emit CreditRootSet(vehicleClass, epoch, root, notesSold[vehicleClass][epoch]);
    }

    /// @notice Transfer the whole treasury out. Authority only.
    /// @param to Recipient.
    function sweep(address to) external onlyAuthority {
        uint256 amount = treasury;
        treasury = 0;
        token.safeTransfer(to, amount);
        emit TreasurySwept(to, amount);
    }

    /// @notice Tokens held above creditPool + treasury: sent here by a plain transfer, so neither the
    /// prepaid credit nor the treasury owns them (the P5.3 "stranded donations" finding applies here too).
    /// @return Surplus in token base units (0 when the balance does not exceed creditPool + treasury).
    function strandedBalance() public view returns (uint256) {
        uint256 bal = token.balanceOf(address(this));
        uint256 owed = creditPool + treasury;
        return bal > owed ? bal - owed : 0;
    }

    /// @notice Transfer the stranded surplus out. Authority only (reverts NotAuthority). It moves only
    /// {strandedBalance}; creditPool and treasury are not touched, so prepaid credit and collected tolls
    /// cannot leave through this path. Emits {StrandedRecovered} (also for a zero surplus).
    /// @param to Recipient.
    /// @return amount Surplus transferred, in token base units.
    function recoverStranded(address to) external onlyAuthority returns (uint256 amount) {
        amount = strandedBalance();
        if (amount != 0) token.safeTransfer(to, amount);
        emit StrandedRecovered(to, amount);
    }

    /// @notice Bind {ticketHash} to this deployment (P2.1 caveat: cross-deployment replay). Authority only
    /// (reverts NotAuthority); one-way (a second call reverts AlreadyBound). Emits {DeploymentBound}.
    /// @dev ticketHash is a public input of the Groth16 proof, so the binding is a change of the value the
    /// prover commits to, not of the circuit. It is a switch and not the default because the committed
    /// test proofs were made over the unbound value; a proof made before the switch stops verifying after
    /// it, so call this before the first deposit window. Wallets must then compute the bound formula.
    function bindDeployment() external onlyAuthority {
        if (deploymentBound) revert AlreadyBound();
        deploymentBound = true;
        emit DeploymentBound(block.chainid, address(this));
    }

    // --------------------------------------------------------------- credit

    /// @notice Buy k toll units for (class, epoch). Anyone may pay; the payer is visible, the notes are not
    /// linkable to later passages except by timing (see the results note's anonymity-set analysis).
    /// Reverts BadDeposit for k = 0, an unknown class or a past epoch.
    /// @param vehicleClass Vehicle class.
    /// @param epoch Epoch (>= currentEpoch).
    /// @param noteCommitments k note commitments Poseidon(noteSecret, 1).
    function buyCredit(uint8 vehicleClass, uint256 epoch, uint256[] calldata noteCommitments) external {
        uint256 k = noteCommitments.length;
        if (k == 0 || !classEnabled[vehicleClass] || epoch < currentEpoch) revert BadDeposit();
        uint128 price = notePriceOf[vehicleClass][epoch];
        if (price == 0) {
            price = feeOf[vehicleClass];
            notePriceOf[vehicleClass][epoch] = price;
        }
        uint256 paid = uint256(price) * k;
        token.safeTransferFrom(msg.sender, address(this), paid);
        creditPool += paid;
        uint256 first = notesSold[vehicleClass][epoch];
        notesSold[vehicleClass][epoch] = first + k;
        emit CreditBought(vehicleClass, epoch, first, noteCommitments, paid);
    }

    // -------------------------------------------------------------- hashing

    /// @notice External signal of the proof: binds it to one gantry, corridor, epoch, class and trip.
    /// @param gantry Submitting gantry.
    /// @param p The passage.
    /// @dev Unbound (default): the value does not include this contract's address, so a proof accepted by
    /// one deployment also verifies on another deployment on the same chain that has the same gantry,
    /// corridor id, epoch and roots. After {bindDeployment} the address is included and such a proof fails
    /// with E_BAD_PROOF.
    /// @return Unbound: keccak256(chainid, gantry, corridorId, epoch, class, tripSalt) >> 8. Bound:
    /// keccak256(chainid, address(this), gantry, corridorId, epoch, class, tripSalt) >> 8. Both fit the field.
    function ticketHash(address gantry, Passage calldata p) public view returns (uint256) {
        if (deploymentBound) {
            return uint256(keccak256(abi.encode(
                block.chainid, address(this), gantry, p.corridorId, p.epoch, p.vehicleClass, p.tripSalt))) >> 8;
        }
        return uint256(keccak256(abi.encode(
            block.chainid, gantry, p.corridorId, p.epoch, p.vehicleClass, p.tripSalt))) >> 8;
    }

    // ------------------------------------------------------------ read path

    /// @notice Read path: would this passage settle if `gantry` submitted it now?
    /// @param p The passage public inputs.
    /// @param pr The Groth16 proof.
    /// @param gantry The submitting gantry.
    /// @return code OK (0) or the first failing E_* reason code.
    /// @return fee Note price in token base units (0 if rejected).
    /// @return th The proof's ticketHash.
    function checkPassage(Passage calldata p, Proof calldata pr, address gantry)
        public view returns (uint8 code, uint256 fee, uint256 th)
    {
        th = ticketHash(gantry, p);
        if (!isGantry[gantry]) return (E_GANTRY, 0, th);
        if (!classEnabled[p.vehicleClass]) return (E_UNKNOWN_CLASS, 0, th);
        if (!corridorEnabled[p.corridorId]) return (E_CORRIDOR, 0, th);
        if (p.epoch != currentEpoch) return (E_EPOCH, 0, th);
        if (p.idRoot == 0 || (p.idRoot != idRootOf[p.vehicleClass] && p.idRoot != prevIdRootOf[p.vehicleClass])) {
            return (E_ID_ROOT, 0, th);
        }
        if (p.noteRoot == 0 || p.noteRoot != noteRootOf[p.vehicleClass][p.epoch]) return (E_NOTE_ROOT, 0, th);
        if (p.nullifier >= SNARK_FIELD || p.noteNullifier >= SNARK_FIELD || p.corridorId >= SNARK_FIELD) {
            return (E_FIELD, 0, th);
        }
        if (nullifierUsed[p.nullifier]) return (E_NULLIFIER_USED, 0, th);
        if (noteSpent[p.noteNullifier]) return (E_NOTE_SPENT, 0, th);
        uint256[7] memory pub = [p.nullifier, p.noteNullifier, p.idRoot, p.noteRoot, p.corridorId, p.epoch, th];
        if (!verifier.verifyProof(pr.a, pr.b, pr.c, pub)) return (E_BAD_PROOF, 0, th);
        return (OK, notePriceOf[p.vehicleClass][p.epoch], th);
    }

    // ----------------------------------------------------------- write path

    /// @notice Settle a passage submitted by the gantry (msg.sender): consumes both nullifiers and moves
    /// one note price from the credit pool to the treasury. Reverts PassageRejected(code).
    /// @param p The passage public inputs.
    /// @param pr The Groth16 proof.
    /// @return fee Fee charged in token base units.
    function payTollZK(Passage calldata p, Proof calldata pr) external returns (uint256 fee) {
        uint8 code;
        uint256 th;
        (code, fee, th) = checkPassage(p, pr, msg.sender);
        if (code != OK) revert PassageRejected(code);
        nullifierUsed[p.nullifier] = true;
        noteSpent[p.noteNullifier] = true;
        creditPool -= fee;
        treasury += fee;
        emit TollPaidZK(msg.sender, p.vehicleClass, p.corridorId, p.epoch, fee, p.nullifier, p.noteNullifier, th);
    }
}
