import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from shazam_research.mcp_server import Server, MAX_LINE
from shazam_research.ssr_bridge import gate_input

ROOT = Path(__file__).parent.parent
CASE = json.loads((ROOT / "examples/beyond71-case.json").read_text())


def rpc(method, rid=None, params=None):
    result = {"jsonrpc": "2.0", "method": method}
    if rid is not None:
        result["id"] = rid
    if params is not None:
        result["params"] = params
    return result


def ready():
    server = Server()
    server.handle(rpc("initialize", 1, {"protocolVersion": "2025-11-25"}))
    server.handle(rpc("notifications/initialized"))
    return server


class ConnectorTests(unittest.TestCase):
    def test_handshake_protocol_negotiation_and_tool_annotations(self):
        server = Server()
        self.assertEqual(server.handle(rpc("tools/list", 1))["error"]["code"], -32000)
        result = server.handle(rpc("initialize", 2, {"protocolVersion": "2025-06-18"}))
        self.assertEqual(result["result"]["protocolVersion"], "2025-06-18")
        self.assertIsNone(server.handle(rpc("notifications/initialized")))
        tools = server.handle(rpc("tools/list", 3))["result"]["tools"]
        self.assertEqual(len(tools), 3)
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in tools))
        self.assertTrue(all(not t["annotations"]["openWorldHint"] for t in tools))
        self.assertEqual(server.handle(rpc("ping", 4))["result"], {})

    def test_real_stdio_process_and_exact_fixture_report(self):
        messages = [
            rpc("initialize", 1, {"protocolVersion": "2025-11-25"}),
            rpc("notifications/initialized"),
            rpc("tools/list", 2),
            rpc("tools/call", 3, {"name": "run_research_fixture", "arguments": {"case": CASE}}),
            rpc("tools/call", 4, {"name": "list_research_branches", "arguments": {}}),
        ]
        process = subprocess.run([sys.executable, "-m", "shazam_research.mcp_server"],
                                 cwd=ROOT, input="".join(json.dumps(m) + "\n" for m in messages),
                                 text=True, capture_output=True, check=True, timeout=10)
        results = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([r["id"] for r in results], [1,2,3,4])
        self.assertEqual(process.stderr, "")
        value = results[2]["result"]
        self.assertFalse(value["isError"])
        expected = json.loads((ROOT / "examples/beyond71-report.json").read_text())
        self.assertEqual(value["structuredContent"], expected)
        self.assertEqual(json.loads(value["content"][0]["text"]), expected)
        self.assertTrue(results[3]["result"]["structuredContent"]["custom_profiles"])

    def test_plan_research_accepts_question_without_inventing_evidence(self):
        server = ready()
        value = server.handle(rpc("tools/call",5,{"name":"plan_research",
            "arguments":{"question":"Does a different baseline help?","branch":"beyond71"}}))["result"]
        self.assertFalse(value["isError"])
        plan=value["structuredContent"]
        self.assertEqual(plan["status"],"unpopulated_plan_not_evidence")
        self.assertEqual(plan["evidence"],[])
        self.assertIsNone(plan["actual_results"])
        self.assertFalse(plan["live_retrieval"] or plan["model_inference"])
        self.assertIn("beyond71",plan["branch"])
        other=server.handle(rpc("tools/call",6,{"name":"plan_research",
            "arguments":{"question":"How could networks adapt?","branch":"new_domain",
            "branch_profile":{"name":"New","focus":"Fictional networks","backlog":["Test matched"] ,
            "cross_domain_questions":["Could another domain help?"]}}}))["result"]
        self.assertFalse(other["isError"])

    def test_rejects_network_paths_and_invalid_requests(self):
        server = ready()
        for args in ({"path":"/tmp/example.json"}, {"case": {**CASE,"permissions":{
                     "inspect_fixture":True,"network":True,"external_write":False}}},
                     {"case": {**CASE,"sources":[{}]*51}}):
            out = server.handle(rpc("tools/call", 2, {"name":"run_research_fixture","arguments":args}))
            self.assertTrue(out["result"]["isError"])
        self.assertEqual(server.handle(rpc("tools/call",3,{"name":[]}))["error"]["code"],-32602)
        self.assertEqual(server.handle(rpc("unknown",4))["error"]["code"],-32601)

    def test_stdio_oversize_and_malformed_messages_do_not_crash(self):
        messages = "{" + "x" * MAX_LINE + "\n" + "{oops}\n" + '{"jsonrpc":"2.0","id":NaN,"method":"ping"}\n' + json.dumps(rpc("ping",7))+"\n"
        process = subprocess.run([sys.executable, "-m", "shazam_research.mcp_server"],
                                 cwd=ROOT,input=messages,text=True,capture_output=True,check=True,timeout=10)
        results = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([x["error"]["code"] for x in results[:3]],[-32600,-32700,-32700])
        self.assertEqual(results[-1]["id"],7)

    def test_skill_wrapper_and_gate_export(self):
        with tempfile.TemporaryDirectory() as temp:
            output, gate = Path(temp)/"report.json", Path(temp)/"gate.json"
            cmd = [sys.executable,str(ROOT/"scripts/run_skill.py"),str(ROOT/"examples/beyond71-case.json"),
                   "--output",str(output),"--ssr-gate-input",str(gate)]
            subprocess.run(cmd,cwd=temp,capture_output=True,text=True,check=True)
            self.assertEqual(output.read_bytes(),(ROOT/"examples/beyond71-report.json").read_bytes())
            self.assertEqual(json.loads(gate.read_text()),gate_input(CASE))
            self.assertEqual(json.loads(gate.read_text())["round"],1)
            self.assertNotEqual(subprocess.run(cmd,cwd=temp,capture_output=True).returncode,0)

    def test_bridge_only_exports_inspected_eligible_publication_records(self):
        x = {**CASE,"publication_cutoff":"2026-06-01"}
        g = gate_input(x)
        self.assertNotIn("control-current",{s["id"] for s in g["evidence"]})
        self.assertTrue(all(s["citation"].startswith("fixture://") for s in g["evidence"]))


if __name__ == "__main__":
    unittest.main()
