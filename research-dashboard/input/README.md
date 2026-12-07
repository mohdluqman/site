# Raw Scopus export (local only)

Save your Scopus export here as **`scopus.csv`**. Everything in this folder except this README is ignored by git (see the repository `.gitignore`), so the export never reaches GitHub or the public website.

The builder needs these columns: `Title`, `Year`, `Cited by`, `DOI`, `EID`. It also uses `Source title`, `Document Type`, `Open Access` and `Author Keywords` when present. Any other columns (abstracts, references, affiliations, correspondence addresses) are read past and never copied into the published page.

To check that git is ignoring the file:

```bash
git check-ignore -v research-dashboard/input/scopus.csv
```

It should print the matching `.gitignore` rule. If it prints nothing, do not commit.
