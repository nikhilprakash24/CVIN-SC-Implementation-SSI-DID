// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import {CVINTollCorridor} from "cvin/Scenarios/CVINTollCorridor.sol";
import {CVINTestStable} from "cvin/Scenarios/CVINTestStable.sol";
import {EthereumDIDRegistry} from "cvin/ERC1056/EthereumDIDRegistry.sol";

/// @notice Stateful handler for CVINTollCorridor (P12, WP 5.3). The handler is the
///         corridor authority and its only gantry. It drives random sequences of
///         deposit / depositWithPermit / withdraw / payToll / settleBatch / sweep, plus
///         adversarial calls (stranger sweep, over-withdraw, replayed nonces, direct
///         token donations) and time warps, and keeps ghost state for the invariants.
contract CorridorHandler is Test {
    CVINTollCorridor public corridor;
    CVINTestStable public token;
    EthereumDIDRegistry public registry;

    uint256 internal constant NV = 4; // vehicles
    uint256 internal constant ISSUER_PK = 0xA11CE;
    uint256[NV] internal vPk;
    address[NV] public vehicles;
    address public issuer;
    address internal constant STRANGER = address(0xBAD);

    // ghosts
    uint256 public ghostDonated; // tokens sent straight to the corridor (not escrow)
    mapping(address => mapping(uint64 => uint256)) public ghostSettles;
    bool public doubleSettle; // some (identity, nonce) settled twice
    bool public treasuryLeak; // treasury decreased outside an authority sweep
    bool public strangerSwept; // a non-authority sweep succeeded
    bool public overWithdraw; // a withdraw above escrow succeeded
    uint256 public calls;
    uint256 public okSettles;
    uint256 public okSweeps;

    constructor() {
        registry = new EthereumDIDRegistry();
        token = new CVINTestStable();
        corridor = new CVINTollCorridor(address(token), address(registry));
        issuer = vm.addr(ISSUER_PK);
        corridor.setIssuer(issuer, true);
        corridor.setGantry(address(this), true);
        corridor.setFee(1, 2_500_000);
        corridor.setFee(3, 9_000_000);
        corridor.setFee(0, 0);
        for (uint256 i = 0; i < NV; i++) {
            vPk[i] = 0xC0FFEE + i;
            vehicles[i] = vm.addr(vPk[i]);
        }
    }

    function vehicleCount() external pure returns (uint256) {
        return NV;
    }

    modifier tracked() {
        uint256 t0 = corridor.treasury();
        calls++;
        _;
        if (corridor.treasury() < t0) treasuryLeak = true;
    }

    // ------------------------------------------------------------- escrow

    function deposit(uint256 payerSeed, uint256 idSeed, uint256 amount) external tracked {
        address payer = vehicles[payerSeed % NV];
        address identity = vehicles[idSeed % NV];
        amount = _bound(amount, 0, 1e12);
        token.mint(payer, amount);
        vm.startPrank(payer);
        token.approve(address(corridor), amount);
        corridor.deposit(identity, amount);
        vm.stopPrank();
    }

    function depositWithPermit(uint256 payerSeed, uint256 idSeed, uint256 amount, bool frontRun) external tracked {
        uint256 pi = payerSeed % NV;
        address payer = vehicles[pi];
        address identity = vehicles[idSeed % NV];
        amount = _bound(amount, 0, 1e12);
        token.mint(payer, amount);
        uint256 deadline = block.timestamp + 1 hours;
        bytes32 structHash = keccak256(abi.encode(
            keccak256("Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)"),
            payer, address(corridor), amount, token.nonces(payer), deadline));
        bytes32 digest = keccak256(abi.encodePacked("\x19\x01", token.DOMAIN_SEPARATOR(), structHash));
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(vPk[pi], digest);
        if (frontRun) token.permit(payer, address(corridor), amount, deadline, v, r, s);
        corridor.depositWithPermit(payer, identity, amount, deadline, v, r, s);
    }

    function withdraw(uint256 idSeed, uint256 amount, uint256 toSeed, bool tryOver) external tracked {
        address identity = vehicles[idSeed % NV];
        uint256 esc = corridor.escrowOf(identity);
        address to = toSeed % 2 == 0 ? identity : STRANGER;
        if (tryOver) {
            amount = esc + 1 + _bound(amount, 0, 1e6);
            vm.prank(identity);
            try corridor.withdraw(identity, amount, to) { overWithdraw = true; } catch {}
            return;
        }
        amount = _bound(amount, 0, esc);
        vm.prank(identity);
        corridor.withdraw(identity, amount, to);
    }

    function donate(uint256 amount) external tracked {
        amount = _bound(amount, 0, 1e9);
        token.mint(STRANGER, amount);
        vm.prank(STRANGER);
        token.transfer(address(corridor), amount);
        ghostDonated += amount;
    }

    // --------------------------------------------------------------- tolls

    function _build(uint256 vSeed, uint64 nonce, uint256 classSeed)
        internal view
        returns (CVINTollCorridor.Endorsement memory e, bytes memory es, CVINTollCorridor.TollTicket memory t, bytes memory ts)
    {
        uint256 vi = vSeed % NV;
        uint8[3] memory classes = [uint8(0), 1, 3];
        e = CVINTollCorridor.Endorsement({
            subject: vehicles[vi],
            vehicleClass: classes[classSeed % 3],
            validUntil: uint64(block.timestamp + 30 days),
            credentialHash: keccak256(abi.encode(vi))
        });
        bytes32 eh = corridor.hashEndorsement(e);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(ISSUER_PK, eh);
        es = abi.encodePacked(r, s, v);
        t = CVINTollCorridor.TollTicket({
            identity: vehicles[vi],
            gantry: address(this),
            nonce: nonce,
            maxFee: type(uint128).max,
            deadline: uint64(block.timestamp + 1 hours),
            endorsementHash: eh
        });
        (v, r, s) = vm.sign(vPk[vi], corridor.hashTicket(t));
        ts = abi.encodePacked(r, s, v);
    }

    function _record(address id, uint64 nonce) internal {
        if (ghostSettles[id][nonce] > 0) doubleSettle = true;
        ghostSettles[id][nonce] += 1;
        okSettles++;
    }

    /// @dev Nonces come from a small range (0..7) so replays are frequent.
    function payToll(uint256 vSeed, uint64 nonce, uint256 classSeed) external tracked {
        nonce = uint64(_bound(nonce, 0, 7));
        (CVINTollCorridor.Endorsement memory e, bytes memory es, CVINTollCorridor.TollTicket memory t, bytes memory ts) =
            _build(vSeed, nonce, classSeed);
        try corridor.payToll(e, es, t, ts) { _record(t.identity, nonce); } catch {}
    }

    function settleBatch(uint256 seed, uint8 n) external tracked {
        n = uint8(_bound(n, 1, 4));
        CVINTollCorridor.Endorsement[] memory es = new CVINTollCorridor.Endorsement[](n);
        bytes[] memory isigs = new bytes[](n);
        CVINTollCorridor.TollTicket[] memory tsx = new CVINTollCorridor.TollTicket[](n);
        bytes[] memory vsigs = new bytes[](n);
        for (uint256 i = 0; i < n; i++) {
            uint256 s = uint256(keccak256(abi.encode(seed, i)));
            (es[i], isigs[i], tsx[i], vsigs[i]) = _build(s, uint64(s % 8), s >> 8);
        }
        try corridor.settleBatch(es, isigs, tsx, vsigs) {
            for (uint256 i = 0; i < n; i++) _record(tsx[i].identity, tsx[i].nonce);
        } catch {}
    }

    // --------------------------------------------------------------- admin

    function sweep(uint256 toSeed, bool asStranger) external {
        uint256 t0 = corridor.treasury();
        calls++;
        address to = toSeed % 2 == 0 ? address(this) : STRANGER;
        if (asStranger) {
            vm.prank(STRANGER);
            try corridor.sweep(to) { strangerSwept = true; } catch {}
            if (corridor.treasury() < t0) treasuryLeak = true;
            return;
        }
        corridor.sweep(to); // authority: the only legitimate decrease
        okSweeps++;
    }

    function warp(uint256 dt) external {
        vm.warp(block.timestamp + _bound(dt, 0, 2 hours));
    }
}

contract CorridorInvariants is Test {
    CorridorHandler internal h;

    function setUp() public {
        h = new CorridorHandler();
        targetContract(address(h));
    }

    function _sumEscrow() internal view returns (uint256 s) {
        for (uint256 i = 0; i < h.vehicleCount(); i++) s += h.corridor().escrowOf(h.vehicles(i));
    }

    /// I1 escrow conservation (direct donations tracked as a separate ghost term).
    function invariant_I1_escrowConservation() public view {
        CVINTollCorridor c = h.corridor();
        assertEq(_sumEscrow() + c.treasury() + h.ghostDonated(), h.token().balanceOf(address(c)));
    }

    /// I1' the corridor is never under-collateralised, whatever is sent to it.
    function invariant_I1b_solvent() public view {
        CVINTollCorridor c = h.corridor();
        assertLe(_sumEscrow() + c.treasury(), h.token().balanceOf(address(c)));
    }

    /// I2 nonce single-use.
    function invariant_I2_nonceSingleUse() public view {
        assertFalse(h.doubleSettle());
    }

    /// I3 treasury decreases only via an authority sweep.
    function invariant_I3_treasuryOnlySweptByAuthority() public view {
        assertFalse(h.treasuryLeak());
        assertFalse(h.strangerSwept());
    }

    /// I3b escrow cannot be over-withdrawn.
    function invariant_I3b_noOverWithdraw() public view {
        assertFalse(h.overWithdraw());
    }

    function afterInvariant() external {
        vm.writeLine("stats/corridor.csv", string.concat(vm.toString(h.okSettles()), ",", vm.toString(h.okSweeps())));
    }
}
