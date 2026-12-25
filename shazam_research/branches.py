"""Domain-agnostic research branch profiles and bounded revisit queues."""
from __future__ import annotations

import re

BRANCHES = {
    "beyond71": {
        "name": "Beyond71",
        "focus": "Synthetic decision learning, uncertainty, and compositional transfer",
        "backlog": ["Test paired held-out families", "Check negative controls and cue reliability",
                    "Separate simulated feedback from hypotheses"],
        "cross_domain_questions": ["Can a decision policy calibrated in one synthetic domain transfer to organizational or wearable-related tasks under matched constraints?"],
    },
    "evolution_performance": {
        "name": "Evolution Performance",
        "focus": "Synthetic evaluation of wearable-derived readiness and training analytics",
        "backlog": ["Validate metric provenance and missingness", "Compare baseline predictions on held-out data",
                    "Audit non-clinical limits and confounding"],
        "cross_domain_questions": ["Do uncertainty and missingness controls from synthetic decision research improve readiness-model evaluation?"],
    },
    "macro_management": {
        "name": "Evolutionary macro-management",
        "focus": "Organizations, markets, operations and strategic adaptation",
        "backlog": ["Identify measurable organizational outcomes", "Compare against counterfactual baselines",
                    "Investigate confounding and external validity"],
        "cross_domain_questions": ["Can a bounded adaptive decision benchmark expose trade-offs in organization-level resource allocation?"],
    },
}



def profile_for(case):
    """Built-in starters or an explicitly supplied case-local custom branch profile."""
    slug = case.get("branch")
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,63}", slug):
        raise ValueError("branch must be a lowercase slug of 2–64 characters")
    if slug in BRANCHES:
        if "branch_profile" in case:
            raise ValueError("starter branch profiles cannot be overridden")
        return BRANCHES[slug]
    profile = case.get("branch_profile")
    if not isinstance(profile, dict) or set(profile) != {"name", "focus", "backlog", "cross_domain_questions"}:
        raise ValueError("custom branch requires explicit name, focus, backlog and cross_domain_questions")
    for key in ("name", "focus"):
        if not isinstance(profile[key], str) or not profile[key].strip():
            raise ValueError("custom branch name and focus must be nonempty text")
    for key in ("backlog", "cross_domain_questions"):
        if not isinstance(profile[key], list) or not profile[key] or len(profile[key]) > 20:
            raise ValueError("custom branch lists require 1–20 questions/items")
        if any(not isinstance(x, str) or not x.strip() for x in profile[key]):
            raise ValueError("custom branch lists must contain nonempty text")
    return profile


def next_steps(case, audit):
    """Produce proposals for a later authorized run, never execute externally."""
    proposals = []
    for rid in audit["unresolved_hard_requirements"]:
        requirement = audit["requirements"][rid]
        proposals.append({"kind": "evidence_gap", "requirement": rid,
                          "reason": requirement["state"],
                          "action": "Inspect a new eligible source or clarify unresolved contradiction."})
    proposals.append({"kind": "experiment", "requirement": None,
                      "reason": "proposed_not_executed",
                      "action": "Execute matched baseline and treatment on held-out conditions only after authorization."})
    profile = profile_for(case)
    for question in profile["cross_domain_questions"]:
        proposals.append({"kind": "cross_domain_question", "requirement": None,
                          "reason": "proposed_not_executed", "action": question})
    return {"branch": case["branch"], "profile": profile,
            "alternate_hypothesis_ids": [h["id"] for h in case["hypotheses"]],
            "proposals": proposals, "scheduled": False, "automatic_external_write": False}
