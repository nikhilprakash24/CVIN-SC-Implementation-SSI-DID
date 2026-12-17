"""
WP 4.2 (idea P15): Merkle trees compatible with OpenZeppelin 5.0.2 MerkleProof and
CVINAnchorLog.

Conventions (must match CVINAnchorLog.sol):
  record  a 32-byte digest of one item (a verification, an attestation, a telemetry
          sample). Build it with record_digest(types, values) or any keccak you like.
  leaf    keccak256(keccak256(abi.encode(bytes32 record)))   -- double hash, so a
          64-byte inner-node preimage can never pass as a 32-byte leaf preimage.
  node    keccak256(min(a, b) || max(a, b))                  -- sorted pair (OZ
          commutative hash), so a proof is a plain list of sibling hashes.

Tree shape: leaves stay in input order; each level pairs neighbours left to right and
carries an odd last node up unchanged. Any shape verifies under OZ MerkleProof; this
one keeps proofs at <= ceil(log2 N) siblings. A one-leaf tree has root == leaf and
an empty proof.

Public API (WP 4.4 imports these):
  record_digest(types, values) -> bytes      keccak256(abi.encode(values)) of a sample
  leaf_hash(record) -> bytes                 the double-hashed leaf
  hash_pair(a, b) -> bytes                   sorted-pair inner node
  MerkleTree(records)                        .root, .leaves, .proof(i), .levels
  verify(proof, root, record) -> bool        Python mirror of OZ MerkleProof.verify
  proof_bytes(proof) -> int                  32 * len(proof)
"""

from typing import List, Sequence

from eth_abi import encode as abi_encode
from eth_utils import keccak


def _b32(x) -> bytes:
    if isinstance(x, str):
        x = bytes.fromhex(x[2:] if x.startswith("0x") else x)
    x = bytes(x)
    if len(x) != 32:
        raise ValueError("expected 32 bytes")
    return x


def record_digest(types: Sequence[str], values: Sequence) -> bytes:
    """keccak256(abi.encode(values)) for an arbitrary ABI tuple (e.g. one EDR sample)."""
    return keccak(abi_encode(list(types), list(values)))


def leaf_hash(record) -> bytes:
    """keccak256(bytes.concat(keccak256(abi.encode(bytes32 record)))) == CVINAnchorLog.leafOf."""
    return keccak(keccak(abi_encode(["bytes32"], [_b32(record)])))


def hash_pair(a: bytes, b: bytes) -> bytes:
    return keccak(a + b) if a < b else keccak(b + a)


class MerkleTree:
    def __init__(self, records: Sequence):
        if not records:
            raise ValueError("empty tree")
        self.records: List[bytes] = [_b32(r) for r in records]
        self.leaves: List[bytes] = [leaf_hash(r) for r in self.records]
        self.levels: List[List[bytes]] = [self.leaves]
        cur = self.leaves
        while len(cur) > 1:
            nxt = [hash_pair(cur[i], cur[i + 1]) for i in range(0, len(cur) - 1, 2)]
            if len(cur) % 2:
                nxt.append(cur[-1])
            self.levels.append(nxt)
            cur = nxt

    @property
    def root(self) -> bytes:
        return self.levels[-1][0]

    def __len__(self) -> int:
        return len(self.leaves)

    def proof(self, index: int) -> List[bytes]:
        if not 0 <= index < len(self.leaves):
            raise IndexError(index)
        out = []
        for level in self.levels[:-1]:
            sib = index ^ 1
            if sib < len(level):
                out.append(level[sib])
            index //= 2
        return out


def process_proof(proof: Sequence[bytes], leaf: bytes) -> bytes:
    h = leaf
    for p in proof:
        h = hash_pair(h, _b32(p))
    return h


def verify(proof: Sequence[bytes], root, record) -> bool:
    return process_proof(proof, leaf_hash(record)) == _b32(root)


def proof_bytes(proof: Sequence[bytes]) -> int:
    return 32 * len(proof)
