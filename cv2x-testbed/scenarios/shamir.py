"""
Shamir secret sharing over a prime field (scenario X5, WP 5.2). Standard library only.

Field: GF(p) with p = 2**521 - 1 (a Mersenne prime), so any 256-bit secret (an AES-256
key) is a field element. A share is (x, y) with x in 1..n. Any k shares recover the
secret by Lagrange interpolation at 0; fewer than k shares are information-theoretically
independent of it (every secret is equally consistent with them).

Shares carry no authentication. A tampered share interpolates to a wrong secret
silently; the caller detects that downstream (X5 uses the secret as an AES-GCM key, so
decryption fails on the tag).
"""

from __future__ import annotations

import secrets
from typing import List, Sequence, Tuple

PRIME = 2 ** 521 - 1
Share = Tuple[int, int]


def split(secret: int, k: int, n: int) -> List[Share]:
    """n shares of `secret`, any k of which recover it."""
    if not 0 <= secret < PRIME:
        raise ValueError("secret outside the field")
    if not 1 <= k <= n:
        raise ValueError("need 1 <= k <= n")
    coeffs = [secret] + [secrets.randbelow(PRIME) for _ in range(k - 1)]
    shares = []
    for x in range(1, n + 1):
        y = 0
        for c in reversed(coeffs):          # Horner
            y = (y * x + c) % PRIME
        shares.append((x, y))
    return shares


def combine(shares: Sequence[Share], k: int) -> int:
    """Recover the secret from at least k shares with distinct x (uses the first k)."""
    pts = list(shares)[:k]
    if len(pts) < k:
        raise ValueError(f"need {k} shares, got {len(pts)}")
    xs = [x for x, _ in pts]
    if len(set(xs)) != len(xs) or any(not 0 < x < PRIME for x in xs):
        raise ValueError("share x-coordinates must be distinct and non-zero")
    secret = 0
    for i, (xi, yi) in enumerate(pts):
        num, den = 1, 1
        for j, (xj, _) in enumerate(pts):
            if i != j:
                num = num * (-xj) % PRIME
                den = den * (xi - xj) % PRIME
        secret = (secret + yi * num * pow(den, -1, PRIME)) % PRIME
    return secret


def split_bytes(secret: bytes, k: int, n: int) -> List[Share]:
    return split(int.from_bytes(secret, "big"), k, n)


def combine_bytes(shares: Sequence[Share], k: int, length: int = 32) -> bytes:
    """Recover a byte secret. A wrong (tampered) result that does not fit raises ValueError."""
    v = combine(shares, k)
    if v.bit_length() > 8 * length:
        raise ValueError("recovered value does not fit the secret length (bad share?)")
    return v.to_bytes(length, "big")
