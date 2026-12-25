"""Portable CLI wrapper; works from a project checkout or installed package."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "shazam_research" / "__init__.py").is_file():
    sys.path.insert(0, str(ROOT))

from shazam_research.workflow import execute
from shazam_research.ssr_bridge import gate_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="explicit synthetic case JSON")
    parser.add_argument("--output", type=Path, help="optional new local report file")
    parser.add_argument("--ssr-gate-input", type=Path,
                        help="optional new local annotation JSON for an existing operator-owned SSR evidence gate")
    args = parser.parse_args()
    destinations = [p.resolve() for p in (args.output, args.ssr_gate_input) if p is not None]
    if args.case.resolve() in destinations or len(set(destinations)) != len(destinations):
        parser.error("input/report/gate paths must be distinct")
    if any(p.exists() for p in destinations):
        parser.error("output already exists; choose a new path")
    try:
        case = json.loads(args.case.read_text(encoding="utf-8"))
        result = execute(case)
        outputs = [(args.output, result)]
        if args.ssr_gate_input:
            if not case["permissions"]["inspect_fixture"]:
                parser.error("fixture inspection denied; no gate input exported")
            outputs.append((args.ssr_gate_input, gate_input(case)))
        for path, value in outputs:
            if path is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("x", encoding="utf-8") as fp:
                    fp.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
