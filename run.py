#!/usr/bin/env python3
"""Run every prompting strategy on every paper pair and save the model's JSON answers.

Examples
  python run.py --provider anthropic --model claude-haiku-5-5
  python run.py --provider openai --model gpt-4o-mini
  OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=ollama python run.py --provider openai --model llama3.1:8b
  python run.py --provider claude-cli --model claude-haiku-5-5      # uses a logged-in Claude Code CLI
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
from pathlib import Path

from conflict_detection.llm import PROVIDERS
from conflict_detection.prompting import (STRATEGIES, build_prompt, extract_final, normalise_type,
                                          parse_json_answer, system_prompt)

ROOT = Path(__file__).resolve().parent


def model_slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def apply_parse(record: dict, raw: str) -> None:
    """Parse a raw model response into record['parsed'], ['prediction'] and ['format_ok']."""
    parsed, repaired = parse_json_answer(raw)
    final, nested_ok = extract_final(parsed)
    ok = nested_ok and not repaired
    final["conflict_type"] = normalise_type(final.get("conflict_type") or "")
    record["parsed"] = parsed
    record["prediction"] = final
    record["format_ok"] = ok
    record["format_issues"] = [m for m, bad in (("final keys nested inside 'analysis'", not nested_ok),
                                                ("unbalanced braces repaired", repaired)) if bad]


def reparse(out_dir: Path) -> None:
    """Re-run only the parsing step on saved raw responses (no model calls)."""
    for path in sorted(out_dir.glob("*.json")):
        record = json.loads(path.read_text())
        if record.get("raw_response"):
            record.pop("error", None)
            apply_parse(record, record["raw_response"])
            path.write_text(json.dumps(record, indent=2, ensure_ascii=False))
            print(f"reparsed {path.name:55s} -> {record['prediction']['conflict_type']}"
                  + ("" if record["format_ok"] else "  (format error, recovered)"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", choices=sorted(PROVIDERS), required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--strategies", nargs="+", default=list(STRATEGIES), choices=list(STRATEGIES))
    ap.add_argument("--pairs", nargs="+", default=None, help="pair ids (default: all in data/inputs)")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--out", default=str(ROOT / "outputs"))
    ap.add_argument("--force", action="store_true", help="overwrite existing outputs")
    ap.add_argument("--reparse", action="store_true", help="only re-parse saved raw responses")
    args = ap.parse_args()
    if args.reparse:
        reparse(Path(args.out) / model_slug(args.model))
        return 0

    complete = PROVIDERS[args.provider]
    pair_files = sorted((ROOT / "data" / "inputs").glob("*.json"))
    pairs = [json.loads(p.read_text()) for p in pair_files]
    if args.pairs:
        pairs = [p for p in pairs if p["pair_id"] in args.pairs]

    out_dir = Path(args.out) / model_slug(args.model)
    out_dir.mkdir(parents=True, exist_ok=True)
    system = system_prompt()

    failures = 0
    for pair in pairs:
        for strategy in args.strategies:
            path = out_dir / f"{pair['pair_id']}__{strategy}.json"
            if path.exists() and not args.force:
                print(f"skip  {path.name} (exists; use --force to re-run)")
                continue
            user = build_prompt(strategy, pair)
            t0 = time.time()
            record = {
                "pair_id": pair["pair_id"],
                "strategy": strategy,
                "provider": args.provider,
                "model": args.model,
                "temperature": "not settable via CLI" if args.provider == "claude-cli" else args.temperature,
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "prompt_sha256": hashlib.sha256((system + "\n\n" + user).encode()).hexdigest(),
                "system_prompt": system,
                "user_prompt": user,
            }
            try:
                raw = complete(system, user, args.model, args.temperature, args.max_tokens)
                record["raw_response"] = raw
                apply_parse(record, raw)
                status = record["prediction"]["conflict_type"]
                if not record["format_ok"]:
                    status += f"  (format error recovered: {', '.join(record['format_issues'])})"
            except Exception as exc:  # keep going; failure is recorded in the output file
                failures += 1
                record.setdefault("raw_response", None)
                record["error"] = f"{type(exc).__name__}: {exc}"
                status = "ERROR " + record["error"][:80]
            record["latency_s"] = round(time.time() - t0, 1)
            path.write_text(json.dumps(record, indent=2, ensure_ascii=False))
            print(f"done  {path.name:55s} -> {status}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
