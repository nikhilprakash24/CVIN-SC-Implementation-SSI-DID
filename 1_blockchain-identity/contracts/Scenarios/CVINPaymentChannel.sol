// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/IERC20Permit.sol";

/// @notice The two ERC-1056 registry views the channel reads when it pins the voucher signer.
interface IDIDRegistry1056Channel {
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

    /// @notice EIP-712 type hash of Voucher(bytes32 channelId,uint128 cumulativeAmount,uint64 sequence).
    bytes32 public constant VOUCHER_TYPEHASH =
        keccak256("Voucher(bytes32 channelId,uint128 cumulativeAmount,uint64 sequence)");
    /// @notice EIP-712 type hash of the payer's OpenChannel request.
    bytes32 public constant OPEN_TYPEHASH = keccak256(
        "OpenChannel(address payer,address identity,address payee,address signer,uint128 amount,uint64 challengePeriod,bytes32 salt,uint64 deadline)");
    /// @notice ERC-1056 delegate type a voucher signer may hold instead of being the identity owner.
    bytes32 public constant VERIKEY = "veriKey";
    /// @notice Shortest allowed challenge period (1 hour).
    uint64 public constant MIN_CHALLENGE_PERIOD = 1 hours;

    /// @notice Settlement stablecoin (CVINTestStable, EIP-2612).
    IERC20 public immutable token;
    /// @notice ERC-1056 registry consulted at open to check the voucher signer.
    IDIDRegistry1056Channel public immutable registry;

    /// @notice channelId => channel state.
    mapping(bytes32 => Channel) public channels;

    /// @notice Emitted when a channel is opened and the deposit locked.
    /// @param channelId Channel id ({channelIdOf}).
    /// @param payer Account whose tokens are locked.
    /// @param payee Account that may close with a voucher.
    /// @param identity Vehicle DID address.
    /// @param signer Voucher key pinned at open.
    /// @param deposit Locked amount in token base units.
    /// @param challengePeriod Timeout length in seconds.
    event ChannelOpened(bytes32 indexed channelId, address indexed payer, address indexed payee,
                        address identity, address signer, uint128 deposit, uint64 challengePeriod);
    /// @notice Emitted when the payee closes the channel.
    /// @param channelId Channel id.
    /// @param paid Amount paid to the payee (the voucher's cumulativeAmount).
    /// @param refunded Amount returned to the payer.
    /// @param sequence Sequence number of the voucher used.
    event ChannelClosed(bytes32 indexed channelId, uint128 paid, uint128 refunded, uint64 sequence);
    /// @notice Emitted when the payer starts the timeout.
    /// @param channelId Channel id.
    /// @param timeoutAt Unix time after which the payer may reclaim.
    event TimeoutStarted(bytes32 indexed channelId, uint64 timeoutAt);
    /// @notice Emitted when the payer reclaims the full deposit after the timeout.
    /// @param channelId Channel id.
    /// @param refunded Amount returned to the payer.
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

    /// @param token_ Settlement stablecoin.
    /// @param registry_ ERC-1056 DID registry.
    constructor(address token_, address registry_) EIP712("CVINPaymentChannel", "1") {
        token = IERC20(token_);
        registry = IDIDRegistry1056Channel(registry_);
    }

    // -------------------------------------------------------------- hashing

    /// @notice Deterministic channel id.
    /// @param payer Payer.
    /// @param payee Payee.
    /// @param salt Caller-chosen salt.
    /// @return keccak256(chainid, this, payer, payee, salt).
    function channelIdOf(address payer, address payee, bytes32 salt) public view returns (bytes32) {
        return keccak256(abi.encode(block.chainid, address(this), payer, payee, salt));
    }

    /// @notice EIP-712 digest of a voucher.
    /// @param channelId Channel id.
    /// @param cumulativeAmount Total owed to the payee so far, in token base units.
    /// @param sequence Voucher sequence number.
    /// @return The typed-data digest the signer signs.
    function hashVoucher(bytes32 channelId, uint128 cumulativeAmount, uint64 sequence) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(VOUCHER_TYPEHASH, channelId, cumulativeAmount, sequence)));
    }

    /// @notice EIP-712 digest of an OpenChannel request.
    /// @param r The request.
    /// @return The typed-data digest the payer signs.
    function hashOpen(OpenRequest calldata r) public view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            OPEN_TYPEHASH, r.payer, r.identity, r.payee, r.signer, r.amount, r.challengePeriod, r.salt, r.deadline)));
    }

    /// @notice The EIP-712 domain separator ("CVINPaymentChannel", "1").
    /// @return The domain separator for this chain and contract.
    function domainSeparator() external view returns (bytes32) {
        return _domainSeparatorV4();
    }

    // ----------------------------------------------------------------- open

    /// @notice Open from an existing allowance; msg.sender is the payer. Reverts ZeroDeposit,
    /// ChallengeTooShort, BadSigner (signer is neither owner nor live veriKey delegate) or ChannelExists.
    /// @param identity Vehicle DID address.
    /// @param payee Account that may close.
    /// @param signer Voucher key (owner or veriKey delegate of `identity`).
    /// @param amount Deposit in token base units.
    /// @param challengePeriod Timeout length in seconds (>= MIN_CHALLENGE_PERIOD).
    /// @param salt Salt for {channelIdOf}.
    /// @return channelId The new channel id.
    function open(address identity, address payee, address signer, uint128 amount, uint64 challengePeriod, bytes32 salt)
        external returns (bytes32 channelId)
    {
        channelId = _open(msg.sender, identity, payee, signer, amount, challengePeriod, salt);
    }

    /// @notice Gasless open: a relayer submits the payer's OpenChannel request and its EIP-2612 permit.
    /// Reverts RequestExpired or BadSignature; a failing permit is tolerated (allowance may exist).
    /// @param r The payer's OpenChannel request.
    /// @param payerSig Payer's EIP-712 signature over `r`.
    /// @param permitDeadline EIP-2612 permit deadline.
    /// @param v Permit signature v.
    /// @param rs Permit signature r.
    /// @param ss Permit signature s.
    /// @return channelId The new channel id.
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

    /// @notice Would this voucher close the channel? 0 = yes; else the reason (read path for the charger):
    /// 1 unknown channel, 2 already closed, 3 over deposit, 4 bad signature.
    /// @param channelId Channel id.
    /// @param cumulativeAmount Total owed to the payee, in token base units.
    /// @param sequence Voucher sequence number.
    /// @param sig Signer's EIP-712 voucher signature.
    /// @return 0 if valid, else the reason code.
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

    /// @notice Payee closes once with any voucher: pays cumulativeAmount to the payee and refunds the rest.
    /// Reverts UnknownChannel, AlreadyClosed, NotPayee, VoucherOverDeposit or BadSignature.
    /// @param channelId Channel id.
    /// @param cumulativeAmount Total owed to the payee, in token base units.
    /// @param sequence Voucher sequence number.
    /// @param sig Signer's EIP-712 voucher signature.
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

    /// @notice Payer starts the challenge window (idempotent once started). Reverts UnknownChannel,
    /// AlreadyClosed or NotPayer.
    /// @param channelId Channel id.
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

    /// @notice Payer reclaims the full deposit after the timeout expired. Reverts UnknownChannel,
    /// AlreadyClosed, NotPayer, TimeoutNotStarted or TimeoutNotExpired.
    /// @param channelId Channel id.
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
