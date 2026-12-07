#!/usr/bin/env python3
"""Optional: regenerate data/recommendations.json with an LLM via OpenRouter.

Runs only on your computer (never on GitHub). Needs an OpenRouter API key in
the terminal session, never in a file:

    PowerShell:  $env:OPENROUTER_API_KEY = "..."; python research-dashboard/scripts/ai.py
    bash:        OPENROUTER_API_KEY=... python3 research-dashboard/scripts/ai.py

Sends paper titles, years, venues, DOIs, citation counts and the rule-based
signals to OpenRouter (a third-party service that may charge). Without a key,
ask Claude to regenerate research-dashboard/data/recommendations.json instead.
The result keeps the same format, so build.py shows it with its timestamp.
"""
import datetime
import json
import os
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import DASH, RECS_FILE, REC_FIELDS, load_config, load_papers  # noqa: E402
from metrics import metrics, signals  # noqa: E402

SYSTEM = (
    "You are an evidence-grounded research-impact adviser. Use only the supplied publication data and "
    "rule-based signals. Return a JSON object {\"items\": [...]} with at most 6 items. Each item has: "
    "id (short kebab-case), title (under 70 characters), why (one or two sentences citing the specific "
    "numbers), steps (2-3 short imperative steps), paper_ids (ids from the supplied papers, may be empty), "
    "effort (Low, Medium or High) and when (Now, Next 90 days or 6-12 months). Be specific to these papers. "
    "No citation exchanges, paid services, irrelevant self-citation, honorary authorship or promises of "
    "future citations. No filler sentences."
)


def main():
    if os.getenv("GITHUB_ACTIONS") == "true":
        print("ai.py runs only on your computer, not on GitHub.", file=sys.stderr)
        return 2
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        print("Set OPENROUTER_API_KEY in this terminal session first (see the top of this file).", file=sys.stderr)
        return 2
    config = load_config()
    data, papers = load_papers()
    m = metrics(papers)
    s = signals(papers, m, int(config.get("target_h_index", 10)), as_of_year=int(data["data_as_of"][:4]))
    model = os.getenv("OPENROUTER_MODEL", "").strip() or config.get("openrouter_model", "openai/gpt-4.1-mini")
    supplied = {
        "data_as_of": data["data_as_of"],
        "metrics": {k: v for k, v in m.items() if k != "ranked_publications"},
        "papers": [{k: p[k] for k in ("id", "title", "year", "venue", "citations", "doi", "open_access", "keywords")}
                   for p in papers],
        "signals": [{k: x[k] for k in ("id", "title", "action")} for x in s],
    }
    body = json.dumps({"model": model, "temperature": 0.2, "max_tokens": 1800,
                       "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": SYSTEM},
                                    {"role": "user", "content": json.dumps(supplied, ensure_ascii=False)}]}).encode()
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions", data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "HTTP-Referer": config.get("site_url", "https://mohdluqman.com"), "X-Title": "My Research dashboard"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.load(response)
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content.strip().removeprefix("```json").removesuffix("```").strip())
    except (OSError, ValueError, KeyError, IndexError) as exc:
        print(f"OpenRouter request failed ({type(exc).__name__}); recommendations unchanged.", file=sys.stderr)
        return 1
    valid_ids = {p["id"] for p in papers}
    items = []
    for raw in parsed.get("items", [])[:6]:
        if not isinstance(raw, dict) or any(k not in raw for k in REC_FIELDS):
            continue
        if not isinstance(raw["steps"], list) or not all(isinstance(x, str) for x in raw["steps"]):
            continue
        item = {k: raw[k] for k in REC_FIELDS}
        item["paper_ids"] = [i for i in raw["paper_ids"] if i in valid_ids]
        items.append(item)
    if not items:
        print("The model returned no usable recommendations; file unchanged.", file=sys.stderr)
        return 1
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    out = {"generated_at": now, "generator": model, "data_as_of": data["data_as_of"], "items": items}
    RECS_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(items)} recommendations to {RECS_FILE.relative_to(DASH.parent).as_posix()}. "
          "Review them, then run build.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
