// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

/// @notice The two MOBIVIDRegistryV2 views the escrow reads (enums ABI-encode as uint8).
interface IRentalMOBIEvents {
    struct LifecycleEvent {
        bytes32 eventId;
        uint8 eventType;
        address issuer;
        uint256 timestamp;
        uint256 odometer;
        bytes32 dataHash;
        bytes32 credentialHash;
        bool verified;
        string jurisdiction;
        uint256 blockNumber;
    }
    struct EventAttestation {
        address attester;
        uint8 role;
        bytes signature;
        uint256 timestamp;
    }
    /// @notice MOBIVIDRegistryV2.getEvent.
    /// @param vehicleIdentity The vehicle's MOBI identity.
    /// @param eventId Lifecycle event id.
    /// @return The recorded lifecycle event.
    function getEvent(address vehicleIdentity, bytes32 eventId) external view returns (LifecycleEvent memory);
    /// @notice MOBIVIDRegistryV2.getEventAttestations.
    /// @param eventId Lifecycle event id.
    /// @return The co-attestations recorded for the event.
    function getEventAttestations(bytes32 eventId) external view returns (EventAttestation[] memory);
}

/**
 * @title CVINRentalEscrow
 * @notice Work package 3.2 (scenario X2): the rental deposit under a 2-of-3 rule (owner, renter,
 *         insurer). The destination is NOT chosen by the signers. It follows from the return
 *         inspection recorded in MOBI VID II:
 *           - the event is an INSPECTION on this car, issued by the named inspector, at or after
 *             the rental start;
 *           - both the inspector and the renter co-attested it (MOBIVIDRegistryV2.attestEvent);
 *           - its dataHash equals inspectionDataHash(damage, reportHash).
 *         damage = true releases the deposit to the owner, damage = false to the renter. Two
 *         distinct parties must approve the same (eventId, damage, reportHash) decision; then
 *         anyone may call release() once.
 *
 * Research scaffolding: one rental per contract, the full deposit goes one way (no partial
 * split), no timeout or dispute path, the inspector is fixed at deployment.
 */
contract CVINRentalEscrow {
    using SafeERC20 for IERC20;

    /// @notice MOBIVIDRegistryV2.EventType.INSPECTION.
    uint8 public constant INSPECTION = 4;
    /// @notice Domain tag inside the inspection dataHash.
    bytes32 public constant INSPECTION_TAG = keccak256("CVIN-X2-RETURN-INSPECTION-v1");

    /// @notice Deposit token (cUSD).
    IERC20 public immutable token;
    /// @notice MOBIVIDRegistryV2 holding the return inspection.
    IRentalMOBIEvents public immutable mobi;
    /// @notice The car's MOBI vehicle identity.
    address public immutable vehicle;
    /// @notice Fleet owner; receives the deposit when damage = true.
    address public immutable owner;
    /// @notice Renter; pays the deposit, receives it back when damage = false.
    address public immutable renter;
    /// @notice Insurer; third approving party.
    address public immutable insurer;
    /// @notice Inspection station that must issue the return INSPECTION event.
    address public immutable inspector;
    /// @notice Deposit in token base units.
    uint256 public immutable deposit;
    /// @notice Earliest acceptable inspection timestamp (Unix seconds).
    uint256 public immutable rentalStart;

    /// @notice Deposit pulled from the renter.
    bool public funded;
    /// @notice Deposit paid out (once).
    bool public released;
    /// @notice decision id => party => approved.
    mapping(bytes32 => mapping(address => bool)) public approvedBy;
    /// @notice decision id => distinct approvals.
    mapping(bytes32 => uint8) public approvals;

    /// @notice Emitted when the renter funds the deposit.
    /// @param amount Deposit.
    event Funded(uint256 amount);
    /// @notice Emitted on each party approval.
    /// @param decision Decision id.
    /// @param party Approving party.
    /// @param count Approvals so far.
    event Approved(bytes32 indexed decision, address indexed party, uint8 count);
    /// @notice Emitted on release.
    /// @param decision Decision id.
    /// @param to Recipient.
    /// @param damage Inspection outcome.
    /// @param amount Deposit.
    event Released(bytes32 indexed decision, address indexed to, bool damage, uint256 amount);

    /// @notice Restricts to the owner, renter or insurer. Reverts "Escrow: not a party".
    modifier onlyParty() {
        require(msg.sender == owner || msg.sender == renter || msg.sender == insurer, "Escrow: not a party");
        _;
    }

    /// @param token_ Deposit token (cUSD).
    /// @param mobi_ MOBIVIDRegistryV2.
    /// @param vehicle_ The car's MOBI vehicle identity.
    /// @param owner_ Fleet owner.
    /// @param renter_ Renter (pays the deposit, co-attests the inspection).
    /// @param insurer_ Insurer (third signer).
    /// @param inspector_ The inspection station that must issue the return INSPECTION.
    /// @param deposit_ Deposit in token base units.
    /// @param rentalStart_ Earliest acceptable inspection time.
    constructor(
        address token_,
        address mobi_,
        address vehicle_,
        address owner_,
        address renter_,
        address insurer_,
        address inspector_,
        uint256 deposit_,
        uint256 rentalStart_
    ) {
        require(
            owner_ != renter_ && owner_ != insurer_ && renter_ != insurer_ && owner_ != address(0)
                && renter_ != address(0) && insurer_ != address(0),
            "Escrow: parties"
        );
        require(inspector_ != renter_ && inspector_ != address(0), "Escrow: inspector");
        require(deposit_ > 0, "Escrow: zero deposit");
        token = IERC20(token_);
        mobi = IRentalMOBIEvents(mobi_);
        vehicle = vehicle_;
        owner = owner_;
        renter = renter_;
        insurer = insurer_;
        inspector = inspector_;
        deposit = deposit_;
        rentalStart = rentalStart_;
    }

    /// @notice The dataHash the inspector must record for a decision.
    /// @param damage Inspection outcome.
    /// @param reportHash Hash of the inspection report.
    /// @return The expected MOBI dataHash.
    function inspectionDataHash(bool damage, bytes32 reportHash) public pure returns (bytes32) {
        return keccak256(abi.encode(INSPECTION_TAG, damage, reportHash));
    }

    /// @notice Decision id the parties approve.
    /// @param eventId MOBI inspection event id.
    /// @param damage Inspection outcome.
    /// @param reportHash Hash of the inspection report.
    /// @return The decision id.
    function decisionId(bytes32 eventId, bool damage, bytes32 reportHash) public view returns (bytes32) {
        return keccak256(abi.encode(address(this), eventId, damage, reportHash));
    }

    /// @notice Renter pulls the deposit in (needs an allowance). Reverts unless called once by the renter.
    function fund() external {
        require(msg.sender == renter, "Escrow: not renter");
        require(!funded, "Escrow: already funded");
        funded = true;
        token.safeTransferFrom(renter, address(this), deposit);
        emit Funded(deposit);
    }

    /// @notice Approve the release that the co-attested inspection implies.
    /// @param eventId MOBI inspection event id.
    /// @param damage Inspection outcome.
    /// @param reportHash Hash of the inspection report.
    function approveRelease(bytes32 eventId, bool damage, bytes32 reportHash) external onlyParty {
        require(funded, "Escrow: not funded");
        require(!released, "Escrow: already released");
        _checkInspection(eventId, damage, reportHash);
        bytes32 id = decisionId(eventId, damage, reportHash);
        require(!approvedBy[id][msg.sender], "Escrow: already approved");
        approvedBy[id][msg.sender] = true;
        uint8 n = approvals[id] + 1;
        approvals[id] = n;
        emit Approved(id, msg.sender, n);
    }

    /// @notice Pay out once 2 of 3 parties approved the same decision.
    /// @param eventId MOBI inspection event id.
    /// @param damage Inspection outcome.
    /// @param reportHash Hash of the inspection report.
    function release(bytes32 eventId, bool damage, bytes32 reportHash) external {
        require(!released, "Escrow: already released");
        require(funded, "Escrow: not funded");
        bytes32 id = decisionId(eventId, damage, reportHash);
        require(approvals[id] >= 2, "Escrow: need 2 of 3");
        released = true;
        address to = damage ? owner : renter;
        token.safeTransfer(to, deposit);
        emit Released(id, to, damage, deposit);
    }

    /// @dev The decision must be the one the co-attested inspection records.
    function _checkInspection(bytes32 eventId, bool damage, bytes32 reportHash) internal view {
        IRentalMOBIEvents.LifecycleEvent memory ev = mobi.getEvent(vehicle, eventId);
        require(ev.eventType == INSPECTION, "Escrow: not an inspection");
        require(ev.issuer == inspector, "Escrow: not the inspector");
        require(ev.timestamp >= rentalStart, "Escrow: inspection before rental");
        require(ev.dataHash == inspectionDataHash(damage, reportHash), "Escrow: decision does not match inspection");
        IRentalMOBIEvents.EventAttestation[] memory atts = mobi.getEventAttestations(eventId);
        bool byInspector;
        bool byRenter;
        for (uint256 i = 0; i < atts.length; ++i) {
            if (atts[i].attester == inspector) byInspector = true;
            if (atts[i].attester == renter) byRenter = true;
        }
        require(byInspector && byRenter, "Escrow: inspection not co-attested");
    }
}
