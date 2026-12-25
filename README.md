# SHAZAM V88

[SHAZAM V88 research overview — TOMD Labs](https://tomdlabs.com/research/shazam-v88/)

![SHAZAM V88 — Research without a finish line](docs/assets/shazam-v88-cover.jpg)

V88 is the chosen project brand, not a claim of eighty-eight prior releases. The current software prototype is version 0.1.0.

**Evidence first. Hypotheses remain hypotheses. The next research step is explicit.**

An independent, runnable research orchestration prototype. SHAZAM V88 is not affiliated with or endorsed by any other product, service or organization using the name. No trademark claim is made. Three deterministic roles inspect authorized fixture evidence, prepare a falsifiable experiment, and independently recheck the evidence manifest and gaps. It is a reference workflow, not a live LLM agent or web search service.

## Run in one minute

Python 3.10+; no runtime dependencies, accounts, credentials, network calls or model inference.

```bash
python3 -m shazam_research examples/beyond71-case.json
python3 -m shazam_research examples/evolution-performance-case.json --output reports/evolution.json
python3 -m unittest discover -s tests -v
```

All provided inputs are authored fictional test cases. The output is an actual deterministic workflow run against that input, not a finding about the real world. No claims about wearable accuracy, health guidance or intelligence are established by these examples.

## Local chat integrations

A portable project Skill and read-only local MCP stdio adapter are included. See [connector setup](docs/connectors.md) for Meta Muse Code, Codex and the explicit existing-SSR annotation bridge. The adapter's actual subprocess protocol tests run locally; no hosted ChatGPT/Muse account is connected or deployed automatically.

## Research roles

| Role | What actually runs | Boundary |
| --- | --- | --- |
| Evidence scout | Inspects authorized fixture records, validates exact excerpt linkage, preserves source dates, authority, source hashes and selected rounds. | No web retrieval, no automatic external action. Fixture annotations are not source truth. |
| Experiment designer | Preserves competing hypotheses, predictions, falsifiers, baseline, treatment, metric, matched conditions and held-out plan. | A proposed experiment is not an executed result. |
| Evidence auditor | Re-reads original fixture records instead of trusting the scout manifest, checks hashes, budget, dates, authority, scope and unresolved contradictions. | Independent input verification, not an independent model or semantic scientific review. |

Each role returns its own versioned JSON output. A dated source is not automatically applicable; current and superseded evidence are kept distinct. A hard requirement is supported only by a matching excerpt from an eligible source meeting the required authority; contradiction remains contested. At most two additional targeted rounds may inspect frozen candidates linked to unresolved hard requirements. Exhausted gaps remain explicit, not invented answers.

The new orchestration layer complements existing SSR workflows; it does not modify, replace, bundle or claim to run SSR v7.1. A future external-adapter contract is documented in the architecture. The architecture applies evidence-first routing principles: clarify constraints, separate capability and authorization, inspect applicable evidence, request bounded targeted follow-up, and audit completion. It does not include a copied private skill or third-party repository implementation. Candidate selection uses fixture annotations; no hybrid retrieval, reranking model, trained router, live search or calibrated model is claimed.

## Research branches — three starters, no fixed domain limit

| Branch | Sample | Actual reference result |
| --- | --- | --- |
| Beyond71 | [Case](examples/beyond71-case.json) · [Report](examples/beyond71-report.json) | Complete fixture coverage after one targeted follow-up. |
| Evolution Performance | [Case](examples/evolution-performance-case.json) · [Report](examples/evolution-performance-report.json) | Insufficient evidence; authority and temporal verification gaps remain. |
| Evolutionary macro-management | [Case](examples/macro-management-case.json) · [Report](examples/macro-management-report.json) | Insufficient evidence; contradictory throughput findings retained. |

The domain-agnostic branch registry keeps a small research backlog per track. To add another domain, choose a new lowercase slug (for example, `supply_networks`) in the case JSON and supply an explicit case-local `branch_profile`:

```json
{
  "branch": "supply_networks",
  "branch_profile": {
    "name": "Supply networks",
    "focus": "Fictional network resilience under changing conditions",
    "backlog": ["Compare matched resource-allocation rules"],
    "cross_domain_questions": ["Do uncertainty controls from decision research transfer to network evaluation?"]
  }
}
```

The three built-in profiles are starter examples, not a restriction on research domains. Cross-domain questions and competing hypotheses are recorded as proposed next research, not findings. Each completed run outputs a next-research queue: named evidence gaps, competing hypothesis IDs and a proposed matched experiment. A new authorized case can revisit previous gaps without silently converting hypotheses into observations.

### Explicit continuous research loop

```bash
python3 -m shazam_research examples/beyond71-case.json --state-dir reports/state
python3 -m shazam_research examples/beyond71-case.json --revisit examples/beyond71-report.json --state-dir reports/state
```

An explicit local state archive uses a content-addressed report filename and exclusive creation; previous reports are never overwritten. A revisit requires the same branch and case ID and reports requirement-state changes. A scheduler may invoke this CLI externally after a user approves the data and permissions. The prototype does not start a daemon, install a scheduler, access a live provider or publish results automatically.

## Contracts and boundaries

- [Input schema](schemas/case-v1.schema.json) and [report schema](schemas/report-v1.schema.json).
- [Architecture, permission and limitations](docs/architecture.md).
- Sources use synthetic fixture citations, content hashes, publication date, effective range, observation date, authority and an explicit temporal-verification annotation.
- Authorization is a separate explicit contract. The reference adapter rejects network and external-write permissions rather than pretend it implements them.
- Exact substring matching verifies excerpt linkage, **not semantic claim support**. Source labels and annotations remain fixture assertions; no report is marked publication-ready.
- Local JSON output is explicit via CLI. Existing output files cannot be overwritten.
- Tests exercise synthetic success, insufficiency, safe rejection and reproducibility. They do not establish real-user or out-of-distribution performance.

## Contribute

We welcome reproducible failed cases, competing hypotheses, stricter evidence contracts, better source provenance, and independent evaluation ideas. See [CONTRIBUTING.md](CONTRIBUTING.md). A live provider adapter is a future milestone and must expose actual capability, authentication, budgets, permissions, inspection and provenance; tests alone must not be presented as live model evidence.

## Rights and current status

This is a source-visible research prototype. No open-source license is granted at present. Any copyright or other rights held by the respective owners are reserved to the extent permitted by law; applicable platform rights and existing third-party licenses remain unaffected. See [RIGHTS.md](RIGHTS.md). Commercial licensing and permitted contributor terms are not yet defined.
