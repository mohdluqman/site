"""Metric correctness on a fake sample export. Runs only on your computer."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from metrics import read_scopus, metrics, signals, h_index, g_index, gap  # noqa: E402

FIXTURE = HERE / "fixtures" / "sample-export.csv"
HEADER = '"Title","Year","Cited by","DOI","EID"\n'


def write_csv(text):
    handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    handle.write(text)
    handle.close()
    return Path(handle.name)


ON_GITHUB = os.getenv("GITHUB_ACTIONS") == "true"


@unittest.skipIf(ON_GITHUB, "research data is processed only locally")
class SampleExport(unittest.TestCase):
    """The fixture mirrors the citation spread of the 2026-11-08 export."""

    def setUp(self):
        self.papers = read_scopus(FIXTURE)
        self.m = metrics(self.papers)

    def test_headline_metrics(self):
        self.assertEqual(self.m["publication_count"], 15)
        self.assertEqual(self.m["total_citations"], 67)
        self.assertEqual(self.m["h_index"], 5)
        self.assertEqual(self.m["g_index"], 7)
        self.assertEqual(self.m["i10_index"], 2)
        self.assertEqual(self.m["uncited_count"], 3)
        self.assertEqual(self.m["mean_citations"], 4.47)

    def test_h_index_gaps(self):
        counts = [p["citations"] for p in self.papers]
        self.assertEqual([gap(counts, t) for t in range(6, 11)], [1, 5, 12, 23, 38])
        gaps = {g["target"]: g["minimum_additional_citations"] for g in self.m["target_gaps"]}
        self.assertEqual(gaps[6], 1)
        self.assertEqual(gaps[10], 38)

    def test_ranked_most_cited_first(self):
        ranked = self.m["ranked_publications"]
        self.assertEqual([p["rank"] for p in ranked], list(range(1, 16)))
        self.assertEqual(ranked[0]["citations"], 13)
        self.assertEqual(sum(p["in_h_core"] for p in ranked), 5)

    def test_signals(self):
        by_id = {s["id"]: s for s in signals(self.papers, self.m, 10, as_of_year=2026)}
        self.assertEqual(len(by_id["near-h"]["paper_ids"]), 3)
        self.assertEqual(by_id["near-h"]["title"], "h=6 is 1 citation away")
        self.assertEqual(len(by_id["missing-doi"]["paper_ids"]), 1)
        self.assertEqual(len(by_id["recent-visibility"]["paper_ids"]), 4)
        self.assertIn("38", by_id["goal"]["title"])

    def test_identifiers_and_links(self):
        paper = next(p for p in self.papers if p["doi"])
        self.assertEqual(paper["doi"], paper["doi"].lower())
        self.assertTrue(paper["doi_url"].startswith("https://doi.org/"))
        self.assertTrue(paper["scopus_url"].endswith(paper["eid"]))


class EdgeCases(unittest.TestCase):
    def test_small_inputs(self):
        self.assertEqual(h_index([]), 0)
        self.assertEqual(h_index([0, 0]), 0)
        self.assertEqual(h_index([3, 3, 3]), 3)
        self.assertEqual(g_index([10, 0, 0]), 3)
        self.assertIsNone(gap([10, 9], 3))
        self.assertEqual(metrics([])["mean_citations"], 0)


@unittest.skipIf(ON_GITHUB, "research data is processed only locally")
class Validation(unittest.TestCase):
    def test_missing_required_column(self):
        with self.assertRaises(ValueError):
            read_scopus(write_csv('"Title","Year"\n"A","2020"\n'))

    def test_negative_citations(self):
        with self.assertRaises(ValueError):
            read_scopus(write_csv(HEADER + '"A","2020","-1","","2-s2.0-1"\n'))

    def test_non_numeric_citations(self):
        with self.assertRaises(ValueError):
            read_scopus(write_csv(HEADER + '"A","2020","many","","2-s2.0-1"\n'))

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            read_scopus(write_csv(HEADER + '"A","2020","1","","2-s2.0-1"\n"B","2021","2","","2-s2.0-1"\n'))

    def test_blank_titles_skipped_and_doi_normalised(self):
        papers = read_scopus(write_csv(HEADER + '"","2020","1","","2-s2.0-1"\n'
                                       '"B","2021","2","https://doi.org/10.1/ABC","2-s2.0-2"\n'))
        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0]["doi"], "10.1/abc")


if __name__ == "__main__":
    unittest.main()
