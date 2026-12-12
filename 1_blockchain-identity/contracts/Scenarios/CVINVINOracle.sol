// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";

/**
 * @title CVINVINOracle
 * @notice Work package 1.3 (idea P9). An m-of-n quorum oracle for vehicle records.
 *         Off-chain nodes read a VIN decode (shaped like NHTSA vPIC DecodeVinValues, S49)
 *         and a title history (shaped like NMVTIS, S50), and each signs the same EIP-712
 *         VINReport. submitReport accepts the report when at least `threshold` distinct
 *         authorised signers signed it.
 *
 *   Privacy    The report never carries the VIN or an unsalted VIN hash. vinCommitment is
 *              keccak256(salt || VIN) with a 32-byte salt the parties to a sale share
 *              off-chain. An unsalted hash of a VIN whose WMI, model and year are known
 *              leaves only the 6-digit serial unknown, which a laptop enumerates in seconds
 *              (docs/MEASUREMENT_CONDITIONS.md row #60, defect D64).
 *   Quorum     Signatures are recovered one by one. Each recovered signer counts only if it
 *              is in the signer set, and only once (a bitmap over signer indices). Invalid
 *              signatures and non-oracle signers add nothing; they do not revert.
 *   Freshness  observedAt must be within maxAge of block.timestamp and not in the future.
 *   Replay     The EIP-712 digest of an accepted report is consumed; the same report cannot
 *              be submitted twice. A report older than the stored one for the same
 *              commitment is refused, so latest-wins cannot be rolled back.
 *   Governance One governor manages the signer set, the threshold and maxAge.
 *
 * Research scaffolding: one governor key (no timelock), at most 256 signers, no signer
 * stake or slashing; a colluding quorum can attest anything (see the collusion matrix in
 * docs/research-expansion/results/P1.3.md).
 */
contract CVINVINOracle is EIP712 {
    enum TitleBrand { CLEAN, SALVAGE, REBUILT, FLOOD, JUNK, THEFT }

    struct VINReport {
        bytes32 vinCommitment; // keccak256(salt || VIN), salted
        bytes32 decodedHash;   // keccak256("MAKE|MODEL|YEAR") from the decode
        uint8 titleBrand;      // TitleBrand
        uint32 lastOdometer;   // highest odometer reading on record (miles)
        uint64 observedAt;     // when the nodes read their sources (unix seconds)
        bytes32 sourceId;      // which source set / fixture version was read
    }

    /// @notice EIP-712 type hash of VINReport.
    bytes32 public constant VIN_REPORT_TYPEHASH = keccak256(
        "VINReport(bytes32 vinCommitment,bytes32 decodedHash,uint8 titleBrand,uint32 lastOdometer,uint64 observedAt,bytes32 sourceId)"
    );
    /// @notice Maximum signer-set size (the quorum bitmap is 256 bits).
    uint256 public constant MAX_SIGNERS = 256;

    /// @notice Manages the signer set, threshold and maxAge.
    address public governor;
    /// @notice Distinct authorised signatures required to accept a report (1..signer count).
    uint8 public threshold;
    /// @notice Maximum report age at submission, in seconds.
    uint64 public maxAge;

    address[] private _signers;
    mapping(address => uint256) private _signerIndex; // index + 1; 0 = not a signer
    /// @notice Accepted report digest => consumed (replay guard).
    mapping(bytes32 => bool) public consumed;           // accepted report digests
    mapping(bytes32 => VINReport) private _latest;      // vinCommitment => latest report

    /// @notice Emitted when a signer is added or removed.
    /// @param signer Signer address.
    /// @param enabled True if added, false if removed.
    event SignerSet(address indexed signer, bool enabled);
    /// @notice Emitted when the quorum threshold changes.
    /// @param threshold New threshold.
    event ThresholdSet(uint8 threshold);
    /// @notice Emitted when maxAge changes.
    /// @param maxAge New maximum report age in seconds.
    event MaxAgeSet(uint64 maxAge);
    /// @notice Emitted when the governor is replaced.
    /// @param governor New governor.
    event GovernorChanged(address indexed governor);
    /// @notice Emitted when a quorum-signed report is stored as the latest for its commitment.
    /// @param vinCommitment Salted VIN commitment.
    /// @param digest EIP-712 report digest (now consumed).
    /// @param titleBrand Title brand (TitleBrand).
    /// @param lastOdometer Highest odometer on record (miles).
    /// @param observedAt When the nodes read their sources (Unix seconds).
    /// @param signers Number of distinct valid signers.
    event ReportAccepted(bytes32 indexed vinCommitment, bytes32 indexed digest, uint8 titleBrand, uint32 lastOdometer, uint64 observedAt, uint256 signers);

    error NotGovernor();
    error BadThreshold();
    error BadSigner();
    error TooManySigners();
    error BadBrand();
    error StaleReport();
    error FutureReport();
    error OlderThanStored();
    error Replayed();
    error InsufficientQuorum(uint256 valid, uint256 required);
    error NoReport();

    /// @notice Restricts to the governor. Reverts NotGovernor.
    modifier onlyGovernor() {
        if (msg.sender != governor) revert NotGovernor();
        _;
    }

    /// @notice The deployer becomes the governor. Reverts BadSigner, TooManySigners or BadThreshold.
    /// @param signers_ Initial signer set (non-zero, distinct, at most MAX_SIGNERS).
    /// @param threshold_ Quorum (1..signers_.length).
    /// @param maxAge_ Maximum report age in seconds.
    constructor(address[] memory signers_, uint8 threshold_, uint64 maxAge_) EIP712("CVINVINOracle", "1") {
        governor = msg.sender;
        for (uint256 i = 0; i < signers_.length; i++) _addSigner(signers_[i]);
        _setThreshold(threshold_);
        maxAge = maxAge_;
    }

    // ------------------------------------------------------------ governance

    /// @notice Add or remove a signer. Governor only. Reverts BadSigner (zero, duplicate or unknown),
    /// TooManySigners, or BadThreshold if removal would leave fewer signers than the threshold.
    /// @param signer Signer address.
    /// @param enabled True to add, false to remove.
    function setSigner(address signer, bool enabled) external onlyGovernor {
        if (enabled) {
            _addSigner(signer);
        } else {
            uint256 idx = _signerIndex[signer];
            if (idx == 0) revert BadSigner();
            if (_signers.length - 1 < threshold) revert BadThreshold(); // never below the quorum
            address last = _signers[_signers.length - 1];
            _signers[idx - 1] = last;
            _signerIndex[last] = idx;
            _signers.pop();
            delete _signerIndex[signer];
            emit SignerSet(signer, false);
        }
    }

    /// @notice Set the quorum. Governor only; reverts BadThreshold unless 1 <= threshold_ <= signer count.
    /// @param threshold_ New threshold.
    function setThreshold(uint8 threshold_) external onlyGovernor {
        _setThreshold(threshold_);
    }

    /// @notice Set the maximum report age. Governor only.
    /// @param maxAge_ New maximum age in seconds.
    function setMaxAge(uint64 maxAge_) external onlyGovernor {
        maxAge = maxAge_;
        emit MaxAgeSet(maxAge_);
    }

    /// @notice Hand over governance. Governor only; reverts BadSigner for the zero address.
    /// @param governor_ New governor.
    function setGovernor(address governor_) external onlyGovernor {
        if (governor_ == address(0)) revert BadSigner();
        governor = governor_;
        emit GovernorChanged(governor_);
    }

    function _addSigner(address signer) private {
        if (signer == address(0) || _signerIndex[signer] != 0) revert BadSigner();
        if (_signers.length >= MAX_SIGNERS) revert TooManySigners();
        _signers.push(signer);
        _signerIndex[signer] = _signers.length;
        emit SignerSet(signer, true);
    }

    function _setThreshold(uint8 threshold_) private {
        if (threshold_ == 0 || threshold_ > _signers.length) revert BadThreshold();
        threshold = threshold_;
        emit ThresholdSet(threshold_);
    }

    // ------------------------------------------------------------ reports

    /// @notice EIP-712 digest of a report (what each node signs).
    /// @param r The report.
    /// @return The typed-data digest.
    function reportDigest(VINReport calldata r) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            VIN_REPORT_TYPEHASH, r.vinCommitment, r.decodedHash, r.titleBrand, r.lastOdometer, r.observedAt, r.sourceId
        )));
    }

    /// @notice Number of distinct authorised signers among `sigs` for report `r` (no state change).
    /// @param r The report.
    /// @param sigs Node signatures; invalid or non-signer ones count zero.
    /// @return Distinct valid signers.
    function countValid(VINReport calldata r, bytes[] calldata sigs) public view returns (uint256) {
        return _count(reportDigest(r), sigs);
    }

    /// @notice Accept a report signed by at least `threshold` distinct signers. Reverts BadBrand,
    /// FutureReport, StaleReport (older than maxAge), Replayed, InsufficientQuorum or
    /// OlderThanStored.
    /// @param r The report.
    /// @param sigs Node signatures.
    /// @return digest The consumed report digest.
    function submitReport(VINReport calldata r, bytes[] calldata sigs) external returns (bytes32 digest) {
        if (r.titleBrand > uint8(TitleBrand.THEFT)) revert BadBrand();
        if (r.observedAt > block.timestamp) revert FutureReport();
        if (block.timestamp - r.observedAt > maxAge) revert StaleReport();
        digest = reportDigest(r);
        if (consumed[digest]) revert Replayed();
        uint256 valid = _count(digest, sigs);
        if (valid < threshold) revert InsufficientQuorum(valid, threshold);
        VINReport storage cur = _latest[r.vinCommitment];
        if (cur.observedAt != 0 && r.observedAt < cur.observedAt) revert OlderThanStored();
        consumed[digest] = true;
        _latest[r.vinCommitment] = r;
        emit ReportAccepted(r.vinCommitment, digest, r.titleBrand, r.lastOdometer, r.observedAt, valid);
    }

    function _count(bytes32 digest, bytes[] calldata sigs) private view returns (uint256 valid) {
        uint256 seen; // bitmap over signer indices (MAX_SIGNERS = 256)
        for (uint256 i = 0; i < sigs.length; i++) {
            (address s, ECDSA.RecoverError err,) = ECDSA.tryRecover(digest, sigs[i]);
            if (err != ECDSA.RecoverError.NoError) continue;
            uint256 idx = _signerIndex[s];
            if (idx == 0) continue;
            uint256 bit = uint256(1) << (idx - 1);
            if (seen & bit != 0) continue;
            seen |= bit;
            valid++;
        }
    }

    // ------------------------------------------------------------ views

    /// @notice The latest accepted report for a commitment. Reverts NoReport if none.
    /// @param vinCommitment Salted VIN commitment.
    /// @return r The report.
    function getReport(bytes32 vinCommitment) external view returns (VINReport memory r) {
        r = _latest[vinCommitment];
        if (r.observedAt == 0) revert NoReport();
    }

    /// @notice Whether a report exists for a commitment.
    /// @param vinCommitment Salted VIN commitment.
    /// @return True if a report is stored.
    function hasReport(bytes32 vinCommitment) external view returns (bool) {
        return _latest[vinCommitment].observedAt != 0;
    }

    /// @notice The current signer set.
    /// @return The signers (order changes on removal).
    function signers() external view returns (address[] memory) {
        return _signers;
    }

    /// @notice Whether `a` is in the signer set.
    /// @param a Address to check.
    /// @return True if a signer.
    function isSigner(address a) external view returns (bool) {
        return _signerIndex[a] != 0;
    }
}
