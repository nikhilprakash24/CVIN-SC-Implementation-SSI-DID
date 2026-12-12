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

    bytes32 public constant WALLET_TYPEHASH =
        keccak256("WalletBinding(uint256 agentId,address wallet,uint64 deadline)");
    bytes32 public constant RECEIPT_TYPEHASH =
        keccak256("RideReceipt(uint256 agentId,address passenger,bytes32 rideId,uint128 fare,uint64 endedAt)");

    uint256 public agentCount;
    mapping(uint256 => Agent) private _agents;
    mapping(uint256 => mapping(string => bytes)) private _meta;
    mapping(uint256 => Feedback[]) private _feedback;
    mapping(uint256 => mapping(bytes32 => bool)) public rideRated;

    event Registered(uint256 indexed agentId, string agentURI, address indexed owner);
    event AgentWalletSet(uint256 indexed agentId, address indexed wallet);
    event MetadataSet(uint256 indexed agentId, string metadataKey, bytes metadataValue);
    event NewFeedback(uint256 indexed agentId, address indexed clientAddress, uint64 feedbackIndex,
                      int128 value, uint8 valueDecimals, bytes32 indexed rideId, string tag1,
                      string feedbackURI, bytes32 feedbackHash);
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

    constructor() EIP712("CVINAgentRegistry", "1") {}

    modifier onlyOwnerOf(uint256 agentId) {
        if (_agents[agentId].owner == address(0)) revert UnknownAgent();
        if (_agents[agentId].owner != msg.sender) revert NotAgentOwner();
        _;
    }

    // -------------------------------------------------------------- identity

    function register(string calldata agentURI) external returns (uint256 agentId) {
        agentId = ++agentCount;
        _agents[agentId].owner = msg.sender;
        _agents[agentId].agentURI = agentURI;
        emit Registered(agentId, agentURI, msg.sender);
    }

    function hashWalletBinding(uint256 agentId, address wallet, uint64 deadline) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(WALLET_TYPEHASH, agentId, wallet, deadline)));
    }

    /// @notice Bind the agent's own key; the key proves possession by signing the binding.
    function setAgentWallet(uint256 agentId, address wallet, uint64 deadline, bytes calldata sig)
        external onlyOwnerOf(agentId)
    {
        if (block.timestamp > deadline) revert BindingExpired();
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashWalletBinding(agentId, wallet, deadline), sig);
        if (err != ECDSA.RecoverError.NoError || who != wallet) revert BadWalletSignature();
        _agents[agentId].wallet = wallet;
        emit AgentWalletSet(agentId, wallet);
    }

    function setMetadata(uint256 agentId, string calldata key, bytes calldata value) external onlyOwnerOf(agentId) {
        _meta[agentId][key] = value;
        emit MetadataSet(agentId, key, value);
    }

    function getMetadata(uint256 agentId, string calldata key) external view returns (bytes memory) {
        return _meta[agentId][key];
    }

    function getAgentWallet(uint256 agentId) external view returns (address) {
        return _agents[agentId].wallet;
    }

    function agentOf(uint256 agentId) external view returns (address owner, address wallet, string memory agentURI) {
        Agent storage a = _agents[agentId];
        return (a.owner, a.wallet, a.agentURI);
    }

    // ------------------------------------------------------------ reputation

    function hashReceipt(RideReceipt calldata r) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            RECEIPT_TYPEHASH, r.agentId, r.passenger, r.rideId, r.fare, r.endedAt)));
    }

    /// @notice A passenger rates one ride. The agent wallet signed the receipt; the passenger sends the tx.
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

    function revokeFeedback(uint256 agentId, uint64 feedbackIndex) external {
        Feedback storage f = _feedback[agentId][feedbackIndex];
        if (f.client != msg.sender) revert NotFeedbackAuthor();
        f.isRevoked = true;
        emit FeedbackRevoked(agentId, msg.sender, feedbackIndex);
    }

    function readFeedback(uint256 agentId, uint64 feedbackIndex)
        external view returns (address client, int128 value, uint8 valueDecimals, bytes32 rideId, bool isRevoked)
    {
        Feedback storage f = _feedback[agentId][feedbackIndex];
        return (f.client, f.value, f.valueDecimals, f.rideId, f.isRevoked);
    }

    /// @notice Count and sum of non-revoked entries (values share one decimals convention per tag, caller's job).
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
