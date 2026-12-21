// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";

/**
 * @title CVINAgentRegistry
 * @notice Scenario X10 (robotaxi as an economic agent, WP 6.4). A minimal,
 *         ERC-8004-SHAPED identity + reputation registry (SOURCES S83, Draft
 *         EIP "Trustless Agents"). It is NOT the vid-build port
 *         (`ERC8004Registries.sol` on branch `vid-build`), which is not on this
 *         branch; function names follow that port where they overlap
 *         (register, setMetadata, getMetadata, getAgentWallet, giveFeedback,
 *         getSummary, readFeedback, revokeFeedback).
 *
 *   IDENTITY   agentId -> (owner, agentURI, agentWallet, metadata). The owner
 *              (the fleet operator) registers; agentURI carries the robotaxi
 *              DID (did:ethr). The agent wallet (the robotaxi's own key) is
 *              bound only with that key's EIP-712 WalletBinding signature, so
 *              an operator cannot point an agent at a key it does not hold.
 *              No ERC-721 token (deviation from the draft; not needed here).
 *   REPUTATION One feedback entry per ride. Differs from the draft on purpose:
 *              the draft accepts feedback from any client address; here a
 *              feedback entry needs a RideReceipt signed by the agent wallet,
 *              and msg.sender must be the receipt's passenger. A party that
 *              did not ride cannot rate; one ride rates once.
 *   VALIDATION Not built (timeboxed). The model-provenance check lives in the
 *              trust registry (CVINTrustRegistry) instead.
 *
 * Representative implementation for research; not audited.
 */
contract CVINAgentRegistry is EIP712 {
    struct Agent {
        address owner;
        address wallet;
        string agentURI;
    }

    struct RideReceipt {
        uint256 agentId;
        address passenger;
        bytes32 rideId;
        uint128 fare;
        uint64 endedAt;
    }

    struct Feedback {
        address client;
        int128 value;
        uint8 valueDecimals;
        bool isRevoked;
        bytes32 rideId;
        string tag1;
    }

    /// @notice EIP-712 type hash of WalletBinding(agentId, wallet, deadline).
    bytes32 public constant WALLET_TYPEHASH =
        keccak256("WalletBinding(uint256 agentId,address wallet,uint64 deadline)");
    /// @notice EIP-712 type hash of RideReceipt(agentId, passenger, rideId, fare, endedAt).
    bytes32 public constant RECEIPT_TYPEHASH =
        keccak256("RideReceipt(uint256 agentId,address passenger,bytes32 rideId,uint128 fare,uint64 endedAt)");

    /// @notice Number of registered agents; also the last agentId issued.
    uint256 public agentCount;
    mapping(uint256 => Agent) private _agents;
    mapping(uint256 => mapping(string => bytes)) private _meta;
    mapping(uint256 => Feedback[]) private _feedback;
    /// @notice True once a ride (agentId, rideId) has been rated.
    mapping(uint256 => mapping(bytes32 => bool)) public rideRated;

    /// @notice An agent entry was created.
    /// @param agentId New agent id.
    /// @param agentURI The agent's DID.
    /// @param owner The registering owner (fleet operator).
    event Registered(uint256 indexed agentId, string agentURI, address indexed owner);
    /// @notice The agent wallet was bound.
    /// @param agentId Agent id.
    /// @param wallet The bound wallet (the robotaxi key).
    event AgentWalletSet(uint256 indexed agentId, address indexed wallet);
    /// @notice A metadata entry was set.
    /// @param agentId Agent id.
    /// @param metadataKey Key.
    /// @param metadataValue Value.
    event MetadataSet(uint256 indexed agentId, string metadataKey, bytes metadataValue);
    /// @notice A passenger rated a ride.
    /// @param agentId Agent id.
    /// @param clientAddress The passenger.
    /// @param feedbackIndex Index of the entry.
    /// @param value Rating value.
    /// @param valueDecimals Decimals of value.
    /// @param rideId The rated ride.
    /// @param tag1 Tag.
    /// @param feedbackURI Optional off-chain detail.
    /// @param feedbackHash Hash of the off-chain detail.
    event NewFeedback(uint256 indexed agentId, address indexed clientAddress, uint64 feedbackIndex,
                      int128 value, uint8 valueDecimals, bytes32 indexed rideId, string tag1,
                      string feedbackURI, bytes32 feedbackHash);
    /// @notice A passenger revoked an entry.
    /// @param agentId Agent id.
    /// @param clientAddress The passenger.
    /// @param feedbackIndex Index of the entry.
    event FeedbackRevoked(uint256 indexed agentId, address indexed clientAddress, uint64 feedbackIndex);

    error NotAgentOwner();
    error UnknownAgent();
    error BindingExpired();
    error BadWalletSignature();
    error NoAgentWallet();
    error BadReceipt();
    error NotPassenger();
    error RideAlreadyRated();
    error ReceiptFromFuture();
    error NotFeedbackAuthor();

    /// @notice Sets the EIP-712 domain (CVINAgentRegistry, 1).
    constructor() EIP712("CVINAgentRegistry", "1") {}

    /// @notice Restricts a call to the agent's owner.
    /// @param agentId Agent id.
    modifier onlyOwnerOf(uint256 agentId) {
        if (_agents[agentId].owner == address(0)) revert UnknownAgent();
        if (_agents[agentId].owner != msg.sender) revert NotAgentOwner();
        _;
    }

    // -------------------------------------------------------------- identity

    /// @notice Register an agent; msg.sender becomes its owner.
    /// @param agentURI The agent's DID.
    /// @return agentId The new agent id.
    function register(string calldata agentURI) external returns (uint256 agentId) {
        agentId = ++agentCount;
        _agents[agentId].owner = msg.sender;
        _agents[agentId].agentURI = agentURI;
        emit Registered(agentId, agentURI, msg.sender);
    }

    /// @notice EIP-712 digest the wallet signs to accept a binding.
    /// @param agentId Agent id.
    /// @param wallet Wallet to bind.
    /// @param deadline Last valid timestamp.
    /// @return The typed-data digest.
    function hashWalletBinding(uint256 agentId, address wallet, uint64 deadline) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(WALLET_TYPEHASH, agentId, wallet, deadline)));
    }

    /// @notice Bind the agent's own key; the key proves possession by signing the binding.
    /// @param agentId Agent id.
    /// @param wallet Wallet to bind.
    /// @param deadline Last valid timestamp of the binding signature.
    /// @param sig The wallet's EIP-712 signature.
    function setAgentWallet(uint256 agentId, address wallet, uint64 deadline, bytes calldata sig)
        external onlyOwnerOf(agentId)
    {
        if (block.timestamp > deadline) revert BindingExpired();
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashWalletBinding(agentId, wallet, deadline), sig);
        if (err != ECDSA.RecoverError.NoError || who != wallet) revert BadWalletSignature();
        _agents[agentId].wallet = wallet;
        emit AgentWalletSet(agentId, wallet);
    }

    /// @notice Owner sets a metadata entry.
    /// @param agentId Agent id.
    /// @param key Key.
    /// @param value Value.
    function setMetadata(uint256 agentId, string calldata key, bytes calldata value) external onlyOwnerOf(agentId) {
        _meta[agentId][key] = value;
        emit MetadataSet(agentId, key, value);
    }

    /// @notice Read a metadata entry.
    /// @param agentId Agent id.
    /// @param key Key.
    /// @return The stored value.
    function getMetadata(uint256 agentId, string calldata key) external view returns (bytes memory) {
        return _meta[agentId][key];
    }

    /// @notice The bound agent wallet.
    /// @param agentId Agent id.
    /// @return The wallet, or zero.
    function getAgentWallet(uint256 agentId) external view returns (address) {
        return _agents[agentId].wallet;
    }

    /// @notice The full agent entry.
    /// @param agentId Agent id.
    /// @return owner Owner.
    /// @return wallet Bound wallet.
    /// @return agentURI The agent's DID.
    function agentOf(uint256 agentId) external view returns (address owner, address wallet, string memory agentURI) {
        Agent storage a = _agents[agentId];
        return (a.owner, a.wallet, a.agentURI);
    }

    // ------------------------------------------------------------ reputation

    /// @notice EIP-712 digest of a ride receipt (signed by the agent wallet).
    /// @param r The receipt.
    /// @return The typed-data digest.
    function hashReceipt(RideReceipt calldata r) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            RECEIPT_TYPEHASH, r.agentId, r.passenger, r.rideId, r.fare, r.endedAt)));
    }

    /// @notice A passenger rates one ride. The agent wallet signed the receipt; the passenger sends the tx.
    /// @param receipt The ride receipt.
    /// @param agentSig The agent wallet's signature over the receipt.
    /// @param value Rating value.
    /// @param valueDecimals Decimals of value.
    /// @param tag1 Tag.
    /// @param feedbackURI Optional off-chain detail.
    /// @param feedbackHash Hash of the off-chain detail.
    /// @return feedbackIndex Index of the new entry.
    function giveFeedback(
        RideReceipt calldata receipt, bytes calldata agentSig, int128 value, uint8 valueDecimals,
        string calldata tag1, string calldata feedbackURI, bytes32 feedbackHash
    ) external returns (uint64 feedbackIndex) {
        address wallet = _agents[receipt.agentId].wallet;
        if (wallet == address(0)) revert NoAgentWallet();
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashReceipt(receipt), agentSig);
        if (err != ECDSA.RecoverError.NoError || who != wallet) revert BadReceipt();
        if (msg.sender != receipt.passenger) revert NotPassenger();
        if (receipt.endedAt > block.timestamp) revert ReceiptFromFuture();
        if (rideRated[receipt.agentId][receipt.rideId]) revert RideAlreadyRated();
        rideRated[receipt.agentId][receipt.rideId] = true;
        feedbackIndex = uint64(_feedback[receipt.agentId].length);
        _feedback[receipt.agentId].push(Feedback(msg.sender, value, valueDecimals, false, receipt.rideId, tag1));
        emit NewFeedback(receipt.agentId, msg.sender, feedbackIndex, value, valueDecimals, receipt.rideId,
                         tag1, feedbackURI, feedbackHash);
    }

    /// @notice The author revokes an entry.
    /// @param agentId Agent id.
    /// @param feedbackIndex Index of the entry.
    function revokeFeedback(uint256 agentId, uint64 feedbackIndex) external {
        Feedback storage f = _feedback[agentId][feedbackIndex];
        if (f.client != msg.sender) revert NotFeedbackAuthor();
        f.isRevoked = true;
        emit FeedbackRevoked(agentId, msg.sender, feedbackIndex);
    }

    /// @notice Read one entry.
    /// @param agentId Agent id.
    /// @param feedbackIndex Index of the entry.
    /// @return client Author.
    /// @return value Rating value.
    /// @return valueDecimals Decimals.
    /// @return rideId Rated ride.
    /// @return isRevoked Revoked flag.
    function readFeedback(uint256 agentId, uint64 feedbackIndex)
        external view returns (address client, int128 value, uint8 valueDecimals, bytes32 rideId, bool isRevoked)
    {
        Feedback storage f = _feedback[agentId][feedbackIndex];
        return (f.client, f.value, f.valueDecimals, f.rideId, f.isRevoked);
    }

    /// @notice Count and sum of non-revoked entries (values share one decimals convention per tag, caller's job).
    /// @param agentId Agent id.
    /// @return count Non-revoked entries.
    /// @return sum Sum of their values.
    function getSummary(uint256 agentId) external view returns (uint64 count, int256 sum) {
        Feedback[] storage fs = _feedback[agentId];
        for (uint256 i = 0; i < fs.length; ++i) {
            if (!fs[i].isRevoked) {
                ++count;
                sum += fs[i].value;
            }
        }
    }
}
