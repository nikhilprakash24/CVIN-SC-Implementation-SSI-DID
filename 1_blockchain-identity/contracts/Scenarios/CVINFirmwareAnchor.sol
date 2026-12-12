// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title CVINFirmwareAnchor
 * @notice Work package 5.1 (scenario X7, recall -> OTA chain of custody). An OEM
 *         (publisher) anchors, once per software release, the hash of the Image
 *         repository's signed Targets metadata and the hash of the Root metadata
 *         that delegates the Targets keys (Uptane S58 roles). A vehicle checks the
 *         anchor before it installs: an image whose Targets metadata was never
 *         anchored, was anchored with a different root, or whose release was
 *         revoked is refused.
 *
 *   Publishers  The governor (deployer) adds and removes publishers.
 *   Releases    anchorRelease(releaseId, hardwareId, targetsHash, rootHash, version)
 *               stores one immutable record per releaseId. It rejects: a non-
 *               publisher, a zero hash, version 0, a second anchor for the same
 *               releaseId, and a Targets version that does not strictly increase per
 *               (publisher, hardwareId). The last rule is an on-chain rollback guard
 *               that holds even for a vehicle that lost its local Uptane state.
 *   Revocation  The release's publisher may revoke it (e.g. a bad image pulled).
 *               isAnchored() is false for a revoked release.
 *
 * Why not CVINAnchorLog (WP 4.2): that log keys roots by (anchorer, minute) and
 * stores no version, so a vehicle cannot look a release up by id, and nothing
 * stops a publisher anchoring an older Targets version later. The fleet's install
 * records still go to CVINAnchorLog as one Merkle root (P15).
 *
 * Research scaffolding: no publisher threshold on chain (the k-of-n Targets
 * signatures are checked off chain by the Uptane client), no expiry.
 */
contract CVINFirmwareAnchor {
    struct Release {
        bytes32 hardwareId;
        bytes32 targetsHash;
        bytes32 rootHash;
        uint64 targetsVersion;
        uint64 anchoredAt;
        address publisher;
        bool revoked;
    }

    /// @notice Deployer; the only account that may add or remove publishers.
    address public immutable governor;
    /// @notice Publisher (OEM) allow-list.
    mapping(address => bool) public isPublisher;
    mapping(bytes32 => Release) private _releases;
    /// @notice Highest anchored Targets version per publisher and hardware id.
    mapping(address => mapping(bytes32 => uint64)) public latestVersion; // publisher => hardwareId => version

    /// @notice A publisher was enabled or disabled.
    /// @param publisher The publisher address.
    /// @param enabled True if it may now anchor.
    event PublisherSet(address indexed publisher, bool enabled);
    /// @notice A release was anchored.
    /// @param releaseId Release id.
    /// @param publisher Anchoring OEM.
    /// @param hardwareId Hardware id the release targets.
    /// @param targetsHash SHA-256 of the signed Image Targets metadata.
    /// @param rootHash SHA-256 of the signed Image Root metadata.
    /// @param targetsVersion Targets metadata version.
    event ReleaseAnchored(bytes32 indexed releaseId, address indexed publisher, bytes32 indexed hardwareId,
                          bytes32 targetsHash, bytes32 rootHash, uint64 targetsVersion);
    /// @notice A release was revoked by its publisher.
    /// @param releaseId Release id.
    /// @param publisher The publisher that revoked it.
    event ReleaseRevoked(bytes32 indexed releaseId, address indexed publisher);

    error NotGovernor();
    error NotPublisher(address who);
    error ZeroHash();
    error ZeroVersion();
    error AlreadyAnchored(bytes32 releaseId);
    error VersionNotIncreasing(bytes32 hardwareId, uint64 version, uint64 latest);
    error UnknownRelease(bytes32 releaseId);
    error NotReleasePublisher(bytes32 releaseId, address who);

    /// @notice Sets the deployer as governor.
    constructor() {
        governor = msg.sender;
    }

    /// @notice Enable or disable a publisher (governor only).
    /// @param publisher The publisher address.
    /// @param enabled True to allow anchoring.
    function setPublisher(address publisher, bool enabled) external {
        if (msg.sender != governor) revert NotGovernor();
        isPublisher[publisher] = enabled;
        emit PublisherSet(publisher, enabled);
    }

    /// @notice Anchor one release; immutable, version strictly increasing per (publisher, hardwareId).
    /// @param releaseId Release id (unique).
    /// @param hardwareId Hardware id the release targets.
    /// @param targetsHash SHA-256 of the signed Image Targets metadata.
    /// @param rootHash SHA-256 of the signed Image Root metadata.
    /// @param targetsVersion Targets metadata version.
    function anchorRelease(bytes32 releaseId, bytes32 hardwareId, bytes32 targetsHash, bytes32 rootHash,
                           uint64 targetsVersion) external {
        if (!isPublisher[msg.sender]) revert NotPublisher(msg.sender);
        if (releaseId == bytes32(0) || hardwareId == bytes32(0) || targetsHash == bytes32(0) || rootHash == bytes32(0))
            revert ZeroHash();
        if (targetsVersion == 0) revert ZeroVersion();
        if (_releases[releaseId].publisher != address(0)) revert AlreadyAnchored(releaseId);
        uint64 latest = latestVersion[msg.sender][hardwareId];
        if (targetsVersion <= latest) revert VersionNotIncreasing(hardwareId, targetsVersion, latest);
        latestVersion[msg.sender][hardwareId] = targetsVersion;
        _releases[releaseId] = Release(hardwareId, targetsHash, rootHash, targetsVersion, uint64(block.timestamp),
                                       msg.sender, false);
        emit ReleaseAnchored(releaseId, msg.sender, hardwareId, targetsHash, rootHash, targetsVersion);
    }

    /// @notice Revoke a release (its publisher only).
    /// @param releaseId Release id.
    function revokeRelease(bytes32 releaseId) external {
        Release storage r = _releases[releaseId];
        if (r.publisher == address(0)) revert UnknownRelease(releaseId);
        if (r.publisher != msg.sender) revert NotReleasePublisher(releaseId, msg.sender);
        r.revoked = true;
        emit ReleaseRevoked(releaseId, msg.sender);
    }

    /// @notice Read a release record.
    /// @param releaseId Release id.
    /// @return The stored release (zero publisher if unknown).
    function releaseOf(bytes32 releaseId) external view returns (Release memory) {
        return _releases[releaseId];
    }

    /// @notice True iff the release exists, is not revoked, and matches the given hashes and version.
    /// @param releaseId Release id.
    /// @param targetsHash Expected Targets metadata hash.
    /// @param rootHash Expected Root metadata hash.
    /// @param targetsVersion Expected Targets version.
    /// @return True when every check holds.
    function isAnchored(bytes32 releaseId, bytes32 targetsHash, bytes32 rootHash, uint64 targetsVersion)
        external view returns (bool)
    {
        Release storage r = _releases[releaseId];
        return r.publisher != address(0) && !r.revoked && r.targetsHash == targetsHash && r.rootHash == rootHash
            && r.targetsVersion == targetsVersion;
    }
}
