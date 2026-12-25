from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from shazam_research.workflow import EvidenceAuditor, execute, validate
from shazam_research.state import archive, compare_previous

ROOT = Path(__file__).parent.parent


def case(name="beyond71"):
    return json.loads((ROOT / "examples" / f"{name}-case.json").read_text())


def audit(result):
    return result["roles"]["evidence_auditor"]


class WorkflowTests(unittest.TestCase):
    def test_samples_match_actual_reports(self):
        for name, status in (("beyond71", "complete_fixture_coverage"),
                             ("evolution-performance", "insufficient_fixture_evidence"),
                             ("macro-management", "insufficient_fixture_evidence")):
            r = execute(case(name))
            self.assertEqual(r, json.loads((ROOT / "examples" / f"{name}-report.json").read_text()))
            self.assertEqual(r["completion"], status)
            self.assertFalse(r["live_retrieval"] or r["model_inference"] or r["external_writes"])
            self.assertFalse(audit(r)["publication_ready"])
            self.assertIsNone(r["roles"]["experiment_designer"]["actual_results"])

    def test_followup_targets_missing_requirement(self):
        result = execute(case())
        rounds = result["roles"]["evidence_scout"]["rounds"]
        self.assertEqual(len(rounds), 2)
        self.assertEqual(rounds[0]["unresolved_hard_requirements"], ["negative_control"])
        self.assertEqual(rounds[1]["inspected"], ["control-current"])
        self.assertEqual(audit(result)["requirements"]["negative_control"]["support"][0]["source_id"], "control-current")

    def test_retains_contradiction(self):
        r = audit(execute(case("macro-management")))["requirements"]["throughput_gain"]
        self.assertEqual(r["state"], "contested")
        self.assertEqual(len(r["support"]), 1)
        self.assertEqual(len(r["contradictions"]), 1)

    def test_authority_and_temporal_checks(self):
        r = audit(execute(case("evolution-performance")))["requirements"]["heldout_validation"]
        self.assertEqual(r["state"], "missing")
        self.assertEqual({x["reason"] for x in r["rejected"]},
                         {"insufficient_authority", "temporal_status_unverified"})

    def test_cutoff_and_expired_material(self):
        x = case()
        x["publication_cutoff"] = "2026-06-01"
        r = audit(execute(x))["requirements"]["negative_control"]
        self.assertEqual(r["state"], "missing")
        self.assertIn("publication_after_cutoff", {a["reason"] for a in r["rejected"]})
        self.assertIn("outside_effective_interval", {a["reason"] for a in r["rejected"]})

    def test_missing_excerpt_not_support(self):
        x = case()
        x["sources"][0]["annotations"][0]["excerpt"] = "Not in supplied source."
        r = audit(execute(x))["requirements"]["paired_design"]
        self.assertEqual(r["state"], "missing")
        self.assertEqual(r["rejected"][0]["reason"], "excerpt_not_found")

    def test_permission_gate(self):
        x = case()
        x["permissions"]["inspect_fixture"] = False
        r = execute(x)
        self.assertEqual(r["completion"], "permission_blocked")
        self.assertEqual(r["roles"]["evidence_scout"]["sources"], {})
        x["permissions"]["network"] = True
        with self.assertRaises(ValueError):
            execute(x)

    def test_no_followup_when_budget_exhausted(self):
        x = case()
        x["budget"]["max_sources"] = 2
        r = execute(x)
        self.assertEqual(len(r["roles"]["evidence_scout"]["rounds"]), 1)
        self.assertEqual(r["completion"], "insufficient_fixture_evidence")

    def test_auditor_rejects_forged_manifest_and_round(self):
        x = case()
        r = execute(x)
        scout = deepcopy(r["roles"]["evidence_scout"])
        scout["sources"]["design"]["source_sha256"] = "0" * 64
        scout["rounds"][1]["inspected"] = ["design"]
        res = EvidenceAuditor().run(x, scout, r["roles"]["experiment_designer"])
        self.assertEqual(res["status"], "audit_failed")
        self.assertIn("source_manifest_mismatch:design", res["contract_issues"])
        self.assertIn("invalid_round_ledger", res["contract_issues"])

    def test_invalid_lineage_and_hypothesis_contract(self):
        x = case()
        x["sources"][0]["supersedes"] = ["control-current"]
        x["sources"][2]["supersedes"] = ["design"]
        with self.assertRaises(ValueError):
            validate(x)
        x = case()
        x["hypotheses"] = x["hypotheses"][:1]
        with self.assertRaises(ValueError):
            validate(x)

    def test_state_idempotency_and_explicit_revisit(self):
        x = case()
        before = execute({**x, "budget": {"max_sources": 2, "followup_rounds": 0}})
        after = execute(x)
        transition = compare_previous(after, before)["requirement_transitions"]["negative_control"]
        self.assertEqual(transition, {"before": "missing", "after": "supported_by_fixture"})
        with tempfile.TemporaryDirectory() as temp:
            first = archive(before, temp)
            self.assertEqual(archive(before, temp), first)
            second = archive(after, temp)
            self.assertNotEqual(first, second)
            self.assertEqual(len(list(Path(temp).glob("*.json"))), 2)
            self.assertEqual(json.loads(first.read_text()), before)

    def test_cli_reproduces_example_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "report.json"
            cmd = [sys.executable, "-m", "shazam_research",
                   str(ROOT / "examples/beyond71-case.json"), "--output", str(output)]
            a = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertEqual(a.stdout, output.read_text())
            self.assertEqual(output.read_bytes(), (ROOT / "examples/beyond71-report.json").read_bytes())
            b = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(b.returncode, 0)
            self.assertIn("already exists", b.stderr)

    def test_custom_branch_profile_extends_domain_registry(self):
        x = case()
        x["branch"] = "supply_networks"
        x["branch_profile"] = {"name": "Supply networks", "focus": "Fictional network behavior",
                               "backlog": ["Compare matched rules"],
                               "cross_domain_questions": ["Can learning baselines transfer across domains?"]}
        result = execute(x)
        queue = result["next_research"]
        self.assertEqual(queue["branch"], "supply_networks")
        self.assertEqual(queue["profile"]["name"], "Supply networks")
        self.assertTrue(any(p["kind"] == "cross_domain_question" for p in queue["proposals"]))
        del x["branch_profile"]
        with self.assertRaises(ValueError):
            execute(x)

    def test_branch_queue_is_bounded_and_proposed_only(self):
        r = execute(case("macro-management"))["next_research"]
        self.assertEqual(r["branch"], "macro_management")
        self.assertFalse(r["scheduled"] or r["automatic_external_write"])
        self.assertTrue(any(s["requirement"] == "throughput_gain" for s in r["proposals"]))


if __name__ == "__main__":
    unittest.main()
