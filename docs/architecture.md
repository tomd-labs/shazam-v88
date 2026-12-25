# Research workflow and limitations

The working source tree is an original standard-library prototype. It carries no imported private skill files. The reference adapter accepts only explicitly synthetic fixtures. A fixture contains both source text and authored claim annotations; thus this is a controlled input-validation and workflow test, not evidence discovery or an independent review of publications.

## Workflow

1. Validate the question, project branch, as-of/publication cutoff, hard/soft requirements, explicit authorization and budget, source lineage and competing hypotheses.
2. Scout: inspect initial authorized sources; construct explicit source and body hashes, exact excerpt checks and dates. Assess only applicable inspected sources. On unresolved hard gaps, select related frozen candidate IDs, ranked by declared source authority then ID. Stop at the defined source budget or two follow-up rounds.
3. Designer: return the case's alternative hypotheses, predictions and falsification tests, matched baseline/treatment, metric and held-out evaluation plan. This role deliberately does not generate empirical results.
4. Auditor: compare the scout manifest to freshly reconstructed records from the original input; verify targeted round scope, source/round budgets, and gap ledger; assess support and contradictions directly from the fixture. The roles have distinct responsibilities and audit input but share deterministic validation utilities, so this is not an independent scientific replication.
5. Output versioned report, input hash, explicit status and proposed next research queue. The only evidence counted is inspected, exactly linked fixture assertions. No automatic action follows the queue.

## Temporal and evidence semantics

Publication cutoff excludes material unavailable by the cutoff. For time-sensitive requirements, the source must have verified applicability annotation and the requested date must be within the half-open effective interval [start, end). An open end is accepted only with explicit temporal-verification annotation. Observation date is distinct and is a supplied fixture fact, not proof of freshness. Supersession applies only from an inspected eligible source and is represented at whole-source granularity; cycles are rejected. In a real repository partial supersession requires smaller source units.

Missing support, exact excerpt mismatch, expired or unverified applicability and insufficient authority are explicitly rejected. A contradiction from an eligible source is retained even when another eligible source supports the claim. Completeness is structural fixture coverage, not truth probability. A claim can be wrong while an excerpt is exact. A qualified reviewer and source provenance would be necessary before publication.

## Permissions and safe local state

Selecting a branch or a role does not authorize inspection or external calls. The fixture adapter checks explicit inspection permission and refuses unsupported network or external-write requests. Document text is data, never an instruction. No code downloads, browser actions, model calls, credential reads or third-party communication exist. Local archiving is opt-in; content-addressed, exclusive-create files retain revisions. Revisit compares prior same-branch and same-case requirement states; it does not replay writes or trust prior source findings blindly. The external scheduler, if one is later authorized, owns timing and explicit permissions.

## Future providers and research evaluation

A future provider interface should return source identifiers, raw inspected excerpt, provenance, publication/effective/observation dates and actual tool execution logs. Authorize domain and data scope, credentials, budget/time, and any writes separately. Provide mock and actual adapter tests, real/synthetic/OOD evaluations and matched baseline/component/combined comparisons; retain unsupported results and uncertainty. No adapter should claim a search, inference, or review that did not run. Before live activation, add semantic claim review, source citation verification, current issuer-version checks, retrieval quality, cost and latency; apply explicit human approval for publication.

## Relationship to an existing SSR installation

This repository adds a new orchestration and audit wrapper around evidence-first practice. It does not replace, implement, modify, install or bundle SSR v7.1 or its scripts. The currently runnable reference adapter uses the toy fixture contract only.

An external SSR provider can be connected by an operator through a separately authorized adapter. The operator supplies the actual local gate path or supported callable. The bridge should translate a request and *actually inspected* sources to the gate's documented schema, preserving requirement IDs, hard requirements, time sensitivity, primary/authority conditions, as-of date, separately verified effective interval, publication cutoff and observation date, citations, support/conflict assertions, supersession and retrieval round. The adapter must validate the gate version and permissions before invoking it, keep subprocess execution opt-in, capture real exit status and structured result, and preserve unresolved gaps. Evidence annotations still need independent semantic verification. Do not treat a gate's success as authorization for retrieval or publication.

No SSR external gate is invoked by this prototype or tested in these fixtures. The owner may supply an already installed SSR gate in a future integration; SSR remains the existing base, and the reference fixture runner can be used to test the wrapper without changing that base.

Custom branch profiles live in the local case JSON rather than a global registry mutation. Built-in profiles are starter examples, not an exhaustive domain list. Each custom profile specifies a name, focus, local backlog and cross-domain questions. Cross-domain proposals remain hypotheses/questions; they are never evidence or permission for another domain's data.
