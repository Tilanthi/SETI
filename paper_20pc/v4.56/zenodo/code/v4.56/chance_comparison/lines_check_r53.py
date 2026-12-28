#!/usr/bin/env python3
"""r53-N LINES (c): classify every CDMS/JPL catalogue line within +-50 km/s (and the nearest 'plausible' one within +-300 km/s) of the
seven strongest features (rules_r53 N53-LINES (c)). Inputs: results/N/lines/cdms_*_pm300.ecsv (lines_query_r53.py), the JPL catalogue
files in tmpN/dl_jpl (all catdir.cat tags; 2 tags returned no file: 44009 N2O, 44012), the CDMS 'molecules in space' page
(tmpN/dl_mis/molecules.html, saved to results/N/lines/). Plausible = species detected in space (formula match, isotopologues mapped to
the main species and flagged), ground vibrational state, Eu <= 300 K, log10 I(300 K) >= -6 nm^2 MHz."""
import glob, html, json, os, re, shutil
from collections import Counter, OrderedDict
from astropy.table import Table
R53 = '<work>/SETI/review_r53'
OUT = R53 + '/results/N/lines'
JPLD = R53 + '/tmpN/dl_jpl'
C = 299792.458
CM2K = 1.438777
seven = json.load(open(R53 + '/results/N/n_r53_so.json'))['seven']
shutil.copy(R53 + '/tmpN/dl_mis/molecules.html', OUT + '/cdms_molecules_in_space.html')
shutil.copy(JPLD + '/catdir.cat', OUT + '/jpl_catdir.cat')
EL = 'He|Li|Be|Na|Mg|Al|Si|Cl|Ar|Ca|Ti|Fe|Cr|Mn|Co|Ni|Cu|Zn|Ge|As|Se|Br|Kr|Rb|Sr|H|D|C|N|O|F|P|S|K|V'


def canon(name):
    s = str(name).split(',')[0].strip()
    s = re.sub(r'\s+v\S*.*$', '', s)                                  # JPL 'NH3-v2', 'H2O v2,...'
    s = re.sub(r'-v\d.*$', '', s)
    s = s.replace('*', '').replace('(?)', '').replace('?', '')
    s = re.sub(r'\(20\d\d\)', '', s)
    s = re.sub(r'-atom.*$', '', s)
    s = re.sub(r'^(?:[0-9]+-|[a-zA-Z\']{1,6}-)+(?=[A-Z(])', '', s)     # structure prefixes c-, l-, i-, n-, E-, aGg'-, 1-
    s = re.sub(r'([A-Z][a-z]?)-(\d+)', r'\1', s)                       # JPL C-13, O-18
    s = re.sub(r'(\d+)-(?=[A-Z])', '', s)                              # 15-NO, 18-O2
    s = re.sub(r'(?<![A-Za-z)\d])(\d+)(?=[A-Z])', '', s)               # leading mass numbers 13CO, 17OH
    s = re.sub(r'(?<=[A-Za-z)])(\d\d)(?=[A-Z(]|$)', lambda m: m.group(1) if int(m.group(1)) < 12 else '', s)  # HCl37 style
    s = s.replace('−', '-').replace(' ', '')
    charge = ''
    if s.endswith('+'):
        charge, s = '+', s[:-1]
    elif s.endswith('-'):
        charge, s = '-', s[:-1]
    try:
        cnt = Counter()
        stack = [Counter()]
        i = 0
        while i < len(s):
            ch = s[i]
            if ch == '(':
                stack.append(Counter()); i += 1; continue
            if ch == ')':
                m = re.match(r'\)(\d*)', s[i:]); k = int(m.group(1) or 1); top = stack.pop()
                for e, n in top.items():
                    stack[-1][e] += n * k
                i += len(m.group(0)); continue
            m = re.match(r'(%s)(\d*)' % EL, s[i:])
            if not m:
                return None
            e = 'H' if m.group(1) == 'D' else m.group(1)
            stack[-1][e] += int(m.group(2) or 1); i += len(m.group(0))
        cnt = stack[0]
        if not cnt or len(stack) != 1:
            return None
        return ''.join('%s%d' % (e, cnt[e]) for e in sorted(cnt)) + charge
    except Exception:
        return None


def isotopic(name):
    s = str(name).split(',')[0]
    return bool(re.search(r'(^|[^A-Za-z])(13|15|17|18|29|30|33|34|36|37|41)(?=[A-Z])|[A-Z][a-z]?-\d+|D(?![a-z])', s.replace('-atom', '')))


def excited(name):
    s = str(name)
    m = re.findall(r'v\w*\s*=\s*([0-9][0-9,\-]*)', s)
    if re.search(r'Dvt|IRUV|snglt', s):
        return True
    if re.search(r'-v\d', s) or re.search(r'\sv\d', s):
        return True
    return any(x.strip() not in ('0',) and not x.startswith('0') for x in m)


cells = re.findall(r'<td[^>]*>(.*?)</td>', open(OUT + '/cdms_molecules_in_space.html', errors='ignore').read(), flags=re.S)
DET = {}
for c in cells:
    t = html.unescape(re.sub(r'<[^>]+>', '', c)).strip()
    t = re.sub(r'\s+', '', t)
    if not t:
        continue
    k = canon(t)
    if k:
        DET[k] = t
json.dump(sorted(DET.items()), open(OUT + '/detected_species_canon.json', 'w'), indent=0)
# JPL names
JN = {}
for ln in open(JPLD + '/catdir.cat'):
    JN[int(ln[0:7])] = ln[7:21].strip()


def jpl_rows(lo_mhz, hi_mhz):
    out = []
    for f in sorted(glob.glob(JPLD + '/c[0-9]*.cat')):
        tag = int(os.path.basename(f)[1:7])
        with open(f, errors='ignore') as fh:
            for ln in fh:
                try:
                    fr = float(ln[0:13])
                except ValueError:
                    break
                if fr < lo_mhz:
                    continue
                if fr > hi_mhz:
                    break
                try:
                    out.append(dict(cat='JPL', name=JN.get(tag, str(tag)), tag=tag, f_MHz=fr, lgint=float(ln[21:29]), elo=float(ln[31:41]),
                                    qn=ln[55:].rstrip()))
                except ValueError:
                    pass
    return out


RES = []
for x in seven:
    f0 = x['f_star'] * 1e3
    tagname = x['star'].split(' Gaia')[0].replace(' ', '')
    lo, hi = f0 * (1 - 300 / C), f0 * (1 + 300 / C)
    rows = jpl_rows(lo, hi)
    t = Table.read(OUT + '/cdms_%s_pm300.ecsv' % tagname)
    for r in t:
        qn = ' '.join(str(r[c]) for c in ('Ju', 'Ku', 'vu', 'F1u', 'Jl', 'Kl', 'vl', 'F1l') if c in t.colnames and str(r[c]) != '--')
        rows.append(dict(cat='CDMS', name=str(r['name']), tag=int(r['TAG']), f_MHz=float(r['FREQ']), lgint=float(r['LGINT']),
                         elo=float(r['ELO']), qn=qn))
    Table(rows=[(r['cat'], r['name'], r['tag'], r['f_MHz'], r['lgint'], r['elo'], r['qn']) for r in rows],
          names=('cat', 'name', 'tag', 'f_MHz', 'lgint', 'elo_cm', 'qn')).write(OUT + '/jplcdms_%s_pm300.ecsv' % tagname, overwrite=True)
    for r in rows:
        r['dv_kms'] = (r['f_MHz'] - f0) / f0 * C * -1.0          # velocity of the feature relative to the line: + = feature redshifted
        r['eu_K'] = (r['elo'] + r['f_MHz'] / 29979.2458) * CM2K
        r['canon'] = canon(r['name'])
        r['detected'] = r['canon'] in DET if r['canon'] else False
        r['isotopologue'] = isotopic(r['name'])
        r['excited'] = excited(r['name'])
        r['plausible'] = bool(r['detected'] and not r['excited'] and r['eu_K'] <= 300 and r['lgint'] >= -6)
    inb = [r for r in rows if abs(r['dv_kms']) <= 50]
    pl_in = sorted([r for r in inb if r['plausible']], key=lambda r: abs(r['dv_kms']))
    pl_all = sorted([r for r in rows if r['plausible']], key=lambda r: abs(r['dv_kms']))
    unparsed = sorted({r['name'] for r in inb if r['canon'] is None})
    rec = OrderedDict(star=x['star'], T=x['T'], f_star_GHz=x['f_star'], n_in_band=len(inb),
                      n_in_band_species=len({(r['cat'], r['tag']) for r in inb}),
                      n_in_band_cdms=sum(r['cat'] == 'CDMS' for r in inb), n_in_band_jpl=sum(r['cat'] == 'JPL' for r in inb),
                      n_in_band_detected=sum(r['detected'] for r in inb), plausible_in_band=pl_in,
                      nearest_plausible=pl_all[0] if pl_all else None, n_plausible_pm300=len(pl_all), unparsed_names_in_band=unparsed,
                      strongest_in_band=sorted(inb, key=lambda r: -r['lgint'])[:5])
    RES.append(rec)
    print('%s T %.2f f* %.5f: %d catalogue lines in +-50 km/s (%d species-files; detected species %d); plausible in band %d: %s; nearest plausible %s'
          % (x['star'][:12], x['T'], x['f_star'], len(inb), rec['n_in_band_species'], rec['n_in_band_detected'], len(pl_in),
             [(r['cat'], r['name'], round(r['dv_kms'], 1), round(r['eu_K']), round(r['lgint'], 2), r['qn']) for r in pl_in[:6]],
             None if not pl_all else (pl_all[0]['cat'], pl_all[0]['name'], round(pl_all[0]['dv_kms'], 1), round(pl_all[0]['eu_K']),
                                      round(pl_all[0]['lgint'], 2), pl_all[0]['qn'])))
json.dump(RES, open(OUT + '/lines_check_r53.json', 'w'), indent=1, default=str)
