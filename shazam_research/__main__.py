"""Run a deterministic SHAZAM V88 fixture."""
import argparse
import json
from pathlib import Path
from .workflow import execute
from .state import archive, compare_previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="explicit synthetic case JSON")
    parser.add_argument("--output", type=Path, help="optional local output path")
    parser.add_argument("--state-dir", type=Path, help="optional local non-overwriting report archive")
    parser.add_argument("--revisit", type=Path, help="compare to an earlier local report of the same case")
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8"))
        result = execute(case)
        if args.revisit:
            previous = json.loads(args.revisit.read_text(encoding="utf-8"))
            result["revisit"] = compare_previous(result, previous)
        if args.state_dir:
            archive(result, args.state_dir)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        if args.output.resolve() in {path.resolve() for path in (args.case, args.revisit) if path is not None}:
            parser.error("output must not overwrite input case")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        try:
            with args.output.open("x", encoding="utf-8") as fp:
                fp.write(text)
        except FileExistsError:
            parser.error("output already exists; choose a new path")
    print(text, end="")


if __name__ == "__main__":
    main()
