// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/IERC20Permit.sol";

/// @notice The EthereumDIDRegistry (ERC-1056) calls the sale settlement makes.
interface ISaleDIDRegistry {
    /// @notice ERC-1056 identityOwner.
    /// @param identity The vehicle identity.
    /// @return Its current owner.
    function identityOwner(address identity) external view returns (address);
    /// @notice ERC-1056 changeOwnerSigned (owner's ERC-191 v0 signature, nonce[owner]).
    /// @param identity The vehicle identity.
    /// @param sigV Owner signature v.
    /// @param sigR Owner signature r.
    /// @param sigS Owner signature s.
    /// @param newOwner New owner.
    function changeOwnerSigned(address identity, uint8 sigV, bytes32 sigR, bytes32 sigS, address newOwner) external;
}

/// @notice The CVINVINOracle views the sale settlement reads.
interface ISaleVINOracle {
    struct VINReport {
        bytes32 vinCommitment;
        bytes32 decodedHash;
        uint8 titleBrand;
        uint32 lastOdometer;
        uint64 observedAt;
        bytes32 sourceId;
    }
    /// @notice Whether a report exists for the commitment.
    /// @param vinCommitment Salted VIN commitment.
    /// @return True if a report is on record.
    function hasReport(bytes32 vinCommitment) external view returns (bool);
    /// @notice The latest report for the commitment.
    /// @param vinCommitment Salted VIN commitment.
    /// @return The report.
    function getReport(bytes32 vinCommitment) external view returns (VINReport memory);
}

/**
 * @title CVINSaleSettlement
 * @notice Work package 1.4 (scenario X3): an atomic used-car sale. Seller and buyer each sign
 *         the same EIP-712 Sale; the DMV signs a RegistrationGrant naming the new
 *         RegistrationCredential digest. One settle() transaction then
 *           1. checks the VIN-oracle report for the sale's salted VIN commitment
 *              (exists, observed no earlier than the buyer's bound, brand in the buyer's
 *              accepted set, THEFT never accepted, odometer on record <= declared reading),
 *           2. pulls `price` of the stablecoin from the buyer to the seller (allowance or permit),
 *           3. moves the ERC-1056 identity owner from seller to buyer through
 *              EthereumDIDRegistry.changeOwnerSigned, using a signature the seller made
 *              in advance over the registry's ERC-191 v0 digest (nonce[seller]),
 *           4. emits RegistrationCredentialIssued with the DMV's credential digest.
 *         Any failed check or step reverts the whole transaction.
 *
 *   Identity transfer design. The seller pre-signs changeOwnerSigned(identity -> buyer)
 *   instead of handing the identity to this contract. Custody never leaves the seller
 *   before settlement, so an abandoned sale needs no unwind and the contract holds no
 *   identities (no stuck-DID risk, cf. the CVINVehicleDIDRegistry wrapper caveat). The
 *   registry's per-owner nonce makes the owner signature single-use; any other signed
 *   operation by the seller invalidates it (stated caveat: the registry digest has no
 *   chainid and no deadline, so the Sale deadline is what bounds it in time).
 *
 * Research scaffolding: no fees, no dispute or escrow period, one DMV key fixed at
 * deployment, the ERC-1056 ownership in the MOBI registry is not moved (see results note).
 */
contract CVINSaleSettlement is EIP712 {
    using SafeERC20 for IERC20;

    struct Sale {
        address identity;         // ERC-1056 vehicle identity (did:ethr address)
        address seller;
        address buyer;
        uint256 price;            // stablecoin base units
        bytes32 vinCommitment;    // keccak256(salt || VIN), as in CVINVINOracle
        uint32 declaredOdometer;  // seller's reading at sale (miles)
        uint64 minObservedAt;     // buyer: oracle report must be at least this recent
        uint8 acceptedBrands;     // buyer: bitmask over CVINVINOracle.TitleBrand
        uint64 deadline;
        uint256 nonce;            // seller-scoped
    }

    struct OwnerSig {
        uint8 v;
        bytes32 r;
        bytes32 s;
    }

    /// @notice EIP-712 type hash of Sale.
    bytes32 public constant SALE_TYPEHASH = keccak256(
        "Sale(address identity,address seller,address buyer,uint256 price,bytes32 vinCommitment,uint32 declaredOdometer,uint64 minObservedAt,uint8 acceptedBrands,uint64 deadline,uint256 nonce)"
    );
    /// @notice EIP-712 type hash of the DMV's RegistrationGrant(bytes32 saleDigest,bytes32 credentialHash).
    bytes32 public constant GRANT_TYPEHASH = keccak256(
        "RegistrationGrant(bytes32 saleDigest,bytes32 credentialHash)"
    );
    /// @notice CVINVINOracle.TitleBrand.THEFT; never accepted whatever the buyer's mask says.
    uint8 public constant BRAND_THEFT = 5;

    /// @notice Settlement stablecoin.
    IERC20 public immutable token;
    /// @notice ERC-1056 registry whose identity owner moves from seller to buyer.
    ISaleDIDRegistry public immutable registry;
    /// @notice VIN oracle checked by {checkTerms}.
    ISaleVINOracle public immutable oracle;
    /// @notice DMV key that signs RegistrationGrants and may call {anchorRegistration}.
    address public immutable dmv;

    /// @notice seller => sale nonce => used (single-use Sale).
    mapping(address => mapping(uint256 => bool)) public nonceUsed; // seller => nonce => used

    /// @notice Emitted when a sale settles atomically.
    /// @param saleDigest EIP-712 Sale digest.
    /// @param identity Vehicle identity transferred.
    /// @param buyer New owner.
    /// @param seller Previous owner (paid).
    /// @param price Price in token base units.
    /// @param titleBrand Title brand on the oracle report.
    /// @param odometerOnRecord Odometer on the oracle report (miles).
    event SaleSettled(bytes32 indexed saleDigest, address indexed identity, address indexed buyer, address seller, uint256 price, uint8 titleBrand, uint32 odometerOnRecord);
    /// @notice Emitted with the DMV's registration credential digest.
    /// @param identity Vehicle identity.
    /// @param owner Registered owner.
    /// @param credentialHash RegistrationCredential digest.
    event RegistrationCredentialIssued(address indexed identity, address indexed owner, bytes32 credentialHash);

    error DeadlinePassed();
    error SaleReplayed();
    error BadSellerSignature();
    error BadBuyerSignature();
    error BadDmvSignature();
    error SellerNotIdentityOwner(address owner);
    error NoOracleReport();
    error OracleReportTooOld(uint64 observedAt, uint64 required);
    error BrandNotAccepted(uint8 brand);
    error OdometerBelowRecord(uint32 declared, uint32 onRecord);
    error NotDmv();

    /// @param token_ Settlement stablecoin.
    /// @param registry_ ERC-1056 DID registry.
    /// @param oracle_ CVINVINOracle.
    /// @param dmv_ DMV signing key.
    constructor(address token_, address registry_, address oracle_, address dmv_) EIP712("CVINSaleSettlement", "1") {
        token = IERC20(token_);
        registry = ISaleDIDRegistry(registry_);
        oracle = ISaleVINOracle(oracle_);
        dmv = dmv_;
    }

    /// @notice EIP-712 digest of a Sale (signed by both seller and buyer).
    /// @param s The sale.
    /// @return The typed-data digest.
    function hashSale(Sale calldata s) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            SALE_TYPEHASH, s.identity, s.seller, s.buyer, s.price, s.vinCommitment,
            s.declaredOdometer, s.minObservedAt, s.acceptedBrands, s.deadline, s.nonce
        )));
    }

    /// @notice EIP-712 digest of a RegistrationGrant (signed by the DMV).
    /// @param saleDigest The Sale digest.
    /// @param credentialHash RegistrationCredential digest.
    /// @return The typed-data digest.
    function hashGrant(bytes32 saleDigest, bytes32 credentialHash) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(GRANT_TYPEHASH, saleDigest, credentialHash)));
    }

    /// @notice Atomic sale; the buyer has approved this contract for at least `price`. Reverts
    /// DeadlinePassed, SaleReplayed, Bad{Seller,Buyer,Dmv}Signature, SellerNotIdentityOwner or
    /// any {checkTerms} error; any failure reverts the whole sale.
    /// @param s The sale.
    /// @param sellerSig Seller's EIP-712 signature over `s`.
    /// @param buyerSig Buyer's EIP-712 signature over `s`.
    /// @param credentialHash RegistrationCredential digest the DMV granted.
    /// @param dmvSig DMV's EIP-712 RegistrationGrant signature.
    /// @param o Seller's pre-signed changeOwnerSigned(identity -> buyer) signature.
    /// @return digest The Sale digest.
    function settle(
        Sale calldata s, bytes calldata sellerSig, bytes calldata buyerSig,
        bytes32 credentialHash, bytes calldata dmvSig, OwnerSig calldata o
    ) external returns (bytes32 digest) {
        return _settle(s, sellerSig, buyerSig, credentialHash, dmvSig, o);
    }

    /// @notice Same as {settle}, with the buyer's EIP-2612 permit relayed in the same transaction
    /// (a failing permit is tolerated).
    /// @param s The sale.
    /// @param sellerSig Seller's EIP-712 signature over `s`.
    /// @param buyerSig Buyer's EIP-712 signature over `s`.
    /// @param credentialHash RegistrationCredential digest the DMV granted.
    /// @param dmvSig DMV's EIP-712 RegistrationGrant signature.
    /// @param o Seller's pre-signed changeOwnerSigned signature.
    /// @param permitDeadline Permit deadline.
    /// @param p Buyer's EIP-2612 permit signature (v, r, s) for `price`.
    /// @return digest The Sale digest.
    function settleWithPermit(
        Sale calldata s, bytes calldata sellerSig, bytes calldata buyerSig,
        bytes32 credentialHash, bytes calldata dmvSig, OwnerSig calldata o,
        uint256 permitDeadline, OwnerSig calldata p
    ) external returns (bytes32 digest) {
        // A front-run permit leaves the allowance in place, so tolerate a failure here.
        try IERC20Permit(address(token)).permit(s.buyer, address(this), s.price, permitDeadline, p.v, p.r, p.s) {} catch {}
        return _settle(s, sellerSig, buyerSig, credentialHash, dmvSig, o);
    }

    /// @notice A DMV registration anchored on its own (baseline for the gas comparison). DMV only.
    /// @param identity Vehicle identity.
    /// @param owner Registered owner.
    /// @param credentialHash RegistrationCredential digest.
    function anchorRegistration(address identity, address owner, bytes32 credentialHash) external {
        if (msg.sender != dmv) revert NotDmv();
        emit RegistrationCredentialIssued(identity, owner, credentialHash);
    }

    /// @notice Oracle terms check without state change (what the buyer's wallet shows). Reverts
    /// NoOracleReport, OracleReportTooOld, BrandNotAccepted or OdometerBelowRecord.
    /// @param s The sale.
    /// @return brand Title brand on the report.
    /// @return odometer Odometer on the report (miles).
    function checkTerms(Sale calldata s) public view returns (uint8 brand, uint32 odometer) {
        if (!oracle.hasReport(s.vinCommitment)) revert NoOracleReport();
        ISaleVINOracle.VINReport memory r = oracle.getReport(s.vinCommitment);
        if (r.observedAt < s.minObservedAt) revert OracleReportTooOld(r.observedAt, s.minObservedAt);
        if (r.titleBrand == BRAND_THEFT || (s.acceptedBrands >> r.titleBrand) & 1 == 0) revert BrandNotAccepted(r.titleBrand);
        if (r.lastOdometer > s.declaredOdometer) revert OdometerBelowRecord(s.declaredOdometer, r.lastOdometer);
        return (r.titleBrand, r.lastOdometer);
    }

    function _settle(
        Sale calldata s, bytes calldata sellerSig, bytes calldata buyerSig,
        bytes32 credentialHash, bytes calldata dmvSig, OwnerSig calldata o
    ) private returns (bytes32 digest) {
        if (block.timestamp > s.deadline) revert DeadlinePassed();
        if (nonceUsed[s.seller][s.nonce]) revert SaleReplayed();
        digest = hashSale(s);
        if (ECDSA.recover(digest, sellerSig) != s.seller) revert BadSellerSignature();
        if (ECDSA.recover(digest, buyerSig) != s.buyer) revert BadBuyerSignature();
        if (ECDSA.recover(hashGrant(digest, credentialHash), dmvSig) != dmv) revert BadDmvSignature();
        address owner = registry.identityOwner(s.identity);
        if (owner != s.seller) revert SellerNotIdentityOwner(owner);
        (uint8 brand, uint32 odo) = checkTerms(s);

        nonceUsed[s.seller][s.nonce] = true;
        token.safeTransferFrom(s.buyer, s.seller, s.price);
        registry.changeOwnerSigned(s.identity, o.v, o.r, o.s, s.buyer);
        emit RegistrationCredentialIssued(s.identity, s.buyer, credentialHash);
        emit SaleSettled(digest, s.identity, s.buyer, s.seller, s.price, brand, odo);
    }
}
