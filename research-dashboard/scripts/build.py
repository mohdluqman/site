#!/usr/bin/env python3
"""Build ONLY the hidden /my-research/ page. It never touches the rest of the site.

Inputs (all committed, none private):
  research-dashboard/data/scopus.json            public paper data (from import_scopus.py)
  research-dashboard/data/recommendations.json   dated LLM recommendations
  research-dashboard/content/strategies.md       your strategy reminders
  research-dashboard/config.json, templates/

Output: my-research/{index.html,research.css,research.js} at the repository root.
The main site has its own builder (scripts/build.py); neither calls the other.

    python research-dashboard/scripts/build.py
Standard library only (Python 3.9+).
"""
import argparse
import datetime
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from metrics import metrics, signals  # noqa: E402

DASH = HERE.parent
ROOT = DASH.parent
DATA_FILE = DASH / "data" / "scopus.json"
RECS_FILE = DASH / "data" / "recommendations.json"
DEFAULT_OUTPUT = ROOT / "my-research"

PAPER_FIELDS = ("id", "title", "year", "venue", "type", "open_access", "keywords",
                "citations", "doi", "eid")
PUBLIC_PAPER_FIELDS = PAPER_FIELDS + ("rank", "in_h_core", "doi_url", "scopus_url")
REC_FIELDS = ("id", "title", "why", "steps", "paper_ids", "effort", "when")


class BuildError(Exception):
    """A problem the person running the build can fix."""


def read_text(path):
    # Git on Windows may check files out with CRLF line endings.
    return Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")


def inline_markdown(text):
    text = html.escape(text, quote=True)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", text)
    return text


def render_markdown(text):
    """Small renderer: front matter, ## headings, - lists, paragraphs, **bold**, *italic*, links."""
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        text = text[4:].split("\n---\n", 1)[1]
    out, items, para = [], [], []

    def flush():
        if para:
            out.append(f"<p>{inline_markdown(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline_markdown(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in text.strip().split("\n"):
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("#"):
            flush()
            level = min(4, max(3, len(line) - len(line.lstrip("#")) + 1))
            out.append(f"<h{level}>{inline_markdown(line.lstrip('#').strip())}</h{level}>")
        elif line.startswith(("- ", "* ")):
            if para:
                flush()
            items.append(line[2:].strip())
        elif items and raw.startswith(("  ", "\t")):
            items[-1] += " " + line
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def load_config():
    return json.loads(read_text(DASH / "config.json"))


def load_papers():
    if not DATA_FILE.exists():
        raise BuildError("research-dashboard/data/scopus.json is missing. Run "
                         "python research-dashboard/scripts/import_scopus.py first.")
    data = json.loads(read_text(DATA_FILE))
    papers = []
    for p in data.get("papers", []):
        extra = set(p) - set(PAPER_FIELDS)
        if extra:
            raise BuildError(f"data/scopus.json has unexpected fields {sorted(extra)}; re-run the importer.")
        if not isinstance(p.get("citations"), int) or p["citations"] < 0:
            raise BuildError(f"Invalid citation count for {p.get('title')!r}")
        paper = dict(p)
        paper["doi_url"] = f"https://doi.org/{p['doi']}" if p.get("doi") else ""
        paper["scopus_url"] = f"https://www.scopus.com/record/display.uri?eid={p['eid']}" if p.get("eid") else ""
        papers.append(paper)
    papers.sort(key=lambda p: (-p["citations"], -p["year"], p["title"]))
    return data, papers


def load_recommendations(paper_ids):
    if not RECS_FILE.exists():
        return None
    recs = json.loads(read_text(RECS_FILE))
    for key in ("generated_at", "generator", "data_as_of", "items"):
        if key not in recs:
            raise BuildError(f"data/recommendations.json is missing '{key}'")
    try:
        datetime.datetime.fromisoformat(recs["generated_at"])
    except ValueError as exc:
        raise BuildError("data/recommendations.json generated_at must be an ISO date-time") from exc
    clean = []
    for item in recs["items"]:
        missing = [k for k in REC_FIELDS if k not in item]
        if missing:
            raise BuildError(f"Recommendation {item.get('id')!r} is missing {missing}")
        unknown = [i for i in item["paper_ids"] if i not in paper_ids]
        if unknown:
            raise BuildError(f"Recommendation {item['id']!r} cites unknown paper IDs {unknown}")
        clean.append({k: item[k] for k in REC_FIELDS})
    return {"generated_at": recs["generated_at"], "generator": recs["generator"],
            "data_as_of": recs["data_as_of"], "items": clean}


def pretty_date(iso_date):
    d = datetime.date.fromisoformat(iso_date)
    return f"{d.day} {d.strftime('%b %Y')}"


def build(output_dir=DEFAULT_OUTPUT):
    config = load_config()
    data, papers = load_papers()
    as_of = data["data_as_of"]
    target = int(config.get("target_h_index", 10))
    m = metrics(papers)
    s = signals(papers, m, target, as_of_year=int(as_of[:4]))
    ids = {p["id"] for p in papers}
    dataset = {
        "source": data.get("source", "Scopus"),
        "data_as_of": as_of,
        "target_h_index": target,
        "table_targets": [int(t) for t in config.get("table_targets", [6, 15])],
        "metrics": {k: v for k, v in m.items() if k != "ranked_publications"},
        "papers": [{k: p[k] for k in PUBLIC_PAPER_FIELDS} for p in m["ranked_publications"]],
        "signals": s,
        "recommendations": load_recommendations(ids),
    }
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    embedded = (json.dumps(dataset, ensure_ascii=False, separators=(",", ":"))
                .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))
    page = (read_text(DASH / "templates" / "index.html")
            .replace("{{UPDATED}}", html.escape(pretty_date(as_of)))
            .replace("{{SOURCE}}", html.escape(dataset["source"]))
            .replace("{{STRATEGIES}}", render_markdown(read_text(DASH / "content" / "strategies.md")))
            .replace("{{DATA}}", embedded))
    (output_dir / "index.html").write_text(page, encoding="utf-8", newline="\n")
    for asset in ("research.css", "research.js"):
        shutil.copyfile(DASH / "templates" / asset, output_dir / asset)
    return dataset


def main():
    parser = argparse.ArgumentParser(description="Build only the hidden /my-research/ page.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT),
                        help="Output folder (default: my-research/ at the repository root)")
    args = parser.parse_args()
    if os.getenv("GITHUB_ACTIONS") == "true":
        print("This script reads research data and runs only on your computer, never on GitHub.", file=sys.stderr)
        return 2
    output = Path(args.output)
    if not output.is_absolute():
        output = Path.cwd() / output
    try:
        dataset = build(output)
    except (BuildError, ValueError, KeyError) as exc:
        print(f"Build stopped: {exc}", file=sys.stderr)
        return 2
    m = dataset["metrics"]
    recs = dataset["recommendations"]
    rec_note = f"{len(recs['items'])} recommendations from {recs['generated_at']}" if recs else "no recommendations file"
    try:
        shown = output.relative_to(ROOT).as_posix()
    except ValueError:
        shown = output
    print(f"Built {shown} | data as of {dataset['data_as_of']} | h={m['h_index']} | "
          f"citations={m['total_citations']} | papers={m['publication_count']} | {rec_note}")
    if recs and recs["data_as_of"] != dataset["data_as_of"]:
        print("Note: recommendations were written for older data. Regenerate them.")
    if output.resolve() == DEFAULT_OUTPUT.resolve():
        print("Preview: python -m http.server 8000   then open http://localhost:8000/my-research/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
