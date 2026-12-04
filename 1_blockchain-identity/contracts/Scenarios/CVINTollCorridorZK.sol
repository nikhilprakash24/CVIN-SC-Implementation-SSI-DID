// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

interface ITollPassageVerifier {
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
    uint8 public constant OK = 0;
    uint8 public constant E_GANTRY = 1;
    uint8 public constant E_UNKNOWN_CLASS = 2;
    uint8 public constant E_CORRIDOR = 3;
    uint8 public constant E_EPOCH = 4;
    uint8 public constant E_ID_ROOT = 5;
    uint8 public constant E_NOTE_ROOT = 6;
    uint8 public constant E_NULLIFIER_USED = 7;
    uint8 public constant E_NOTE_SPENT = 8;
    uint8 public constant E_BAD_PROOF = 9;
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

    address public immutable authority;
    IERC20 public immutable token;
    ITollPassageVerifier public immutable verifier;

    uint256 public currentEpoch;
    mapping(address => bool) public isGantry;
    mapping(uint256 => bool) public corridorEnabled;
    mapping(uint8 => uint128) public feeOf;
    mapping(uint8 => bool) public classEnabled;
    mapping(uint8 => uint256) public idRootOf;        // current identity root per class
    mapping(uint8 => uint256) public prevIdRootOf;    // previous root (grace for in-flight proofs)
    mapping(uint8 => mapping(uint256 => uint256)) public noteRootOf;       // class => epoch => credit root
    mapping(uint8 => mapping(uint256 => uint128)) public notePriceOf;      // price locked at first deposit
    mapping(uint8 => mapping(uint256 => uint256)) public notesSold;
    mapping(uint256 => bool) public nullifierUsed;     // passage nullifiers
    mapping(uint256 => bool) public noteSpent;         // note nullifiers
    uint256 public creditPool;                         // prepaid, not yet spent
    uint256 public treasury;                           // spent

    event GantrySet(address indexed gantry, bool enabled);
    event CorridorSet(uint256 indexed corridorId, bool enabled);
    event FeeSet(uint8 indexed vehicleClass, uint128 fee);
    event IdRootSet(uint8 indexed vehicleClass, uint256 root);
    event EpochSet(uint256 epoch);
    event CreditBought(uint8 indexed vehicleClass, uint256 indexed epoch, uint256 firstIndex, uint256[] noteCommitments, uint256 paid);
    event CreditRootSet(uint8 indexed vehicleClass, uint256 indexed epoch, uint256 root, uint256 notes);
    event TollPaidZK(
        address indexed gantry, uint8 vehicleClass, uint256 corridorId, uint256 epoch,
        uint256 fee, uint256 nullifier, uint256 noteNullifier, uint256 ticketHash
    );
    event TreasurySwept(address indexed to, uint256 amount);

    error NotAuthority();
    error PassageRejected(uint8 code);
    error BadDeposit();

    modifier onlyAuthority() {
        if (msg.sender != authority) revert NotAuthority();
        _;
    }

    constructor(address token_, address verifier_) {
        authority = msg.sender;
        token = IERC20(token_);
        verifier = ITollPassageVerifier(verifier_);
    }

    // ---------------------------------------------------------------- admin

    function setGantry(address gantry, bool enabled) external onlyAuthority {
        isGantry[gantry] = enabled;
        emit GantrySet(gantry, enabled);
    }

    function setCorridor(uint256 corridorId, bool enabled) external onlyAuthority {
        corridorEnabled[corridorId] = enabled;
        emit CorridorSet(corridorId, enabled);
    }

    function setFee(uint8 vehicleClass, uint128 fee) external onlyAuthority {
        feeOf[vehicleClass] = fee;
        classEnabled[vehicleClass] = true;
        emit FeeSet(vehicleClass, fee);
    }

    /// @notice Publish a new identity-group root for a class (after inserting or removing members off chain).
    function setIdRoot(uint8 vehicleClass, uint256 root) external onlyAuthority {
        prevIdRootOf[vehicleClass] = idRootOf[vehicleClass];
        idRootOf[vehicleClass] = root;
        emit IdRootSet(vehicleClass, root);
    }

    function setEpoch(uint256 epoch) external onlyAuthority {
        currentEpoch = epoch;
        emit EpochSet(epoch);
    }

    /// @notice Publish the credit-tree root of (class, epoch). Leaves are the notes of CreditBought, in order.
    function setCreditRoot(uint8 vehicleClass, uint256 epoch, uint256 root) external onlyAuthority {
        noteRootOf[vehicleClass][epoch] = root;
        emit CreditRootSet(vehicleClass, epoch, root, notesSold[vehicleClass][epoch]);
    }

    function sweep(address to) external onlyAuthority {
        uint256 amount = treasury;
        treasury = 0;
        token.safeTransfer(to, amount);
        emit TreasurySwept(to, amount);
    }

    // --------------------------------------------------------------- credit

    /// @notice Buy k toll units for (class, epoch). Anyone may pay; the payer is visible, the notes are not
    ///         linkable to later passages except by timing (see the results note's anonymity-set analysis).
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
    function ticketHash(address gantry, Passage calldata p) public view returns (uint256) {
        return uint256(keccak256(abi.encode(
            block.chainid, gantry, p.corridorId, p.epoch, p.vehicleClass, p.tripSalt))) >> 8;
    }

    // ------------------------------------------------------------ read path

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
