# Use SHAZAM V88 from a local chat agent

Two local integration layers are included: a project Skill and a read-only MCP stdio server. Both run the existing deterministic fixture workflow. Neither installs itself, changes an existing SSR installation, connects a hosted account, calls an LLM, retrieves real-world evidence or publishes anything.

## 1. Project Skill (portable)

Canonical entry: [SKILL.md](../.agents/skills/shazam-v88/SKILL.md). In an agent host supporting project skills, open a trusted checkout of this project and load or invoke the `shazam-v88` skill using that host's skill mechanism. For example, Muse Code documents repo-local skills at `.agents/skills/<skill-id>/SKILL.md`.

Run from the project checkout:

```bash
python3 scripts/run_skill.py examples/beyond71-case.json
python3 scripts/run_skill.py examples/beyond71-case.json --output reports/skill-report.json
```

The script resolves the project package from its sibling directory; it also works when the package is already installed. Copying only the Skill text does not install the Python package, examples or a connector. No automatic installation or configuration is performed.

### Existing SSR integration

If the operator already has SSR v7.1 and authorizes use of its actual evidence gate, export the fixture-specific annotation contract and invoke the installed script explicitly:

```bash
python3 scripts/run_skill.py examples/beyond71-case.json --ssr-gate-input reports/ssr-input.json
python3 /absolute/path/to/existing/SSR/scripts/evidence_gate.py reports/ssr-input.json
```

The gate's real path and documented contract must be checked by the operator. The exporter includes inspected exact-excerpt annotations, filters publication cutoff and insufficient-authority support, and preserves conflicts and eligible lineage. It is a fixture-only mapping; the complete SHAZAM report retains original rejects and metadata. A successful gate result is not independent proof of claim support. No external SSR script ran during this adapter's tests, and the original SSR skill is unchanged.

## 2. Local read-only MCP server

```bash
python3 -m shazam_research.mcp_server
```

This opens a subprocess stdio transport, not a public network listener. It implements the [2025-11-25 MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) and legacy initialization handshake subset, also negotiating 2025-06-18. It supports newline-delimited JSON-RPC `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`. The newer stateless protocol, HTTP transport, resources, prompts, sampling, elicitation, authentication and hosted deployment are not implemented. No compatibility with every MCP client is claimed.

Three tools:
- `plan_research`: accepts a question and an optional starter or custom branch profile, returns a generic planning scaffold with no evidence or results. It prompts the chat host to define measurable claims, competing hypotheses, source permissions, matched controls and falsifiers. It is deterministic, not model reasoning. The host can separately use authorized real research tools; the fixture adapter itself only accepts fictional inputs.
- `run_research_fixture`: accepts exactly an inline synthetic case object, returns the same report as the CLI. No path, file access, local state write, network call or credentials.
- `list_research_branches`: returns starter profiles and custom-profile support. All three tools are declared read-only, non-destructive, idempotent and closed-world.

Input messages are bounded to 262,144 bytes; up to 50 source and requirement records, 20 hypotheses, 300 annotations, 24 nested levels and 20,000 nodes. The existing fixture budget limits still apply. Only protocol JSON is written to stdout. Invalid or unsupported inputs return errors. The suite tests an actual subprocess handshake and tool call; no external host account or model was connected.

### Meta Muse Code

Use the project skill entry above. The example [Muse Code MCP configuration](../config/muse-code.example.json) corresponds to the official [Extending and automating documentation](https://dev.meta.ai/docs/muse-code/extending). After you choose a trusted checkout or install the package in an authorized Python environment, merge the example into the intended Muse Code settings. Use the Python executable that can import the package; otherwise run from the project checkout. Inspect the skill and connector in your host, then try an explicitly synthetic case. Do not overwrite existing settings wholesale.

This is a configuration example, not a verified connection to the consumer Muse app, Meta account, or hosted service.

### Codex CLI / IDE

Use [config/codex.example.toml](../config/codex.example.toml), replacing the working directory with the absolute checkout path and the launch command with the authorized Python executable. The example is opt-in; merge only the server entry rather than replacing unrelated configuration. See [OpenAI Codex MCP documentation](https://developers.openai.com/codex/mcp). Verify discovery with the local host's MCP inventory before reporting it connected.

### Hosted ChatGPT connector / plugin

A local Skill file or stdio process is not automatically available globally in a hosted chat. Depending on the host, a trusted installed desktop plugin or separately deployed and authenticated remote MCP endpoint may be necessary. This repository has no hosted endpoint, OAuth implementation, listing, paid account, automatic install, deployment or verified consumer ChatGPT/Muse integration. Use the official host-specific packaging and review process if available, and verify tool discovery and a real test call before claiming connectivity. OpenAI also documents [Secure MCP Tunnels](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) for private testing of local servers, subject to eligible account/workspace access, and [connecting a plugin to ChatGPT](https://developers.openai.com/plugins/deploy/connect-chatgpt). Public submission may require a hosted HTTPS Streamable HTTP endpoint; the current stdio server is not that endpoint. No tunnel, remote server or hosted account has been created or tested. Any setup must be operator-controlled, permission-bounded and must not expose private data or credentials.

## Reproduce adapter checks

```bash
python3 -m unittest discover -s tests -v
```

Existing SSR remains the established base; SHAZAM V88 is a separate portable orchestration layer around fixture evidence, independent checks and proposed next research. Actual external retrieval and independent source verification remain future work.
