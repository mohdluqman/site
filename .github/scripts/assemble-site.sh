#!/usr/bin/env bash
# Assemble the deployable site in _site/ from:
#   - dist/         the main site, built by scripts/build.py earlier in the workflow;
#   - my-research/  the hidden dashboard page, built on the owner's computer and committed.
# Used by both workflows (deploy.yml and research-dashboard.yml). It reads no research data.
set -euo pipefail

cd "$(dirname "$0")/../.."
OUT=_site

for required in dist/index.html dist/sitemap.xml my-research/index.html my-research/research.css my-research/research.js; do
  if [ ! -f "$required" ]; then
    echo "assemble-site: $required is missing." >&2
    exit 1
  fi
done

rm -rf "$OUT"
mkdir -p "$OUT"
cp -a dist/. "$OUT"/
mkdir -p "$OUT/my-research"
cp -a my-research/. "$OUT/my-research"/
[ -f CNAME ] && cp CNAME "$OUT/CNAME"
touch "$OUT/.nojekyll"

# Last-line guards: nothing raw and nothing that points at the hidden page.
if find "$OUT" -type f -iname '*.csv' | grep -q .; then
  echo "assemble-site: a CSV file ended up in the site. Refusing to deploy." >&2
  find "$OUT" -type f -iname '*.csv' >&2
  exit 1
fi
if grep -q 'my-research' "$OUT/sitemap.xml"; then
  echo "assemble-site: sitemap.xml lists /my-research/. Refusing to deploy." >&2
  exit 1
fi
if ! grep -q 'name="robots" content="noindex,nofollow,noarchive"' "$OUT/my-research/index.html"; then
  echo "assemble-site: my-research/index.html is not marked noindex. Refusing to deploy." >&2
  exit 1
fi

echo "assemble-site: $(find "$OUT" -type f | wc -l | tr -d ' ') files in $OUT/"
