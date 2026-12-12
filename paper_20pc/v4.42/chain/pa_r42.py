#!/usr/bin/env python3
"""r42-P1 generator (round 4210, prefix \\Pa): WP-A3 -- the 272 windows (60 EBs) of freeze_r42/a3_windows.csv read at the
star, the processing manifest and the sample hierarchy (Part 3 A3.5).

Inputs (chain-relative; made by P1's lanes + p1_build.py, installed by r42inputs/P1/install_p1.sh):
  freeze_r42/a3_windows.csv            the frozen list
  r42inputs/P1/p1_manifest.csv         every A3 EB: status (processed/dropped), reason, route, sizes, read position
  r42inputs/P1/reext_windows_r42.csv   every A3 window read at the star (primary group, both masks, noise ratio)
  r42inputs/P1/p1_windows.csv          the same windows with every T >= 5 group (S3's format)
  r42inputs/P1/validation.json         chain validation numbers (old-sign reproduction, point source, segmented, legacy,
                                       online-flag check of ruling R1)
  ALMA_Technosignatures_40pc/catalogues/{stellar_sample,window_sign_response}.csv   (after make; window table incl.
                                       the A3 windows that are 're-extracted')
  r40inputs/R2/system_limits.csv, r40inputs/R2/coarse_system_limits.csv           (P1's R2-format hand-off)
  s1_system_q_r42*.csv (optional)      S1's occurrence set (systems used for the population statistic)
Outputs: numbers/survey_numbers_round4210.tex, pa_r42.json.  DRIVE=k (env) breaks check k on purpose."""
import csv, glob, json, os, sys

DRIVE = int(os.environ.get('DRIVE', '0'))
IN = 'r42inputs/P1/'
DEP = 'ALMA_Technosignatures_40pc/catalogues/'
FAIL = []


def ck(name, ok, info=''):
    print('  [%s] %s  %s' % ('PASS' if ok else 'FAIL', name, info), flush=True)
    if not ok:
        FAIL.append(name)


def rows(p):
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


A3 = rows('freeze_r42/a3_windows.csv')
MAN = rows(IN + 'p1_manifest.csv')
RX = rows(IN + 'reext_windows_r42.csv')
S3 = rows(IN + 'p1_windows.csv')
VAL = json.load(open(IN + 'validation.json'))
SS = rows(DEP + 'stellar_sample.csv')
WSR = rows(DEP + 'window_sign_response.csv')
SL = rows('r40inputs/R2/system_limits.csv')
CSL = rows('r40inputs/R2/coarse_system_limits.csv')
SQ = sorted(glob.glob('s1_system_q_r42*.csv'))

ebs = sorted({a['eb'] for a in A3})
proc = [m for m in MAN if m['status'] == 'processed']
drop = [m for m in MAN if m['status'] == 'dropped']
ck('A1 freeze list: 272 windows, 60 EBs, manifest has every EB once',
   DRIVE != 1 and len(A3) == 272 and len(ebs) == 60 and sorted(m['eb'] for m in MAN) == ebs,
   '%d windows, %d EBs, manifest %d' % (len(A3), len(ebs), len(MAN)))
ck('A2 every EB is processed or dropped with a reason (queue finished)',
   DRIVE != 2 and all(m['status'] in ('processed', 'dropped') for m in MAN) and all(m['reason'] for m in drop),
   '%d processed, %d dropped' % (len(proc), len(drop)))
rows_read = {int(r['a3_row']) for r in RX}
ck('A3 every window read at the star is a freeze-list window of a processed EB, read once',
   DRIVE != 3 and len(rows_read) == len(RX) and rows_read <= {int(a['row']) for a in A3}
   and {r['eb'] for r in RX} <= {m['eb'] for m in proc}, '%d windows read' % len(RX))
ck('A4 the S3 table has the same windows as the star-side table',
   DRIVE != 4 and {int(r['a3_row']) for r in S3} == rows_read)
nr = sorted(float(r['noise_ratio']) for r in RX if r['noise_ratio'])
ck('A5 new/published noise of every window read within 0.3-2 (calibration and flux scale reproduced; < 1 where the\n'
   '   whole-beam rule finds more on-source time than the stored product -- the chain floors the ratio at 1)',
   DRIVE != 5 and nr and 0.3 < nr[0] and nr[-1] < 2.0, 'range %.3f-%.3f, %d below 0.9' % (nr[0], nr[-1], sum(1 for x in nr if x < 0.9)) if nr else 'none')
reread_tbl = [w for w in WSR if w['window_use'] == 're-extracted']
a3keys = {(a['eb'], round(float(a['nu_lo_GHz']), 3), a['star']) for a in A3 if int(a['row']) in rows_read}
tblkeys = {(w['eb'], round(float(w['nu_lo_GHz']), 3), w['star']) for w in reread_tbl}
ck('A6 every A3 window read at the star is a re-extracted window of the window table (install applied, make run)',
   DRIVE != 6 and a3keys <= tblkeys, '%d of %d in the table' % (len(a3keys & tblkeys), len(a3keys)))

fine = {int(a['row']) for a in A3 if a['search_class'] == 'A'}
cr = [r for r in RX if r['new_crossings']]
cr_un = [r for r in cr if r['new_crossings'].endswith(':U')]
cr_un_pre = [r for r in cr if r['primary_attributed_pre'] == '0']
# sample hierarchy (A3.5)
sys_all = sorted({s['system'] for s in SS})
fine_sys = sorted({w['system'] for w in WSR if w['search_class'] == 'A' and w['included'] == '1'})
lim_sys = sorted(({r['system'] for r in SL} | {r['system'] for r in CSL if r.get('set', 'main') != 'T5'}) & set(sys_all))   # main sample
if SQ:
    occ_sys = sorted({r['system'] for r in rows(SQ[0]) if r.get('pos_cond', '0') == '0'})
    occ_src = os.path.basename(SQ[0])
else:
    occ_sys, occ_src = [], 'S1 occurrence table absent'
ck('A7 hierarchy nested: suitable >= fine-channel and >= valid limit >= population set',
   DRIVE != 7 and len(sys_all) >= len(fine_sys) and len(sys_all) >= len(lim_sys) >= len(occ_sys),
   '%d >= %d; %d >= %d (%s)' % (len(sys_all), len(fine_sys), len(lim_sys), len(occ_sys), occ_src))

MAC = []


def m(name, val, meaning):
    MAC.append((name, str(val), meaning))


m('PaNWinList', len(A3), 'windows of the frozen list not read at the star in the record')
m('PaNWinListFine', sum(1 for a in A3 if a['search_class'] == 'A'), '... of them fine-channel windows')
m('PaNWinListCoarse', sum(1 for a in A3 if a['search_class'] == 'B'), '... of them coarse windows')
m('PaNEbList', len(ebs), 'execution blocks of the frozen list')
m('PaNSysList', len({a['system'] for a in A3}), 'systems of the frozen list')
m('PaNEbDone', len(proc), 'execution blocks processed (raw data fetched, delivered calibration and flags applied, read at the star)')
m('PaNEbDropped', len(drop), 'execution blocks dropped (reason in the manifest)')
m('PaNWinRead', len(RX), 'frozen-list windows read at the star')
m('PaNWinReadFine', sum(1 for r in RX if int(r['a3_row']) in fine), '... fine-channel')
m('PaNWinReadCoarse', sum(1 for r in RX if int(r['a3_row']) not in fine), '... coarse')
m('PaNEbSegmented', sum(1 for m_ in proc if 'segmented' in m_['route']), 'processed EBs extracted in time segments (scratch-disk limit)')
m('PaNEbLegacy', sum(1 for m_ in proc if m_['route'].startswith('legacy')), 'processed EBs with a delivered calibration script (early cycles)')
m('PaNoiseMin', '%.2f' % nr[0] if nr else '--', 'smallest new/published noise ratio of a window read at the star')
m('PaNoiseMax', '%.2f' % nr[-1] if nr else '--', 'largest new/published noise ratio')
m('PaNWinNoiseLow', sum(1 for x in nr if x < 0.9), 'windows whose new noise is below 0.9 of the stored (more on-source time in the whole beam)')
m('PaNCross', len(cr), 'windows read at the star whose largest group reaches T = 5')
m('PaNCrossUnattr', len(cr_un), '... unattributed under the full mask')
m('PaNCrossUnattrPre', len(cr_un_pre), '... unattributed under the pre-inspection mask')
m('PaNCrossAttr', len(cr) - len(cr_un), '... attributed to a masked line (full mask)')
tmax = max((float(r['new_crossings'].split(':')[1]) for r in cr_un), default=0.0)
m('PaTMaxUnattr', '%.2f' % tmax if cr_un else '--', 'largest unattributed T among the frozen-list windows read at the star')
m('PaNSysSuitable', len(sys_all), 'systems with suitable archival data (main sample)')
m('PaNSysFine', len(fine_sys), 'systems with fine-channel data read at the star')
m('PaNSysLimit', len(lim_sys), 'systems with a valid upper limit (carrier or coarse)')
m('PaNSysLimitFine', len({r['system'] for r in SL}), 'systems with a carrier (fine-channel) limit')
m('PaNSysSecure', len(occ_sys) if occ_sys else '--', 'systems with secure astrometry used for the population statistic')
for k, v in VAL.get('macros', {}).items():
    m(k, v['value'], v['meaning'])
for name, _, _ in MAC:
    assert name.isalpha(), name
ck('A8 macro names unique, letters only', DRIVE != 8 and len({x[0] for x in MAC}) == len(MAC), '%d macros' % len(MAC))
# r42-I: PA_PRE=1 (first pass in make, before zdeposit writes the window table) tolerates A6; PA_PROV=1 (dry run on a
#   provisional hand-off) tolerates A2.  The record build runs the second pass with neither.
if os.environ.get('PA_PRE') == '1' and not DRIVE:
    FAIL = [f for f in FAIL if not f.startswith('A6')]
if os.environ.get('PA_PROV') == '1' and not DRIVE:
    FAIL = [f for f in FAIL if not f.startswith('A2')]
if FAIL:
    print('CHECKS FAILED:', FAIL); sys.exit(1)
if DRIVE:
    print('DRIVE %d did not fire' % DRIVE); sys.exit(2)
os.makedirs('numbers', exist_ok=True)
with open('numbers/survey_numbers_round4210.tex', 'w') as fh:
    fh.write('%% generated by pa_r42.py (r42-P1, WP-A3 + sample hierarchy) -- do not edit\n')
    for name, val, mean in MAC:
        fh.write('\\newcommand{\\%s}{%s}%% %s\n' % (name, val, mean))
json.dump(dict(macros={a: dict(value=b, meaning=c) for a, b, c in MAC}, dropped=drop,
               hierarchy=dict(suitable=sys_all, fine=fine_sys, limit=lim_sys, population=occ_sys, population_source=occ_src)),
          open('pa_r42.json', 'w'), indent=1)
print('ALL CHECKS PASS; %d macros -> numbers/survey_numbers_round4210.tex' % len(MAC))
