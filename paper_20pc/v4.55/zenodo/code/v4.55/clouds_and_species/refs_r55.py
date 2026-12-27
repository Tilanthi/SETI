#!/usr/bin/env python3
"""refs_r49.py -- r55-G (port of r50 refs_r49.py) reference round trip (rules_r48 O48-4; port of refs_r47.py). Every bibitem of the v4.47 record tex is checked against its
Crossref (DOI) or arXiv record; 2025-2026 items without a journal record are searched for a published version (Crossref
bibliographic query on the title). Writes results/O/refs/{refs_records_r48.json, refs_auto_r48.csv}. Read-only on the tree.
  python3 code/O/refs_r47.py
"""
import csv, json, re, time, urllib.parse, urllib.request
TEX = '<work>/SETI/r54build/push_v454/bibliography_v454w.tex'
OUT = '<work>/SETI/review_r55/results/G/refs/'
import os; os.makedirs(OUT, exist_ok=True)
R47REC = json.load(open('<work>/SETI/review_r49/O_private/refs/refs_records_r49.json'))
R45 = '<work>/SETI/review_r45/results/RF/refs_check.csv'
UA = {'User-step': 'refcheck (mailto:openkalki@proton.me)'}
src = open(TEX).read()
bib = re.findall(r'\\bibitem\[(.*?)\]\{(.*?)\}\s*(.*)', src)
doi45 = {}
for r in csv.DictReader(open(R45)):
    mm = re.search(r'doi:(10\.\S+?)(?:[\s;,)]|$)', r['note'])
    if mm:
        doi45[r['key']] = mm.group(1).rstrip('.')
for _k, _r in R47REC.items():
    if _r.get('crossref', {}).get('doi'):
        doi45.setdefault(_k, _r['crossref']['doi'])
doi45.setdefault('CroninColtsmann2023', '10.1093/mnras/stad3083')
EXTRA = {}
ARX = {'Mason2026': '2610.22266', 'SETIreview2025': '2605.21093', 'White2026ASTRA': '2610.36144', 'Richards2022': '2207.05591'}
NODOI = {'Mauersberger1996': 'ADS 1996A&A...306..141M', 'Splatalogue2007': 'ADS 2007AAS...211.1311R', 'SIdeposit': 'placeholder'}


def get(url):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except Exception as e:
            err = e; time.sleep(2)
    raise err


def cr(doi):
    m = json.loads(get('https://api.crossref.org/works/' + urllib.parse.quote(doi)))['message']
    dp = lambda f: (m.get(f, {}).get('date-parts', [[None]])[0])
    return dict(doi=doi, journal=(m.get('container-title') or [''])[0], vol=m.get('volume'), issue=m.get('issue'), page=m.get('page'),
                artno=m.get('article-number'), issued=dp('issued'), print=dp('published-print'), online=dp('published-online'),
                nauth=len(m.get('author', [])), authors=[(a.get('family') or a.get('name', '')) + ' ' + (a.get('given') or '')[:8] for a in m.get('author', [])][:8],
                title=(m.get('title') or [''])[0][:160], type=m.get('type'), relation=list((m.get('relation') or {}).keys()),
                update_to=[u.get('DOI') for u in m.get('update-to', [])] if m.get('update-to') else [])


def arx(aid):
    x = get('https://export.arxiv.org/api/query?id_list=' + aid).decode()
    g = lambda t: re.findall(r'<%s[^>]*>(.*?)</%s>' % (t, t), x, re.S)
    return dict(arxiv=aid, title=' '.join(g('title')[1].split()) if len(g('title')) > 1 else '', updated=g('updated')[-1],
                published=g('published')[0] if g('published') else '', journal_ref=g('arxiv:journal_ref'), doi=g('arxiv:doi'),
                authors=[' '.join(a.split()) for a in g('name')][:25], nauth=len(g('name')))


def search(title):
    q = urllib.parse.urlencode({'query.bibliographic': title, 'rows': 4, 'filter': 'from-pub-date:2025-01-01'})
    it = json.loads(get('https://api.crossref.org/works?' + q))['message']['items']
    return [dict(doi=i['DOI'], title=(i.get('title') or [''])[0][:140], journal=(i.get('container-title') or [''])[0], type=i.get('type'),
                 issued=i.get('issued', {}).get('date-parts', [[None]])[0]) for i in it]


REC = {}
for lab, key, txt in bib:
    rec = dict(label=lab, key=key, printed=txt.strip())
    if key in doi45 or key in EXTRA:
        try:
            rec['crossref'] = cr(doi45.get(key) or EXTRA[key])
        except Exception as e:
            rec['crossref_err'] = str(e)
    if key in ARX:
        try:
            rec['arxiv'] = arx(ARX[key])
        except Exception as e:
            rec['arxiv_err'] = str(e)
        if 'arxiv' in rec and rec['arxiv']['title']:
            try:
                rec['published_search'] = search(rec['arxiv']['title'])
            except Exception as e:
                rec['search_err'] = str(e)
    if key in NODOI:
        rec['nodoi'] = NODOI[key]
    REC[key] = rec
    print(key, 'CR' if 'crossref' in rec else '', 'AX' if 'arxiv' in rec else '', rec.get('crossref_err', ''), flush=True)
    time.sleep(0.25)
json.dump(REC, open(OUT + 'refs_records_r55.json', 'w'), indent=1, ensure_ascii=False)
with open(OUT + 'refs_auto_r55.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['key', 'printed', 'record_journal', 'vol', 'page_or_artno', 'year', 'nauth', 'first_author', 'flag'])
    for k, r in REC.items():
        c = r.get('crossref') or {}
        yr = (c.get('issued') or [None])[0]
        pg = c.get('page') or c.get('artno') or ''
        flag = []
        if c:
            if c.get('vol') and not re.search(r'\b%s\b' % re.escape(str(c['vol'])), r['printed']): flag.append('VOL?')
            if pg and not re.search(re.escape(str(pg).split('-')[0]), r['printed']): flag.append('PAGE?')
            if yr and str(yr) not in r['printed'] and str(yr) not in r['label']: flag.append('YEAR?')
        if 'preprint' in r['printed'].lower(): flag.append('PREPRINT-WORD')
        w.writerow([k, r['printed'][:120], c.get('journal', r.get('arxiv', {}).get('journal_ref', '')), c.get('vol', ''), pg, yr or '',
                    c.get('nauth', r.get('arxiv', {}).get('nauth', '')), (c.get('authors') or r.get('arxiv', {}).get('authors') or [''])[0], ' '.join(flag)])
print('done', len(REC))
