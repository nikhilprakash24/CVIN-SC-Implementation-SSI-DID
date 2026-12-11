// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/IERC20Permit.sol";

interface IDIDRegistry1056Channel {
    function identityOwner(address identity) external view returns (address);
    function validDelegate(address identity, bytes32 delegateType, address delegate) external view returns (bool);
}

/**
 * @title CVINPaymentChannel
 * @notice Scenario X6 ("sovereign Plug & Charge"). A unidirectional payment
 *         channel in a stablecoin (CVINTestStable, EIP-2612), after the
 *         µRaiden / MOTIVE pattern (SOURCES S37, S38).
 *
 *   OPEN     The payer locks `deposit` for one payee. The voucher `signer` is
 *            fixed at open and must be the vehicle DID's ERC-1056 owner or a
 *            live `veriKey` delegate at that moment (one registry read, paid
 *            once). Pinning it means a later delegate expiry cannot strip the
 *            payee of vouchers it already holds. `openWithPermit` lets a
 *            relayer (the charger) open it gaslessly; the payer's EIP-712
 *            OpenChannel signature fixes payee, signer, amount and period.
 *   VOUCHER  Off-chain, the signer issues EIP-712 Voucher{channelId,
 *            cumulativeAmount, sequence} every 0.1 kWh. Each voucher replaces
 *            the previous one; the payee keeps only the highest.
 *   CLOSE    Only the payee closes, once, with any voucher it chooses. It is
 *            paid cumulativeAmount; the rest returns to the payer. A voucher
 *            above the deposit reverts, so the payer can never lose more than
 *            it locked. Closing with an older (lower) voucher is allowed: only
 *            the payee loses.
 *   TIMEOUT  Only the payee holds vouchers, so there is nothing for the payer
 *            to challenge. If the payee never closes, the payer calls
 *            `startTimeout`, waits `challengePeriod` (chain time) and calls
 *            `reclaim`. The payee can still close during that window.
 *
 *   V2G      The contract is direction-agnostic: for vehicle-to-grid the grid
 *            operator opens a channel with itself as payer and the vehicle
 *            DID's address as payee (signer = operator key, identity =
 *            operator address). The X6 scenario models the V2G evidence leg
 *            as a vehicle-issued EnergyReceipt VC, not a second channel.
 *
 * Research scaffolding: no top-up, no partial withdrawal, no dispute oracle.
 */
contract CVINPaymentChannel is EIP712 {
    using SafeERC20 for IERC20;

    struct Channel {
        address payer;
        address payee;
        address identity;        // vehicle DID (did:ethr:<identity>)
        address signer;          // voucher key, pinned at open
        uint128 deposit;
        uint64 challengePeriod;  // seconds
        uint64 timeoutAt;        // 0 = no timeout started
        bool closed;
    }

    struct OpenRequest {
        address payer;
        address identity;
        address payee;
        address signer;
        uint128 amount;
        uint64 challengePeriod;
        bytes32 salt;
        uint64 deadline;
    }

    bytes32 public constant VOUCHER_TYPEHASH =
        keccak256("Voucher(bytes32 channelId,uint128 cumulativeAmount,uint64 sequence)");
    bytes32 public constant OPEN_TYPEHASH = keccak256(
        "OpenChannel(address payer,address identity,address payee,address signer,uint128 amount,uint64 challengePeriod,bytes32 salt,uint64 deadline)");
    bytes32 public constant VERIKEY = "veriKey";
    uint64 public constant MIN_CHALLENGE_PERIOD = 1 hours;

    IERC20 public immutable token;
    IDIDRegistry1056Channel public immutable registry;

    mapping(bytes32 => Channel) public channels;

    event ChannelOpened(bytes32 indexed channelId, address indexed payer, address indexed payee,
                        address identity, address signer, uint128 deposit, uint64 challengePeriod);
    event ChannelClosed(bytes32 indexed channelId, uint128 paid, uint128 refunded, uint64 sequence);
    event TimeoutStarted(bytes32 indexed channelId, uint64 timeoutAt);
    event Reclaimed(bytes32 indexed channelId, uint128 refunded);

    error ChannelExists();
    error UnknownChannel();
    error AlreadyClosed();
    error NotPayer();
    error NotPayee();
    error BadSigner();
    error BadSignature();
    error VoucherOverDeposit(uint128 cumulativeAmount, uint128 deposit);
    error ChallengeTooShort();
    error ZeroDeposit();
    error RequestExpired();
    error TimeoutNotStarted();
    error TimeoutNotExpired(uint64 timeoutAt);

    constructor(address token_, address registry_) EIP712("CVINPaymentChannel", "1") {
        token = IERC20(token_);
        registry = IDIDRegistry1056Channel(registry_);
    }

    // -------------------------------------------------------------- hashing

    function channelIdOf(address payer, address payee, bytes32 salt) public view returns (bytes32) {
        return keccak256(abi.encode(block.chainid, address(this), payer, payee, salt));
    }

    function hashVoucher(bytes32 channelId, uint128 cumulativeAmount, uint64 sequence) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(VOUCHER_TYPEHASH, channelId, cumulativeAmount, sequence)));
    }

    function hashOpen(OpenRequest calldata r) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            OPEN_TYPEHASH, r.payer, r.identity, r.payee, r.signer, r.amount, r.challengePeriod, r.salt, r.deadline)));
    }

    function domainSeparator() external view returns (bytes32) {
        return _domainSeparatorV4();
    }

    // ----------------------------------------------------------------- open

    /// @notice Open from an existing allowance; msg.sender is the payer.
    function open(address identity, address payee, address signer, uint128 amount, uint64 challengePeriod, bytes32 salt)
        external returns (bytes32 channelId)
    {
        channelId = _open(msg.sender, identity, payee, signer, amount, challengePeriod, salt);
    }

    /// @notice Gasless open: a relayer submits the payer's OpenChannel request and its EIP-2612 permit.
    function openWithPermit(
        OpenRequest calldata r, bytes calldata payerSig, uint256 permitDeadline, uint8 v, bytes32 rs, bytes32 ss
    ) external returns (bytes32 channelId) {
        if (block.timestamp > r.deadline) revert RequestExpired();
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashOpen(r), payerSig);
        if (err != ECDSA.RecoverError.NoError || who != r.payer) revert BadSignature();
        // A front-run permit leaves the allowance in place, so tolerate a failure here (as X1 does).
        try IERC20Permit(address(token)).permit(r.payer, address(this), r.amount, permitDeadline, v, rs, ss) {} catch {}
        channelId = _open(r.payer, r.identity, r.payee, r.signer, r.amount, r.challengePeriod, r.salt);
    }

    function _open(
        address payer, address identity, address payee, address signer, uint128 amount, uint64 challengePeriod, bytes32 salt
    ) internal returns (bytes32 channelId) {
        if (amount == 0) revert ZeroDeposit();
        if (challengePeriod < MIN_CHALLENGE_PERIOD) revert ChallengeTooShort();
        if (signer != registry.identityOwner(identity) && !registry.validDelegate(identity, VERIKEY, signer)) {
            revert BadSigner();
        }
        channelId = channelIdOf(payer, payee, salt);
        if (channels[channelId].payer != address(0)) revert ChannelExists();
        channels[channelId] = Channel(payer, payee, identity, signer, amount, challengePeriod, 0, false);
        token.safeTransferFrom(payer, address(this), amount);
        emit ChannelOpened(channelId, payer, payee, identity, signer, amount, challengePeriod);
    }

    // ---------------------------------------------------------------- close

    /// @notice Would this voucher close the channel? 0 = yes; else the reason (read path for the charger).
    function checkVoucher(bytes32 channelId, uint128 cumulativeAmount, uint64 sequence, bytes calldata sig)
        public view returns (uint8)
    {
        Channel storage c = channels[channelId];
        if (c.payer == address(0)) return 1;            // unknown channel
        if (c.closed) return 2;                         // already closed
        if (cumulativeAmount > c.deposit) return 3;     // over deposit
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashVoucher(channelId, cumulativeAmount, sequence), sig);
        if (err != ECDSA.RecoverError.NoError || who != c.signer) return 4;  // bad signature
        return 0;
    }

    function close(bytes32 channelId, uint128 cumulativeAmount, uint64 sequence, bytes calldata sig) external {
        Channel storage c = channels[channelId];
        if (c.payer == address(0)) revert UnknownChannel();
        if (c.closed) revert AlreadyClosed();
        if (msg.sender != c.payee) revert NotPayee();
        if (cumulativeAmount > c.deposit) revert VoucherOverDeposit(cumulativeAmount, c.deposit);
        (address who, ECDSA.RecoverError err,) = ECDSA.tryRecover(hashVoucher(channelId, cumulativeAmount, sequence), sig);
        if (err != ECDSA.RecoverError.NoError || who != c.signer) revert BadSignature();
        c.closed = true;
        uint128 refund = c.deposit - cumulativeAmount;
        if (cumulativeAmount > 0) token.safeTransfer(c.payee, cumulativeAmount);
        if (refund > 0) token.safeTransfer(c.payer, refund);
        emit ChannelClosed(channelId, cumulativeAmount, refund, sequence);
    }

    // -------------------------------------------------------------- timeout

    function startTimeout(bytes32 channelId) external {
        Channel storage c = channels[channelId];
        if (c.payer == address(0)) revert UnknownChannel();
        if (c.closed) revert AlreadyClosed();
        if (msg.sender != c.payer) revert NotPayer();
        if (c.timeoutAt == 0) {
            c.timeoutAt = uint64(block.timestamp) + c.challengePeriod;
            emit TimeoutStarted(channelId, c.timeoutAt);
        }
    }

    function reclaim(bytes32 channelId) external {
        Channel storage c = channels[channelId];
        if (c.payer == address(0)) revert UnknownChannel();
        if (c.closed) revert AlreadyClosed();
        if (msg.sender != c.payer) revert NotPayer();
        if (c.timeoutAt == 0) revert TimeoutNotStarted();
        if (block.timestamp < c.timeoutAt) revert TimeoutNotExpired(c.timeoutAt);
        c.closed = true;
        token.safeTransfer(c.payer, c.deposit);
        emit Reclaimed(channelId, c.deposit);
    }
}
