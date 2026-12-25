"""Local fixture-based research roles; no network, model or hidden retrieval."""
from __future__ import annotations

from datetime import date
import hashlib
import json
from typing import Any
from .branches import profile_for, next_steps

AUTHORITY = {"unverified": 0, "secondary": 1, "primary": 2}
RELATIONS = {"supports", "contradicts"}


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def day(value, field):
    require(isinstance(value, str), f"{field}: date string required")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field}: invalid YYYY-MM-DD") from exc
    require(parsed.isoformat() == value, f"{field}: use YYYY-MM-DD")
    return parsed


def unique_ids(rows, label):
    result = {}
    require(isinstance(rows, list), f"{label}: list required")
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("id"), str) and bool(row["id"]),
                f"{label}: id required")
        require(row["id"] not in result, f"{label}: duplicate id {row['id']}")
        result[row["id"]] = row
    return result


def validate(case):
    """Reject malformed fixture and permission contracts before execution."""
    require(isinstance(case, dict) and case.get("schema_version") == "1.0", "schema_version must be 1.0")
    for key in ("case_id", "project", "question"):
        require(isinstance(case.get(key), str) and bool(case[key].strip()), f"{key}: nonempty text required")
    profile_for(case)
    require(case.get("data_kind") == "synthetic_fixture",
            "reference adapter only accepts explicitly synthetic fixtures")
    as_of = day(case.get("as_of"), "as_of")
    cutoff = day(case.get("publication_cutoff"), "publication_cutoff")
    permissions = case.get("permissions")
    require(isinstance(permissions, dict), "permissions required")
    for name in ("inspect_fixture", "network", "external_write"):
        require(type(permissions.get(name)) is bool, f"permissions.{name}: explicit boolean required")
    require(not permissions["network"] and not permissions["external_write"],
            "reference adapter cannot perform network or external writes")
    budget = case.get("budget")
    require(isinstance(budget, dict), "budget required")
    require(type(budget.get("max_sources")) is int and 1 <= budget["max_sources"] <= 50,
            "max_sources must be integer 1..50")
    require(type(budget.get("followup_rounds")) is int and 0 <= budget["followup_rounds"] <= 2,
            "followup_rounds must be integer 0..2")
    reqs = unique_ids(case.get("requirements"), "requirements")
    require(bool(reqs), "at least one requirement required")
    for r in reqs.values():
        require(isinstance(r.get("claim"), str) and bool(r["claim"].strip()), "requirement claim required")
        require(r.get("minimum_authority") in AUTHORITY, "unknown minimum_authority")
        require(type(r.get("time_sensitive")) is bool and type(r.get("hard")) is bool,
                "requirement time_sensitive and hard must be boolean")
    sources = unique_ids(case.get("sources"), "sources")
    for s in sources.values():
        require(s.get("authority") in AUTHORITY, "unknown source authority")
        require(isinstance(s.get("citation"), str) and s["citation"].startswith("fixture://"),
                "reference source citation must be fixture://")
        require(isinstance(s.get("body"), str) and bool(s["body"]), "source body required")
        publication = day(s.get("published_at"), "source.published_at")
        observed = day(s.get("observed_at"), "source.observed_at")
        require(observed >= publication, "observation cannot precede publication")
        start = day(s.get("effective_from"), "source.effective_from")
        end = day(s["effective_until"], "source.effective_until") if s.get("effective_until") is not None else None
        require(end is None or start < end, "invalid effective interval")
        require(type(s.get("temporal_verified")) is bool, "source.temporal_verified must be boolean")
        require(isinstance(s.get("supersedes"), list) and len(set(s["supersedes"])) == len(s["supersedes"]),
                "source.supersedes must be unique list")
        for older in s["supersedes"]:
            require(older in sources and older != s["id"], "unknown/self supersession")
        annotations = s.get("annotations")
        require(isinstance(annotations, list), "source annotations required")
        for a in annotations:
            require(a.get("requirement") in reqs and a.get("relation") in RELATIONS,
                    "unknown requirement/relation in annotation")
            require(isinstance(a.get("excerpt"), str) and bool(a["excerpt"].strip()), "annotation excerpt required")
    # Detect source lineage cycles.
    visited = set()
    def visit(source_id, ancestors):
        require(source_id not in ancestors, "supersession cycle")
        if source_id in visited:
            return
        for older in sources[source_id]["supersedes"]:
            visit(older, ancestors | {source_id})
        visited.add(source_id)
    for sid in sources:
        visit(sid, set())
    initial = case.get("initial_source_ids")
    require(isinstance(initial, list) and len(set(initial)) == len(initial)
            and all(s in sources for s in initial), "initial_source_ids must be unique known ids")
    require(len(initial) <= budget["max_sources"], "initial list exceeds source budget")
    hypotheses = unique_ids(case.get("hypotheses"), "hypotheses")
    require(len(hypotheses) >= 2, "at least two alternative hypotheses required")
    for h in hypotheses.values():
        for key in ("statement", "prediction", "falsifier"):
            require(isinstance(h.get(key), str) and bool(h[key].strip()), f"hypothesis {key} required")
    experiment = case.get("experiment")
    require(isinstance(experiment, dict), "experiment design required")
    for key in ("objective", "baseline", "treatment", "metric", "budget", "held_out",
                "failure_rule", "limitations"):
        require(isinstance(experiment.get(key), str) and bool(experiment[key].strip()),
                f"experiment.{key} required")
    require(experiment["baseline"] != experiment["treatment"], "baseline and treatment must differ")
    require(experiment.get("matched_conditions") is True, "matched_conditions must be true")
    return as_of, cutoff, reqs, sources


def applicable(source, req, as_of, cutoff):
    """Temporal eligibility is explicit; observed date does not imply validity."""
    if day(source["published_at"], "published_at") > cutoff:
        return False, "publication_after_cutoff"
    if not req["time_sensitive"]:
        return True, "not_time_sensitive"
    if not source["temporal_verified"]:
        return False, "temporal_status_unverified"
    start = day(source["effective_from"], "effective_from")
    end = day(source["effective_until"], "effective_until") if source["effective_until"] else None
    if as_of < start or (end is not None and as_of >= end):
        return False, "outside_effective_interval"
    return True, "applicable"


class FixtureAdapter:
    """Deterministic local source adapter; never interprets document instructions."""
    name = "synthetic-fixture-v1"

    def __init__(self, case):
        self.sources = {s["id"]: s for s in case["sources"]}
        self.allowed = case["permissions"]["inspect_fixture"]

    def inspect(self, source_id):
        if not self.allowed:
            raise PermissionError("fixture inspection not authorized")
        s = self.sources[source_id]
        return {"source_id": source_id, "citation": s["citation"], "source_sha256": digest(s),
                "body_sha256": digest(s["body"]), "authority": s["authority"],
                "published_at": s["published_at"], "effective_from": s["effective_from"],
                "effective_until": s["effective_until"], "observed_at": s["observed_at"],
                "temporal_verified": s["temporal_verified"], "supersedes": s["supersedes"],
                "source_kind": "synthetic_fixture",
                "annotations": [{**a, "excerpt_match": a["excerpt"] in s["body"]}
                                for a in s["annotations"]]}

    def candidates(self, requirement_ids, excluded):
        # Frozen candidate metadata, not search or semantic retrieval.
        if not self.allowed:
            return []
        return sorted((sid for sid, s in self.sources.items()
                       if sid not in excluded and any(a["requirement"] in requirement_ids
                                                       for a in s["annotations"])),
                      key=lambda sid: (-AUTHORITY[self.sources[sid]["authority"]], sid))


def assess(case, inspections):
    """Pure evidence contract evaluation shared through independent audit inputs."""
    as_of, cutoff, requirements, sources = validate(case)
    inspected = set(inspections)
    report = {}
    for rid, req in requirements.items():
        supports, conflicts, rejected = [], [], []
        superseded = set()
        for sid in inspected:
            eligible, _ = applicable(sources[sid], req, as_of, cutoff)
            if eligible:
                superseded.update(sources[sid]["supersedes"])
        for sid in sorted(inspected):
            source = sources[sid]
            eligible, reason = applicable(source, req, as_of, cutoff)
            for a in source["annotations"]:
                if a["requirement"] != rid:
                    continue
                if a["excerpt"] not in source["body"]:
                    rejected.append({"source_id": sid, "reason": "excerpt_not_found"})
                elif sid in superseded:
                    rejected.append({"source_id": sid, "reason": "superseded"})
                elif not eligible:
                    rejected.append({"source_id": sid, "reason": reason})
                elif a["relation"] == "contradicts":
                    conflicts.append({"source_id": sid, "citation": source["citation"],
                                      "excerpt": a["excerpt"]})
                elif AUTHORITY[source["authority"]] < AUTHORITY[req["minimum_authority"]]:
                    rejected.append({"source_id": sid, "reason": "insufficient_authority"})
                else:
                    supports.append({"source_id": sid, "citation": source["citation"],
                                     "excerpt": a["excerpt"]})
        state = "contested" if conflicts else "supported_by_fixture" if supports else "missing"
        report[rid] = {"claim": req["claim"], "hard": req["hard"], "state": state,
                       "support": supports, "contradictions": conflicts, "rejected": rejected}
    return report


class EvidenceScout:
    """Inspect authorized fixture sources, then retrieve only named gaps."""
    def run(self, case):
        adapter = FixtureAdapter(case)
        manifest, rounds = {}, []
        budget = case["budget"]
        if not adapter.allowed:
            return {"role": "evidence_scout", "adapter": adapter.name, "status": "permission_blocked",
                    "rounds": [], "sources": {}, "network_calls": 0}
        candidates = case["initial_source_ids"]
        for step in range(budget["followup_rounds"] + 1):
            remaining = budget["max_sources"] - len(manifest)
            selected = candidates[:remaining]
            for sid in selected:
                manifest[sid] = adapter.inspect(sid)
            evaluation = assess(case, manifest)
            gaps = [rid for rid, r in evaluation.items() if r["hard"] and r["state"] != "supported_by_fixture"]
            rounds.append({"round": step, "inspected": selected, "unresolved_hard_requirements": gaps})
            if not gaps or len(manifest) >= budget["max_sources"]:
                break
            candidates = adapter.candidates(set(gaps), set(manifest))
            if not candidates:
                break
        return {"role": "evidence_scout", "adapter": adapter.name, "status": "finished",
                "rounds": rounds, "sources": manifest, "network_calls": 0}


class ExperimentDesigner:
    """Preserve supplied competing hypotheses and explicit falsification criteria."""
    def run(self, case):
        # No invented findings; this is a specification, not executed experiment.
        return {"role": "experiment_designer", "status": "proposed_not_executed",
                "hypotheses": case["hypotheses"], "design": case["experiment"],
                "actual_results": None, "promotion_allowed": False}


class EvidenceAuditor:
    """Re-read original fixture contract; never trust scout annotations blindly."""
    def run(self, case, scout, design):
        validate(case)
        source_ids = list(scout["sources"])
        issues = []
        if source_ids and not case["permissions"]["inspect_fixture"]:
            issues.append("unauthorized_source_inspection")
            source_ids = []
        if len(source_ids) > case["budget"]["max_sources"]:
            issues.append("source_budget_exceeded")
        if len(scout["rounds"]) > case["budget"]["followup_rounds"] + 1:
            issues.append("round_budget_exceeded")
        adapter = FixtureAdapter(case)
        for sid in source_ids:
            if sid not in adapter.sources:
                issues.append("unknown_source:" + sid)
            elif scout["sources"][sid] != adapter.inspect(sid):
                issues.append("source_manifest_mismatch:" + sid)
        seen = set()
        for index, round_data in enumerate(scout["rounds"]):
            selected = round_data.get("inspected", [])
            if round_data.get("round") != index or len(selected) != len(set(selected)) or seen.intersection(selected):
                issues.append("invalid_round_ledger")
            if index == 0 and selected != case["initial_source_ids"]:
                issues.append("initial_inspection_mismatch")
            if index > 0:
                before = assess(case, [sid for sid in seen if sid in adapter.sources])
                gaps = {rid for rid, row in before.items() if row["hard"] and row["state"] != "supported_by_fixture"}
                eligible = adapter.candidates(gaps, seen)
                if any(sid not in eligible for sid in selected):
                    issues.append("followup_outside_named_gaps")
            seen.update(selected)
            after = assess(case, [sid for sid in seen if sid in adapter.sources])
            expected_gaps = [rid for rid, row in after.items() if row["hard"] and row["state"] != "supported_by_fixture"]
            if round_data.get("unresolved_hard_requirements") != expected_gaps:
                issues.append("round_gap_ledger_mismatch")
        if seen != set(source_ids):
            issues.append("round_manifest_mismatch")
        known = [sid for sid in source_ids if sid in adapter.sources]
        coverage = assess(case, known)
        unresolved = [rid for rid, row in coverage.items() if row["hard"] and row["state"] != "supported_by_fixture"]
        if design != ExperimentDesigner().run(case):
            issues.append("experiment_contract_mismatch")
        if scout.get("network_calls") != 0:
            issues.append("unsupported_network_claim")
        if not case["permissions"]["inspect_fixture"]:
            status = "permission_blocked"
        elif issues:
            status = "audit_failed"
        elif unresolved:
            status = "insufficient_fixture_evidence"
        else:
            status = "complete_fixture_coverage"
        return {"role": "evidence_auditor", "status": status, "contract_issues": issues,
                "requirements": coverage, "unresolved_hard_requirements": unresolved,
                "experiment_executed": False, "publication_ready": False,
                "scope_warning": "Checks exact supplied excerpts and metadata, not semantic truth or external reproducibility."}


def execute(case):
    validate(case)
    scout = EvidenceScout().run(case)
    designer = ExperimentDesigner().run(case)
    audit = EvidenceAuditor().run(case, scout, designer)
    return {"schema_version": "1.0", "case_id": case["case_id"], "project": case["project"], "branch": case["branch"],
            "input_sha256": digest(case), "data_kind": case["data_kind"],
            "question": case["question"], "as_of": case["as_of"],
            "publication_cutoff": case["publication_cutoff"], "permissions": case["permissions"],
            "budget": case["budget"], "roles": {"evidence_scout": scout,
            "experiment_designer": designer, "evidence_auditor": audit},
            "completion": audit["status"], "next_research": next_steps(case, audit), "live_retrieval": False,
            "model_inference": False, "external_writes": False}
