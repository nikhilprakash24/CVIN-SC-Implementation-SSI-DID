// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title CVINCarControl
 * @notice Work package 3.2 (scenario X2, rental handoff): the car's actuator surface as a contract.
 *         Only the car's own ERC-4337 account (CVINVehicleAccountHardened) may call it, so a renter
 *         reaches unlock/drive/lock only through a session key the account installed, and loses
 *         them the moment the account revokes or the key expires.
 *
 * Research scaffolding: one car per contract, no telemetry, no physical interlock. drive()
 * stands for "ignition granted"; the credential re-check that gates it runs in the car
 * (off-chain verifier), before the car lets the renter's drive() op through.
 */
contract CVINCarControl {
    /// @notice The car's 4337 account; the only caller allowed.
    address public immutable vehicleAccount;
    /// @notice Doors unlocked.
    bool public unlocked;
    /// @notice Engine running (set by drive, cleared by lock).
    bool public engineOn;
    /// @notice Ignitions granted so far.
    uint64 public ignitions;

    /// @notice Emitted on unlock.
    /// @param at Block time.
    event Unlocked(uint256 at);
    /// @notice Emitted when an ignition is granted.
    /// @param ignition Running count.
    /// @param at Block time.
    event Ignition(uint64 ignition, uint256 at);
    /// @notice Emitted on lock.
    /// @param at Block time.
    event Locked(uint256 at);

    /// @dev Only the car's account.
    modifier onlyVehicle() {
        require(msg.sender == vehicleAccount, "CarControl: not vehicle account");
        _;
    }

    /// @param vehicleAccount_ The car's 4337 account.
    constructor(address vehicleAccount_) {
        require(vehicleAccount_ != address(0), "CarControl: zero account");
        vehicleAccount = vehicleAccount_;
    }

    /// @notice Unlock the doors.
    function unlock() external onlyVehicle {
        unlocked = true;
        emit Unlocked(block.timestamp);
    }

    /// @notice Start the engine (ignition). Requires unlocked doors.
    function drive() external onlyVehicle {
        require(unlocked, "CarControl: locked");
        engineOn = true;
        ignitions += 1;
        emit Ignition(ignitions, block.timestamp);
    }

    /// @notice Stop the engine and lock the doors.
    function lock() external onlyVehicle {
        unlocked = false;
        engineOn = false;
        emit Locked(block.timestamp);
    }
}
