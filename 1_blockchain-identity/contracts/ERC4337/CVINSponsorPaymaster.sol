// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {PackedUserOperation} from "./CVINVehicleAccount.sol";
import {IPaymaster} from "./CVINMinimalEntryPointPM.sol";

/**
 * @title CVINSponsorPaymaster
 * @author CVIN research project
 * @notice Representative implementation (WP 3.1): a sponsoring paymaster that pays only for accounts on an
 *         allow-list, each with a gas budget. The sponsor role (e.g. the DMV) mirrors the authority pattern of the X1
 *         toll corridor.
 * @dev validatePaymasterUserOp reserves maxGas from the sender's budget and returns the reservation as context;
 *      postOp refunds maxGas - actualGas. Budgets are in gas units, not wei (the harness EntryPoint has no deposits).
 * @custom:standard ERC-4337 (paymaster, v0.7 shape) https://eips.ethereum.org/EIPS/eip-4337
 * @custom:security Only the bound EntryPoint may call validate/postOp; only the sponsor may change the allow-list.
 * @custom:see docs/research-expansion/results/P3.1.md
 */
contract CVINSponsorPaymaster is IPaymaster {
    /// @notice The EntryPoint this paymaster serves.
    address public immutable entryPoint;
    /// @notice Sponsor role (e.g. the DMV).
    address public sponsor;
    /// @notice True when the account may be sponsored.
    mapping(address => bool) public allowed;
    /// @notice Remaining gas budget per account.
    mapping(address => uint256) public gasBudget;

    /// @notice Emitted when an account's sponsorship changes.
    /// @param account The account.
    /// @param allowed Allow-listed.
    /// @param gasBudget New budget.
    event SponsorshipSet(address indexed account, bool allowed, uint256 gasBudget);
    /// @notice Emitted after a sponsored op settles.
    /// @param account The account.
    /// @param gasCharged Gas charged.
    /// @param budgetLeft Remaining budget.
    event Sponsored(address indexed account, uint256 gasCharged, uint256 budgetLeft);
    /// @notice Emitted when the sponsor role moves.
    /// @param previous Old sponsor.
    /// @param next New sponsor.
    event SponsorChanged(address indexed previous, address indexed next);

    /// @notice Bind to an EntryPoint and a sponsor.
    /// @param _entryPoint EntryPoint.
    /// @param _sponsor Sponsor role.
    constructor(address _entryPoint, address _sponsor) {
        require(_entryPoint != address(0) && _sponsor != address(0), "Paymaster: zero address");
        entryPoint = _entryPoint;
        sponsor = _sponsor;
    }

    /// @notice Allow-list an account with a gas budget (or remove it).
    /// @dev Sponsor only. Emits {SponsorshipSet}.
    /// @param account The account.
    /// @param isAllowed Allow-listed.
    /// @param budget Gas budget.
    function setSponsorship(address account, bool isAllowed, uint256 budget) external {
        require(msg.sender == sponsor, "Paymaster: not sponsor");
        allowed[account] = isAllowed;
        gasBudget[account] = isAllowed ? budget : 0;
        emit SponsorshipSet(account, isAllowed, gasBudget[account]);
    }

    /// @notice Move the sponsor role.
    /// @dev Sponsor only. Emits {SponsorChanged}.
    /// @param next New sponsor.
    function setSponsor(address next) external {
        require(msg.sender == sponsor, "Paymaster: not sponsor");
        require(next != address(0), "Paymaster: zero address");
        emit SponsorChanged(sponsor, next);
        sponsor = next;
    }

    /// @inheritdoc IPaymaster
    function validatePaymasterUserOp(PackedUserOperation calldata userOp, bytes32, uint256 maxCost)
        external
        override
        returns (bytes memory context, uint256 validationData)
    {
        require(msg.sender == entryPoint, "Paymaster: not entryPoint");
        require(allowed[userOp.sender], "Paymaster: account not sponsored");
        require(maxCost > 0, "Paymaster: zero gas limits");
        uint256 budget = gasBudget[userOp.sender];
        require(budget >= maxCost, "Paymaster: budget exceeded");
        gasBudget[userOp.sender] = budget - maxCost;
        return (abi.encode(userOp.sender, maxCost), 0);
    }

    /// @inheritdoc IPaymaster
    function postOp(bytes calldata context, uint256 actualGasCost) external override {
        require(msg.sender == entryPoint, "Paymaster: not entryPoint");
        (address account, uint256 reserved) = abi.decode(context, (address, uint256));
        uint256 charged = actualGasCost < reserved ? actualGasCost : reserved;
        gasBudget[account] += reserved - charged;
        emit Sponsored(account, charged, gasBudget[account]);
    }
}
