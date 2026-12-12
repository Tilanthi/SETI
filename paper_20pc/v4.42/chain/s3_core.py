#!/usr/bin/env python3
r"""s3_core.py -- r42-S3 (WP-B4): the candidate catalogue, derived from the chain's own records.

Imported by s3_r42.py (the round-4250 generator) and by s3_splat_query.py (the one-off frozen line query).
Reads only files in the chain tree (CH).  Nothing here is typed by hand: every candidate, its attribution under
both masks of the freeze (FREEZE_r42.md section 2), its drift, repeat reading and visibility result come from records.

THE WINDOW SET (freeze section 3: "every main-sample fine-channel window read at the star"):
  window_sign_response_r39.csv, search_class A, dsign_basis 'as published' or 're-extracted'   (v4.41: 284 + 50 = 334)
  + (P1 rerun) the WP-A3 windows that pass, from the P1 hand-off (see P1_HANDOFF below).
THE EVENTS AT THE STAR (groups: maximal runs of adjacent channels at T >= 5, at the largest cell):
  'as published' windows : r36inputs/anycell_r36.json star_events  [chan, T, f_topo]   (stored spectra)
  're-extracted' windows : r40inputs_R1/r1_windows.csv 'crossings' (R1 lean re-extraction, with drift and the
                           full-mask attribution of the R1 run), else r39inputs_T7/reext_windows.csv (asserted empty)
  P1 windows             : the P1 hand-off file, same columns as r1_windows.csv (P1_HANDOFF)
THE MASKS (freeze section 2):
  full mask   = maskframe_v411.TRANS_ALL (maskcat_v412 MASK, 111 entries) within +-50 km/s in the star's frame,
                plus the atmospheric screen M5 (calib_r15 telluric lines, 2 x 31.25 MHz, topocentric) as chance_v414
  pre-inspection mask = M1: for each of the 15 dictionary frequencies of seti_drift_search_generic.py (2026-08-30),
                every entry of r11inputs/linelist_v412.json of the same species within +-50 km/s of it and inside a
                searched island; +-50 km/s, star's frame; no M2-M5.
A candidate is the strongest group of a window at the star (one per window: the "crossing" of the record); a
secondary peak is any further group of that window that is not attributed (and not screened).
"""
import csv
import gzip
import json
import math
import os
import re
import sys

C_KMS = 299792.458
HALF = 50.0
TRIG = 5.0

# The 2026-08-30 dictionary (FREEZE_r42 section 2, M1), as (species in linelist_v412 'name', label, rest GHz)
#: values copied from seti_drift_search_generic.py:95-101 via the freeze; asserted against the frozen query below
M1_DICT = [
    ('CO', 'CO(1-0)', 115.271202), ('CO', 'CO(2-1)', 230.538000), ('CO', 'CO(3-2)', 345.795990),
    ('CO', 'CO(4-3)', 461.040768), ('CO', 'CO(6-5)', 691.473076),
    ('13CO', '13CO(2-1)', 220.398684), ('C18O', 'C18O(2-1)', 219.560354),
    ('HCN', 'HCN(1-0)', 88.631602), ('HCN', 'HCN(3-2)', 265.886434),
    ('HCO+', 'HCO+(1-0)', 89.188525), ('HCO+', 'HCO+(3-2)', 267.557626),
    ('CS', 'CS(5-4)', 244.935556), ('CN', 'CN(1-0)', 113.490970),
    ('SiO', 'SiO(5-4)', 217.104980), ('H2CO', 'H2CO(3(0,3)-2(0,2))', 218.222192),
]


def to_stellar(f_topo, v_bary, v_sys):
    return f_topo * (1.0 - v_bary / C_KMS) * (1.0 + v_sys / C_KMS)


def dv(f, f0):
    return C_KMS * (f - f0) / f0


class Chain:
    def __init__(self, ch, p1=None):
        self.ch = ch
        self.p1 = p1
        sys.path.insert(0, ch)
        self.J = lambda *p: json.load(open(os.path.join(ch, *p)))
        self.R = lambda *p: list(csv.DictReader(open(os.path.join(ch, *p))))

    # ------------------------------------------------------------------ masks
    def masks(self):
        import maskframe_v411 as mf
        import calib_r15 as c15
        self.mf = mf
        self.FULL = {k: v[0] for k, v in mf.TRANS_ALL.items()}
        self.FULL_TEX = {k: v[1] for k, v in mf.TRANS_ALL.items()}
        LL = self.J('r11inputs', 'linelist_v412.json')
        isl = LL['islands']
        inisl = lambda f: any(lo - 1e-9 <= f <= hi + 1e-9 for lo, hi in isl)  # noqa: E731
        name = lambda s: re.sub(r'\s*v\s*=\s*0\s*$', '', re.sub(r'<[^>]*>', '', s)).strip()  # noqa: E731
        M1 = {}
        self.M1_CHECK = []
        for sp, lab, f0 in M1_DICT:
            if not inisl(f0):
                self.M1_CHECK.append((lab, f0, 'outside every searched island', None))
                continue
            ent = [r for r in LL['rows'] if name(r['name']) == sp and abs(dv(r['f'], f0)) <= HALF and inisl(r['f'])]
            assert ent, ('M1 entry has no linelist rows', lab)
            strongest = max(ent, key=lambda r: (r['aij'] if r['aij'] is not None else -99))
            self.M1_CHECK.append((lab, f0, 'in island', abs(strongest['f'] - f0) * 1e3))
            for r in ent:
                M1['%s|%.6f' % (lab, r['f'])] = (r['f'], lab)
        self.M1 = {k: v[0] for k, v in M1.items()}
        self.M1_LAB = {k: v[1] for k, v in M1.items()}
        TL = self.J('r15inputs', 'calib', 'calspec_r15.json')
        self.TL_RAD = 2 * float(TL['tsys_resolution_MHz'])
        self.TL = sorted(x[0] for x in c15.telluric_lines(float(TL['t_atmosphere_K']), 80.0, 960.0)[1])

    def nearest(self, f_star, which):
        T = self.FULL if which == 'full' else self.M1
        best = min(T.items(), key=lambda kv: abs(dv(f_star, kv[1])))
        return best[0], best[1], dv(f_star, best[1])

    def telluric(self, f_topo):
        x = f_topo * 1e3
        return min(abs(x - a) for a in self.TL) <= self.TL_RAD

    # ------------------------------------------------------------------ windows and events
    def _p1keys(self):
        if not self.p1:
            return set()
        return {(r['eb'], round(min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])), 3)) for r in csv.DictReader(open(self.p1))}

    def windows(self):
        self._P1K = self._p1keys()
        W = [w for w in self.R('window_sign_response_r39.csv')
             if w['search_class'] == 'A' and w['dsign_basis'] in ('as published', 're-extracted')]
        AC = self.J('r36inputs', 'anycell_r36.json')['windows']
        acx = {}
        for a in AC:
            acx.setdefault((a['eb'], round(min(a['lo'], a['hi']), 3)), []).append(a)
        R1 = {}
        for r in self.R('r40inputs_R1', 'r1_windows.csv'):
            R1.setdefault((r['eb'], round(float(r['nu_lo_GHz']), 3)), []).append(r)
        T7 = {(r['eb'], round(float(r['nu_lo_GHz']), 3)): r for r in self.R('r39inputs_T7', 'reext_windows.csv')}
        self.SW = self.R('per_target_results_v3.99.csv')   # the window catalogue: star_snr = window maximum at the star
        self.NOPROF = []
        out = []
        for w in W:
            lo = round(min(float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])), 3)
            k = (w['eb'], lo)
            rec = dict(star=w['star'], system=w['system'], eb=w['eb'], lo=float(w['nu_lo_GHz']),
                       hi=float(w['nu_hi_GHz']), array=w['array'], basis=w['dsign_basis'], events=[])
            if w['dsign_basis'] == 'as published':
                c = acx.get(k, [])
                if len(c) > 1:
                    c = [a for a in c if a['star'].replace(' ', '').lower()[:6] == w['star'].replace(' ', '').lower()[:6]] or c
                if not c:
                    # four windows have no retained profile in anycell_r36: they hold no group if their window
                    # maximum at the star (whole beam) is below the trigger in the window catalogue
                    s = [x for x in self.SW if x['eb'] == w['eb'] and abs(float(x['flo_GHz']) - float(w['nu_lo_GHz'])) < 0.01]
                    assert len(s) == 1 and float(s[0]['star_snr']) < TRIG, \
                        ('as-published window not in anycell_r36 and not below the trigger', k)
                    rec.update(v_bary=None, v_sys=None, src='no profile; window maximum %s < 5' % s[0]['star_snr'])
                    self.NOPROF.append(k)
                    out.append(rec)
                    continue
                a = c[0]
                rec.update(v_bary=a['v_bary'], v_sys=a['v_sys'] or 0.0, src='anycell_r36 ' + a['key'])
                rec['events'] = [dict(f_topo=e[2], T=e[1], chan=e[0], drift=None) for e in a['star_events']]
            else:
                r1 = [r for r in R1.get(k, []) if r['star'] == w['star']] or R1.get(k, [])
                if r1:
                    r = r1[0]
                    rec.update(v_bary=float(r['v_bary']), v_sys=float(r['v_sys'] or 0.0), src='r1_windows ' + r['job'])
                    rec['events'] = [dict(f_topo=e['nu_topo_GHz'], T=e['T'], drift=e['drift_Hz_s'],
                                          r1_attr=e['attributed']) for e in json.loads(r['crossings'] or '[]')]
                elif k in getattr(self, '_P1K', set()):
                    continue      # r42-I: a WP-A3 window (re-extracted by P1's installer); p1_windows() adds it per component
                else:
                    t = T7[k]
                    assert int(t['n_new_crossings'] or 0) == 0, ('T7 re-extraction with crossings not handled', k)
                    rec.update(v_bary=None, v_sys=None, src='T7 ' + t['source'][:30])
            out.append(rec)
        if self.p1:
            out += self.p1_windows()
        return out

    # P1_HANDOFF: a csv with the columns of r40inputs_R1/r1_windows.csv (eb, star, system, spw, nu_lo_GHz, nu_hi_GHz,
    #   chanwidth_Hz, crossings [JSON list of {nu_topo_GHz, T, drift_Hz_s, attributed}], v_bary, v_sys, ...) plus
    #   'array' and 'p1_status' ('included' for a window that passes the freeze's WP-A3 chain).  Only fine-channel
    #   rows (chanwidth_Hz < 5 MHz) with p1_status == 'included' enter.  The 'crossings' list must hold EVERY group
    #   at T >= 5 at the star (attributed or not), as R1's did.
    #   Optional per-crossing keys, used when present: 'T_rep' (combined repeat reading at the stationary track in
    #   separated sessions, the record's reader) and 'n_sep' (0 = no separated session at that frequency).
    def p1_windows(self):
        out = []
        WS = {(w['eb'], round(min(float(w['nu_lo_GHz']), float(w['nu_hi_GHz'])), 3)): w['dsign_basis']
              for w in self.R('window_sign_response_r39.csv') if w['search_class'] == 'A'}
        for r in csv.DictReader(open(self.p1)):
            if float(r['chanwidth_Hz']) >= 5e6 or r.get('p1_status', 'included') != 'included':
                continue
            k = (r['eb'], round(min(float(r['nu_lo_GHz']), float(r['nu_hi_GHz'])), 3))
            # r42-I: after install_p1.sh the window table marks the A3 windows 're-extracted' (t7_dsign reads P1's rows)
            assert WS.get(k, 'excluded').startswith('excluded') or WS.get(k) == 're-extracted', ('P1 window already read at the star', k)
            out.append(dict(star=r['star'], system=r['system'], eb=r['eb'], lo=float(r['nu_lo_GHz']),
                            hi=float(r['nu_hi_GHz']), array=r['array'], basis='WP-A3', v_bary=float(r['v_bary']),
                            v_sys=float(r['v_sys'] or 0.0), src='P1 ' + os.path.basename(self.p1),
                            events=[dict(f_topo=e['nu_topo_GHz'], T=e['T'], drift=e['drift_Hz_s'],
                                         r1_attr=e['attributed'],
                                         p1=dict(T_rep=e.get('T_rep'), n_sep=e.get('n_sep')))
                                    for e in json.loads(r['crossings'] or '[]')]))
        return out

    # ------------------------------------------------------------------ classification
    def classify(self, W):
        rows = []
        for w in W:
            if not w['events']:
                continue
            ev = sorted(w['events'], key=lambda e: -e['T'])
            for i, e in enumerate(ev):
                fs = to_stellar(e['f_topo'], w['v_bary'], w['v_sys'] or 0.0)
                kf, f0f, dvf = self.nearest(fs, 'full')
                kp, f0p, dvp = self.nearest(fs, 'pre')
                scr = self.telluric(e['f_topo'])
                rows.append(dict(star=w['star'], system=w['system'], eb=w['eb'], array=w['array'],
                                 basis=w['basis'], win_lo=w['lo'], win_hi=w['hi'], v_bary=w['v_bary'],
                                 v_sys=w['v_sys'] or 0.0, f_topo=e['f_topo'], f_star=fs, T=e['T'],
                                 drift=e.get('drift'), rank=i, n_events=len(ev),
                                 full_line=kf, full_tex=self.FULL_TEX[kf], full_dv=dvf, full_attr=abs(dvf) <= HALF,
                                 pre_line=self.M1_LAB[kp], pre_dv=dvp, pre_attr=abs(dvp) <= HALF, screened=scr,
                                 r1_attr=e.get('r1_attr'), p1=e.get('p1'), src=w['src']))
        for r in rows:
            r['kind'] = 'candidate' if r['rank'] == 0 else 'secondary'
            r['out_full'] = not r['full_attr'] and not r['screened']
            r['out_pre'] = not r['pre_attr']          # M5 is not part of the pre-inspection mask
        return rows


# ====================================================================== the table rows
def _k(eb, f, nd=3):
    return (eb, round(float(f), nd))


class Assemble:
    """Every row of the candidate table, with every column except the common-species match (needs the frozen query)."""

    def __init__(self, ch, extra_dir):
        self.ch = ch
        self.X = extra_dir

    def lookups(self):
        ch = self.ch
        D = {}
        src = {}
        def put(eb, f, v, s):
            k = _k(eb, f, 4)
            if k in D and abs(D[k] - float(v)) > 0.2:
                raise AssertionError(('drift disagrees between records', k, D[k], src[k], v, s))
            D.setdefault(k, float(v)); src.setdefault(k, s)
        for cid, c in ch.J('r10inputs', 'recur_v411.json')['crossings'].items():
            if c.get('discovery') and c['discovery'].get('drift_Hz_s') is not None:
                put(c['eb'], c['freq_GHz'], c['discovery']['drift_Hz_s'], 'recur_v411 ' + cid)
        for x in ch.J('r37inputs', 'A4', 'six_cells_A4.json'):
            put(x['eb'], x['f_topo_GHz'], x['drift_Hz_s'], 'six_cells_A4')
        for x in ch.J('r41inputs', 'F1', 'reext_weaker_F1.json'):
            put(x['eb'], x['f_topo_GHz'], x['drift_Hz_s'], 'reext_weaker_F1')
        for x in ch.J('r39inputs', 'T6', 'outside_windows_T6.json')['rows']:
            if x['T_star'] >= TRIG:
                put(x['eb'], x['nu_peak_GHz'], x['drift'], 'outside_windows_T6')
        for x in json.load(open(os.path.join(self.X, 'drift_extra_s3.json')))['rows']:
            put(x['eb'], x['f_topo_GHz'], x['drift_Hz_s'], 'drift_extra_s3 (search result json, sha256 %s)' % x['sha256'][:8])
        self.DRIFT, self.DSRC = D, src
        self.ARR_X = {x['eb']: x['array'] for x in json.load(open(os.path.join(self.X, 'array_extra_s3.json')))['rows']}
        # repeat test (Fig. 11's record): r37inputs/A1/recurrence_tests_stationary.csv, the tested set of w2_c1x_r39 /
        # fig_n6_r38 (status ok, unattributed, a reading, discovery read at the star)
        import dsign_r39 as DS
        self.REP = {}
        for r in ch.R('r37inputs', 'A1', 'recurrence_tests_stationary.csv'):
            tested = (r['status'] == 'ok' and r['unattributed'] == 'True' and r['new_T_rep'] != ''
                      and DS.crossing_at_star(r['eb'], float(r['freq_GHz'])))
            self.REP[_k(r['eb'], r['freq_GHz'])] = dict(cid=r['cid'], status=r['status'], n_sep=r['n_sep'],
                                                       T_rep=float(r['new_T_rep']) if r['new_T_rep'] else None,
                                                       tested=tested, unattr=r['unattributed'] == 'True')
        self.REFR = ch.J('archrefresh_r39.json')['readings']['outside_crossings']
        self.VIS = {_k(r['eb'], r['f_topo_GHz']): r for r in ch.J('vis_r37.json')['rows']}
        self.T2 = {}
        for r in ch.R('t2_cells_r39.csv'):
            self.T2[_k(r['eb'], r['nu_GHz'])] = r

    def drift(self, eb, f, given=None):
        k = _k(eb, f, 4)
        if given is not None:
            if k in self.DRIFT:
                assert abs(self.DRIFT[k] - float(given)) < 0.2, ('drift', k, self.DRIFT[k], given)
            return float(given), 'event record'
        return self.DRIFT.get(k), self.DSRC.get(k)

    def rep(self, eb, f, kind, block):
        if kind == 'secondary':
            return 'not tested', None
        r = self.REP.get(_k(eb, f))
        if r is None:
            return 'not in the repeat selection', None
        if r['status'] != 'ok' or r['T_rep'] is None:
            return 'none', None                     # no separated session at that frequency
        if r['tested']:
            return 'tested', r['T_rep']
        if not r['unattr']:
            return 'reading (full mask attributes it)', r['T_rep']
        return 'not tested (discovery not read at the star)', None

    def vis(self, eb, f, kind):
        if kind == 'secondary':
            t = self.T2.get(_k(eb, f))
            if t is None:
                return 'not tested'
            return 'point-like (baseline split)' if t['R_verdict'].startswith('within') else 'below point-source range'
        v = self.VIS.get(_k(eb, f))
        if v is None:
            return 'not fitted'
        return {'compact': 'positive, point-like', 'weaker than a point source': 'positive, weaker than a point source',
                'fitted, no positive response': 'no response at the star'}.get(v['class'], 'not fitted')

    def rows(self, CL):
        """CL = Chain.classify output.  Blocks: A outside the full mask; B outside the pre-inspection mask only;
        S secondary peaks (outside either mask); D the additional observations of HD 14055 (added last, refresh)."""
        out = []
        cand = [r for r in CL if r['kind'] == 'candidate']
        sec = [r for r in CL if r['kind'] == 'secondary' and (r['out_full'] or r['out_pre'])]
        wkey = lambda r: (r['eb'], r['win_lo'], r['star'])  # noqa: E731
        two_full = {wkey(r) for r in sec if r['out_full']} & {wkey(r) for r in cand if r['out_full']}
        two_pre = {wkey(r) for r in sec if r['out_pre']} & {wkey(r) for r in cand if r['out_pre']}
        for r in cand:
            if r['out_full']:
                blk = 'A'
            elif r['out_pre']:
                blk = 'B'
            else:
                continue
            out.append(self._row(r, blk, 'candidate', wkey(r) in (two_full if blk == 'A' else two_pre)))
        for r in sec:
            out.append(self._row(r, 'S', 'secondary', wkey(r) in two_full or wkey(r) in two_pre))
        out += self.block_d()
        return out

    def _row(self, r, blk, kind, two):
        d, ds = self.drift(r['eb'], r['f_topo'], r.get('drift'))
        assert d is not None, ('no drift for', r['star'], r['eb'], r['f_topo'])
        st, trep = self.rep(r['eb'], r['f_topo'], kind, blk)
        if r.get('p1') and kind == 'candidate':          # WP-A3 window: the P1 hand-off's own repeat reading
            p = r['p1']
            if p.get('n_sep') is not None and int(p['n_sep']) == 0:
                st, trep = 'none', None
            elif p.get('T_rep') is not None:
                st, trep = ('tested' if blk == 'A' else 'reading (full mask attributes it)'), float(p['T_rep'])
        # a re-read window's candidate: the record's visibility fits belong to the stored reading and are not counted
        vis = self.vis(r['eb'], r['f_topo'], kind) if (r['basis'] == 'as published' or kind == 'secondary') \
            else 'not fitted'
        return dict(block=blk, kind=kind, star=r['star'], system=r['system'], eb=r['eb'], array=r['array'],
                    basis=r['basis'], f_topo=r['f_topo'], f_star=r['f_star'], T=r['T'], drift=d, drift_src=ds,
                    a_los=C_KMS * 1e3 * d / (r['f_topo'] * 1e9), full_line=r['full_line'], full_tex=r['full_tex'],
                    full_dv=r['full_dv'], pre_line=r['pre_line'], pre_dv=r['pre_dv'], out_full=r['out_full'],
                    out_pre=r['out_pre'], screened=r['screened'], rep_status=st, T_rep=trep,
                    vis=vis, two=two)

    def block_d(self):
        """HD 14055 in blocks outside the main sample: the two crossings of the blocks searched last (in the repeat
        test, Fig. 11) and the two of the archive refresh (repeat readings in the text)."""
        ch = self.ch
        out = []
        X37 = {(r['eb'], round(float(r['nu_topo_GHz']), 4)): r for r in ch.R('crossings_by_data_set_r37.csv')}
        for cid, c in ch.J('r10inputs', 'recur_v411.json')['crossings'].items():
            k = (c['eb'], round(float(c['freq_GHz']), 4))
            x = X37.get(k)
            if x is None or x['data_set'] != 'archival tail':
                continue
            fs = float(x['nu_star_GHz'])
            out.append(self._drow('D', 'added last', x['star'], c['eb'], float(c['freq_GHz']), fs, float(c['tstar'])))
        for c in self.REFR:
            if c['star'].replace(' ', '') != 'HD14055':
                continue                      # HD 172555's two were read too far from the star to count
            out.append(self._drow('D', 'refresh', 'HD 14055', c['eb'], c['nu_topo_GHz'], c['nu_star_GHz'], c['T_star'],
                                  trep=c['T_rep_sep']))
        return out

    def _drow(self, blk, sub, star, eb, ft, fs, T, trep=None):
        kf, f0f, dvf = self.ch.nearest(fs, 'full')
        kp, f0p, dvp = self.ch.nearest(fs, 'pre')
        d, ds = self.drift(eb, ft)
        assert d is not None, ('no drift', eb, ft)
        if trep is None:
            st, trep = self.rep(eb, ft, 'candidate', blk)
        else:
            st = 'refresh reading'
        return dict(block=blk, kind='candidate', sub=sub, star=star, system='HD 14055', eb=eb, array=self.ARR_X[eb],
                    basis=sub, f_topo=ft, f_star=fs, T=T, drift=d, drift_src=ds, a_los=C_KMS * 1e3 * d / (ft * 1e9),
                    full_line=kf, full_tex=self.ch.FULL_TEX[kf], full_dv=dvf, pre_line=self.ch.M1_LAB[kp], pre_dv=dvp,
                    out_full=abs(dvf) > HALF, out_pre=abs(dvp) > HALF, screened=self.ch.telluric(ft), rep_status=st,
                    T_rep=trep, vis=self.vis(eb, ft, 'candidate'), two=False)
