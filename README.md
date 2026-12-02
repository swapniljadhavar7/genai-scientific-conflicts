# Detecting Scientific Conflicts with Prompting (Assignment 1)

*Engineering with Generative AI, Winter Semester 2026/27*

Given text from two papers, an LLM identifies the conflicting claim, classifies the conflict type and explains the disagreement. Its answers are compared with hand-written gold labels. Three prompting strategies are compared on three paper pairs.

| Pair | Paper A | Paper B | Gold conflict type |
|---|---|---|---|
| `jadhavar-pair1` | He et al. 2017, *Neural Collaborative Filtering* ([arXiv:1708.05031](https://arxiv.org/abs/1708.05031)) | Rendle et al. 2020, *NCF vs. Matrix Factorization Revisited* ([arXiv:2005.09683](https://arxiv.org/abs/2005.09683)) | replication_failure |
| `jadhavar-pair2` | Riess et al. 2019, *LMC Cepheid Standards ... H0* ([arXiv:1903.07603](https://arxiv.org/abs/1903.07603)) | Freedman et al. 2019, *CCHP VIII: H0 from the TRGB* ([arXiv:1907.05922](https://arxiv.org/abs/1907.05922)) | methodological_disagreement |
| `jadhavar-pair3` | Frankle & Carbin 2019, *The Lottery Ticket Hypothesis* ([arXiv:1803.03635](https://arxiv.org/abs/1803.03635)) | Liu et al. 2019, *Rethinking the Value of Network Pruning* ([arXiv:1810.05270](https://arxiv.org/abs/1810.05270)) | definition_scope_mismatch |

All six papers are open-access PDFs on arXiv. More detail is in [`docs/paper_pairs.md`](docs/paper_pairs.md).

## Repository layout

```
data/inputs/<pair>.json        model input: title, year and verbatim abstract of Paper A and Paper B
gold/<pair>.json               gold labels (one JSON file per pair, assignment schema + alternatives)
prompts/system.txt             shared system prompt
prompts/s1_zero_shot.txt       S1: direct zero-shot instruction
prompts/s2_few_shot.txt        S2: label definitions + two worked examples
prompts/s3_structured_evidence.txt  S3: structured evidence extraction + ordered decision guide
conflict_detection/llm.py      LLM back-ends (Anthropic API, any OpenAI-compatible API, Claude Code CLI)
conflict_detection/prompting.py prompt filling + robust JSON parsing
run.py                         runs strategies x pairs and writes outputs/<model>/<pair>__<strategy>.json
evaluate.py                    scores outputs against gold and writes evaluation/results_<model>.{md,csv}
evaluation/manual_scores.csv   manual claim-match and explanation (1-5) scores
outputs/                       saved model outputs (prompt, raw response, parsed JSON, metadata)
report/report.pdf              2-page report (source: report/report.html)
```

## How to run

Requirements: Python 3.9+ and no third-party packages (only the standard library is used).

Pick **one** back-end.

**Anthropic API**

```bash
export ANTHROPIC_API_KEY=...
```

```bash
python run.py --provider anthropic --model claude-haiku-5-5
```

**Any OpenAI-compatible API** (OpenAI, Groq, Together, a local Ollama, ...)

```bash
export OPENAI_API_KEY=...
```

```bash
python run.py --provider openai --model gpt-4o-mini
```

For a local Ollama model, set `OPENAI_BASE_URL=http://localhost:11434/v1` and `OPENAI_API_KEY=ollama`, then pass e.g. `--model llama3.1:8b`.

**Claude Code CLI** (this is how the submitted outputs were produced)

```bash
python run.py --provider claude-cli --model claude-haiku-5-5
```

Useful options: `--strategies s1_zero_shot s3_structured_evidence`, `--pairs jadhavar-pair3`, `--force` (re-run and overwrite existing outputs), `--reparse` (re-parse saved raw responses without calling the model).

Then build the results table:

```bash
python evaluate.py --model claude-haiku-5-5
```

Conflict type is scored automatically (`✓` = gold label, `~` = an acceptable alternative listed in the gold file, `✗` = wrong). Claim match and explanation quality are manual scores taken from `evaluation/manual_scores.csv`. If you run a new model, add rows for it there.

### Reproducing the submitted JSON outputs

```bash
python run.py --provider claude-cli --model claude-haiku-5-5 --force
```

```bash
python run.py --provider claude-cli --model claude-sonnet-5-5 --force
```

The Claude Code CLI does not let you set the temperature, so re-runs may differ slightly in wording and, occasionally, in label. The exact responses used in the report are stored in `outputs/`, together with each prompt and its SHA-256 hash. With the API back-ends, temperature defaults to 0.

## Output format

Each file in `outputs/<model>/` contains the full prompt, the raw response, the parsed JSON and the normalised prediction:

```json
"prediction": {
  "conflicting_claim": "...",
  "conflict_type": "replication_failure",
  "explanation": "..."
},
"format_ok": true
```

If the model put the three required keys somewhere other than the top level, or left braces unclosed, the parser recovers the answer but sets `format_ok: false` and lists the problem in `format_issues`. These errors are reported in the results table rather than hidden.
