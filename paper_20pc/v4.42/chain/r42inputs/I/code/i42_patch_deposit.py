#!/usr/bin/env python3
"""r42-I: round-42 deposit wiring (idempotent; chain root).  Patches zdeposit.py and zverify.py.

zdeposit.py
  * candidates/candidate_table.csv -- S3's candidate catalogue (Table tab:candidates), documented column by column;
    window-use labels in the paper's words (no history words); the internal drift-source column is not deposited.
  * frozen/ -- the analysis rules as committed before any round-42 computation (FREEZE_r42.md body + footer, the two
    work lists) and the WP-B2 step-7 archive query record, verbatim, with frozen/SHA256SUMS (r42inputs/I/deposit_r42.json).
  * Robin Dey's author details (/shared/kb/authors/robin-dey.md, exactly) in the Zenodo metadata; ORCID added.
  * CODE_REQUIREMENTS + pandas==2.3.3 (code/injection_campaign/r2_fit.py imports pandas; P2/A5); README sentence.
zverify.py
  * frozen/ is a verbatim, SHA-pinned record (like code/revised/): exempt from V4 (wording sweep), V12 narrative rule
    and V2 column documentation; V12 instead checks every frozen/ file against frozen/SHA256SUMS.
"""
import re

DEY_AFFIL = 'OpenKalki, P73 CIT Road, Entally, Kolkata 700014, West Bengal, India'
DEY_ORCID = '0009-0008-5169-2461'

z = open('zdeposit.py').read()
ch = []
a = "dict(name='Dey, Robin', affiliation='VBRL Holdings Inc')"
if a in z:
    z = z.replace(a, "dict(name='Dey, Robin', affiliation=%r, orcid=%r)" % (DEY_AFFIL, DEY_ORCID))
    ch.append('Zenodo creators: Robin Dey OpenKalki + ORCID')
a = "CODE_REQUIREMENTS = ('numpy==2.2.6\\nscipy==1.15.3\\n')"
if a in z:
    z = z.replace(a, "CODE_REQUIREMENTS = ('numpy==2.2.6\\npandas==2.3.3\\nscipy==1.15.3\\n')   # r42: r2_fit.py imports pandas")
    ch.append('CODE_REQUIREMENTS + pandas')
a = 'Python 3 with `numpy` and `scipy`'
if a in z:
    z = z.replace(a, 'Python 3 with `numpy`, `scipy` and `pandas`')
    ch.append('README requirement sentence')
ANCH = "# r41-I (F2 G4/G5): every reading of the comparison with chance"
BLOCK = r'''# r42-I: the candidate catalogue of the article's candidate table (S3, s3_r42.py -> candidates_r42.csv)
_R42_BASIS = {'as published': 'main sample, spectrum as extracted', 're-extracted': 'main sample, extracted at the star',
              'added last': 'additional observations (identified after the main sample)',
              'refresh': 'additional observations (second archive query)'}
_R42_REP = {'refresh reading': 'reading in the additional observations'}


def _cand_r42():
    out = []
    for r in csv.DictReader(open(os.path.join(BASE, 'candidates_r42.csv'))):
        r = dict(r)
        r.pop('drift_src', None)
        r['basis'] = _R42_BASIS.get(r['basis'], r['basis'])
        r['rep_status'] = _R42_REP.get(r['rep_status'], r['rep_status'])
        out.append(r)
    return out


TABLES.append(Table(
    'candidates/candidate_table.csv',
    ["Every candidate and secondary peak of the article's candidate table: block A, outside the full line mask in the "
     "main sample; B, outside the pre-inspection mask only; S, secondary peaks; D, HD 14055 in additional observations."],
    "(eb, f_topo) joins candidates/threshold_crossings.csv where the candidate is in the stored spectra.",
    [('block', '', 'A outside the full mask (main sample); B outside the pre-inspection mask only; S secondary peak; '
                   'D HD 14055, additional observations'),
     ('kind', '', 'candidate or secondary peak'), ('star', '', 'star'), ('system', '', 'system'),
     ('eb', '', 'ALMA execution block identifier'), ('array', '', '12m or 7m'),
     ('basis', '', 'data set and how the spectrum was read'),
     ('f_topo', 'GHz', 'sky frequency'), ('f_star', 'GHz', "frequency in the star's frame"),
     ('T', '', 'search statistic'), ('drift', 'Hz/s', 'fitted drift, observatory frame'),
     ('a_los', 'm/s2', 'line-of-sight acceleration c*drift/f_topo'),
     ('full_line', '', 'nearest transition of the full mask'), ('full_dv', 'km/s', 'its offset'),
     ('pre_line', '', 'nearest transition of the pre-inspection mask'), ('pre_dv', 'km/s', 'its offset'),
     ('out_full', '', 'outside the full mask'), ('out_pre', '', 'outside the pre-inspection mask'),
     ('screened', '', 'removed by the atmospheric screen'),
     ('common_mol', '', 'nearest transition of a common molecule within 50 km/s'), ('common_dv', 'km/s', 'its offset'),
     ('rep_status', '', 'repeat test status'), ('T_rep', '', 'repeat reading at a fixed stellar-frame frequency'),
     ('vis', '', 'visibility test'), ('two', '', 'window holding two candidates outside the mask')],
    _cand_r42()))
assert len(TABLES[-1].rows) == maci('SsNRows'), ('candidate table rows vs \\SsNRows', len(TABLES[-1].rows))


'''
if 'candidates/candidate_table.csv' not in z:
    assert ANCH in z, 'zdeposit anchor (chance rows)'
    z = z.replace(ANCH, BLOCK + ANCH, 1)
    ch.append('candidates/candidate_table.csv')
# frozen/ record (copied verbatim after the tables are written; the copy step sits before the README listing)
ANCH2 = "_tree = collections.OrderedDict()"
FBLOCK = r'''# r42-I: frozen/ -- the analysis rules committed before any round-42 computation and the step-7 archive query, verbatim
_R42DEP = json.load(open(os.path.join(BASE, 'r42inputs', 'I', 'deposit_r42.json')))
os.makedirs(os.path.join(OUT, 'frozen'), exist_ok=True)
with open(os.path.join(OUT, 'frozen', 'SHA256SUMS'), 'w') as _fh:
    for _it in _R42DEP['items']:
        if not _it['target'].startswith('frozen/'):
            continue
        _src = _it['path'] if os.path.isabs(_it['path']) else os.path.join(BASE, _it['path'])
        _b = open(_src, 'rb').read()
        if _it.get('sha256'):
            assert _hl.sha256(_b).hexdigest() == _it['sha256'], ('frozen item changed', _it['path'])
        _d = os.path.join(OUT, _it['target'])
        os.makedirs(os.path.dirname(_d), exist_ok=True)
        open(_d, 'wb').write(_b)
        _fh.write('%s  %s\n' % (_hl.sha256(_b).hexdigest(), _it['target'][len('frozen/'):]))


'''
if "'frozen', 'SHA256SUMS'" not in z:
    assert ANCH2 in z, 'zdeposit anchor (README tree)'
    z = z.replace(ANCH2, FBLOCK + ANCH2, 1)
    ch.append('frozen/ record')
open('zdeposit.py', 'w').write(z)

v = open('zverify.py').read()
a = "            or os.path.relpath(d, TREE).startswith(os.path.join('code', 'revised'))):   # r41-I: as run, V12 pins it"
if a in v and "startswith('frozen')" not in v:
    v = v.replace(a, "            or os.path.relpath(d, TREE).startswith(os.path.join('code', 'revised'))   # r41-I: as run, V12 pins it\n"
                     "            or os.path.relpath(d, TREE).startswith('frozen')):   # r42-I: verbatim frozen record, V12 pins it")
    ch.append('zverify V4 frozen/')
a = "    if rel.startswith('code/revised/'):   # r41-I: inputs of the revised programs as run (V12 pins them), not documented tables"
if a in v and "rel.startswith('frozen/')" not in v:
    v = v.replace(a, "    if rel.startswith('frozen/'):   # r42-I: verbatim frozen record (V12 pins it)\n        continue\n" + a)
    ch.append('zverify V2 frozen/')
a = "          and not f.startswith('code/revised/')]   # r41-I: the inputs of the revised programs, pinned below"
if a in v and "f.startswith('frozen/')]" not in v:
    v = v.replace(a, "          and not f.startswith('code/revised/')   # r41-I: the inputs of the revised programs, pinned below\n"
                     "          and not f.startswith('frozen/')]   # r42-I: verbatim frozen record, pinned below")
    ch.append('zverify V12 prose frozen/')
a = "gate('V12', not _prose and not _pbad and bool(_pipe),"
if a in v and '_zsum' not in v:
    v = v.replace(a, """#: r42-I: frozen/ -- every file listed in frozen/SHA256SUMS and byte-identical to it
_zsum = {}
if os.path.exists(os.path.join(TREE, 'frozen', 'SHA256SUMS')):
    for _ln in open(os.path.join(TREE, 'frozen', 'SHA256SUMS')):
        _h, _r = _ln.split(None, 1)
        _zsum['frozen/' + _r.strip()] = _h
_zf = [f for f in _files if f.startswith('frozen/') and f != 'frozen/SHA256SUMS']
_pbad += sorted(set(_zsum) ^ set(_zf))
_pbad += [f for f in _zf if hashlib.sha256(open(os.path.join(TREE, f), 'rb').read()).hexdigest() != _zsum.get(f)]
""" + a)
    ch.append('zverify V12 frozen/ SUMS')
open('zverify.py', 'w').write(v)
print('i42_patch_deposit: %s' % (', '.join(ch) or 'nothing to do'))
