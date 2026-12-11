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
 * Research scaffolding: no root revocation, no retention window, no lower bound on
 * how old a minute may be (an RSU may anchor a late minute once; WP 4.4 compares
 * anchor block time with the incident time).
 */
contract CVINAnchorLog {
    address public immutable governor;
    ITrustRegistry public immutable registry; // optional; zero = governor list only
    bytes32 public immutable regAction;
    bytes32 public immutable regResource;
    bytes32 public immutable regFramework;

    mapping(address => bool) public isListedAnchorer;
    mapping(address => mapping(uint64 => bytes32)) private _roots; // anchorer => minute => root

    event AnchorerSet(address indexed anchorer, bool enabled);
    event Anchored(address indexed anchorer, uint64 indexed minute, bytes32 root, uint32 count);

    error NotGovernor();
    error NotAnchorer(address who);
    error ZeroRoot();
    error ZeroCount();
    error FutureMinute(uint64 minute, uint64 currentMinute);
    error AlreadyAnchored(address anchorer, uint64 minute);

    constructor(address trustRegistry, bytes32 action, bytes32 resource, bytes32 framework) {
        governor = msg.sender;
        registry = ITrustRegistry(trustRegistry);
        regAction = action;
        regResource = resource;
        regFramework = framework;
    }

    function setAnchorer(address anchorer, bool enabled) external {
        if (msg.sender != governor) revert NotGovernor();
        isListedAnchorer[anchorer] = enabled;
        emit AnchorerSet(anchorer, enabled);
    }

    function isAnchorer(address who) public view returns (bool) {
        if (isListedAnchorer[who]) return true;
        if (address(registry) == address(0)) return false;
        try registry.isAuthorized(who, regAction, regResource, regFramework) returns (bool ok) {
            return ok;
        } catch {
            return false;
        }
    }

    function currentMinute() public view returns (uint64) {
        return uint64(block.timestamp / 60);
    }

    function anchor(bytes32 root, uint64 minute, uint32 count) external {
        if (!isAnchorer(msg.sender)) revert NotAnchorer(msg.sender);
        if (root == bytes32(0)) revert ZeroRoot();
        if (count == 0) revert ZeroCount();
        uint64 nowMin = currentMinute();
        if (minute > nowMin) revert FutureMinute(minute, nowMin);
        if (_roots[msg.sender][minute] != bytes32(0)) revert AlreadyAnchored(msg.sender, minute);
        _roots[msg.sender][minute] = root;
        emit Anchored(msg.sender, minute, root, count);
    }

    function rootOf(address anchorer, uint64 minute) external view returns (bytes32) {
        return _roots[anchorer][minute];
    }

    /// The domain-separated tree leaf for a 32-byte record digest (see the contract notice).
    function leafOf(bytes32 record) public pure returns (bytes32) {
        return keccak256(bytes.concat(keccak256(abi.encode(record))));
    }

    /// True iff `record` is in the tree whose root `anchorer` anchored for `minute`.
    /// `record` is the leaf PREIMAGE (record digest); the contract derives the leaf.
    function verifyInclusion(address anchorer, uint64 minute, bytes32 record, bytes32[] calldata proof)
        external view returns (bool)
    {
        bytes32 root = _roots[anchorer][minute];
        if (root == bytes32(0)) return false;
        return MerkleProof.verifyCalldata(proof, root, leafOf(record));
    }
}
