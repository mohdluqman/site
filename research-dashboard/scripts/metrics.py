"""Compute research metrics from a Scopus CSV export; no third-party dependencies."""
import csv
import math
from pathlib import Path


def read_scopus(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"Title", "Year", "Cited by", "DOI", "EID"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required Scopus columns: {', '.join(sorted(missing))}")
        papers = []
        for row in reader:
            if not row.get("Title", "").strip():
                continue
            raw = (row.get("Cited by") or "0").strip()
            try:
                citations = int(raw or "0")
            except ValueError as exc:
                raise ValueError(f"Invalid citation count for {row['Title']}: {raw!r}") from exc
            if citations < 0:
                raise ValueError("Citation counts cannot be negative")
            year = int(row.get("Year") or 0)
            eid = (row.get("EID") or "").strip()
            doi = (row.get("DOI") or "").strip().lower().removeprefix("https://doi.org/")
            papers.append({
                "id": eid or doi or f"no-id-{len(papers)+1}",
                "title": row["Title"].strip(),
                "year": year,
                "citations": citations,
                "doi": doi,
                "eid": eid,
                "venue": (row.get("Source title") or "").strip(),
                "type": (row.get("Document Type") or "").strip(),
                "open_access": (row.get("Open Access") or "").strip(),
                "keywords": (row.get("Author Keywords") or "").strip(),
                "scopus_url": f"https://www.scopus.com/record/display.uri?eid={eid}" if eid else "",
                "doi_url": f"https://doi.org/{doi}" if doi else "",
            })
    ids = [p["id"] for p in papers]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate Scopus EIDs or identifiers in the CSV")
    return sorted(papers, key=lambda p: (-p["citations"], -p["year"], p["title"]))


def h_index(counts):
    return sum(c >= i for i, c in enumerate(sorted(counts, reverse=True), 1))


def g_index(counts):
    ranked = sorted(counts, reverse=True)
    total, g = 0, 0
    for k, c in enumerate(ranked, 1):
        total += c
        if total >= k*k:
            g = k
    return g


def gap(counts, target):
    ranked = sorted(counts, reverse=True)
    if target > len(ranked):
        return None
    return sum(max(0, target-c) for c in ranked[:target])


def metrics(papers):
    counts = [p["citations"] for p in papers]
    h = h_index(counts)
    total = sum(counts)
    ranks = []
    for i, p in enumerate(papers, 1):
        ranks.append({**p, "rank": i, "in_h_core": i <= h, "to_next": max(0, h+1-p["citations"]), "to_ten": max(0, 10-p["citations"])})
    return {
        "h_index": h, "g_index": g_index(counts), "i10_index": sum(c>=10 for c in counts),
        "total_citations": total, "publication_count": len(counts),
        "mean_citations": round(total / len(counts), 2) if counts else 0,
        "uncited_count": sum(c == 0 for c in counts),
        "ranked_publications": ranks,
        "target_gaps": [{"target": x, "minimum_additional_citations": gap(counts,x)} for x in range(h+1, min(15,len(counts))+1)],
    }


def signals(papers, m, target=10, as_of_year=None):
    """Short, rule-based action items. Heuristics, not forecasts."""
    h = m["h_index"]
    counts = [p["citations"] for p in papers]
    result = []
    nxt = gap(counts, h + 1)
    near = [p for p in papers if p["citations"] == h]
    if near and nxt is not None:
        result.append({"id": "near-h", "urgency": "Now", "level": "high",
            "title": f"h={h+1} is {nxt} citation{'s' if nxt != 1 else ''} away",
            "action": "Compare each paper's Scopus citations with Google Scholar. Where an indexed citing paper is missing, request a Scopus citation correction. Any one of these papers is enough.",
            "paper_ids": [p["id"] for p in near]})
    no_doi = [p for p in papers if not p["doi"]]
    if no_doi:
        result.append({"id": "missing-doi", "urgency": "Now", "level": "medium",
            "title": f"{len(no_doi)} paper{'s' if len(no_doi) != 1 else ''} without a DOI in Scopus",
            "action": "Find the DOI in the publisher's listing and request a Scopus metadata correction. Missing DOIs can stop citations from linking.",
            "paper_ids": [p["id"] for p in no_doi]})
    bridge = [p for p in papers if any(k in p["title"].lower() for k in ("crypto mining", "cryptomining", "secure data transmission", "fog-assisted"))]
    if bridge:
        result.append({"id": "reproducibility", "urgency": "Next 90 days", "level": "medium",
            "title": "Release code or data for one of these papers",
            "action": "Publish a tested, documented repository with a DOI (for example via Zenodo) and link it from the paper page and this site.",
            "paper_ids": [p["id"] for p in bridge]})
    year = as_of_year or max((p["year"] for p in papers), default=0)
    recent = [p for p in papers if p["year"] >= year - 1 and p["citations"] <= 1]
    if recent:
        result.append({"id": "recent-visibility", "urgency": "Next 90 days", "level": "low",
            "title": f"{len(recent)} recent paper{'s' if len(recent) != 1 else ''} with 0-1 citations",
            "action": "Check each has a DOI, an open version where the publisher allows it, and appears on ORCID and Google Scholar.",
            "paper_ids": [p["id"] for p in recent]})
    goal = gap(counts, target)
    result.append({"id": "goal", "urgency": "Long term", "level": "low",
        "title": f"h={target} needs at least {goal} more citations" if goal is not None else f"h={target} needs more indexed papers",
        "action": "See H-index targets for the per-paper split. Reassess after each new export.",
        "paper_ids": []})
    return result
