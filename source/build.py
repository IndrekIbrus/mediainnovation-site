#!/usr/bin/env python3
"""Builds the site: python3 source/build.py
Writes the pages to the folder above. No dependencies.
  --preview FILE   also writes every page into one self-contained file."""
import json, re, sys, html, base64
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import art

SRC = Path(__file__).parent; OUT = SRC.parent
SITE = 'https://mediainnovation.eu'
SUBSTACK = 'https://indrekibrus.substack.com'
THEMES = {'evolution': 'How media evolve', 'crossmedia': 'Cross- and transmedia', 'data': 'Data that media share',
          'value': 'Public value', 'decentral': 'Media without a centre'}
PUBS = json.loads((SRC / 'publications.json').read_text())
BY = {p['id']: p for p in PUBS}
esc = html.escape

def names(a):
    return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]

def ref(p):
    """Harvard: Surname, Initials (Year) 'Article title', Journal, Vol(Issue), pp. x-y."""
    url = p.get('url') or (p.get('doi') and 'https://doi.org/' + p['doi'])
    lang = f' lang="{p["lang"]}"' if 'lang' in p else ''
    t = f'<a href="{esc(url)}"{lang}>{esc(p["t"])}</a>' if url else f'<span{lang}>{esc(p["t"])}</span>'
    yr = 'forthcoming' if p['year'] == 9999 else p['year']
    s = f'{esc(names(p["a"]))}{" (eds)" if p.get("eds") else ""} ({yr}) '
    pp = ''
    if p.get('p'):
        pp = p['p'] if p['p'].startswith('e') else ('p. ' if p.get('single') else 'pp. ') + p['p']
        pp = f'<span class="nb">{pp}</span>'
    if p['type'] == 'article':
        bits = [f'‘{t}’', f'<i>{esc(p["j"])}</i>'] + [x for x in (p.get('v'), p.get('note'), pp) if x]
        s += ', '.join(bits) + '.'
    elif p['type'] == 'chapter':
        s += f'‘{t}’, in ' + (esc(p['ed']) + ' ' if p.get('ed') else '') + f'<i>{esc(p["b"])}</i>'
        s += (f'. {esc(p["edn"])}' if p.get('edn') else '') + f'. {esc(p["pub"])}' + (f', {pp}' if pp else '') + '.'
    else:
        s += f'<i>{t}</i>. {esc(p["pub"])}.'
    if p.get('tail'): s += ' ' + p['tail']
    return s

def sq(th): return f'<span class="sq {th}"></span>'

def refs(ids):
    return '<ul class="refs">' + ''.join(f'<li>{ref(BY[i])}</li>' for i in ids.split()) + '</ul>'

def yearlist(items, attrs=''):
    out = []
    for y in sorted({p['year'] for p in items}, reverse=True):
        rows = ''.join(
            f'<li data-th="{" ".join(p["th"])}"><span class="marks">{"".join(sq(t) for t in sorted(p["th"], key=list(THEMES).index))}</span><span>{ref(p)}</span></li>'
            for p in items if p['year'] == y)
        out.append(f'<li class="year"><h3{" class=\"fc\"" if y == 9999 else ""}>{"Forthcoming" if y == 9999 else y}</h3><ul>{rows}</ul></li>')
    return f'<ol class="publist"{attrs}>{"".join(out)}</ol>'

def publist():
    main = [p for p in PUBS if p.get('lang') != 'et']
    et = [p for p in PUBS if p.get('lang') == 'et']
    return (yearlist(main, ' id="list"') +
            '<h2 class="large pubgroup">In Estonian</h2>' + yearlist(et))

def filters():
    b = '<button class="f" aria-pressed="true">All themes</button>'
    b += ''.join(f'<button class="f" aria-pressed="false" data-th="{k}">{sq(k)}{v}</button>' for k, v in THEMES.items())
    return f'<div id="filter" role="group" aria-label="Filter by theme">{b}</div><p id="count" class="quiet" aria-live="polite">{len(PUBS)} publications</p>'

NAV = [('media-innovation.html', 'Media innovation'), ('research.html', 'Research'),
       ('publications.html', 'Publications'), ('about.html', 'About')]
def header(page):
    cur = lambda f: ' aria-current="page"' if f == page else ''
    links = ''.join(f'<a href="{f}"{cur(f)}>{n}</a>' for f, n in NAV)
    return (f'<a class="skip" href="#main">Skip to content</a><header class="top"><a href="index.html"{cur("index.html")}><b>Indrek Ibrus</b></a>'
            f'<nav aria-label="Main">{links}<a href="{SUBSTACK}">Substack</a></nav></header>')

FOOTER = f'''<footer><p class="large"><a href="mailto:indrek.ibrus@tlu.ee">indrek.ibrus@tlu.ee</a></p>
<ul><li><a href="{SUBSTACK}">Substack</a></li><li><a href="https://ee.linkedin.com/in/indrekibrus">LinkedIn</a></li><li><a href="https://bsky.app/profile/indrekibrus.bsky.social">Bluesky</a></li>
<li><a href="https://orcid.org/0000-0003-1524-270X">ORCID</a></li><li><a href="https://www.researchgate.net/profile/Indrek-Ibrus">ResearchGate</a></li>
<li><a href="https://tallinn.academia.edu/IndrekIbrus">Academia.edu</a></li></ul>
<p class="quiet">Indrek Ibrus, Baltic Film, Media and Arts School, Tallinn University</p></footer>'''

PERSON = {"@context": "https://schema.org", "@type": "Person", "name": "Indrek Ibrus",
  "jobTitle": "Professor of Media Innovation", "url": SITE + "/", "email": "indrek.ibrus@tlu.ee",
  "affiliation": {"@type": "CollegeOrUniversity", "name": "Tallinn University"},
  "alumniOf": ["London School of Economics and Political Science", "University of Oslo", "University of Tartu"],
  "knowsAbout": ["Media innovation", "Datafication of media", "Public value", "Public service media", "Media evolution"],
  "sameAs": ["https://orcid.org/0000-0003-1524-270X", SUBSTACK, "https://ee.linkedin.com/in/indrekibrus", "https://bsky.app/profile/indrekibrus.bsky.social"]}

def load(f):
    raw = (SRC / 'pages' / f).read_text()
    meta, body = raw.split('\n---\n', 1)
    m = dict(l.split(': ', 1) for l in meta.strip().splitlines())
    body = re.sub(r'\{\{art (\w+)\}\}', lambda k: art.svg(k[1]), body)
    body = re.sub(r'\{\{refs ([\w ]+)\}\}', lambda k: refs(k[1]), body)
    body = re.sub(r'\{\{sq (\w+)\}\}', lambda k: sq(k[1]), body)
    body = body.replace('{{publist}}', publist()).replace('{{filters}}', filters())
    assert '{{' not in body, re.findall(r'\{\{.*?\}\}', body)
    return m, body

FILES = ['index.html', 'media-innovation.html', 'research.html', 'publications.html', 'about.html', '404.html']
def build():
    for f in FILES:
        m, body = load(f)
        url = SITE + '/' + ('' if f == 'index.html' else f)
        extra = f'<script type="application/ld+json">{json.dumps(PERSON)}</script>' if f in ('index.html', 'about.html') else ''
        base = '<base href="/">' if f == '404.html' else ''
        (OUT / f).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">{base}
<title>{esc(m["title"])}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{esc(m["description"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(m["title"])}"><meta property="og:description" content="{esc(m["description"])}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/heros-bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">{extra}</head>
<body>{header(f)}
<main id="main">{body}</main>
{FOOTER}
<script src="assets/site.js"></script></body></html>
''')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(f'<url><loc>{SITE}/{"" if f == "index.html" else f}</loc></url>' for f in FILES[:-1]) + '</urlset>\n')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    (OUT / '.nojekyll').write_text('')
    (OUT / 'CNAME').write_text('mediainnovation.eu\n')

def preview(path):
    """All pages in one file, switched by #name, for looking at before publishing."""
    css = (OUT / 'assets/site.css').read_text()
    for w in ('regular', 'bold'):
        b = base64.b64encode((OUT / f'assets/heros-{w}.woff2').read_bytes()).decode()
        css = css.replace(f'url(heros-{w}.woff2)', f'url(data:font/woff2;base64,{b})')
    views = ''
    for f in FILES[:-1]:
        m, body = load(f)
        views += f'<div class="view" id="{f[:-5]}" data-title="{esc(m["title"])}" hidden>{header(f)}<main>{body}</main></div>'
    doc = views + FOOTER
    doc = re.sub(r'<a class="skip".*?</a>', '', doc)
    doc = re.sub(r'src="assets/(covers/[\w-]+\.jpg)"', lambda m: 'src="data:image/jpeg;base64,' + base64.b64encode((OUT / 'assets' / m[1]).read_bytes()).decode() + '"', doc)
    doc = doc.replace(' loading="lazy"', '')
    doc = re.sub(r'href="([\w-]+)\.html#([\w-]+)"', r'href="#\2"', doc)
    doc = re.sub(r'href="([\w-]+)\.html"', r'href="#\1"', doc)
    route = '''{const go=()=>{const t=document.getElementById(location.hash.slice(1))||document.getElementById('index');const v=t.closest('.view');
for(const x of document.querySelectorAll('.view'))x.hidden=x!==v;dispatchEvent(new Event('resize'));
if(t===v)scrollTo(0,0);else t.scrollIntoView()};addEventListener('hashchange',go);go()}'''
    Path(path).write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Media innovation website draft</title>
<meta name="claude:search" content="Draft website for mediainnovation.eu, the home page of Indrek Ibrus, Professor of Media Innovation. Pages on the field, research themes, books and publications, and a biography. Black and white, large Helvetica, gallery style, with an interactive wall of evolving shapes.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body>{doc}
<script>{route}</script><script>{(OUT / 'assets/site.js').read_text()}</script></body></html>''')

build()
if '--preview' in sys.argv: preview(sys.argv[sys.argv.index('--preview') + 1])
print('Built', len(FILES), 'pages,', len(PUBS), 'publications')
