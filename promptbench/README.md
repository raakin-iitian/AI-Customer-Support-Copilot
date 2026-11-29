# PromptBench — LLM Prompt Evaluation Framework

A small, reproducible Python framework for comparing prompt versions against a standardized set of test cases. It records model outputs, scores instruction-following and relevance with transparent baseline heuristics, flags failures, and compares results against a baseline run.

## Tools
- Python
- LLM API (OpenAI-compatible Chat Completions endpoint; optional)
- Pandas

## What it does
- Runs multiple prompt versions against the same test cases
- Includes a generated suite of 100+ support-style cases
- Records instruction-following checks, keyword relevance, response consistency, and failure indicators
- Exports detailed CSV results and a prompt-level summary
- Compares a candidate prompt with a baseline and flags score regressions

## Quick start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python generate_cases.py
python evaluate.py --offline
```

Offline mode evaluates deterministic sample responses so the pipeline can be explored without an API key. For actual LLM evaluation, configure `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` in `.env`, then run:

```bash
python evaluate.py
```

## Outputs
- `outputs/results.csv`: one row per prompt version and test case
- `outputs/summary.csv`: aggregate metric scores by prompt version
- `outputs/regressions.csv`: candidate prompt metric drops relative to the baseline

## Important evaluation note
The built-in relevance and instruction-following checks are lightweight heuristics, not a validated benchmark or a substitute for human review. Consistency is measured by repeated-run similarity only when repeated runs are enabled. Do not interpret heuristic scores as objective model quality. Review sampled outputs before making release decisions.

## Example commands
```bash
python evaluate.py --offline --repeats 2
python evaluate.py --repeats 2 --baseline v1 --candidate v2
```

## Project structure
- `prompts/`: prompt versions being compared
- `data/`: generated standardized test cases
- `generate_cases.py`: creates 120 reproducible cases
- `evaluate.py`: batch runner, metric calculations, CSV reports and regression checks
