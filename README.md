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

Open http://localhost:8000. The Python fallback uses markdown2; the deployed workflow uses `jaywcjlove/markdown-to-html-cli` to render all Markdown into HTML and then `scripts/build.py` assembles the site. Outputs are in `dist/` and do not need to be committed.

## Deploy

1. Copy project files to the root of your GitHub repository (including `.github/workflows/deploy.yml`).
2. Configure **Settings → Pages → Build and deployment → GitHub Actions**.
3. Configure your custom domain, `mohdluqman.com`, and DNS with GitHub Pages. The `CNAME` file is already included from your original repository.
4. Push to `main` or manually run the workflow.
5. Adjust the `SITE_URL` variable in `.github/workflows/deploy.yml` if you change the domain; this controls canonical URLs, sitemap, RSS, and AMP links. This implementation assumes the website is served from the domain root, not a `/repository-name/` subpath.

For repeatable and secure deployment, pin GitHub Actions and the CLI dependency to audited versions/commit SHAs before public production use. The sample workflow currently uses standard action major-version tags and `npx` latest.

## Metadata, search and AMP

This build generates canonical URLs, meta descriptions, Open Graph / Twitter preview metadata, `BlogPosting` JSON-LD, category/tag archive pages, `sitemap.xml`, `robots.txt`, and `feed.xml`. Each article gets a linked AMP companion with AMP boilerplate and inline CSS. **AMP output has not been checked against the official AMP validator**; run the validator before relying on it as valid AMP. Search ranking and generative-engine inclusion cannot be guaranteed. No analytics, tracking pixels, or contact forms are included.

## Privacy

Only selected public professional background and external academic links appear in the site. There are no private emails, phone numbers, home addresses, date of birth, references, or résumé attachments.
