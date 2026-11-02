# Mohammad Luqman — static portfolio and blog

Minimal, responsive academic portfolio using the friendly tone and plain typography of a personal homepage, and a section flow inspired by Joan Henry's portfolio. All published content is static HTML.

## Publish a blog post

Create `content/blog-my-new-article.md` (nested folders under `content/` are fine). The `blog-` filename prefix determines whether it becomes a blog post. Example:

```markdown
---
title: My New Article
description: A concise, useful description of this article.
date: 2026-11-02
slug: my-new-article
category: Cybersecurity
tags: IoT, Networks
---

# My New Article

Your Markdown here.
```

On the next GitHub Actions run this is automatically available at `/blog/my-new-article/`, with AMP companion at `/amp/my-new-article/`, under `/blog/`, `/blog/category/cybersecurity/`, and matching tag pages. Sitemap and RSS are regenerated, and the newest three articles appear on the homepage. Avoid changing existing slugs after publication.

## Add a standalone navigation page

Add `content/talks.md` or any non-`blog-` Markdown file with an optional `title`, `description`, and `slug` front matter. It becomes `/talks.html` (or the specified slug), and a top-level nav link is added to every page. Root page filenames and blog slugs must be unique; the build fails on conflicts. `content/README.md` is intentionally excluded.

## Build locally

```bash
python -m pip install beautifulsoup4 markdown2 mistune
python scripts/build.py
python -m http.server 8000 --directory dist
```

Open http://localhost:8000. The Python fallback uses markdown2; the deployed workflow uses `jaywcjlove/markdown-to-html-cli` to render all Markdown into HTML and then `scripts/build.py` assembles the site. Outputs are in `dist/`. The GitHub Actions workflow also mirrors the generated site to the repository root for compatibility with branch-based GitHub Pages publishing.

## Deploy

1. Copy **the files inside the project folder** to the root of your GitHub repository, not the enclosing folder. Ensure the repository root contains `index.html`, `blog/`, `.github/` and `content/`.
2. Configure **Settings → Pages → Build and deployment → GitHub Actions** (recommended). The repository-root static files also support **Deploy from a branch → main → / (root)**.
3. Configure your custom domain, `mohdluqman.com`, and DNS with GitHub Pages. The `CNAME` file is already included from your original repository.
4. Push to `main` or manually run the workflow. The workflow publishes `dist/` through Actions and commits built files to root to support existing branch-based Pages configuration. The repo requires Actions write access for the mirror step.
5. Adjust the `SITE_URL` variable in `.github/workflows/deploy.yml` if you change the domain; this controls canonical URLs, sitemap, RSS, and AMP links. This implementation assumes the website is served from the domain root, not a `/repository-name/` subpath.

For repeatable and secure deployment, pin GitHub Actions and the CLI dependency to audited versions/commit SHAs before public production use. The sample workflow currently uses standard action major-version tags and `npx` latest.

## Metadata, search and AMP

This build generates canonical URLs, meta descriptions, Open Graph / Twitter preview metadata, `BlogPosting` JSON-LD, category/tag archive pages, `sitemap.xml`, `robots.txt`, and `feed.xml`. Each article gets a linked AMP companion with AMP boilerplate and inline CSS. **AMP output has not been checked against the official AMP validator**; run the validator before relying on it as valid AMP. Search ranking and generative-engine inclusion cannot be guaranteed. No analytics, tracking pixels, or contact forms are included.

## Privacy

Only selected public professional background and external academic links appear in the site. There are no private emails, phone numbers, home addresses, date of birth, references, or résumé attachments.

## Troubleshooting: homepage shows README

The homepage is **`index.html` at repository root**, not `README.md`. GitHub renders README when browsing a repository, but Pages needs `index.html` in the configured publishing directory. This fixed package includes root `index.html`, plus `dist/index.html`. Do not upload the enclosing ZIP folder as an extra directory level. If your Pages source is a branch, use `main` and `/ (root)`. If source is Actions, run the included deployment workflow. Check that the build and deploy jobs succeed.
