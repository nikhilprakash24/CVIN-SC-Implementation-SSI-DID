"""One network for the whole test session: reset, bring up all six nodes, tear down at the end.

Set CVIN_KEEP_NETWORK=1 to leave it running after the tests.
"""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("network", "toolchain", "ledger"):
    sys.path.insert(0, str(ROOT / sub))

from netctl import Network  # noqa: E402


@pytest.fixture(scope="session")
def net():
    n = Network()
    n.reset()
    n.up()
    n.wait_height("validator-1", 3, 120.0)
    yield n
    if not os.environ.get("CVIN_KEEP_NETWORK"):
        n.down()
