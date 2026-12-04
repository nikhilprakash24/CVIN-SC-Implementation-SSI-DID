// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {PackedUserOperation, IAccount} from "./CVINVehicleAccount.sol";

/// @title IPaymaster
/// @notice ERC-4337 v0.7-shaped paymaster interface (as used by CVINMinimalEntryPointPM).
/// @custom:standard ERC-4337 https://eips.ethereum.org/EIPS/eip-4337
interface IPaymaster {
    /// @notice Decide whether to sponsor `userOp`.
    /// @param userOp The packed user operation.
    /// @param userOpHash Its hash.
    /// @param maxCost Maximum gas the op may use (gas units in this harness, not wei).
    /// @return context Passed back to {postOp}.
    /// @return validationData 0 = sponsor.
    function validatePaymasterUserOp(PackedUserOperation calldata userOp, bytes32 userOpHash, uint256 maxCost)
        external
        returns (bytes memory context, uint256 validationData);

    /// @notice Settle after execution.
    /// @param context From {validatePaymasterUserOp}.
    /// @param actualGasCost Gas actually used (gas units in this harness).
    function postOp(bytes calldata context, uint256 actualGasCost) external;
}

/**
 * @title CVINMinimalEntryPointPM
 * @author CVIN research project
 * @notice SIMPLIFIED RESEARCH HARNESS (representative implementation) — NOT the canonical ERC-4337 EntryPoint.
 *         CVINMinimalEntryPoint plus paymasterAndData support (WP 3.1). The original harness is unchanged.
 * @dev Same single-op flow and v0.7 userOpHash as CVINMinimalEntryPoint. Additions:
 *      - paymasterAndData = paymaster(20 bytes) || paymasterData. When present, after the account validates, the
 *        EntryPoint calls validatePaymasterUserOp(op, hash, maxGas) with
 *        maxGas = verificationGasLimit + callGasLimit + preVerificationGas (unpacked from accountGasLimits, high 128
 *        bits = verificationGasLimit, low 128 bits = callGasLimit), then postOp(context, actualGas) after execution.
 *      - The inner call is gas-capped at callGasLimit when callGasLimit is non-zero.
 *      Still omitted: ETH deposits, stakes, refunds, bundler compensation, batching, aggregation, initCode, the
 *      postOp revert modes. Budgets are counted in gas units by the paymaster, not wei.
 * @custom:standard ERC-4337 (simplified; canonical entry point is handleOps) https://eips.ethereum.org/EIPS/eip-4337
 * @custom:security Not a canonical EntryPoint: no deposits or stakes, so a paymaster cannot be economically drained
 *                  here; only its gas budget bookkeeping is exercised. Any failure reverts the whole transaction.
 * @custom:see docs/research-expansion/results/P3.1.md
 */
contract CVINMinimalEntryPointPM {
    /// @notice Plain sequential nonce per account.
    mapping(address => uint256) public nonces;

    /// @notice Emitted after a user operation executed.
    /// @param userOpHash The op hash.
    /// @param sender The account.
    /// @param paymaster Sponsor (zero if none).
    /// @param nonce Consumed nonce.
    /// @param actualGas Gas charged to the paymaster's budget (0 if none).
    event UserOperationHandled(
        bytes32 indexed userOpHash, address indexed sender, address indexed paymaster, uint256 nonce, uint256 actualGas
    );

    /// @notice v0.7-style userOpHash (identical scheme to CVINMinimalEntryPoint, bound to this address).
    /// @param userOp The packed user operation.
    /// @return The hash.
    function getUserOpHash(PackedUserOperation calldata userOp) public view returns (bytes32) {
        bytes32 packedHash = keccak256(
            abi.encode(
                userOp.sender,
                userOp.nonce,
                keccak256(userOp.initCode),
                keccak256(userOp.callData),
                userOp.accountGasLimits,
                userOp.preVerificationGas,
                userOp.gasFees,
                keccak256(userOp.paymasterAndData)
            )
        );
        return keccak256(abi.encode(packedHash, address(this), block.chainid));
    }

    /// @notice Validate (account, then paymaster) and execute one user operation.
    /// @dev Open to any caller. Bubbles the account's revert. Emits {UserOperationHandled}.
    /// @param userOp The packed user operation.
    function handleOp(PackedUserOperation calldata userOp) external {
        uint256 gasStart = gasleft();
        require(userOp.initCode.length == 0, "CVINEntryPointPM: initCode unsupported");
        require(userOp.nonce == nonces[userOp.sender], "CVINEntryPointPM: invalid nonce");
        nonces[userOp.sender] = userOp.nonce + 1;

        bytes32 userOpHash = getUserOpHash(userOp);
        require(
            IAccount(userOp.sender).validateUserOp(userOp, userOpHash, 0) == 0,
            "CVINEntryPointPM: signature validation failed"
        );

        uint256 callGasLimit = uint128(uint256(userOp.accountGasLimits));
        address paymaster;
        bytes memory context;
        if (userOp.paymasterAndData.length > 0) {
            require(userOp.paymasterAndData.length >= 20, "CVINEntryPointPM: bad paymasterAndData");
            paymaster = address(bytes20(userOp.paymasterAndData[0:20]));
            uint256 maxGas = (uint256(userOp.accountGasLimits) >> 128) + callGasLimit + userOp.preVerificationGas;
            uint256 pmData;
            (context, pmData) = IPaymaster(paymaster).validatePaymasterUserOp(userOp, userOpHash, maxGas);
            require(pmData == 0, "CVINEntryPointPM: paymaster rejected");
        }

        (bool success, bytes memory ret) = callGasLimit == 0
            ? userOp.sender.call(userOp.callData)
            : userOp.sender.call{gas: callGasLimit}(userOp.callData);
        if (!success) {
            assembly {
                revert(add(ret, 32), mload(ret))
            }
        }

        uint256 actualGas;
        if (paymaster != address(0)) {
            actualGas = gasStart - gasleft() + userOp.preVerificationGas;
            IPaymaster(paymaster).postOp(context, actualGas);
        }
        emit UserOperationHandled(userOpHash, userOp.sender, paymaster, userOp.nonce, actualGas);
    }
}
