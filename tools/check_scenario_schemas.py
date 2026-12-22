#!/usr/bin/env python3
"""Every CredentialSchema built in scenario code must declare its properties (second pass, item 2.3).

The defect class (X1 and X11, first pass): CredentialSchema(...) was called with positional arguments
in the wrong order, so the schema held no properties and validate() accepted any claims. The scenario
ran and its tests passed, because an empty schema rejects nothing.

Rule, checked on the syntax tree of each file under the scanned directories:
  - `properties` is passed by keyword;
  - it is not an empty list or tuple literal;
  - at most three positional arguments are used (schema_id, credential_type, description).

  python3 tools/check_scenario_schemas.py            # exit 1 on a violation
  python3 tools/check_scenario_schemas.py --probe    # self-test: the rule must catch three bad calls
"""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAN = ["cv2x-testbed/scenarios", "cv2x-testbed/oracle", "cv2x-testbed/anchoring", "cv2x-testbed/ota"]


def problems_in(source: str, name: str):
    out = []
    for node in ast.walk(ast.parse(source, filename=name)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if (f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None) != "CredentialSchema":
            continue
        where = f"{name}:{node.lineno}"
        if len(node.args) > 3:
            out.append(f"{where}: more than three positional arguments (pass properties= by keyword)")
        props = [k.value for k in node.keywords if k.arg == "properties"]
        if not props:
            out.append(f"{where}: no properties= keyword (the schema would accept any claims)")
        elif isinstance(props[0], (ast.List, ast.Tuple)) and not props[0].elts:
            out.append(f"{where}: properties is empty")
    return out


def probe():
    bad = ['S = CredentialSchema("id", "T", "d")',
           'S = CredentialSchema("id", "T", "d", [PropertySpec("a", (str,))])',
           'S = CredentialSchema(schema_id="id", credential_type="T", description="d", properties=[])']
    good = 'S = CredentialSchema("id", "T", "d", properties=[PropertySpec("a", (str,))])'
    missed = [b for b in bad if not problems_in(b, "probe")]
    if missed or problems_in(good, "probe"):
        print("PROBE FAILED:", missed or "the valid call was flagged")
        return 1
    print(f"probe: {len(bad)} bad calls caught, the valid call passes")
    return 0


def main():
    if "--probe" in sys.argv:
        return probe()
    files = sorted(p for d in SCAN for p in (ROOT / d).rglob("*.py") if (ROOT / d).is_dir())
    found, calls = [], 0
    for p in files:
        text = p.read_text()
        calls += text.count("CredentialSchema(")
        found += problems_in(text, str(p.relative_to(ROOT)))
    if found:
        print("SCENARIO SCHEMA WITHOUT PROPERTIES:\n  " + "\n  ".join(found))
        return 1
    print(f"scenario schemas: {calls} CredentialSchema calls in {len(files)} files, all declare properties")
    return 0


if __name__ == "__main__":
    sys.exit(main())
