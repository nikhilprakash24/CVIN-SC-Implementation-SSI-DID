// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./MOBIVIDRegistryV2.sol";
import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";

/**
 * @title MOBIVIDRegistryV2Typed - MOBIVIDRegistryV2 plus an EIP-712 attestation path
 * @author CVIN research project
 * @notice Work package 0.4 (P1). Inherits MOBIVIDRegistryV2 unchanged (its
 *         ad-hoc-domain {attestEvent} is kept for parity rows) and adds
 *         {attestEventTyped}, whose signature is EIP-712 typed data
 *         Attestation(vehicleIdentity, eventId) under the domain (name, version,
 *         chainId, verifyingContract). Lives only in 1_blockchain-identity; the
 *         byte-identical cv2x-testbed copies of the MOBI originals are untouched.
 * @custom:standard EIP-712 (typed structured data) https://eips.ethereum.org/EIPS/eip-712
 * @custom:standard MOBI Vehicle Identity (VID II) https://dlt.mobi/standards/
 * @custom:see docs/research-expansion/results/P0.4.md
 */
contract MOBIVIDRegistryV2Typed is MOBIVIDRegistryV2, EIP712 {
    /// @notice EIP-712 type of the attester-signed attestation.
    bytes32 public constant ATTESTATION_TYPEHASH =
        keccak256("Attestation(address vehicleIdentity,bytes32 eventId)");

    /// @notice Domain: name "MOBIVIDRegistryV2", version "1".
    constructor() MOBIVIDRegistryV2() EIP712("MOBIVIDRegistryV2", "1") {}

    /// @notice The EIP-712 digest an attester signs for {attestEventTyped}.
    /// @param eventId Event to attest.
    /// @param vehicleIdentity Vehicle DID.
    /// @return The typed-data digest.
    function attestationTypedDigest(bytes32 eventId, address vehicleIdentity) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(ATTESTATION_TYPEHASH, vehicleIdentity, eventId)));
    }

    /**
     * @notice {attestEvent} with an EIP-712 signature. Same access rules,
     *         duplicate guard, storage and event as {attestEvent}.
     * @dev hasAttested is shared with {attestEvent}: one attestation per
     *      (event, attester) across both paths.
     * @param eventId Event to attest.
     * @param vehicleIdentity Vehicle DID.
     * @param signature EIP-712 signature by msg.sender.
     */
    function attestEventTyped(bytes32 eventId, address vehicleIdentity, bytes calldata signature) external {
        require(lifecycleEvents[vehicleIdentity][eventId].eventId == eventId, "Event does not exist");
        require(authorizedIssuers[msg.sender] != IssuerRole.NONE, "Not authorized to attest");
        require(
            msg.sender == identityOwner(vehicleIdentity) ||
                validDelegate(vehicleIdentity, "veriKey", msg.sender),
            "Attester is not the vehicle's owner or delegate"
        );
        require(!hasAttested[eventId][msg.sender], "Already attested");
        hasAttested[eventId][msg.sender] = true;

        address recovered = ECDSA.recover(attestationTypedDigest(eventId, vehicleIdentity), signature);
        require(recovered == msg.sender, "Invalid attestation signature");

        eventAttestations[eventId].push(
            EventAttestation({
                attester: msg.sender,
                role: authorizedIssuers[msg.sender],
                signature: signature,
                timestamp: block.timestamp
            })
        );
        emit EventAttested(eventId, msg.sender, authorizedIssuers[msg.sender], block.timestamp);
    }
}
