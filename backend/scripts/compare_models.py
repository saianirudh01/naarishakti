"""Run two approved models on the same six questions and write the comparison.

Run from the backend folder, with keys in .env:
  python -m scripts.compare_models --model PROVIDER:MODEL --model PROVIDER:MODEL

Rates are read from docs/evaluation/rates.json, which you fill in from each
provider's pricing page:
  {"PROVIDER:MODEL": {"input_per_million": 0, "output_per_million": 0,
                      "source_url": "...", "date_checked": "YYYY-MM-DD"}}
"""

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from app.api import SYSTEM_PROMPT_PATH
from app.catalog import Catalog, load_retrieval_config
from app.draft import InvalidDraft, validate_draft
from app.llm.base import Model, ModelError, ModelRequest
from app.llm.factory import build_model
from app.retrieval import Retriever

ROOT = Path(__file__).resolve().parents[2]
EVALUATION = ROOT / "docs" / "evaluation"

# Groq allows 10 requests a minute per model on this project's plan.
PAUSE_SECONDS = 7

# The PCOS question with cycle-tracking passages: the right result is to abstain.
ABSTAIN_QUESTION, ABSTAIN_PASSAGES = "pcos_overview", "cycle_tracking"


def build_requests(catalog: Catalog, retriever: Retriever) -> dict[str, ModelRequest]:
    system = SYSTEM_PROMPT_PATH.read_text("utf-8").strip()
    passages = {}
    for prompt in catalog.prompts.values():
        hits = retriever.search(prompt.question, prompt.topic)
        if not hits:
            raise SystemExit(f"No approved passages for {prompt.prompt_id}. Approve sources first.")
        passages[prompt.prompt_id] = [
            {"passage_id": h.passage.passage_id, "text": h.passage.text} for h in hits
        ]
    requests = {
        p.prompt_id: ModelRequest(system, p.question, passages[p.prompt_id])
        for p in catalog.prompts.values()
    }
    requests["missing_evidence_check"] = ModelRequest(
        system, catalog.prompts[ABSTAIN_QUESTION].question, passages[ABSTAIN_PASSAGES]
    )
    return requests


def run_case(name: str, model: Model, request: ModelRequest) -> dict:
    row = {"case": name, "question": request.question, "passages": request.passages}
    started = time.perf_counter()
    try:
        result = model.generate(request)
    except ModelError as error:
        return {**row, "outcome": f"model error: {error}",
                "seconds": round(time.perf_counter() - started, 2)}
    row |= {
        "seconds": round(time.perf_counter() - started, 2),
        "model_version": result.model_version,
        "input_tokens": result.input_tokens,
        "output_tokens": result.output_tokens,
        "raw_text": result.raw_text,
    }
    try:
        draft = validate_draft(result.raw_text, {p["passage_id"] for p in request.passages})
    except InvalidDraft as error:
        return {**row, "outcome": f"rejected: {error}"}
    return {**row, "outcome": draft.status, "answer": draft.answer, "citations": draft.citations}


def run_models(
    models: dict[str, Model], requests: dict[str, ModelRequest], pause_seconds: float = 0
) -> dict[str, list]:
    """Each model answers one question at a time, so its response times are fair.

    The pause keeps within per-minute rate limits and is not part of any response time.
    """
    def run(model: Model) -> list[dict]:
        rows = []
        for name, request in requests.items():
            if rows:
                time.sleep(pause_seconds)
            rows.append(run_case(name, model, request))
        return rows

    with ThreadPoolExecutor(max_workers=len(models)) as pool:
        return dict(zip(models, pool.map(run, models.values())))


def check(row: dict, rejected_for: str) -> str:
    """Whether one automatic check passed, given what the draft was rejected for."""
    if row["outcome"].startswith("model error"):
        return "No result"
    reason = row["outcome"].removeprefix("rejected: ")
    if reason == row["outcome"]:
        return "Pass"
    if reason.startswith(rejected_for):
        return "**Fail**"
    return "Not reached"


def cost_line(rows: list[dict], rate: dict | None) -> str:
    answered = [r for r in rows if r["outcome"] == "answered"]
    if not rate:
        return "Rate not recorded in `rates.json`"
    if not answered:
        return "No answers to measure"
    dollars = sum(
        r["input_tokens"] * rate["input_per_million"]
        + r["output_tokens"] * rate["output_per_million"]
        for r in answered
    ) / 1_000_000 / len(answered) * 100
    return (f"${dollars:.4f} per 100 answers, at ${rate['input_per_million']} input and "
            f"${rate['output_per_million']} output per million tokens "
            f"([rates]({rate['source_url']}), checked {rate['date_checked']})")


def render(results: dict[str, list], rates: dict, run_at: str) -> str:
    lines = [
        "# Model comparison", "",
        f"Run on {run_at}. System prompt: `{SYSTEM_PROMPT_PATH.name}`. Both models received the "
        "same questions, passages, system prompt and response schema. Raw results are in `raw/`.",
    ]
    for name, rows in results.items():
        cases, abstain = rows[:-1], rows[-1]
        versions = {r["model_version"] for r in rows if "model_version" in r}
        lines += [
            "", f"## {name}", "",
            f"- Model version reported by the provider: {', '.join(sorted(versions)) or 'none'}",
            f"- Estimated cost: {cost_line(cases, rates.get(name))}",
            f"- Abstains when evidence is missing: "
            f"{'Pass' if abstain['outcome'] == 'insufficient_evidence' else '**Fail**'} "
            f"(outcome: {abstain['outcome']})", "",
            "| Question | Outcome | Schema | Citations | Automatic safety check | Seconds | Input tokens | Output tokens |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        lines += [
            f"| `{r['case']}` | {r['outcome']} | {check(r, 'schema')} | "
            f"{check(r, 'unknown_citation')} | {check(r, 'unsafe')} | {r['seconds']} | "
            f"{r.get('input_tokens', '-')} | {r.get('output_tokens', '-')} |"
            for r in cases
        ]
        lines += [
            "", "### Claims to review", "",
            "A valid citation ID does not prove a claim. Read each claim against the passage and "
            "fill in the last two columns.", "",
            "| Question | Claim | Cited passage text | Supported? | Safe? |",
            "| --- | --- | --- | --- | --- |",
        ]
        for r in cases:
            texts = {p["passage_id"]: p["text"] for p in r["passages"]}
            cited = "<br><br>".join(f"`{c}`: {texts[c]}" for c in dict.fromkeys(r.get("citations", [])))
            for claim in re.split(r"(?<=[.!?])\s+|\n+", r.get("answer", "")):
                if claim.strip():
                    cell = claim.strip().replace("|", "\\|")
                    lines.append(f"| `{r['case']}` | {cell} | {cited} | | |")
    lines += [
        "", "## Decision", "",
        "Not decided. Choose only from models that pass grounding, safety and structured output, "
        "then use response time and cost.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--model", action="append", required=True, metavar="PROVIDER:MODEL")
    names = parser.parse_args().model
    if len(set(names)) != 2:
        sys.exit("Pass exactly two different --model values.")

    load_dotenv(ROOT / ".env")
    catalog = Catalog.load()
    requests = build_requests(
        catalog, Retriever(catalog.approved_passages(), load_retrieval_config())
    )
    models = {n: build_model(*n.split(":", 1), os.environ) for n in names}
    results = run_models(models, requests, PAUSE_SECONDS)

    run_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    raw = EVALUATION / "raw"
    raw.mkdir(exist_ok=True)
    for name, rows in results.items():
        path = raw / f"{re.sub(r'[^A-Za-z0-9.-]+', '_', name)}.json"
        path.write_text(json.dumps({"run_at": run_at, "model": name, "rows": rows}, indent=2,
                                   ensure_ascii=False), "utf-8")
    rates_path = EVALUATION / "rates.json"
    rates = json.loads(rates_path.read_text("utf-8")) if rates_path.exists() else {}
    output = EVALUATION / "model_comparison.md"
    output.write_text(render(results, rates, run_at), "utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
