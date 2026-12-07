"""Pre-deploy guards for the hidden /my-research/ page.

Run on your computer before every push (the optional pre-push hook does this).
On GitHub only the page and workflow checks run: anything that reads research
data is skipped there, because research data is processed only locally.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DASH = HERE.parent
ROOT = DASH.parent
PAGE = ROOT / "my-research" / "index.html"
WORKFLOWS = ROOT / ".github" / "workflows"
sys.path.insert(0, str(DASH / "scripts"))
import build  # noqa: E402
import import_scopus  # noqa: E402

ON_GITHUB = os.getenv("GITHUB_ACTIONS") == "true"
LOCAL_ONLY = unittest.skipIf(ON_GITHUB, "research data is processed only on your computer")

# Raw-export columns that must never appear in anything published or committed.
FORBIDDEN_KEYS = {"abstract", "references", "authors", "author full names", "affiliations",
                  "authors with affiliations", "correspondence address", "index keywords"}
SKIP_DIRS = {".git", "my-research", "research-dashboard", "_site", ".converted", ".staged", "node_modules"}


def git(*args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")  # never leave .lock files behind
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, env=env)


def git_available():
    try:
        return git("rev-parse", "--is-inside-work-tree").stdout.strip() == "true"
    except OSError:
        return False


def read(path):
    return Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")


def embedded_dataset(page_text):
    match = re.search(r'<script type="application/json" id="research-dataset">(.*?)</script>', page_text, re.S)
    if not match:
        raise AssertionError("my-research/index.html has no embedded dataset")
    return json.loads(match.group(1))


def block(text, pattern):
    match = re.search(pattern, text, re.S)
    return match.group(0) if match else None


def all_keys(value):
    if isinstance(value, dict):
        for key, inner in value.items():
            yield key
            yield from all_keys(inner)
    elif isinstance(value, list):
        for inner in value:
            yield from all_keys(inner)


@unittest.skipUnless(git_available(), "git is not available here")
class RawExportStaysLocal(unittest.TestCase):
    def test_raw_export_is_git_ignored(self):
        result = git("check-ignore", "-q", "research-dashboard/input/scopus.csv")
        self.assertEqual(result.returncode, 0, "research-dashboard/input/scopus.csv is NOT ignored by git")

    def test_no_raw_export_is_tracked_or_staged(self):
        tracked = git("ls-files", "--cached").stdout.splitlines()
        inputs = [p for p in tracked if p.startswith("research-dashboard/input/") and p != "research-dashboard/input/README.md"]
        self.assertEqual(inputs, [], f"Raw files are tracked by git: {inputs}. Run: git rm --cached <file>")
        scopus_named = [p for p in tracked if re.search(r"(^|/)scopus[^/]*\.csv$", p, re.I)]
        self.assertEqual(scopus_named, [], f"Scopus CSVs are tracked by git: {scopus_named}")
        for path in tracked:
            if path.lower().endswith(".csv") and not path.startswith("research-dashboard/tests/fixtures/"):
                with open(ROOT / path, encoding="utf-8-sig", errors="replace") as handle:
                    header = handle.readline().lower()
                self.assertFalse("abstract" in header or "references" in header,
                                 f"{path} looks like a full Scopus export and is tracked by git")


class PageIsBuiltAndHidden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not PAGE.exists():
            raise AssertionError("my-research/index.html is missing. Run: python research-dashboard/scripts/build.py")
        cls.page = read(PAGE)
        cls.data = embedded_dataset(cls.page)

    def test_assets_present(self):
        for name in ("research.css", "research.js"):
            self.assertTrue((ROOT / "my-research" / name).exists(), f"my-research/{name} is missing")

    def test_noindex(self):
        self.assertIn('<meta name="robots" content="noindex,nofollow,noarchive">', self.page)

    def test_only_whitelisted_paper_fields(self):
        allowed = set(build.PUBLIC_PAPER_FIELDS)
        for paper in self.data["papers"]:
            self.assertLessEqual(set(paper), allowed, f"Unexpected fields published: {set(paper) - allowed}")
        leaked = {k.lower() for k in all_keys(self.data)} & FORBIDDEN_KEYS
        self.assertEqual(leaked, set(), f"Raw-export fields found in the page: {leaked}")

    def test_no_secrets(self):
        for path in (ROOT / "my-research").iterdir():
            text = path.read_text(encoding="utf-8", errors="replace")
            self.assertNotIn("sk-or-", text, f"Possible OpenRouter key in {path.name}")
            self.assertNotIn("OPENROUTER_API_KEY", text, f"Key variable name in {path.name}")

    def test_header_and_footer_match_site(self):
        home = read(ROOT / "index.html")
        for name, pattern in (("header", r'<header class="site-head">.*?</header>'),
                              ("footer", r'<footer class="wrap footer">.*?</footer>')):
            self.assertIsNotNone(block(home, pattern), f"Could not find the site {name} in index.html")
            self.assertEqual(block(self.page, pattern), block(home, pattern),
                             f"Dashboard {name} differs from the homepage. Update research-dashboard/templates/index.html.")

    def test_recommendations_carry_a_timestamp(self):
        recs = self.data.get("recommendations")
        if recs:
            for key in ("generated_at", "generator", "data_as_of"):
                self.assertTrue(recs.get(key), f"Recommendations are missing {key}")


class NotLinkedFromSite(unittest.TestCase):
    def test_not_in_sitemaps(self):
        for sitemap in (ROOT / "sitemap.xml", ROOT / "dist" / "sitemap.xml"):
            if sitemap.exists():
                self.assertNotIn("my-research", read(sitemap), f"{sitemap.relative_to(ROOT)} lists /my-research/")

    def test_not_linked_from_other_pages(self):
        offenders = []
        for path in ROOT.rglob("*"):
            rel = path.relative_to(ROOT)
            if rel.parts and rel.parts[0] in SKIP_DIRS:
                continue
            if path.suffix.lower() in {".html", ".xml", ".txt"} and path.is_file():
                if "my-research" in path.read_text(encoding="utf-8", errors="replace"):
                    offenders.append(rel.as_posix())
        self.assertEqual(offenders, [], f"These files link to /my-research/: {offenders}")

    def test_main_builder_untouched(self):
        self.assertNotIn("my-research", read(ROOT / "scripts" / "build.py"))


class WorkflowsStaySeparate(unittest.TestCase):
    """Main site builds on push; the dashboard publishes only when run by hand; neither reads research data."""

    def test_dashboard_workflow_is_manual_only(self):
        text = read(WORKFLOWS / "research-dashboard.yml")
        triggers = text.split("\non:", 1)[1].split("\npermissions:", 1)[0]
        self.assertIn("workflow_dispatch", triggers)
        for event in ("push", "pull_request", "schedule"):
            self.assertNotIn(f"{event}:", triggers, f"research-dashboard.yml must not run on {event}")

    def test_main_workflow_runs_on_push_but_ignores_dashboard_files(self):
        text = read(WORKFLOWS / "deploy.yml")
        self.assertIn("push:", text)
        for path in ("research-dashboard/**", "my-research/**", ".github/workflows/research-dashboard.yml"):
            self.assertIn(f"'{path}'", text, f"deploy.yml should ignore {path}")

    def test_no_workflow_reads_research_data(self):
        for wf in WORKFLOWS.glob("*.yml"):
            text = read(wf)
            for script in ("import_scopus.py", "research-dashboard/scripts/build.py", "scripts/ai.py", "input/scopus.csv"):
                self.assertNotIn(script, text, f"{wf.name} must not run {script} on GitHub")


@LOCAL_ONLY
class CommittedFilesAreCurrent(unittest.TestCase):
    def test_public_data_has_only_whitelisted_fields(self):
        data = json.loads(read(build.DATA_FILE))
        for paper in data["papers"]:
            self.assertLessEqual(set(paper), set(build.PAPER_FIELDS))

    def test_page_matches_a_fresh_build(self):
        out = Path(tempfile.mkdtemp())
        try:
            fresh = build.build(out)
            committed = embedded_dataset(read(PAGE))
            self.assertEqual(committed, fresh, "my-research/ is out of date. Run: python research-dashboard/scripts/build.py")
            self.assertEqual(read(out / "index.html"), read(PAGE), "my-research/index.html is out of date. Rebuild.")
            for name in ("research.css", "research.js"):
                self.assertEqual(read(out / name), read(ROOT / "my-research" / name),
                                 f"my-research/{name} is out of date. Rebuild before pushing.")
        finally:
            shutil.rmtree(out, ignore_errors=True)

    @unittest.skipUnless(import_scopus.DEFAULT_INPUT.exists(), "raw Scopus export not present")
    def test_public_data_matches_the_raw_export(self):
        if "origin" in json.loads(read(build.DATA_FILE)):
            self.skipTest("data/scopus.json was refreshed from the Scopus API, not from the CSV")
        out = Path(tempfile.mkdtemp()) / "scopus.json"
        try:
            fresh = import_scopus.run(import_scopus.DEFAULT_INPUT, data_file=out, snapshot=False)
            self.assertEqual(json.loads(read(build.DATA_FILE)), fresh,
                             "data/scopus.json is out of date. Run: python research-dashboard/scripts/import_scopus.py")
        finally:
            shutil.rmtree(out.parent, ignore_errors=True)

    def test_import_drops_raw_fields(self):
        out = Path(tempfile.mkdtemp()) / "scopus.json"
        try:
            import_scopus.run(HERE / "fixtures" / "sample-export.csv", data_file=out, snapshot=False)
            text = read(out)
            for marker in ("FAKE-ABSTRACT-TEXT", "FAKE-REFERENCE-LIST", "Example A."):
                self.assertNotIn(marker, text)
        finally:
            shutil.rmtree(out.parent, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
