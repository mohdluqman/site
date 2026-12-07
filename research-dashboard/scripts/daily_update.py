#!/usr/bin/env python3
"""Daily Scopus check: refresh citation counts, rebuild the dashboard and push.

Runs on your computer only (Windows Task Scheduler, see research-dashboard/README.md).
It reads your Elsevier API key from the ELSEVIEWER_API_KEY environment variable and,
if your institution needs it, a token from ELSEVIER_INSTTOKEN. Neither is ever written
to disk, logged or committed.

What it does:
  1. git pull --ff-only, so it works on the latest master.
  2. Asks the Scopus Search API for every document of the author in config.json.
  3. Compares citation counts and the document list with data/scopus.json.
  4. No change: logs it and stops. Nothing is committed.
  5. Change: sets data_as_of to today, writes data/scopus.json and a dated snapshot,
     rebuilds /my-research/, runs the tests, then commits only those files and pushes.

Safety stops (nothing is written or pushed): API errors, an empty result, or fewer
documents than are already published (a paper never disappears because of a bad
response). Run with --dry-run to see what would change.

    python research-dashboard/scripts/daily_update.py --dry-run
    python research-dashboard/scripts/daily_update.py
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import import_scopus  # noqa: E402
from metrics import metrics  # noqa: E402

DASH = HERE.parent
ROOT = DASH.parent
CONFIG = DASH / "config.json"
DATA_FILE = import_scopus.DATA_FILE
KEY_VAR = "ELSEVIEWER_API_KEY"
TOKEN_VAR = "ELSEVIER_INSTTOKEN"
API = "https://api.elsevier.com/content/search/scopus"
LOG = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "research-dashboard" / "daily-update.log"
# No console windows when run by Task Scheduler through pythonw.exe.
NO_WINDOW = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
COMMIT_PATHS = ["research-dashboard/config.json", "research-dashboard/data/scopus.json",
                "research-dashboard/snapshots", "my-research"]


class Stop(Exception):
    """A reason to stop without changing anything."""


def log(message):
    line = f"{datetime.datetime.now().isoformat(timespec='seconds')} {message}"
    if sys.stdout:  # None under pythonw.exe
        print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def git(*args, check=True):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, **NO_WINDOW)
    if check and result.returncode != 0:
        raise Stop(f"git {' '.join(args)} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


def fetch_documents(author_id, key, token=None):
    """Return the Scopus search entries for one author, following pagination."""
    headers = {"X-ELS-APIKey": key, "Accept": "application/json"}
    if token:
        headers["X-ELS-Insttoken"] = token
    entries, start = [], 0
    while True:
        query = urllib.parse.urlencode({"query": f"AU-ID({author_id})", "count": 25, "start": start,
                                        "view": "STANDARD"})
        request = urllib.request.Request(f"{API}?{query}", headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            hint = {401: "the key was rejected or needs your institution's network or ELSEVIER_INSTTOKEN",
                    403: "the key has no access to Scopus Search from this network",
                    429: "the API quota is used up for now"}.get(exc.code, "see the Elsevier developer portal")
            raise Stop(f"Scopus API returned HTTP {exc.code}: {hint}") from None
        except urllib.error.URLError as exc:
            raise Stop(f"Could not reach the Scopus API: {exc.reason}") from None
        results = body.get("search-results", {})
        page = [e for e in results.get("entry", []) if "error" not in e]
        entries += page
        total = int(results.get("opensearch:totalResults", 0) or 0)
        start += len(page)
        if not page or start >= total:
            return entries


def to_paper(entry, previous=None):
    """Turn one API entry into the dashboard's public paper record."""
    eid = entry.get("eid", "").strip()
    if not eid:
        raise Stop("An API entry has no EID")
    citations = int(entry.get("citedby-count") or 0)
    if previous:
        # Keep the richer CSV fields (keywords, open-access detail); refresh the count.
        return {**previous, "citations": citations}
    doi = (entry.get("prism:doi") or "").strip().lower()
    year = int((entry.get("prism:coverDate") or "0")[:4] or 0)
    return {
        "id": eid, "title": (entry.get("dc:title") or "").strip(), "year": year,
        "venue": (entry.get("prism:publicationName") or "").strip(),
        "type": (entry.get("subtypeDescription") or "").strip(),
        "open_access": "All Open Access" if str(entry.get("openaccessFlag")).lower() == "true" else "",
        "keywords": "", "citations": citations, "doi": doi, "eid": eid,
    }


def merge(current, entries):
    """Return (new paper list, list of human-readable changes)."""
    known = {p["eid"]: p for p in current["papers"]}
    seen, papers, changes = set(), [], []
    for entry in entries:
        eid = entry.get("eid", "").strip()
        if eid in seen:
            continue
        seen.add(eid)
        paper = to_paper(entry, known.get(eid))
        papers.append(paper)
        old = known.get(eid)
        if old is None:
            changes.append(f"new paper: {paper['title'][:70]} ({paper['citations']} citations)")
        elif old["citations"] != paper["citations"]:
            changes.append(f"{old['citations']} -> {paper['citations']}: {paper['title'][:70]}")
    missing = [p for eid, p in known.items() if eid not in seen]
    if missing:
        raise Stop(f"Scopus returned {len(seen)} documents but {len(missing)} published paper(s) are missing "
                   f"(first: {missing[0]['title'][:60]}). Not updating; check the profile by hand.")
    papers.sort(key=lambda p: (-p["citations"], -p["year"], p["title"]))
    return papers, changes


def write_update(papers, today):
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    config["data_as_of"] = today
    CONFIG.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")
    dataset = import_scopus.public_dataset(papers, today)
    dataset["origin"] = "Scopus Search API"
    DATA_FILE.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    import_scopus.save_snapshot(today, papers, replace=True)


def run(args):
    if os.getenv("GITHUB_ACTIONS") == "true":
        raise Stop("This script uses your API key and runs only on your computer, never on GitHub.")
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    author_id = str(config.get("scopus_author_id", "")).strip()
    if not author_id.isdigit():
        raise Stop("Set scopus_author_id in research-dashboard/config.json")
    if args.response:
        entries = json.loads(Path(args.response).read_text(encoding="utf-8"))["search-results"]["entry"]
    else:
        key = os.getenv(KEY_VAR, "").strip()
        if not key:
            raise Stop(f"{KEY_VAR} is not set. Set it once with: setx {KEY_VAR} \"<your key>\"")
        if not args.dry_run and not args.no_git:
            git("pull", "--ff-only", "--quiet")
        entries = fetch_documents(author_id, key, os.getenv(TOKEN_VAR, "").strip() or None)
    if not entries:
        raise Stop("Scopus returned no documents. Not updating.")

    current = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    papers, changes = merge(current, entries)
    total = sum(p["citations"] for p in papers)
    h = metrics(papers)["h_index"]
    if not changes:
        log(f"No change: {len(papers)} papers, {total} citations, h={h}.")
        return 0
    for change in changes:
        log("  " + change)
    if args.dry_run:
        log(f"Dry run: would update to {len(papers)} papers, {total} citations, h={h}.")
        return 0

    today = datetime.date.today().isoformat()
    write_update(papers, today)
    for step in (["research-dashboard/scripts/build.py"],
                 ["-m", "unittest", "discover", "-s", "research-dashboard/tests", "-q"]):
        result = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), *step], cwd=ROOT,
                                capture_output=True, text=True, **NO_WINDOW)
        if result.returncode != 0:
            raise Stop(f"{' '.join(step)} failed, nothing committed. Output:\n{result.stdout}\n{result.stderr}")
    log(f"Updated to {len(papers)} papers, {total} citations, h={h} (data as of {today}).")
    if any("new paper" in c for c in changes):
        log("  A new paper has no article page yet: add content/papers/<slug>.md and rebuild the site.")
    if args.no_git:
        return 0
    git("add", "--", *COMMIT_PATHS)
    staged = git("diff", "--cached", "--name-only").splitlines()
    if any(name.lower().endswith(".csv") for name in staged):
        git("reset", "--quiet")
        raise Stop("A CSV file was staged. Refusing to commit.")
    if not staged:
        log("Nothing to commit after the rebuild.")
        return 0
    git("commit", "--quiet", "-m", f"Daily Scopus update {today}: {total} citations, h={h}")
    git("push", "--quiet", "origin", "HEAD:master")
    log(f"Committed and pushed {git('rev-parse', '--short', 'HEAD')}.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Refresh Scopus citation data and publish the dashboard.")
    parser.add_argument("--dry-run", action="store_true", help="show what would change; write nothing")
    parser.add_argument("--no-git", action="store_true", help="update and rebuild but do not pull, commit or push")
    parser.add_argument("--response", help=argparse.SUPPRESS)  # saved API response, for offline tests
    args = parser.parse_args()
    try:
        return run(args)
    except Stop as exc:
        log(f"Stopped: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
