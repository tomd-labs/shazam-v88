"""Optional explicit local state; exclusive-create files, no scheduler."""
from pathlib import Path
import json

from .workflow import digest


def compare_previous(report, previous):
    if previous.get("schema_version") != "1.0" or previous.get("branch") != report["branch"]:
        raise ValueError("previous report must be schema 1.0 from the same branch")
    if previous.get("case_id") != report["case_id"]:
        raise ValueError("previous report must refer to the same case_id")
    before = previous["roles"]["evidence_auditor"]["requirements"]
    after = report["roles"]["evidence_auditor"]["requirements"]
    return {"previous_report_sha256": digest(previous),
            "requirement_transitions": {rid: {"before": before.get(rid, {}).get("state", "new"),
                                            "after": row["state"]} for rid, row in after.items()},
            "removed_requirements": sorted(set(before) - set(after))}


def archive(report, state_dir):
    """Write one immutable-by-convention local report; never replace an existing file."""
    path = Path(state_dir)
    path.mkdir(parents=True, exist_ok=True)
    target = path / (digest(report) + ".json")
    content = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    try:
        with target.open("x", encoding="utf-8") as fp:
            fp.write(content)
    except FileExistsError:
        if target.read_text(encoding="utf-8") != content:
            raise ValueError("state path already exists with different content")
    return target
