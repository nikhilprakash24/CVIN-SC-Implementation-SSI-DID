// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";
import "./CVINTrustRegistry.sol";

/**
 * @title CVINAnchorLog
 * @notice Work package 4.2 (idea P15): Merkle batch anchoring at the RSU. An
 *         authorised anchorer (an RSU) aggregates the N records it handled in one
 *         minute (verifications, attestations, telemetry samples) into one Merkle
 *         root and anchors that root once. The on-chain cost is one storage slot per
 *         (anchorer, minute), whatever N is.
 *
 *   Anchorers  The governor (deployer) adds and removes anchorers. Optionally, the
 *              constructor names a CVINTrustRegistry and an (action, resource,
 *              framework) triple; an address authorised there for that triple is an
 *              anchorer too. A reverting registry counts as "no".
 *   Anchors    anchor(root, minute, count) stores root at (msg.sender, minute).
 *              minute is a Unix minute (timestamp / 60). It rejects: a non-anchorer,
 *              a zero root, count == 0, a minute after the current block's minute,
 *              and a second root for the same (anchorer, minute). count is emitted,
 *              not stored.
 *   Leaves     A tree leaf is the double hash of a 32-byte record digest:
 *                  leaf = keccak256(bytes.concat(keccak256(abi.encode(record))))
 *              This is the OpenZeppelin StandardMerkleTree leaf for the encoding
 *              ["bytes32"]. Inner nodes are keccak256 of a sorted 64-byte pair
 *              (OZ MerkleProof, commutative). A leaf preimage is 32 bytes and an
 *              inner-node preimage is 64 bytes, and the leaf is hashed twice, so an
 *              inner node offered as a record cannot verify (second-preimage
 *              defence). Callers therefore pass the RECORD to verifyInclusion, never
 *              a leaf; there is deliberately no raw-leaf verification entry point.
 *
 *   Delay      maxAnchorDelay (in minutes, governor-set, 0 = disabled, the default)
 *              bounds how old an anchored minute may be: with K > 0, anchor rejects a
 *              minute more than K minutes before the current block's minute. With 0
 *              an RSU may anchor a late minute once, and WP 4.4 compares the anchor
 *              block time with the incident time off chain.
 *
 * Research scaffolding: no root revocation, no retention window.
 */
contract CVINAnchorLog {
    /// @notice Deployer; the only address that may add or remove listed anchorers.
    address public immutable governor;
    /// @notice Optional CVINTrustRegistry consulted by {isAnchorer}; zero means the governor list only.
    ITrustRegistry public immutable registry; // optional; zero = governor list only
    /// @notice Registry action an address must be authorised for to count as an anchorer.
    bytes32 public immutable regAction;
    /// @notice Registry resource an address must be authorised for to count as an anchorer.
    bytes32 public immutable regResource;
    /// @notice Registry framework an address must be authorised under to count as an anchorer.
    bytes32 public immutable regFramework;

    /// @notice anchorer => enabled by the governor (independent of the registry).
    mapping(address => bool) public isListedAnchorer;
    mapping(address => mapping(uint64 => bytes32)) private _roots; // anchorer => minute => root
    /// @notice Maximum age, in minutes, of a minute at anchoring time; 0 disables the bound (default).
    uint64 public maxAnchorDelay;

    /// @notice Emitted when the governor adds or removes a listed anchorer.
    /// @param anchorer The anchorer address.
    /// @param enabled True if added, false if removed.
    event AnchorerSet(address indexed anchorer, bool enabled);
    /// @notice Emitted when an anchorer anchors a Merkle root for a minute.
    /// @param anchorer The anchoring RSU (msg.sender).
    /// @param minute Unix minute (timestamp / 60) the batch covers.
    /// @param root Merkle root of the batch.
    /// @param count Number of records in the batch (emitted only, not stored).
    event Anchored(address indexed anchorer, uint64 indexed minute, bytes32 root, uint32 count);
    /// @notice Emitted when the governor sets the maximum anchoring delay.
    /// @param maxDelayMinutes New bound in minutes (0 = disabled).
    event MaxAnchorDelaySet(uint64 maxDelayMinutes);

    error NotGovernor();
    error NotAnchorer(address who);
    error ZeroRoot();
    error ZeroCount();
    error FutureMinute(uint64 minute, uint64 currentMinute);
    error AlreadyAnchored(address anchorer, uint64 minute);
    error StaleMinute(uint64 minute, uint64 oldestAllowed);

    /// @param trustRegistry Optional CVINTrustRegistry (zero = governor list only).
    /// @param action Registry action that makes an address an anchorer.
    /// @param resource Registry resource that makes an address an anchorer.
    /// @param framework Registry framework that makes an address an anchorer.
    constructor(address trustRegistry, bytes32 action, bytes32 resource, bytes32 framework) {
        governor = msg.sender;
        registry = ITrustRegistry(trustRegistry);
        regAction = action;
        regResource = resource;
        regFramework = framework;
    }

    /// @notice Add or remove a listed anchorer. Reverts NotGovernor unless called by the governor.
    /// @param anchorer The anchorer address.
    /// @param enabled True to add, false to remove.
    function setAnchorer(address anchorer, bool enabled) external {
        if (msg.sender != governor) revert NotGovernor();
        isListedAnchorer[anchorer] = enabled;
        emit AnchorerSet(anchorer, enabled);
    }

    /// @notice Set the maximum anchoring delay. Reverts NotGovernor unless called by the governor.
    /// Applies to later {anchor} calls only; roots already anchored stay valid. Emits {MaxAnchorDelaySet}.
    /// @param maxDelayMinutes Oldest accepted minute is currentMinute - maxDelayMinutes; 0 disables the bound.
    function setMaxAnchorDelay(uint64 maxDelayMinutes) external {
        if (msg.sender != governor) revert NotGovernor();
        maxAnchorDelay = maxDelayMinutes;
        emit MaxAnchorDelaySet(maxDelayMinutes);
    }

    /// @notice Whether `who` may anchor: listed by the governor, or authorised in the registry for
    /// (regAction, regResource, regFramework). A reverting registry counts as "no".
    /// @param who Address to check.
    /// @return True if `who` is an anchorer.
    function isAnchorer(address who) public view returns (bool) {
        if (isListedAnchorer[who]) return true;
        if (address(registry) == address(0)) return false;
        try registry.isAuthorized(who, regAction, regResource, regFramework) returns (bool ok) {
            return ok;
        } catch {
            return false;
        }
    }

    /// @notice The current block's Unix minute.
    /// @return block.timestamp / 60.
    function currentMinute() public view returns (uint64) {
        return uint64(block.timestamp / 60);
    }

    /// @notice Anchor the Merkle root of the records the caller handled in `minute`. Reverts
    /// NotAnchorer, ZeroRoot, ZeroCount, FutureMinute (minute after the current minute), StaleMinute
    /// (only when {maxAnchorDelay} > 0: minute older than currentMinute - maxAnchorDelay) or
    /// AlreadyAnchored (one root per (anchorer, minute)).
    /// @param root Merkle root (OZ sorted-pair tree over {leafOf} leaves).
    /// @param minute Unix minute (timestamp / 60) the batch covers; not in the future, and not older than
    /// {maxAnchorDelay} minutes when that bound is set.
    /// @param count Number of records in the batch (> 0; emitted, not stored).
    function anchor(bytes32 root, uint64 minute, uint32 count) external {
        if (!isAnchorer(msg.sender)) revert NotAnchorer(msg.sender);
        if (root == bytes32(0)) revert ZeroRoot();
        if (count == 0) revert ZeroCount();
        uint64 nowMin = currentMinute();
        if (minute > nowMin) revert FutureMinute(minute, nowMin);
        uint64 maxDelay = maxAnchorDelay;
        if (maxDelay != 0 && nowMin > maxDelay && minute < nowMin - maxDelay) {
            revert StaleMinute(minute, nowMin - maxDelay);
        }
        if (_roots[msg.sender][minute] != bytes32(0)) revert AlreadyAnchored(msg.sender, minute);
        _roots[msg.sender][minute] = root;
        emit Anchored(msg.sender, minute, root, count);
    }

    /// @notice The root `anchorer` anchored for `minute`.
    /// @param anchorer The anchoring RSU.
    /// @param minute Unix minute.
    /// @return The root, or zero if none was anchored.
    function rootOf(address anchorer, uint64 minute) external view returns (bytes32) {
        return _roots[anchorer][minute];
    }

    /// @notice The domain-separated tree leaf for a 32-byte record digest (see the contract notice).
    /// @param record The record digest (leaf preimage).
    /// @return keccak256(bytes.concat(keccak256(abi.encode(record)))).
    function leafOf(bytes32 record) public pure returns (bytes32) {
        return keccak256(bytes.concat(keccak256(abi.encode(record))));
    }

    /// @notice True iff `record` is in the tree whose root `anchorer` anchored for `minute`.
    /// `record` is the leaf PREIMAGE (record digest); the contract derives the leaf.
    /// @param anchorer The anchoring RSU.
    /// @param minute Unix minute of the batch.
    /// @param record The record digest (not a leaf).
    /// @param proof OZ MerkleProof sibling path.
    /// @return False if no root is anchored for (anchorer, minute) or the proof fails.
    function verifyInclusion(address anchorer, uint64 minute, bytes32 record, bytes32[] calldata proof)
        external view returns (bool)
    {
        bytes32 root = _roots[anchorer][minute];
        if (root == bytes32(0)) return false;
        return MerkleProof.verifyCalldata(proof, root, leafOf(record));
    }
}
