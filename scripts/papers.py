"""Paper showcase pages for the main site.

Each file in content/papers/*.md describes one published paper: front matter
holds the bibliographic record and the Markdown body holds a short plain-language
article. build.py calls build_papers() to write:

    /papers/                      list of all papers, newest first
    /papers/<slug>/               article with IEEE, BibTeX and RIS citations
    /papers/<slug>/<key>.bib      BibTeX download
    /papers/<slug>/<key>.ris      RIS download

House style for generated citations: no serial comma and only plain hyphens
in page ranges (official titles keep their published punctuation).
"""
import html
import json
import re

REQUIRED = ('title', 'slug', 'authors', 'year', 'type', 'venue', 'description')
TYPES = {'article': 'Journal article', 'conference': 'Conference paper'}
OWNER = 'Luqman, Mohammad'
STOP = {'a', 'an', 'the', 'on', 'of', 'in', 'for'}


def esc(s):
    return html.escape(str(s), quote=True)


def split_list(value):
    return [v.strip() for v in value.split(';') if v.strip()]


def initials(given):
    """'Arman Rasool' -> 'A. R.'; 'Yu-Dong' -> 'Y.-D.'; 'M.' stays 'M.'."""
    out = []
    for part in given.split():
        if part.endswith('.'):
            out.append(part)
        else:
            out.append('-'.join(p[0] + '.' for p in part.split('-') if p))
    return ' '.join(out)


def ieee_name(name):
    if ',' not in name:
        return name
    family, given = [s.strip() for s in name.split(',', 1)]
    return f'{initials(given)} {family}'


def display_name(name):
    if ',' not in name:
        return name
    family, given = [s.strip() for s in name.split(',', 1)]
    return f'{given} {family}'


def join_names(names):
    """IEEE list without the serial comma: 'A, B and C'."""
    if len(names) <= 1:
        return ''.join(names)
    return ', '.join(names[:-1]) + ' and ' + names[-1]


def pages_of(p):
    return p.get('pages', '').replace('--', '-')


def link_of(p):
    if p.get('doi'):
        return 'https://doi.org/' + p['doi']
    return p.get('url', '')


def bib_key(p):
    family = p['authors'][0].split(',')[0].lower()
    family = re.sub(r'[^a-z]', '', family)
    words = [w for w in re.findall(r'[a-z0-9]+', p['title'].lower()) if w not in STOP]
    return f'{family}{p["year"]}{words[0] if words else ""}'


def ieee(p, markup=True):
    """IEEE reference. markup=True returns HTML with the venue in italics."""
    it = (lambda s: f'<i>{esc(s)}</i>') if markup else (lambda s: s)
    e = esc if markup else (lambda s: s)
    title = p['title']
    sep = '' if title.endswith(('?', '!')) else ','
    parts = [e(join_names([ieee_name(a) for a in p['authors']])) + ', ' + e(f'"{title}{sep}"')]
    if p['type'] == 'conference':
        venue = 'in ' + it(p.get('booktitle') or p['venue'])
        if p.get('series'):
            venue += e(f' ({p["series"]}, vol. {p["series_volume"]})' if p.get('series_volume') else f' ({p["series"]})')
        parts.append(venue)
        if p.get('editors'):
            parts.append(e(join_names([ieee_name(n) for n in p['editors']]) + ', Eds.'))
        if p.get('location'):
            parts.append(e(p['location']))
        parts.append(e(p['year']))
        if pages_of(p):
            parts.append(e('pp. ' + pages_of(p)))
    else:
        parts.append(it(p['venue']))
        if p.get('volume'):
            parts.append(e('vol. ' + p['volume']))
        if p.get('issue'):
            parts.append(e('no. ' + p['issue']))
        if pages_of(p):
            parts.append(e('pp. ' + pages_of(p)))
        elif p.get('article_no'):
            parts.append(e('Art. no. ' + p['article_no']))
        if p.get('status'):
            parts.append(e(p['status']))
        parts.append(e(p['year']))
    text = parts[0] + ' ' + ', '.join(parts[1:])
    if p.get('doi'):
        text += e(', doi: ' + p['doi'] + '.')
    elif p.get('url'):
        text += e('. [Online]. Available: ' + p['url'])
    else:
        text += '.'
    return text


def bibtex(p):
    entry = 'inproceedings' if p['type'] == 'conference' else 'article'
    authors = ' and '.join(a if ',' in a else '{' + a + '}' for a in p['authors'])
    fields = [('author', authors), ('title', '{' + p['title'] + '}')]
    if p['type'] == 'conference':
        fields.append(('booktitle', p.get('booktitle') or p['venue']))
        if p.get('editors'):
            fields.append(('editor', ' and '.join(p['editors'])))
        if p.get('series'):
            fields.append(('series', p['series']))
        if p.get('series_volume'):
            fields.append(('volume', p['series_volume']))
        if p.get('location'):
            fields.append(('address', p['location']))
    else:
        fields.append(('journal', p['venue']))
        if p.get('volume'):
            fields.append(('volume', p['volume']))
        if p.get('issue'):
            fields.append(('number', p['issue']))
    fields.append(('year', p['year']))
    if pages_of(p):
        fields.append(('pages', pages_of(p)))
    elif p.get('article_no'):
        fields.append(('pages', p['article_no']))
    if p.get('publisher'):
        fields.append(('publisher', p['publisher']))
    if p.get('issn'):
        fields.append(('issn', p['issn']))
    if p.get('isbn'):
        fields.append(('isbn', p['isbn']))
    if p.get('doi'):
        fields.append(('doi', p['doi']))
    if link_of(p):
        fields.append(('url', link_of(p)))
    if p.get('keywords'):
        fields.append(('keywords', ', '.join(p['keywords'])))
    body = ',\n'.join(f'  {k} = {{{v}}}' for k, v in fields)
    return f'@{entry}{{{bib_key(p)},\n{body}\n}}\n'


def ris(p):
    rows = [('TY', 'CPAPER' if p['type'] == 'conference' else 'JOUR')]
    rows += [('AU', a) for a in p['authors']]
    rows += [('ED', n) for n in p.get('editors', [])]
    rows.append(('TI', p['title']))
    rows.append(('T2', p.get('booktitle') or p['venue']))
    if p.get('series'):
        rows.append(('T3', p['series']))
    rows.append(('PY', p['year']))
    volume = p.get('series_volume') if p['type'] == 'conference' else p.get('volume')
    if volume:
        rows.append(('VL', volume))
    if p.get('issue'):
        rows.append(('IS', p['issue']))
    if pages_of(p):
        start, _, end = pages_of(p).partition('-')
        rows.append(('SP', start))
        if end:
            rows.append(('EP', end))
    elif p.get('article_no'):
        rows.append(('SP', p['article_no']))
    if p.get('location'):
        rows.append(('CY', p['location']))
    if p.get('publisher'):
        rows.append(('PB', p['publisher']))
    if p.get('issn') or p.get('isbn'):
        rows.append(('SN', p.get('issn') or p.get('isbn')))
    if p.get('doi'):
        rows.append(('DO', p['doi']))
    if link_of(p):
        rows.append(('UR', link_of(p)))
    rows += [('KW', k) for k in p.get('keywords', [])]
    rows.append(('ER', ''))
    return ''.join(f'{tag}  - {value}\r\n' for tag, value in rows)


def load(src, meta_read, conv):
    papers = []
    for path in sorted((src / 'papers').glob('*.md')):
        fields, body = meta_read(path)
        missing = [k for k in REQUIRED if not fields.get(k)]
        if missing:
            raise SystemExit(f'{path}: missing {missing}')
        if fields['type'] not in TYPES:
            raise SystemExit(f'{path}: type must be one of {sorted(TYPES)}')
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', fields['slug']):
            raise SystemExit(f'{path}: slug must be lowercase words joined by hyphens')
        p = dict(fields)
        for key in ('authors', 'editors', 'keywords'):
            p[key] = split_list(fields.get(key, ''))
        p['body'] = conv(path, body)
        p['route'] = f'/papers/{p["slug"]}/'
        p['key'] = bib_key(p)
        papers.append(p)
    slugs = [p['slug'] for p in papers]
    if len(slugs) != len(set(slugs)):
        raise SystemExit('Duplicate paper slug in content/papers')
    papers.sort(key=lambda p: (p['year'], p['title'].lower()), reverse=True)
    return papers


def author_line(p):
    names = []
    for a in p['authors']:
        n = esc(display_name(a))
        names.append(f'<strong>{n}</strong>' if a == OWNER else n)
    return join_names(names)


def venue_line(p):
    kind = TYPES[p['type']]
    return f'{kind} · <i>{esc(p["venue"])}</i> · {esc(p["year"])}'


def structured(p, base):
    data = {
        '@context': 'https://schema.org', '@type': 'ScholarlyArticle',
        'headline': p['title'][:110], 'name': p['title'], 'description': p['description'],
        'datePublished': p['year'], 'url': base + p['route'],
        'author': [{'@type': 'Person', 'name': display_name(a)} for a in p['authors']],
        'isPartOf': {'@type': 'Periodical' if p['type'] == 'article' else 'Book', 'name': p['venue']},
        'keywords': p.get('keywords', []),
    }
    if p.get('doi'):
        data['sameAs'] = 'https://doi.org/' + p['doi']
    if p.get('publisher'):
        data['publisher'] = {'@type': 'Organization', 'name': p['publisher']}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>'


def article_html(p, base):
    bib_name, ris_name = p['key'] + '.bib', p['key'] + '.ris'
    source = link_of(p)
    source_label = 'Read the paper (DOI)' if p.get('doi') else 'Read the paper'
    links = [f'<a href="{esc(source)}" rel="noopener">{source_label}</a>'] if source else []
    links += [f'<a href="{esc(bib_name)}" download>BibTeX</a>', f'<a href="{esc(ris_name)}" download>RIS</a>']
    if p.get('open_access') == 'yes':
        links.append('<span class="muted">Open access</span>')
    keywords = ''.join(f'<span>{esc(k)}</span>' for k in p.get('keywords', []))
    return (
        f'<article class="article paper">{structured(p, base)}'
        f'<p><a href="/papers/">← All papers</a></p>'
        f'<p class="muted">{venue_line(p)}</p>'
        f'<h1>{esc(p["title"])}</h1>'
        f'<p class="authors">{author_line(p)}</p>'
        f'<p class="dek">{esc(p["description"])}</p>'
        f'<p class="paper-links">{" · ".join(links)}</p>'
        f'<div class="prose">{p["body"]}</div>'
        + (f'<div class="tags paper-keywords">{keywords}</div>' if keywords else '')
        + '<section class="cite prose" id="cite"><h2>Cite this paper</h2>'
        f'<h3>IEEE</h3><p class="ieee">{ieee(p)}</p>'
        f'<h3>BibTeX</h3><pre><code>{esc(bibtex(p))}</code></pre>'
        f'<p><a href="{esc(bib_name)}" download>Download {esc(bib_name)}</a></p>'
        f'<h3>RIS</h3><pre><code>{esc(ris(p).replace(chr(13), ""))}</code></pre>'
        f'<p><a href="{esc(ris_name)}" download>Download {esc(ris_name)}</a> (EndNote, Zotero, Mendeley)</p>'
        '</section></article>'
    )


def index_html(papers):
    years = []
    for p in papers:
        if not years or years[-1][0] != p['year']:
            years.append((p['year'], []))
        years[-1][1].append(p)
    out = ['<article class="article paper-index"><h1>Papers</h1>'
           '<p class="intro">Short summaries of my published research. Each page explains the problem, '
           'the approach and the main results and gives the citation in IEEE, BibTeX and RIS formats.</p>']
    for year, items in years:
        out.append(f'<h2>{esc(year)}</h2><ul class="paper-list">')
        for p in items:
            out.append(
                f'<li><a href="{esc(p["route"])}">{esc(p["title"])}</a>'
                f'<span class="muted">{author_line(p)}</span>'
                f'<span class="muted">{venue_line(p)}</span></li>')
        out.append('</ul>')
    out.append('</article>')
    return ''.join(out)


def build_papers(src, base, meta_read, conv, shell, write, dest):
    """Write all paper pages and downloads. Returns the papers for the sitemap."""
    papers = load(src, meta_read, conv)
    if not papers:
        return []
    write('/papers/index.html', shell('Papers', 'Plain-language summaries of my published research with IEEE, BibTeX and RIS citations.', '/papers/', index_html(papers)))
    for p in papers:
        write(p['route'] + 'index.html', shell(p['title'], p['description'][:160], p['route'], article_html(p, base)))
        folder = dest / p['route'].strip('/')
        (folder / (p['key'] + '.bib')).write_text(bibtex(p), encoding='utf-8', newline='\n')
        (folder / (p['key'] + '.ris')).write_bytes(ris(p).encode('utf-8'))
    return papers
