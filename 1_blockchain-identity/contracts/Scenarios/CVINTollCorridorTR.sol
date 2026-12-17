// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/IERC20Permit.sol";
import "./CVINTrustRegistry.sol";

/// @notice The two ERC-1056 registry views the toll corridor reads.
interface IDIDRegistry1056TR {
    /// @notice ERC-1056 identityOwner.
    /// @param identity The identity (vehicle DID address).
    /// @return Its current owner.
    function identityOwner(address identity) external view returns (address);
    /// @notice ERC-1056 validDelegate.
    /// @param identity The identity.
    /// @param delegateType Delegate type (here "veriKey").
    /// @param delegate Candidate delegate.
    /// @return True if the delegate is live now.
    function validDelegate(address identity, bytes32 delegateType, address delegate) external view returns (bool);
}

/**
 * @title CVINTollCorridorTR
 * @notice Scenario X1 with issuer trust read live from a TRQP-shaped trust registry
 *         (work package 0.6, idea P7). Identical to CVINTollCorridor (same structs,
 *         reason codes, escrow, nonce and revocation logic) except one point: an
 *         endorsement issuer is trusted iff
 *             trustRegistry.isAuthorized(issuer, ENDORSE_CORRIDOR, corridorId, framework)
 *         instead of a local `trustedIssuer` allow-list. Revoking the grant in the
 *         registry (or its expiry) takes effect on the next ticket, with no call here.
 *
 * Why a copy and not a subclass: X1's checkTicket / payToll are not `virtual`, and X1's
 * source and tests are frozen. Keeping X1 byte-identical was preferred over a
 * shared base contract. The EIP-712 domain name differs ("CVINTollCorridorTR").
 */
contract CVINTollCorridorTR is EIP712 {
    using SafeERC20 for IERC20;

    struct Endorsement {
        address subject;          // vehicle DID (did:ethr:<subject>)
        uint8 vehicleClass;       // e.g. 0 emergency, 1 car, 2 EV, 3 truck
        uint64 validUntil;        // unix seconds
        bytes32 credentialHash;   // digest of the off-chain W3C VC
    }

    struct TollTicket {
        address identity;         // same DID as the endorsement subject
        address gantry;           // the RSU that may submit this ticket
        uint64 nonce;             // one-time, per identity
        uint128 maxFee;           // vehicle-side price cap
        uint64 deadline;          // ticket expiry
        bytes32 endorsementHash;  // EIP-712 digest of the endorsement presented
    }

    /// @notice EIP-712 type hash of Endorsement.
    bytes32 public constant ENDORSEMENT_TYPEHASH =
        keccak256("Endorsement(address subject,uint8 vehicleClass,uint64 validUntil,bytes32 credentialHash)");
    /// @notice EIP-712 type hash of TollTicket.
    bytes32 public constant TICKET_TYPEHASH =
        keccak256("TollTicket(address identity,address gantry,uint64 nonce,uint128 maxFee,uint64 deadline,bytes32 endorsementHash)");
    /// @notice ERC-1056 delegate type a ticket signer may hold instead of being the identity owner.
    bytes32 public constant VERIKEY = "veriKey";
    /// @notice Trust-registry action an issuer must be authorised for.
    bytes32 public constant ENDORSE_CORRIDOR = "ENDORSE_CORRIDOR";

    // Reason codes returned by checkTicket (0 = OK).
    /// @notice checkTicket reason code: the ticket would settle.
    uint8 public constant OK = 0;
    /// @notice Reason code: caller is not an enabled gantry or not the ticket's gantry.
    uint8 public constant E_GANTRY = 1;
    /// @notice Reason code: ticket deadline passed.
    uint8 public constant E_EXPIRED_TICKET = 2;
    /// @notice Reason code: (identity, nonce) already settled.
    uint8 public constant E_NONCE_USED = 3;
    /// @notice Reason code: the ticket's endorsementHash is not the presented endorsement's digest.
    uint8 public constant E_ENDORSEMENT_MISMATCH = 4;
    /// @notice Reason code: endorsement signature invalid or its issuer is not trusted.
    uint8 public constant E_UNTRUSTED_ISSUER = 5;
    /// @notice Reason code: endorsement validUntil passed.
    uint8 public constant E_ENDORSEMENT_EXPIRED = 6;
    /// @notice Reason code: endorsement revoked.
    uint8 public constant E_ENDORSEMENT_REVOKED = 7;
    /// @notice Reason code: endorsement subject is not the ticket identity.
    uint8 public constant E_SUBJECT_MISMATCH = 8;
    /// @notice Reason code: no fee set for the endorsed vehicle class.
    uint8 public constant E_UNKNOWN_CLASS = 9;
    /// @notice Reason code: ticket not signed by the identity owner or a live veriKey delegate.
    uint8 public constant E_BAD_VEHICLE_SIGNER = 10;
    /// @notice Reason code: class fee exceeds the ticket's maxFee.
    uint8 public constant E_FEE_ABOVE_MAX = 11;
    /// @notice Reason code: identity escrow below the fee.
    uint8 public constant E_INSUFFICIENT_ESCROW = 12;

    /// @notice Deployer; sets gantries and fees, revokes endorsements, sweeps the treasury.
    address public immutable authority;
    /// @notice Settlement stablecoin (CVINTestStable, EIP-2612).
    IERC20 public immutable token;
    /// @notice ERC-1056 registry used to check the ticket signer and escrow withdrawals.
    IDIDRegistry1056TR public immutable registry;
    /// @notice Trust registry consulted on every issuer check.
    ITrustRegistry public immutable trustRegistry;
    /// @notice Trust-registry governance framework.
    bytes32 public immutable framework;
    /// @notice Trust-registry resource (this corridor).
    bytes32 public immutable corridorId;

    /// @notice gantry (RSU) => enabled.
    mapping(address => bool) public isGantry;
    /// @notice vehicle class => fee in token base units.
    mapping(uint8 => uint128) public feeOf;
    /// @notice vehicle class => a fee has been set.
    mapping(uint8 => bool) public classEnabled;
    /// @notice endorsement digest => revoked.
    mapping(bytes32 => bool) public endorsementRevoked;
    /// @notice identity => escrowed balance in token base units.
    mapping(address => uint256) public escrowOf;
    /// @notice identity => ticket nonce => used.
    mapping(address => mapping(uint64 => bool)) public nonceUsed;
    /// @notice Tolls collected and not yet swept, in token base units.
    uint256 public treasury;
    /// @notice Tokens this contract owes: the sum of every escrowOf balance plus the treasury, in token
    /// base units. Raised by deposits, lowered by withdrawals and sweeps; a settled toll moves value from
    /// escrow to the treasury and leaves it unchanged. Any token balance above it is owned by no one.
    uint256 public liabilities;

    /// @notice Emitted when a gantry is enabled or disabled.
    /// @param gantry Gantry address.
    /// @param enabled New state.
    event GantrySet(address indexed gantry, bool enabled);
    /// @notice Emitted when a class fee is set.
    /// @param vehicleClass Vehicle class.
    /// @param fee Fee in token base units.
    event FeeSet(uint8 indexed vehicleClass, uint128 fee);
    /// @notice Emitted when an endorsement is revoked.
    /// @param endorsementHash Endorsement digest.
    event EndorsementRevoked(bytes32 indexed endorsementHash);
    /// @notice Emitted when escrow is topped up.
    /// @param identity Credited identity.
    /// @param payer Token source.
    /// @param amount Amount in token base units.
    event Deposited(address indexed identity, address indexed payer, uint256 amount);
    /// @notice Emitted when the identity owner withdraws escrow.
    /// @param identity Debited identity.
    /// @param to Recipient.
    /// @param amount Amount in token base units.
    event Withdrawn(address indexed identity, address indexed to, uint256 amount);
    /// @notice Emitted when a toll settles.
    /// @param identity Vehicle identity charged.
    /// @param gantry Submitting gantry.
    /// @param vehicleClass Endorsed class.
    /// @param fee Fee charged in token base units.
    /// @param ticketHash EIP-712 ticket digest.
    event TollPaid(address indexed identity, address indexed gantry, uint8 vehicleClass, uint256 fee, bytes32 ticketHash);
    /// @notice Emitted when the authority sweeps the treasury.
    /// @param to Recipient.
    /// @param amount Amount in token base units.
    event TreasurySwept(address indexed to, uint256 amount);
    /// @notice Emitted when the authority recovers stranded tokens (balance above {liabilities}).
    /// @param to Recipient.
    /// @param amount Surplus transferred, in token base units.
    event StrandedRecovered(address indexed to, uint256 amount);

    error NotAuthority();
    error NotIdentityOwner();
    error TicketRejected(uint8 code);

    /// @notice Restricts to the authority. Reverts NotAuthority.
    modifier onlyAuthority() {
        if (msg.sender != authority) revert NotAuthority();
        _;
    }

    /// @notice The deployer becomes the authority.
    /// @param token_ Settlement stablecoin.
    /// @param registry_ ERC-1056 DID registry.
    /// @param trustRegistry_ TRQP-shaped trust registry.
    /// @param framework_ Governance framework identifier.
    /// @param corridorId_ Corridor (resource) identifier.
    constructor(address token_, address registry_, address trustRegistry_, bytes32 framework_, bytes32 corridorId_)
        EIP712("CVINTollCorridorTR", "1")
    {
        authority = msg.sender;
        token = IERC20(token_);
        registry = IDIDRegistry1056TR(registry_);
        trustRegistry = ITrustRegistry(trustRegistry_);
        framework = framework_;
        corridorId = corridorId_;
    }

    /// @notice Live trust read: replaces X1's `trustedIssuer` mapping.
    /// @param issuer Issuer address.
    /// @return trustRegistry.isAuthorized(issuer, ENDORSE_CORRIDOR, corridorId, framework).
    function trustedIssuer(address issuer) public view returns (bool) {
        return trustRegistry.isAuthorized(issuer, ENDORSE_CORRIDOR, corridorId, framework);
    }

    // ---------------------------------------------------------------- admin

    /// @notice Enable or disable a gantry. Authority only.
    /// @param gantry Gantry address.
    /// @param enabled New state.
    function setGantry(address gantry, bool enabled) external onlyAuthority {
        isGantry[gantry] = enabled;
        emit GantrySet(gantry, enabled);
    }

    /// @notice Set (and enable) a vehicle class fee. Authority only.
    /// @param vehicleClass Vehicle class.
    /// @param fee Fee in token base units.
    function setFee(uint8 vehicleClass, uint128 fee) external onlyAuthority {
        feeOf[vehicleClass] = fee;
        classEnabled[vehicleClass] = true;
        emit FeeSet(vehicleClass, fee);
    }

    /// @notice Authority or the endorsement's own (still trusted) issuer may revoke it; otherwise
    /// reverts NotAuthority.
    /// @param e The endorsement.
    /// @param issuerSig The issuer's signature over `e` (ignored when the authority calls).
    function revokeEndorsement(Endorsement calldata e, bytes calldata issuerSig) external {
        bytes32 eh = hashEndorsement(e);
        if (msg.sender != authority) {
            if (ECDSA.recover(eh, issuerSig) != msg.sender || !trustedIssuer(msg.sender)) revert NotAuthority();
        }
        endorsementRevoked[eh] = true;
        emit EndorsementRevoked(eh);
    }

    /// @notice Transfer the whole treasury out. Authority only.
    /// @param to Recipient.
    function sweep(address to) external onlyAuthority {
        uint256 amount = treasury;
        treasury = 0;
        liabilities -= amount;
        token.safeTransfer(to, amount);
        emit TreasurySwept(to, amount);
    }

    /// @notice Tokens held above {liabilities}: sent to this contract by a plain transfer, so no escrow
    /// entry and no treasury entry owns them (P5.3 finding "stranded donations").
    /// @return Surplus in token base units (0 when the balance does not exceed the liabilities).
    function strandedBalance() public view returns (uint256) {
        uint256 bal = token.balanceOf(address(this));
        uint256 owed = liabilities;
        return bal > owed ? bal - owed : 0;
    }

    /// @notice Transfer the stranded surplus out. Authority only (reverts NotAuthority). It moves only
    /// {strandedBalance}, i.e. balance minus (all escrow + treasury); escrow, the treasury and
    /// {liabilities} are not touched, so no deposited or collected token can leave through this path.
    /// Emits {StrandedRecovered} (also for a zero surplus).
    /// @param to Recipient.
    /// @return amount Surplus transferred, in token base units.
    function recoverStranded(address to) external onlyAuthority returns (uint256 amount) {
        amount = strandedBalance();
        if (amount != 0) token.safeTransfer(to, amount);
        emit StrandedRecovered(to, amount);
    }

    // --------------------------------------------------------------- escrow

    /// @notice Top up `identity`'s escrow from msg.sender (needs an allowance).
    /// @param identity Credited identity.
    /// @param amount Amount in token base units.
    function deposit(address identity, uint256 amount) external {
        token.safeTransferFrom(msg.sender, address(this), amount);
        escrowOf[identity] += amount;
        liabilities += amount;
        emit Deposited(identity, msg.sender, amount);
    }

    /// @notice Gasless top-up: anyone (e.g. the gantry) relays the payer's EIP-2612 permit
    /// (a failing permit is tolerated if an allowance exists).
    /// @param payer Token source and permit signer.
    /// @param identity Credited identity.
    /// @param amount Amount in token base units.
    /// @param deadline Permit deadline.
    /// @param v Permit signature v.
    /// @param r Permit signature r.
    /// @param s Permit signature s.
    function depositWithPermit(
        address payer, address identity, uint256 amount, uint256 deadline, uint8 v, bytes32 r, bytes32 s
    ) external {
        // A front-run permit leaves the allowance in place, so tolerate a failure here.
        try IERC20Permit(address(token)).permit(payer, address(this), amount, deadline, v, r, s) {} catch {}
        token.safeTransferFrom(payer, address(this), amount);
        escrowOf[identity] += amount;
        liabilities += amount;
        emit Deposited(identity, payer, amount);
    }

    /// @notice Withdraw escrow. Only the identity's current ERC-1056 owner (reverts NotIdentityOwner);
    /// underflow reverts.
    /// @param identity Debited identity.
    /// @param amount Amount in token base units.
    /// @param to Recipient.
    function withdraw(address identity, uint256 amount, address to) external {
        if (msg.sender != registry.identityOwner(identity)) revert NotIdentityOwner();
        escrowOf[identity] -= amount;
        liabilities -= amount;
        token.safeTransfer(to, amount);
        emit Withdrawn(identity, to, amount);
    }

    // -------------------------------------------------------------- hashing

    /// @notice EIP-712 digest of an endorsement (what the issuer signs).
    /// @param e The endorsement.
    /// @return The typed-data digest.
    function hashEndorsement(Endorsement calldata e) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            ENDORSEMENT_TYPEHASH, e.subject, e.vehicleClass, e.validUntil, e.credentialHash)));
    }

    /// @notice EIP-712 digest of a toll ticket (what the vehicle signs).
    /// @param t The ticket.
    /// @return The typed-data digest.
    function hashTicket(TollTicket calldata t) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            TICKET_TYPEHASH, t.identity, t.gantry, t.nonce, t.maxFee, t.deadline, t.endorsementHash)));
    }

    /// @notice The EIP-712 domain separator.
    /// @return The domain separator for this chain and contract.
    function domainSeparator() external view returns (bytes32) {
        return _domainSeparatorV4();
    }

    // ------------------------------------------------------------ read path

    /// @notice The gate's on-chain read: would this ticket settle if `gantry` submitted it now?
    /// @param e The endorsement presented.
    /// @param issuerSig Issuer's signature over `e`.
    /// @param t The toll ticket.
    /// @param vehicleSig Vehicle's signature over `t`.
    /// @param gantry The submitting gantry.
    /// @return code OK (0) or the first failing E_* reason code.
    /// @return fee Class fee in token base units (0 if rejected before the fee check).
    /// @return ticketHash EIP-712 ticket digest.
    function checkTicket(
        Endorsement calldata e, bytes calldata issuerSig, TollTicket calldata t, bytes calldata vehicleSig, address gantry
    ) public view returns (uint8 code, uint256 fee, bytes32 ticketHash) {
        ticketHash = hashTicket(t);
        if (!isGantry[gantry] || t.gantry != gantry) return (E_GANTRY, 0, ticketHash);
        if (block.timestamp > t.deadline) return (E_EXPIRED_TICKET, 0, ticketHash);
        if (nonceUsed[t.identity][t.nonce]) return (E_NONCE_USED, 0, ticketHash);

        bytes32 eh = hashEndorsement(e);
        if (t.endorsementHash != eh) return (E_ENDORSEMENT_MISMATCH, 0, ticketHash);
        (address issuer, ECDSA.RecoverError ierr,) = ECDSA.tryRecover(eh, issuerSig);
        if (ierr != ECDSA.RecoverError.NoError || !trustedIssuer(issuer)) return (E_UNTRUSTED_ISSUER, 0, ticketHash);
        if (block.timestamp > e.validUntil) return (E_ENDORSEMENT_EXPIRED, 0, ticketHash);
        if (endorsementRevoked[eh]) return (E_ENDORSEMENT_REVOKED, 0, ticketHash);
        if (e.subject != t.identity) return (E_SUBJECT_MISMATCH, 0, ticketHash);
        if (!classEnabled[e.vehicleClass]) return (E_UNKNOWN_CLASS, 0, ticketHash);

        (address signer, ECDSA.RecoverError verr,) = ECDSA.tryRecover(ticketHash, vehicleSig);
        if (verr != ECDSA.RecoverError.NoError) return (E_BAD_VEHICLE_SIGNER, 0, ticketHash);
        if (signer != registry.identityOwner(t.identity) && !registry.validDelegate(t.identity, VERIKEY, signer)) {
            return (E_BAD_VEHICLE_SIGNER, 0, ticketHash);
        }

        fee = feeOf[e.vehicleClass];
        if (fee > t.maxFee) return (E_FEE_ABOVE_MAX, fee, ticketHash);
        if (escrowOf[t.identity] < fee) return (E_INSUFFICIENT_ESCROW, fee, ticketHash);
        return (OK, fee, ticketHash);
    }

    // ----------------------------------------------------------- write path

    /// @notice Settle one ticket submitted by the gantry (msg.sender). Reverts TicketRejected(code).
    /// @param e The endorsement presented.
    /// @param issuerSig Issuer's signature over `e`.
    /// @param t The toll ticket.
    /// @param vehicleSig Vehicle's signature over `t`.
    /// @return fee Fee charged in token base units.
    function payToll(
        Endorsement calldata e, bytes calldata issuerSig, TollTicket calldata t, bytes calldata vehicleSig
    ) external returns (uint256 fee) {
        return _settle(e, issuerSig, t, vehicleSig);
    }

    /// @notice All-or-nothing batch: a gantry pre-screens with checkTicket, then settles. Reverts on
    /// length mismatch or any TicketRejected.
    /// @param es Endorsements.
    /// @param issuerSigs Issuer signatures.
    /// @param ts Toll tickets.
    /// @param vehicleSigs Vehicle signatures.
    /// @return total Sum of fees charged in token base units.
    function settleBatch(
        Endorsement[] calldata es, bytes[] calldata issuerSigs, TollTicket[] calldata ts, bytes[] calldata vehicleSigs
    ) external returns (uint256 total) {
        uint256 n = ts.length;
        require(es.length == n && issuerSigs.length == n && vehicleSigs.length == n, "length mismatch");
        for (uint256 i = 0; i < n; ++i) {
            total += _settle(es[i], issuerSigs[i], ts[i], vehicleSigs[i]);
        }
    }

    function _settle(
        Endorsement calldata e, bytes calldata issuerSig, TollTicket calldata t, bytes calldata vehicleSig
    ) internal returns (uint256 fee) {
        uint8 code;
        bytes32 th;
        (code, fee, th) = checkTicket(e, issuerSig, t, vehicleSig, msg.sender);
        if (code != OK) revert TicketRejected(code);
        nonceUsed[t.identity][t.nonce] = true;
        escrowOf[t.identity] -= fee;
        treasury += fee;
        emit TollPaid(t.identity, msg.sender, e.vehicleClass, fee, th);
    }
}
