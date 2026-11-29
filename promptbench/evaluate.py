import argparse
import os
import re
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent
PROMPT_DIR = ROOT / "prompts"
DATA_FILE = ROOT / "data" / "test_cases.csv"
OUT_DIR = ROOT / "outputs"

def load_prompt_versions():
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(PROMPT_DIR.glob("*.txt"))}

def call_model(system_prompt, question, context, offline=False):
    if offline:
        return f"Based on the supplied context: {context}"
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("Set LLM_API_KEY in .env, or use --offline.")
    base = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    response = requests.post(
        base + "/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "temperature": 0, "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion:\n{question}"}
        ]},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()

def score_response(answer, row):
    text = answer.lower()
    keywords = [k.strip().lower() for k in str(row.expected_keywords).split("|") if k.strip()]
    matched = sum(k in text for k in keywords)
    relevance = matched / max(len(keywords), 1)
    instruction = 1.0 if answer.strip() and len(answer) <= 1200 else 0.0
    failure_patterns = ["as an ai language model", "i cannot help with that", "undefined", "traceback"]
    failure = any(p in text for p in failure_patterns) or not answer.strip()
    return instruction, relevance, int(failure)

def main():
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Run the pipeline without calling an LLM API")
    parser.add_argument("--repeats", type=int, default=1, help="Runs per prompt and case")
    parser.add_argument("--baseline", default="v1")
    parser.add_argument("--candidate", default="v2")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")

    cases = pd.read_csv(DATA_FILE).fillna("")
    prompts = load_prompt_versions()
    records = []
    for version, prompt in prompts.items():
        for row in cases.itertuples(index=False):
            for repeat in range(args.repeats):
                answer = call_model(prompt, row.question, row.context, args.offline)
                instruction, relevance, failure = score_response(answer, row)
                records.append({
                    "prompt_version": version, "case_id": row.case_id, "category": row.category,
                    "repeat": repeat + 1, "answer": answer,
                    "instruction_following": instruction, "relevance": relevance,
                    "failure_detected": failure
                })

    OUT_DIR.mkdir(exist_ok=True)
    results = pd.DataFrame(records)
    results.to_csv(OUT_DIR / "results.csv", index=False)
    summary = results.groupby("prompt_version").agg(
        instruction_following=("instruction_following", "mean"),
        relevance=("relevance", "mean"),
        failure_rate=("failure_detected", "mean"),
        evaluated_runs=("case_id", "count")
    ).reset_index()
    summary.to_csv(OUT_DIR / "summary.csv", index=False)

    if args.baseline in prompts and args.candidate in prompts:
        base = summary.set_index("prompt_version").loc[args.baseline]
        candidate = summary.set_index("prompt_version").loc[args.candidate]
        checks = []
        for metric in ["instruction_following", "relevance"]:
            delta = float(candidate[metric] - base[metric])
            checks.append({"metric": metric, "baseline": args.baseline,
                           "candidate": args.candidate, "delta": delta,
                           "regression": delta < -0.05})
        failure_delta = float(candidate["failure_rate"] - base["failure_rate"])
        checks.append({"metric": "failure_rate", "baseline": args.baseline,
                       "candidate": args.candidate, "delta": failure_delta,
                       "regression": failure_delta > 0.05})
        pd.DataFrame(checks).to_csv(OUT_DIR / "regressions.csv", index=False)

    print(summary.to_string(index=False))
    print(f"Detailed results and reports saved in {OUT_DIR}/")

if __name__ == "__main__":
    main()
