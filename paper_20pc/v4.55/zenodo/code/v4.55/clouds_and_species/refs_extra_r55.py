#!/usr/bin/env python3
"""r55-G: records for bibitems without a DOI in the r49 map (Crossref by DOI or bibliographic query; Zenodo records; arXiv API).
Writes results/G/refs/refs_extra_r55.json"""
import json, re, time, urllib.parse, urllib.request
UA = {'User-step': 'refcheck (mailto:openkalki@proton.me)'}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as e: err = e; time.sleep(2)
    raise err
def cr(doi):
    m = json.loads(get('https://api.crossref.org/works/' + urllib.parse.quote(doi)))['message']
    return dict(doi=doi, journal=(m.get('container-title') or [''])[0], vol=m.get('volume'), page=m.get('page') or m.get('article-number'),
                issued=m.get('issued', {}).get('date-parts'), authors=[(a.get('family') or '') + ' ' + (a.get('given') or '') for a in m.get('author', [])][:12],
                nauth=len(m.get('author', [])), title=(m.get('title') or [''])[0])
def q(bib, extra=''):
    u = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': bib, 'rows': 3}) + extra
    return [dict(doi=i['DOI'], title=(i.get('title') or [''])[0][:150], journal=(i.get('container-title') or [''])[0], vol=i.get('volume'),
                 page=i.get('page') or i.get('article-number'), issued=i.get('issued', {}).get('date-parts'),
                 authors=[(a.get('family') or '') for a in i.get('author', [])][:6]) for i in json.loads(get(u))['message']['items']]
def arx(aid):
    x = get('https://export.arxiv.org/api/query?id_list=' + aid).decode()
    g = lambda t: re.findall(r'<%s[^>]*>(.*?)</%s>' % (t, t), x, re.S)
    return dict(title=' '.join(g('title')[1].split()) if len(g('title')) > 1 else '', published=(g('published') or [''])[0],
                journal_ref=g('arxiv:journal_ref'), doi=g('arxiv:doi'), authors=[' '.join(a.split()) for a in g('name')][:12], nauth=len(g('name')),
                summary=' '.join((g('summary') or [''])[0].split())[:1500])
def zen(doi):
    rid = doi.split('zenodo.')[-1]
    m = json.loads(get('https://zenodo.org/api/records/' + rid))['metadata']
    return dict(title=m.get('title'), creators=[c['name'] for c in m.get('creators', [])][:8], ncreators=len(m.get('creators', [])),
                date=m.get('publication_date'), version=m.get('version'), doi=m.get('doi'))
R = {}
jobs = [('Gibbs2026', lambda: cr('10.3847/2041-8213/ae801b')),
        ('Dame2001', lambda: cr('10.1086/318388')),
        ('Lagrange2025_q', lambda: q('Lagrange Wilkinson Malin 2025 Nature 642 905')),
        ('Thompson2025_q', lambda: q('Thompson 2025 Astronomical Journal 170 301')),
        ('Choza2024_q', lambda: q('Choza 2024 Astronomical Journal 167 10 technosignature')),
        ('Lagrange2019_q', lambda: q('Lagrange Meunier Rubini 2019 Nature Astronomy 3 1135 beta Pictoris c')),
        ('Pickett1998_q', lambda: q('Pickett Poynter Cohen 1998 submillimeter millimeter microwave spectral line catalog JQSRT 60 883')),
        ('Mauersberger1996_q', lambda: q('Mauersberger Wilson Rood Bania 1996 A&A 306 141')),
        ('Mason2025_arxiv_q', lambda: q('Mason Garrett Wandia Siemion Conducting high-frequency radio SETI searches using ALMA')),
        ('ALMAHandbook', lambda: zen('10.5281/zenodo.18793803')),
        ('ALMAPropGuide', lambda: zen('10.5281/zenodo.18793859')),
        ('Mason2026', lambda: arx('2610.22266')),
        ('SETIreview2025', lambda: arx('2605.21093')),
        ('White2026ASTRA', lambda: arx('2610.36144')),
        ('Gibbs2026_arxiv', lambda: arx('2606.23789')),
        ('Mason2026_pub', lambda: q('Millimetre/Sub-Millimetre SETI: Expanding the Radio Technosignature Parameter Space with ALMA2040', '&filter=from-pub-date:2026-01-01')),
        ('Vidal_pub', lambda: q('The Search for Technosignatures: a Review of Possibilities Vidal', '&filter=from-pub-date:2026-01-01')),
        ('Richards2022', lambda: arx('2207.05591'))]
for k, f in jobs:
    try: R[k] = f()
    except Exception as e: R[k] = {'error': str(e)}
    print(k, json.dumps(R[k], ensure_ascii=False)[:700], flush=True); time.sleep(0.4)
json.dump(R, open('<work>/SETI/review_r55/results/G/refs/refs_extra_r55.json', 'w'), indent=1, ensure_ascii=False)
