import json, re, sys, time, urllib.parse, urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-step': 'refcheck'}), timeout=40).read().decode()
for q in sys.argv[1:]:
    x = get('https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'max_results': 3}))
    for e in re.findall(r'<entry>(.*?)</entry>', x, re.S):
        g = lambda t: re.findall(r'<%s[^>]*>(.*?)</%s>' % (t, t), e, re.S)
        print('##', q, '|', g('id')[0], '|', ' '.join(g('title')[0].split()), '|', [' '.join(a.split()) for a in g('name')][:5], '|', g('arxiv:journal_ref'), '|', g('arxiv:comment'))
        print('   ', ' '.join(g('summary')[0].split())[:1800])
    time.sleep(3)
