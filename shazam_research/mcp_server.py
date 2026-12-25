"""Small read-only MCP stdio server for the 2025-11-25 handshake protocol."""
from __future__ import annotations

import json
import sys

from .branches import BRANCHES, profile_for
from .workflow import execute

SUPPORTED = ("2025-11-25", "2025-06-18")
MAX_LINE = 262144
MAX_SOURCES = 50
MAX_REQUIREMENTS = 50
MAX_ANNOTATIONS = 300
INFO = {"name": "shazam-v88", "version": "0.1.0"}
ANNOTATIONS = {"readOnlyHint": True, "destructiveHint": False,
               "idempotentHint": True, "openWorldHint": False}
TOOLS = [
    {"name": "plan_research", "title": "Open a SHAZAM V88 research question",
     "description": "Return a generic, unpopulated research planning scaffold for an inline question. No evidence or model inference.",
     "inputSchema": {"type": "object", "properties": {
         "question": {"type": "string", "minLength": 1, "maxLength": 4000},
         "branch": {"type": "string"},
         "branch_profile": {"type": "object"}},
         "required": ["question"], "additionalProperties": False},
     "annotations": ANNOTATIONS},
    {"name": "run_research_fixture", "title": "Run SHAZAM V88 research fixture",
     "description": "Execute an explicitly synthetic inline case. No search, live model, file access or external write.",
     "inputSchema": {"type": "object", "properties": {"case": {"type": "object"}},
                     "required": ["case"], "additionalProperties": False},
     "annotations": ANNOTATIONS},
    {"name": "list_research_branches", "title": "List starter research branches",
     "description": "Return starter branch profiles; additional local case profiles are supported.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
     "annotations": ANNOTATIONS},
]


def response(request_id, result):
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def tool_result(value, failed=False):
    return {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, separators=(",", ":"))}],
            "structuredContent": value, "isError": failed}


def check_bounds(case):
    if not isinstance(case, dict):
        raise ValueError("case must be an object")
    for name, maximum in (("sources", MAX_SOURCES), ("requirements", MAX_REQUIREMENTS),
                          ("hypotheses", 20)):
        rows = case.get(name)
        if not isinstance(rows, list) or len(rows) > maximum:
            raise ValueError(f"{name} must be a list of at most {maximum} items")
    annotations = []
    for source in case["sources"]:
        if not isinstance(source, dict) or not isinstance(source.get("annotations"), list):
            raise ValueError("source annotations must be a list")
        annotations.extend(source["annotations"])
    if len(annotations) > MAX_ANNOTATIONS:
        raise ValueError("too many annotations")
    # Limit nesting and node count, even for unknown extra fields.
    stack, count = [(case, 0)], 0
    while stack:
        obj, depth = stack.pop()
        count += 1
        if depth > 24 or count > 20000:
            raise ValueError("case exceeds structural limits")
        if isinstance(obj, dict):
            stack.extend((x, depth + 1) for x in obj.values())
        elif isinstance(obj, list):
            stack.extend((x, depth + 1) for x in obj)



def plan_research(arguments):
    """A deterministic planning template, not generated domain reasoning."""
    if not set(arguments) <= {"question", "branch", "branch_profile"}:
        raise ValueError("unknown research plan argument")
    question = arguments.get("question")
    if not isinstance(question, str) or not question.strip() or len(question) > 4000:
        raise ValueError("question must be 1–4000 characters")
    branch = arguments.get("branch")
    profile = None
    if branch is not None:
        profile = profile_for(arguments)
    elif "branch_profile" in arguments:
        raise ValueError("custom profile requires a branch slug")
    return {
        "status": "unpopulated_plan_not_evidence",
        "question": question, "branch": branch, "profile": profile,
        "requirements_to_define": [
            "Name the exact claim or outcome, hard requirements, and scope.",
            "Choose as-of date, publication cutoff, source authority and freshness requirements.",
            "Specify authorized evidence sources, inspection constraints and bounded effort."
        ],
        "competing_hypotheses_to_define": [
            "Specify a plausible primary hypothesis, predicted observable outcome and falsifier.",
            "Specify a meaningful alternative explanation or null result and its distinct prediction."
        ],
        "experiment_to_define": {
            "baseline": None, "treatment": None, "objective": None, "metric": None,
            "matched_conditions": None, "held_out": None, "failure_rule": None
        },
        "evidence": [], "actual_results": None,
        "next_steps": [
            "Use the host's separately authorized research capabilities to inspect real evidence, if available.",
            "Preserve source provenance, date applicability, contradictory findings and unknowns.",
            "For a fictional experiment, populate the synthetic fixture schema and call run_research_fixture."
        ],
        "scope_warning": "This is a static research scaffold, not question-specific analysis or a valid completed case. Never label real evidence synthetic.",
        "live_retrieval": False, "model_inference": False, "publication_ready": False
    }


class Server:
    def __init__(self):
        self.initialized = False
        self.negotiated = None

    def handle(self, message):
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
            return error(None, -32600, "Invalid Request")
        method = message["method"]
        notification = "id" not in message
        rid = message.get("id")
        if not notification and (type(rid) not in (int, str)):
            return error(None, -32600, "Invalid request id")
        params = message.get("params", {})
        if not isinstance(params, dict):
            return None if notification else error(rid, -32602, "Invalid params")
        if notification:
            if method == "notifications/initialized" and self.negotiated is not None:
                self.initialized = True
            # No response to notifications; no external action.
            return None
        if method == "initialize":
            if self.negotiated is not None:
                return error(rid, -32600, "Already initialized")
            requested = params.get("protocolVersion")
            if not isinstance(requested, str):
                return error(rid, -32602, "protocolVersion required")
            self.negotiated = requested if requested in SUPPORTED else SUPPORTED[0]
            return response(rid, {"protocolVersion": self.negotiated,
                                 "capabilities": {"tools": {"listChanged": False}},
                                 "serverInfo": INFO,
                                 "instructions": "Synthetic inline research fixtures only. No live retrieval, model inference, external writes or file access."})
        if method == "ping":
            return response(rid, {})
        if not self.initialized:
            return error(rid, -32000, "Complete initialize and notifications/initialized first")
        if method == "tools/list":
            if params.get("cursor") is not None:
                return error(rid, -32602, "No pagination cursor")
            return response(rid, {"tools": TOOLS})
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {})
            if not isinstance(name, str) or name not in {t["name"] for t in TOOLS}:
                return error(rid, -32602, "Unknown tool")
            if not isinstance(arguments, dict):
                return error(rid, -32602, "arguments must be an object")
            try:
                if name == "plan_research":
                    result = plan_research(arguments)
                elif name == "list_research_branches":
                    if arguments:
                        raise ValueError("list_research_branches takes no arguments")
                    result = {"starter_branches": BRANCHES, "custom_profiles": True}
                else:
                    if set(arguments) != {"case"}:
                        raise ValueError("run_research_fixture requires exactly one case object")
                    case = arguments["case"]
                    check_bounds(case)
                    result = execute(case)
                return response(rid, tool_result(result))
            except (ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
                return response(rid, tool_result({"error": str(exc)}, True))
        return error(rid, -32601, "Method not found")


def reject_constant(value):
    raise ValueError("Non-JSON numeric constant: " + value)


def main():
    server = Server()
    # Binary streams give a real byte bound, rather than a Unicode character count.
    source, destination = sys.stdin.buffer, sys.stdout.buffer
    while True:
        line = source.readline(MAX_LINE + 1)
        if not line:
            break
        if len(line) > MAX_LINE:
            while line and not line.endswith(b"\n"):
                line = source.readline(MAX_LINE + 1)
            result = error(None, -32600, "Message exceeds 262144 bytes")
        else:
            try:
                result = server.handle(json.loads(line, parse_constant=reject_constant))
            except (ValueError, UnicodeError, RecursionError):
                result = error(None, -32700, "Parse error")
        if result is not None:
            destination.write((json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
            destination.flush()


if __name__ == "__main__":
    main()
