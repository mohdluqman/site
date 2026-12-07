#!/usr/bin/env python3
"""Import a Scopus CSV export into the dashboard's public data file.

Run this on your computer after saving a new export. The raw CSV
(research-dashboard/input/scopus.csv) is git-ignored and never leaves your
machine. This script writes only whitelisted fields, the same ones the page
shows, to research-dashboard/data/scopus.json, plus a small dated snapshot
of citation counts in research-dashboard/snapshots/.

    python research-dashboard/scripts/import_scopus.py
    python research-dashboard/scripts/build.py
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from metrics import read_scopus, metrics  # noqa: E402

DASH = HERE.parent
ROOT = DASH.parent
DEFAULT_INPUT = DASH / "input" / "scopus.csv"
DATA_FILE = DASH / "data" / "scopus.json"
SNAPSHOTS = DASH / "snapshots"

# The only per-paper fields that leave your computer. Abstracts, references,
# author lists, affiliations and correspondence addresses are never copied.
PUBLIC_FIELDS = ("id", "title", "year", "venue", "type", "open_access", "keywords",
                 "citations", "doi", "eid")


class ImportError_(Exception):
    """A problem the person running the import can fix."""


def load_as_of():
    config = json.loads((DASH / "config.json").read_text(encoding="utf-8"))
    as_of = str(config.get("data_as_of", ""))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", as_of):
        raise ImportError_(f"config.json data_as_of must be a YYYY-MM-DD date, got {as_of!r}")
    return as_of


def public_dataset(papers, as_of):
    return {
        "source": "Scopus",
        "data_as_of": as_of,
        "papers": [{k: p[k] for k in PUBLIC_FIELDS} for p in papers],
    }


def save_snapshot(as_of, papers, replace=False):
    record = {
        "data_as_of": as_of,
        "metrics": {k: v for k, v in metrics(papers).items() if k != "ranked_publications"},
        "papers": [{"id": p["id"], "citations": p["citations"]} for p in papers],
    }
    path = SNAPSHOTS / f"scopus-{as_of}.json"
    if path.exists() and not replace:
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            existing = None
        if existing is not None and existing.get("papers") != record["papers"]:
            raise ImportError_(
                f"{path.relative_to(ROOT).as_posix()} already holds different citation data for {as_of}. "
                "If this is a new export, set data_as_of in research-dashboard/config.json to the "
                "export date. To overwrite that date on purpose, rerun with --replace-snapshot.")
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    return path


def run(input_path=DEFAULT_INPUT, replace_snapshot=False, data_file=DATA_FILE, snapshot=True):
    input_path = Path(input_path)
    if not input_path.exists():
        raise ImportError_(
            f"Scopus export not found at {input_path}.\n"
            "  It is git-ignored on purpose, so a fresh clone will not have it.\n"
            "  Export your documents from Scopus as CSV and save the file as\n"
            "  research-dashboard/input/scopus.csv (or pass --input PATH).")
    as_of = load_as_of()
    papers = read_scopus(input_path)
    if snapshot:
        save_snapshot(as_of, papers, replace=replace_snapshot)
    dataset = public_dataset(papers, as_of)
    data_file = Path(data_file)
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8", newline="\n")
    return dataset


def main():
    parser = argparse.ArgumentParser(description="Import a Scopus CSV into research-dashboard/data/scopus.json.")
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Scopus CSV export")
    parser.add_argument("--replace-snapshot", action="store_true",
                        help="Overwrite an existing snapshot with the same data_as_of date")
    args = parser.parse_args()
    if os.getenv("GITHUB_ACTIONS") == "true":
        print("This script reads research data and runs only on your computer, never on GitHub.", file=sys.stderr)
        return 2
    try:
        dataset = run(args.input, replace_snapshot=args.replace_snapshot)
    except (ImportError_, ValueError) as exc:
        print(f"Import stopped: {exc}", file=sys.stderr)
        return 2
    total = sum(p["citations"] for p in dataset["papers"])
    print(f"Imported {len(dataset['papers'])} papers, {total} citations, data as of {dataset['data_as_of']} "
          "-> research-dashboard/data/scopus.json")
    print("Next: python research-dashboard/scripts/build.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
