"""Export a fixture-only annotation contract for an existing operator-owned SSR gate.

This module does not execute an external gate or grant permissions.
"""
from __future__ import annotations

from .workflow import AUTHORITY, execute


def gate_input(case):
    report = execute(case)
    scout = report["roles"]["evidence_scout"]
    reqs = [r for r in case["requirements"] if r["hard"]]
    req_by_id = {r["id"]: r for r in reqs}
    inspected = list(scout["sources"].values())
    evidence = []
    for s in inspected:
        exact = [a for a in s["annotations"] if a["excerpt_match"] and a["requirement"] in req_by_id]
        evidence.append({"id": s["source_id"], "citation": s["citation"],
                         "inspected": True, "primary": s["authority"] == "primary",
                         "supports": sorted({a["requirement"] for a in exact if a["relation"] == "supports" and AUTHORITY[s["authority"]] >= AUTHORITY[req_by_id[a["requirement"]]["minimum_authority"]]}),
                         "conflicts": sorted({a["requirement"] for a in exact if a["relation"] == "contradicts"}),
                         "published_at": s["published_at"], "effective_from": s["effective_from"],
                         "effective_until": s["effective_until"], "retrieved_at": s["observed_at"],
                         "temporal_verified": s["temporal_verified"],
                         "supersedes": [sid for sid in s["supersedes"] if sid in scout["sources"]]})
    # Only currently eligible publication cutoff records enter a gate that does not
    # itself accept a separate publication cutoff. The original report keeps rejects.
    evidence = [s for s in evidence if s["published_at"] <= case["publication_cutoff"]]
    kept = {s["id"] for s in evidence}
    for s in evidence:
        s["supersedes"] = [sid for sid in s["supersedes"] if sid in kept]
    return {"as_of": case["as_of"], "requirements": [r["id"] for r in reqs],
            "time_sensitive": [r["id"] for r in reqs if r["time_sensitive"]],
            "primary_required": [r["id"] for r in reqs if r["minimum_authority"] == "primary"],
            "round": len(scout["rounds"]) - 1 if scout["rounds"] else 0,
            "evidence": evidence}
