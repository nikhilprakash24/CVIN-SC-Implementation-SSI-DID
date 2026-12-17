"""
VIN helpers for the quorum VIN oracle (WP 1.3, idea P9).

- check_digit / with_check_digit: the North American VIN check digit (position 9),
  49 CFR 565.15 weights and transliteration.
- vin_commitment(vin, salt): keccak256(salt || VIN), the value the oracle reports commit to.
- unsalted_vin_hash(vin): keccak256(VIN), the form defect D64 shows is reversible.
- brute_force_serial(target, prefix11, serials): enumerate the unknown 6-digit serial
  (positions 12-17) for a known 11-character prefix, recomputing the check digit each time.
  Against an unsalted hash it finds the VIN; against a salted commitment it cannot.
"""

from __future__ import annotations

from typing import Iterable, Optional

from eth_utils import keccak

_TRANSLIT = {**{str(d): d for d in range(10)},
             **dict(zip("ABCDEFGH", range(1, 9))), **dict(zip("JKLMN", range(1, 6))),
             "P": 7, "R": 9, **dict(zip("STUVWXYZ", range(2, 10)))}
_WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2)


def normalise(vin: str) -> str:
    v = vin.strip().upper()
    if len(v) != 17 or any(c not in _TRANSLIT for c in v):
        raise ValueError(f"not a 17-character VIN: {vin!r}")
    return v


def check_digit(vin: str) -> str:
    v = vin.upper()
    total = sum(_TRANSLIT[c] * w for c, w in zip(v, _WEIGHTS))
    r = total % 11
    return "X" if r == 10 else str(r)


def with_check_digit(vin: str) -> str:
    v = vin.upper()
    return v[:8] + check_digit(v) + v[9:]


def is_valid(vin: str) -> bool:
    try:
        v = normalise(vin)
    except ValueError:
        return False
    return v[8] == check_digit(v)


def vin_commitment(vin: str, salt: bytes) -> bytes:
    if len(salt) != 32:
        raise ValueError("salt must be 32 bytes")
    return keccak(salt + normalise(vin).encode("ascii"))


def unsalted_vin_hash(vin: str) -> bytes:
    return keccak(normalise(vin).encode("ascii"))


def brute_force_serial(target: bytes, prefix11: str, serials: Iterable[int],
                       salt: Optional[bytes] = None) -> Optional[str]:
    """Search VINs prefix11 + 6-digit serial. salt=None models the unsalted hash; an
    attacker who does not hold the salt has no better choice than salt=None or a guess."""
    p = prefix11.upper()
    if len(p) != 11:
        raise ValueError("prefix11 is VIN positions 1-11")
    for s in serials:
        cand = with_check_digit(p + f"{s:06d}")
        h = keccak((salt or b"") + cand.encode("ascii"))
        if h == target:
            return cand
    return None
