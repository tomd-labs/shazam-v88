---
name: shazam-v88
description: Run a bounded evidence-first research workflow over explicitly authorized synthetic fixtures, preserve competing hypotheses, audit evidence gaps and propose next research across domains. Use for structured SHAZAM V88 research planning and reproducible fixture evaluation.
---

# SHAZAM V88 local research skill

This portable skill is an orchestration wrapper; it does not install, replace, modify or bundle SSR, and does not imply access to a web retriever, model, connector, files or publication rights.

1. Clarify the research question, required claim/evidence threshold, branch or custom domain, as-of and cutoff dates, available evidence, permission and budget. Keep hypotheses and observations separate.
2. For the bundled reference workflow, use an explicitly synthetic case conforming to the project contract. Do not convert private real-world data into a fixture or claim that fixture annotations establish external truth.
3. From the checked-out project root, run:
   ```bash
   python3 scripts/run_skill.py examples/beyond71-case.json
   ```
   When the package is already installed in an authorized environment, the equivalent is:
   ```bash
   python3 -m shazam_research examples/beyond71-case.json
   ```
   Use an explicit authorized local path for a custom case. The runner is provided in the project root; a copied SKILL.md alone is not a runnable package.
4. Inspect the report's evidence_scout, experiment_designer and evidence_auditor. Keep complete fixture coverage distinct from verified real-world evidence; preserve contradictory or unsupported requirements and the proposed next research queue. Do not interpret proposed experiments as executed.
5. If an existing SSR v7.1 evidence gate is available and the operator explicitly authorizes its invocation, export the fixture annotation input to a **new** local file:
   ```bash
   python3 scripts/run_skill.py examples/beyond71-case.json --ssr-gate-input reports/ssr-input.json
   python3 /absolute/path/to/existing/SSR/scripts/evidence_gate.py reports/ssr-input.json
   ```
   Substitute the actual operator-provided gate path and check its documented schema/version first. This wrapper never calls or modifies SSR automatically. Gate success verifies annotations, not source truth or external access.
6. If the host has a separately configured SHAZAM V88 local MCP connector, call `plan_research` with the question for an unpopulated planning scaffold, `run_research_fixture` with an inline synthetic case, or `list_research_branches` for starters. MCP has no filesystem or network actions. Do not claim a hosted connector is active without verification.
7. Stop when the budget or capabilities are exhausted; report supported fixture results, unknowns, actual actions and proposed next steps without invention.

See the project README and `docs/connectors.md` for local host setup and limitations.
