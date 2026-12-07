# Hidden research dashboard (`/my-research/`)

A single static page at **https://mohdluqman.com/my-research/** with six tabs:

- **Priorities:** rule-based action items.
- **Recommendations:** LLM-written, dated.
- **H-index targets:** which papers need how many citations for h = 6 to 15.
- **Publications:** search, filter, sort.
- **Metrics:** chart and indicators.
- **Strategies:** your editable reminder list.

How it is kept apart from the rest of the site:

- **Hidden, not private.** It is not in the site menu or `sitemap.xml` and is marked `noindex`, but anyone with the link can open it. This repository is public too.
- **Research data is processed only on your computer.**
  - The Scopus export is git-ignored.
  - The importer, the builder and the optional AI script refuse to run on GitHub.
  - No workflow reads research data.
- **Separate builders.** `scripts/build.py` builds the main site. `research-dashboard/scripts/build.py` builds only `/my-research/`. Neither calls the other.

## Folder layout

```text
research-dashboard/
  config.json               data_as_of (export date), h-index goal, table range (h=6..15)
  input/scopus.csv          YOUR EXPORT: git-ignored, never committed
  data/scopus.json          public paper fields only (made by the importer), committed
  data/recommendations.json dated LLM recommendations, committed
  content/strategies.md     your strategy list (edit freely, Markdown)
  snapshots/                one small file per export date (paper IDs + citation counts)
  scripts/import_scopus.py  LOCAL: CSV -> data/scopus.json
  scripts/build.py          LOCAL: data -> my-research/
  scripts/ai.py             LOCAL, optional: regenerate recommendations via OpenRouter
  scripts/metrics.py        h-index, g-index, i10, gaps, rule-based priorities
  templates/                page HTML, CSS, JavaScript
  tests/                    metric tests (fake data) and publish guards
  hooks/pre-push            optional hook: blocks a push when the checks fail
my-research/                GENERATED page, committed, published at /my-research/
```

## How publishing works

| What changed | What happens |
|---|---|
| Main site (`content/`, `scripts/`, `assets/` …) | **Build and deploy main site** runs automatically on push. It builds with `scripts/build.py`, commits the generated pages, and deploys the whole site. |
| Dashboard (`research-dashboard/`, `my-research/`) | Nothing runs on push. Open **Actions → Publish research dashboard → Run workflow** to publish. It checks the committed page and deploys the whole site. It never builds from research data. |

Both workflows deploy the whole site: the main pages plus the committed `my-research/`. That means a later main-site deploy also carries whatever dashboard page is committed at that time.

**Required once:** in **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions**. Until then, Pages keeps publishing the `master` branch root directly and the workflows' deploy step fails.

## One-time setup

You need **Python 3.9 or newer**; the dashboard needs no packages. Check with `python --version`. If Python is missing, install it from python.org or with `winget install Python.Python.3.12`. On Windows, `py` also works in place of `python`.

Recommended: run the checks automatically before every push.

```powershell
cd C:\Users\luqman\Documents\GitHub\site
git config core.hooksPath research-dashboard/hooks
```

On macOS/Linux, also run `chmod +x research-dashboard/hooks/pre-push`.

## Update the dashboard and check it locally

All commands run from the repository root (PowerShell shown; macOS/Linux use `python3` and `/`).

```powershell
cd C:\Users\luqman\Documents\GitHub\site
python research-dashboard\scripts\import_scopus.py         # only after a new export
python research-dashboard\scripts\build.py
python -m unittest discover -s research-dashboard\tests -v
python -m http.server 8000
```

Then open **http://localhost:8000/my-research/** and stop the server with `Ctrl+C`. Serve the repository root, because the page loads `/assets/site.css` from there. Opening the file directly will not load the styles.

What to look at:

- The header, menu and footer match http://localhost:8000/, and the menu has **no** link to this page.
- Every tab opens:
  - Recommendations shows a **Current** badge and its last-updated time.
  - H-index targets lists each paper's extra citations for h=6 to h=15.
  - Metrics shows the chart; hovering a bar shows the paper.
- Publications: search, filter, sort and paging work.
- Phone width: press `F12`, then `Ctrl+Shift+M`. The tab row and the targets table scroll sideways, and nothing else overflows.

All tests must end with `OK`. Among other things they confirm that:

- the export is ignored by git;
- `data/scopus.json` holds only public fields and matches your export;
- the committed page matches a fresh build;
- the header and footer match the homepage;
- the workflow triggers follow the rules above.

## Import a new Scopus export

1. Export your documents from Scopus as CSV and save it as `research-dashboard/input/scopus.csv`.
2. Set `data_as_of` in `research-dashboard/config.json` to the export date (`YYYY-MM-DD`). The importer refuses to overwrite an earlier date's snapshot with different numbers. Use `--replace-snapshot` only to correct a snapshot on purpose.
3. Run the importer, the build and the checks above.
4. Regenerate the recommendations (next section). Until you do, the tab shows **Out of date**.

## Daily automatic update (Scopus API)

`scripts/daily_update.py` refreshes citation counts from the Scopus Search API, rebuilds `/my-research/`, runs the tests, then commits and pushes. It runs on your computer only and refuses to run on GitHub.

- **Key:** set your Elsevier API key once as a user environment variable. It is never written to a file, logged or committed.

  ```powershell
  setx ELSEVIEWER_API_KEY "<your key>"
  ```

  If Elsevier only accepts the key from your institution's network, also set `ELSEVIER_INSTTOKEN` the same way.
- **Author:** the Scopus author ID is `scopus_author_id` in `config.json`.
- **Schedule:** Windows Task Scheduler task "Research dashboard daily Scopus update" runs it every day at 21:00 with `pythonw.exe`. A missed run starts when the PC is next on.
- **Commits only on change.** No change in counts or papers means nothing is written. A change sets `data_as_of` to today, writes `data/scopus.json` and a dated snapshot, rebuilds and pushes only `config.json`, `data/scopus.json`, `snapshots/` and `my-research/`. Branch publishing then puts it live.
- **Safety stops:** API errors, an empty result or fewer documents than already published stop the run with nothing written.
- **New papers** are added to the dashboard with basic fields. Their article page in `content/papers/` still has to be written by hand.
- **Log:** `%LOCALAPPDATA%\research-dashboard\daily-update.log`.
esearch-dashboard\daily-update.log`.
esearch-dashboard\daily-update.log`.

```powershell
python research-dashboard\scripts\daily_update.py --dry-run    # show what would change
python research-dashboard\scripts\daily_update.py --no-git     # update and rebuild without committing
```

## Refresh the recommendations

Recommendations live in `research-dashboard/data/recommendations.json`. Each set records:

- `generated_at`: when it was written;
- `generator`: which model wrote it;
- `data_as_of`: which export it was written for.

The Recommendations tab shows this as "Last updated … (N days ago)" with a badge:

| Badge | Meaning |
|---|---|
| **Current** | Written for the data on the page, within the last 90 days. |
| **Over 90 days old** | Same data, but worth refreshing. |
| **Out of date** | Written for an older export. Regenerate. |

Two ways to regenerate:

- **Ask Claude** (no API key): "Regenerate research-dashboard/data/recommendations.json from my current data." Then run the build and checks.
- **OpenRouter** (optional, paid per request): set the key in the terminal session only, never in a file.

  ```powershell
  $env:OPENROUTER_API_KEY = "paste-key-here"
  python research-dashboard\scripts\ai.py
  Remove-Item Env:OPENROUTER_API_KEY
  python research-dashboard\scripts\build.py
  ```

  This sends paper titles, years, venues, DOIs, citation counts and the priorities to OpenRouter. Review the output before publishing.

## Publish (when you are ready)

**First time only:**
1. Switch Settings → Pages → Source to **GitHub Actions**.
2. Commit and push as below. The push also changes main-site files (`scripts/build.py`, `deploy.yml`, `README.md`), so **Build and deploy main site** runs. It deploys the whole site, including `/my-research/`.

```powershell
git pull
git check-ignore -v research-dashboard/input/scopus.csv     # must print the .gitignore rule
git add .gitignore .github README.md scripts/build.py research-dashboard my-research
git status                                                  # scopus.csv must NOT be listed
git commit -m "Add hidden /my-research/ dashboard and separate site builders"
git push origin master
```

**Later dashboard updates:**
1. Import, build and check locally.
2. Commit `research-dashboard` and `my-research`, then push.
3. Run **Actions → Publish research dashboard → Run workflow**.

**After any push:**
- The main workflow may commit generated pages back to `master`, so run `git pull` before your next commit.
- Check the run in the **Actions** tab.
- Open https://mohdluqman.com/my-research/ (`Ctrl+F5` skips the cache).

## Troubleshooting

| Message | Fix |
|---|---|
| `Scopus export not found` | Save the export as `research-dashboard/input/scopus.csv`. A fresh clone never has it. |
| `already holds different citation data` | You replaced the CSV but not `data_as_of` in `config.json`. |
| `my-research/ is out of date` or `data/scopus.json is out of date` | Run the importer and/or the build again, then commit. |
| `Dashboard header differs from the homepage` | Copy the new header/footer from `index.html` into `templates/index.html`, then rebuild. |
| `runs only on your computer, never on GitHub` | Expected. Research data is processed locally by design. |
| Deploy step fails with a Pages error | Settings → Pages → Source must be **GitHub Actions**. |
| Page has no styling | Use `python -m http.server` from the repo root, not a file path. |
