#!/usr/bin/env python3
r"""r40_limits.py -- r40-I: ONE reader of the per-window upper limits of r40 WP R2 (frozen hand-off r40inputs/R2/).

Every generator that prints a quantity derived from the carrier-search upper limits (centimetre comparison, ETZ/HZ
table, CWTFM, forecast gain and its split, Fig. 1, the coverage figure, Table 3) takes them from here, so that one
definition holds across the paper: a system's upper limit is that of its best window read at the star, measured by
injections into that window's stored spectrum at T >= 6 (R2: ul6_W, with c_vis), and the summaries run over the
systems that are not position-conditional.  No numbers are written by this module.
"""
import csv
import os
import statistics as _st

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, 'r40inputs', 'R2')
#: r40-I pass 2b: the early-cycle frame fallback (c4_r40.py) -- adjusted window/system tables in r2c4/ where present
C4DIR = os.path.join(HERE, 'r2c4')


def _inp(name):
    p = os.path.join(C4DIR, name)
    return p if os.path.exists(p) else os.path.join(IN, name)


def systems(include_pos=True):
    """sid -> dict(ul, lo, hi, nu_lo, nu_hi, nu, chan_Hz, eb, array, use, pos, dist_pc, m6, changed)"""
    out = {}
    for r in csv.DictReader(open(_inp('system_limits.csv'))):
        pos = r['pos_cond'] == '1'
        if pos and not include_pos:
            continue
        out[r['system']] = dict(ul=float(r['ul6_W']), lo=float(r['ul6_lo_W']), hi=float(r['ul6_hi_W']),
                                ul_nodecor=float(r['ul6_nodecor_W']),
                                nu_lo=float(r['best_nu_lo_GHz']), nu_hi=float(r['best_nu_hi_GHz']),
                                nu=0.5 * (float(r['best_nu_lo_GHz']) + float(r['best_nu_hi_GHz'])),
                                chan_Hz=float(r['chan_width_Hz']), eb=r['best_eb'], array=r['best_array'],
                                use=r['best_window_use'], pos=pos, dist_pc=float(r['dist_pc']),
                                m6=float(r['m6']), e_unit=float(r['e_unit_W']), c4=r.get('c4_response', ''), changed=r['best_changed'] == 'True', key=r['best_key'])
    return out


def windows(included_only=True):
    out = []
    for r in csv.DictReader(open(_inp('window_limits.csv'))):
        if included_only and r['included'] != '1':
            continue
        out.append(r)
    return out


def headline():
    """the summary systems (not position-conditional)"""
    return systems(include_pos=False)


def median_ul():
    return _st.median(v['ul'] for v in headline().values())


def worst_ul():
    return max(v['ul'] for v in headline().values())


def n_le(x):
    return sum(1 for v in headline().values() if v['ul'] <= x)


def coarse():
    """r40-I (R2 follow-up r2b): per-window coarse-window calibration of the coarse-only systems ('coarse') and of the
    bright stars of the separate data set ('T5'), keyed by system id / T5 star name:
    dict(set, trig (90 per cent recovery power at the trigger of the best window), ul (T >= 6), nu (window centre),
    chan_Hz, key).  Empty when the hand-off file is absent."""
    p = os.path.join(IN, 'coarse_system_limits.csv')
    if not os.path.exists(p):
        return {}
    W = {r['key']: r for r in csv.DictReader(open(os.path.join(IN, 'coarse_window_limits.csv')))}
    # r40-I pass 2b: G 272-61 B's re-read used A's position (R1) -> its windows are not B's and leave the coarse table
    DROP = {'G 272-61B'}
    out = {}
    for r in csv.DictReader(open(p)):
        w = W[r['best_key']]
        if w['star'] in DROP:
            c = [x for x in W.values() if x['system'] == r['system'] and x['star'] not in DROP
                 and x['window_use'] in ('as published', 're-extracted') and x['ul6_W'] not in ('', 'inf')]
            w = min(c, key=lambda x: float(x['ul6_W']))   # best = smallest upper limit, as R2
            r = dict(r, best_key=w['key'], eirp90_W=w['eirp90_W'], ul6_W=w['ul6_W'])
        # r41-K1 (referee C1): 'ul' is the T >= 6 upper limit of the best window (the window chosen by the limit itself,
        #   among the windows whose star spectrum holds no unattributed group at T >= 6; inf if there is none) -- the
        #   coarse number every table and figure calls a limit; 'trig_same' is that window's trigger power (the
        #   sensitivity of the trigger, for a like-for-like ratio); 'trig' (system minimum over windows) is kept
        out[r['star'] if r['set'] == 'T5' else r['system']] = dict(
            set=r['set'], trig=float(r['eirp90_W']), ul=float(r['ul6_W']), trig_same=float(w['eirp90_W']),
            ul_lo=float(w['ul6_lo_W']), ul_hi=float(w['ul6_hi_W']), n_inj=int(float(w['n_inj'])),
            nu=0.5 * (float(w['nu_lo_GHz']) + float(w['nu_hi_GHz'])), chan_Hz=float(w['chan_width_Hz']), key=r['best_key'])
    return out
