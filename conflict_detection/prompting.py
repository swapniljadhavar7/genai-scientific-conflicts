"""Prompt construction and robust JSON parsing of model answers."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPT_DIR = ROOT / "prompts"

STRATEGIES = {
    "s1_zero_shot": "s1_zero_shot.txt",
    "s2_few_shot": "s2_few_shot.txt",
    "s3_structured_evidence": "s3_structured_evidence.txt",
}

CONFLICT_TYPES = [
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
]


def system_prompt() -> str:
    return (PROMPT_DIR / "system.txt").read_text().strip()


def build_prompt(strategy: str, pair: dict) -> str:
    template = (PROMPT_DIR / STRATEGIES[strategy]).read_text()
    a, b = pair["paper_a"], pair["paper_b"]
    values = {
        "<<A_TITLE>>": a["title"], "<<A_YEAR>>": str(a["year"]), "<<A_TEXT>>": a["text"],
        "<<B_TITLE>>": b["title"], "<<B_YEAR>>": str(b["year"]), "<<B_TEXT>>": b["text"],
    }
    for k, v in values.items():
        template = template.replace(k, v)
    return template.strip()


def parse_json_answer(raw: str) -> tuple[dict, bool]:
    """Extract the first top-level JSON object from a model response.

    Handles ```json fences and leading/trailing prose. Returns (object, repaired) where
    repaired=True means the object was truncated/unbalanced and missing closing braces were
    appended. Raises ValueError if no object can be recovered.
    """
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object in response")
    depth, in_str, esc = 0, False, False
    for i, ch in enumerate(text[start:], start):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start : i + 1]), False
    if depth > 0 and not in_str:
        try:
            return json.loads(text[start:] + "}" * depth), True
        except json.JSONDecodeError:
            pass
    raise ValueError("unbalanced JSON object in response")


def normalise_type(label: str) -> str:
    """Map small label variations (spaces, hyphens, case, '/') onto the canonical labels."""
    norm = re.sub(r"[^a-z]+", "_", (label or "").lower()).strip("_")
    aliases = {"definition_mismatch": "definition_scope_mismatch", "scope_mismatch": "definition_scope_mismatch"}
    norm = aliases.get(norm, norm)
    return norm if norm in CONFLICT_TYPES else f"INVALID:{label}"


FINAL_KEYS = ("conflicting_claim", "conflict_type", "explanation")


def extract_final(parsed: dict) -> tuple[dict, bool]:
    """Return (final answer, format_ok).

    format_ok is True when the three required keys are at the top level. If the model
    nested them (e.g. inside "analysis"), we recover them from the nested object but
    report format_ok = False so the formatting error stays visible in the evaluation.
    """
    if all(k in parsed for k in FINAL_KEYS):
        return {k: parsed[k] for k in FINAL_KEYS}, True

    def search(obj):
        if isinstance(obj, dict):
            if all(k in obj for k in FINAL_KEYS):
                return obj
            for v in obj.values():
                hit = search(v)
                if hit is not None:
                    return hit
        return None

    hit = search(parsed) or {}
    return {k: hit.get(k) for k in FINAL_KEYS}, False
