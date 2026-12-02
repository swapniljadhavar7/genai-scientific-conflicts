#!/usr/bin/env python3
"""Compare model outputs with the gold labels and build the results table.

Conflict type is scored automatically against the gold label:
  correct  = same label as gold
  partial  = one of the gold file's "acceptable_alternative_types"
  wrong    = anything else
Claim match (yes / partial / no) and explanation quality (1-5) are MANUAL scores read
from evaluation/manual_scores.csv (one row per model, pair and strategy).

  python evaluate.py --model claude-haiku-5-5
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from run import model_slug

ROOT = Path(__file__).resolve().parent
SHORT = {
    "s1_zero_shot": "S1 zero-shot",
    "s2_few_shot": "S2 few-shot",
    "s3_structured_evidence": "S3 structured",
}


def load_manual(path: Path, model: str) -> dict:
    scores = {}
    if path.exists():
        with path.open() as fh:
            for row in csv.DictReader(fh):
                if row["model"] == model:
                    scores[(row["pair_id"], row["strategy"])] = row
    return scores


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    args = ap.parse_args()

    out_dir = ROOT / "outputs" / model_slug(args.model)
    gold = {json.loads(p.read_text())["pair_id"]: json.loads(p.read_text())
            for p in sorted((ROOT / "gold").glob("*.json"))}
    manual = load_manual(ROOT / "evaluation" / "manual_scores.csv", args.model)

    rows = []
    for f in sorted(out_dir.glob("*.json")):
        rec = json.loads(f.read_text())
        g = gold[rec["pair_id"]]
        pred = rec.get("prediction") or {}
        ptype = pred.get("conflict_type", "NO_OUTPUT")
        if ptype == g["conflict_type"]:
            type_score = "correct"
        elif ptype in g.get("acceptable_alternative_types", []):
            type_score = "partial"
        else:
            type_score = "wrong"
        m = manual.get((rec["pair_id"], rec["strategy"]), {})
        rows.append({
            "pair_id": rec["pair_id"],
            "strategy": rec["strategy"],
            "gold_type": g["conflict_type"],
            "predicted_type": ptype,
            "type_score": type_score,
            "format_ok": rec.get("format_ok", False),
            "format_issues": "; ".join(rec.get("format_issues", [])),
            "claim_match": m.get("claim_match", "?"),
            "explanation_score": m.get("explanation_score", "?"),
            "notes": m.get("notes", ""),
        })

    eval_dir = ROOT / "evaluation"
    eval_dir.mkdir(exist_ok=True)
    slug = model_slug(args.model)
    with (eval_dir / f"results_{slug}.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    sym = {"correct": "✓", "partial": "~", "wrong": "✗"}
    lines = [f"# Results for `{args.model}`", "",
             "| Pair | Strategy | Gold type | Predicted type | Type | Claim | Expl. (1-5) | JSON format |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['pair_id']} | {SHORT.get(r['strategy'], r['strategy'])} | {r['gold_type']} | "
                     f"{r['predicted_type']} | {sym[r['type_score']]} | {r['claim_match']} | {r['explanation_score']} | "
                     f"{'ok' if r['format_ok'] else 'error: ' + r['format_issues']} |")

    agg = defaultdict(lambda: {"n": 0, "type": 0.0, "claim": 0.0, "expl": []})
    for r in rows:
        a = agg[r["strategy"]]
        a["n"] += 1
        a["type"] += {"correct": 1, "partial": 0.5, "wrong": 0}[r["type_score"]]
        a["claim"] += {"yes": 1, "partial": 0.5}.get(r["claim_match"], 0)
        if str(r["explanation_score"]).isdigit():
            a["expl"].append(int(r["explanation_score"]))
    lines += ["", "| Strategy | Type accuracy (partial = 0.5) | Claim match | Mean explanation |", "|---|---|---|---|"]
    for s, a in agg.items():
        mean = f"{sum(a['expl']) / len(a['expl']):.2f}" if a["expl"] else "?"
        lines.append(f"| {SHORT.get(s, s)} | {a['type']:.1f}/{a['n']} | {a['claim']:.1f}/{a['n']} | {mean} |")
    md = "\n".join(lines) + "\n"
    (eval_dir / f"results_{slug}.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
