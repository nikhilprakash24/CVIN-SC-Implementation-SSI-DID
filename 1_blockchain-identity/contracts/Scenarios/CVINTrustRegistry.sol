// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @notice The query surface of a TRQP-shaped trust registry (SOURCES S70, S71).
interface ITrustRegistry {
    /// Full query: local grants, then registries recognised for this exact (framework, action).
    function isAuthorized(address entity, bytes32 action, bytes32 resource, bytes32 framework) external view returns (bool);
    /// Local grants only. Federated lookups call this, which bounds recognition depth at 1.
    function isAuthorizedLocal(address entity, bytes32 action, bytes32 resource, bytes32 framework) external view returns (bool);
}

/**
 * @title CVINTrustRegistry
 * @notice Work package 0.6 (idea P7). An on-chain trust registry shaped after the
 *         ToIP Trust Registry Query Protocol v2.0 authorization query (S70): "is
 *         entity E authorized to perform action A on resource R under governance
 *         framework F?" The EBSI Trusted Issuers Registry (S71) is the closest
 *         deployed analogue.
 *
 *   Writes     Each framework has its own governors. A governor of framework F can
 *              grant / revoke (E, A, R, F) with an expiry, and can recognise another
 *              registry for one action under F. A governor of F has no power over G.
 *              The owner (deployer) only appoints and removes framework governors.
 *   Federation recognise(registry, F, A) means: "for action A under F, a grant held
 *              in that registry counts here". It is scoped to the single action, so
 *              WA can recognise BC for TITLE_HISTORY but not for REGISTRATION.
 *              The federated call is isAuthorizedLocal, so recognition is never
 *              transitive (max depth 1, no loops). A reverting or non-conforming
 *              recognised registry is treated as "no".
 *
 * Research scaffolding: no upgradeability, no delegation chains, no off-chain
 * TRQP binding (DID resolution of the entity, metadata queries).
 */
contract CVINTrustRegistry is ITrustRegistry {
    uint256 public constant MAX_RECOGNISED = 8; // per (framework, action): bounds the query gas

    address public immutable owner;

    mapping(bytes32 => mapping(address => bool)) public isGovernor;               // framework => governor
    mapping(bytes32 => uint64) private _grantUntil;                              // grantKey => validUntil (0 = none)
    mapping(bytes32 => mapping(bytes32 => address[])) private _recognised;       // framework => action => registries
    mapping(bytes32 => mapping(bytes32 => mapping(address => bool))) public isRecognised;

    event GovernorSet(bytes32 indexed framework, address indexed governor, bool enabled);
    event Granted(address indexed entity, bytes32 indexed action, bytes32 indexed resource, bytes32 framework, uint64 validUntil, address governor);
    event Revoked(address indexed entity, bytes32 indexed action, bytes32 indexed resource, bytes32 framework, address governor);
    event Recognised(address indexed registry, bytes32 indexed framework, bytes32 indexed action, address governor);
    event RecognitionRevoked(address indexed registry, bytes32 indexed framework, bytes32 indexed action, address governor);

    error NotOwner();
    error NotGovernor(bytes32 framework);
    error BadExpiry();
    error SelfRecognition();
    error AlreadyRecognised();
    error NotRecognised();
    error TooManyRecognised();

    modifier onlyGovernor(bytes32 framework) {
        if (!isGovernor[framework][msg.sender]) revert NotGovernor(framework);
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    // ------------------------------------------------------------ governance

    function setGovernor(bytes32 framework, address governor, bool enabled) external {
        if (msg.sender != owner) revert NotOwner();
        isGovernor[framework][governor] = enabled;
        emit GovernorSet(framework, governor, enabled);
    }

    function grant(address entity, bytes32 action, bytes32 resource, bytes32 framework, uint64 validUntil)
        external onlyGovernor(framework)
    {
        if (validUntil <= block.timestamp) revert BadExpiry();
        _grantUntil[grantKey(entity, action, resource, framework)] = validUntil;
        emit Granted(entity, action, resource, framework, validUntil, msg.sender);
    }

    function revoke(address entity, bytes32 action, bytes32 resource, bytes32 framework)
        external onlyGovernor(framework)
    {
        delete _grantUntil[grantKey(entity, action, resource, framework)];
        emit Revoked(entity, action, resource, framework, msg.sender);
    }

    function recognise(address registry, bytes32 framework, bytes32 action) external onlyGovernor(framework) {
        if (registry == address(this)) revert SelfRecognition();
        if (isRecognised[framework][action][registry]) revert AlreadyRecognised();
        address[] storage list = _recognised[framework][action];
        if (list.length >= MAX_RECOGNISED) revert TooManyRecognised();
        list.push(registry);
        isRecognised[framework][action][registry] = true;
        emit Recognised(registry, framework, action, msg.sender);
    }

    function unrecognise(address registry, bytes32 framework, bytes32 action) external onlyGovernor(framework) {
        if (!isRecognised[framework][action][registry]) revert NotRecognised();
        address[] storage list = _recognised[framework][action];
        uint256 n = list.length;
        for (uint256 i = 0; i < n; ++i) {
            if (list[i] == registry) {
                list[i] = list[n - 1];
                list.pop();
                break;
            }
        }
        isRecognised[framework][action][registry] = false;
        emit RecognitionRevoked(registry, framework, action, msg.sender);
    }

    // ----------------------------------------------------------------- query

    function grantKey(address entity, bytes32 action, bytes32 resource, bytes32 framework) public pure returns (bytes32) {
        return keccak256(abi.encode(entity, action, resource, framework));
    }

    function grantUntil(address entity, bytes32 action, bytes32 resource, bytes32 framework) external view returns (uint64) {
        return _grantUntil[grantKey(entity, action, resource, framework)];
    }

    function recognisedRegistries(bytes32 framework, bytes32 action) external view returns (address[] memory) {
        return _recognised[framework][action];
    }

    function isAuthorizedLocal(address entity, bytes32 action, bytes32 resource, bytes32 framework)
        public view returns (bool)
    {
        return block.timestamp <= _grantUntil[grantKey(entity, action, resource, framework)];
    }

    function isAuthorized(address entity, bytes32 action, bytes32 resource, bytes32 framework)
        external view returns (bool)
    {
        if (isAuthorizedLocal(entity, action, resource, framework)) return true;
        address[] storage list = _recognised[framework][action];
        uint256 n = list.length;
        for (uint256 i = 0; i < n; ++i) {
            try ITrustRegistry(list[i]).isAuthorizedLocal(entity, action, resource, framework) returns (bool ok) {
                if (ok) return true;
            } catch {}
        }
        return false;
    }
}
