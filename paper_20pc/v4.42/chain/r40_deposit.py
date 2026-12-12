#!/usr/bin/env python3
r"""r40_deposit.py -- r40-I: the deposited tables of the per-window injection calibration (r40 WP R2), built from the
frozen hand-off r40inputs/R2/ (window_limits.csv, system_limits.csv, validation.json, prevalence_curve.csv, criteria.json,
frozen/injection_records.csv.gz, frozen/window_channels.csv.gz) and the attribution mask of unmask_r26.json.
zdeposit.py imports TABLES() and writes them with its own Table machinery; code/upper_limits.py rebuilds the printed
limits and the prevalence bound from them (reproduce.py).  Writes nothing itself.

    TABLES(base) -> list of (path, about, join, columns, rows)
"""
import csv
import gzip
import json
import math
import os

SEED_MAIN = 40200000      # r40 R2 r2_jobs.py: seed of window row i = 40200000 + i (one stream per window)


def _f(x, nd=None):
    if x in ('', None):
        return ''
    v = float(x)
    if not math.isfinite(v):
        return 'inf' if v > 0 else ''
    return repr(v) if nd is None else ('%.*g' % (nd, v))


def TABLES(base):
    IN = os.path.join(base, 'r40inputs', 'R2')
    C4 = os.path.join(base, 'r2c4')   # r40-I pass 2b: early-cycle frame fallback (c4_r40.py)
    _i = lambda n: os.path.join(C4, n) if os.path.exists(os.path.join(C4, n)) else os.path.join(IN, n)  # noqa: E731
    WL = list(csv.DictReader(open(_i('window_limits.csv'))))
    SL = list(csv.DictReader(open(_i('system_limits.csv'))))
    VAL = json.load(open(os.path.join(IN, 'validation.json')))
    CRI = json.load(open(os.path.join(IN, 'criteria.json')))
    best = {r['best_key'] for r in SL}
    use = ('as published', 're-extracted')
    out = []
    wrows = []
    # r42-I: the seed column is the seed the window's own injection records carry (WP-A3 windows use the freeze's
    #   42300000 + row, the record windows 40200000 + row); the formula only where a window has no record
    import gzip as _gz
    _SEEDS = {}
    _ir = os.path.join(IN, 'frozen', 'injection_records.csv.gz')
    if os.path.exists(_ir):
        for _x in csv.DictReader(_gz.open(_ir, 'rt')):
            if _x['profile'] == 'own':
                _SEEDS.setdefault(_x['window_row'], set()).add(_x['seed'])
    assert all(len(v_) == 1 for v_ in _SEEDS.values()), 'a window with two seeds in its injection records'
    for r in WL:
        used = r['window_use'] in use and r['ul6_W'] not in ('', 'inf', 'nan') and math.isfinite(float(r['ul6_W']))
        wrows.append(dict(
            window_key=r['key'], window_row=r['i'], star=r['star'], system=r['system'], eb=r['eb'],
            nu_lo_GHz=r['nu_lo_GHz'], nu_hi_GHz=r['nu_hi_GHz'], array=r['array'], band=r['band'],
            chan_width_Hz=r['chan_width_Hz'], online_average=r['N'], dist_pc=r['dist_pc'], window_use=r['window_use'],
            used='1' if used else '0', position_conditional='1' if r['position_conditional'] in ('1', '1.0') else '0',
            best_window='1' if r['key'] in best else '0', n_injected=r['n_inj'], seed=(next(iter(_SEEDS[r['i']])) if r['i'] in _SEEDS else str(SEED_MAIN + int(r['i']))),
            masked_fraction=_f(r['masked_frac'], 6), early_cycle_response=_f(r.get('c4_response', '')), e_unit_W=_f(r['e_unit_W']), curve_A=_f(r['A']),
            curve_mu=_f(r['mu']), curve_s=_f(r['s']), m90=_f(r['m6']), m90_lo=_f(r['m6_lo']), m90_hi=_f(r['m6_hi']),
            local_A=_f(r['A_l']), local_mu=_f(r['mu_l']), local_s=_f(r['s_l']), eta_decor=_f(r['eta_decor']),
            decor_basis=r['decor_basis'], upper_limit_W=_f(r['ul6_W']), upper_limit_lo_W=_f(r['ul6_lo_W']),
            upper_limit_hi_W=_f(r['ul6_hi_W']), upper_limit_no_decor_W=_f(r['ul6_nodecor_W']),
            recovered_interior=_f(r['rec_inner'], 6), recovered_near_edge=_f(r['rec_edge'], 6),
            recovered_near_mask=_f(r['rec_nearmask'], 6), fraction_near_edge=_f(r['frac_edge'], 6),
            fraction_near_mask=_f(r['frac_nearmask'], 6)))
    out.append(('sensitivity/window_upper_limits.csv',
                ["The upper limit of every fine-channel window of the systems searched at the star, each calibrated by "
                 "its own injections.",
                 "Continuous drifting carriers were added to the window's stored dynamic spectrum at the star (its own "
                 "noise, time sampling and channel response), the survey's search, grouping and line mask were run, and "
                 "a carrier counts as recovered when an unattributed group with T of at least 6 holds a channel within "
                 "two of its start (sensitivity/injection_records.csv, one row per carrier).  The recovery curve "
                 "A Phi((ln f - mu)/s), f the carrier power over the window's trigger power, is fitted by maximum "
                 "likelihood; m90 is its 90 per cent multiple and the limit is E_unit x m90 x c_vis "
                 "(sensitivity/injection_parameters.csv).  The local curve (local_*) is the same in units of the trigger "
                 "power of the channel the carrier starts in; with sensitivity/window_channels.csv it gives the "
                 "frequency-dependent recovery used for the prevalence bound.  code/upper_limits.py refits every curve "
                 "from the records and rebuilds the limits and the bound."],
                'window_key joins sensitivity/injection_records.csv (via window_row), sensitivity/window_channels.csv '
                'and sensitivity/system_upper_limits.csv; (eb, nu_lo_GHz, star) join catalogues/window_sign_response.csv',
                [('window_key', '', 'system | block | lower edge'), ('window_row', '', 'row index of the window in the '
                  'injection campaign'), ('star', '', 'the star'), ('system', '', 'its stellar system'),
                 ('eb', '', 'ALMA execution block'), ('nu_lo_GHz', 'GHz', 'lower edge'), ('nu_hi_GHz', 'GHz', 'upper edge'),
                 ('array', '', '12m or 7m'), ('band', '', 'ALMA band'), ('chan_width_Hz', 'Hz', 'channel width'),
                 ('online_average', '', 'channels averaged on line (N)'), ('dist_pc', 'pc', 'distance'),
                 ('window_use', '', 'how the window is used (catalogues/window_sign_response.csv)'),
                 ('used', '', '1 where the window gives a limit (read at the star, outside the line mask somewhere)'),
                 ('position_conditional', '', '1 where the system\'s position is uncertain (left out of the summaries)'),
                 ('best_window', '', '1 for the window that sets its system\'s limit'),
                 ('n_injected', '', 'carriers injected'), ('seed', '', 'random seed of the window\'s injections'),
                 ('masked_fraction', '', 'fraction of the window\'s channels inside the line mask'),
                 ('early_cycle_response', '', 'for a window of a block observed before 2015 October whose recorded frame '
                  'could not be checked: the response a star would keep a full parallax from the point read; the unit power '
                  'and the limits of the row are already divided by it (empty otherwise)'),
                 ('e_unit_W', 'W', 'EIRP of a carrier at the window\'s trigger power (distance, beam, parallax, smearing '
                  'and decorrelation terms applied)'),
                 ('curve_A', '', 'ceiling of the recovery curve'), ('curve_mu', '', 'its location (ln f)'),
                 ('curve_s', '', 'its width (ln f)'), ('m90', '', '90 per cent multiple of the trigger power'),
                 ('m90_lo', '', '5 per cent point of m90 from resampling the injections'),
                 ('m90_hi', '', '95 per cent point'), ('local_A', '', 'ceiling of the local-unit curve'),
                 ('local_mu', '', 'its location'), ('local_s', '', 'its width'),
                 ('eta_decor', '', 'decorrelation factor applied (amplitude kept)'),
                 ('decor_basis', '', 'measured in the block or imputed from blocks of matched baselines'),
                 ('upper_limit_W', 'W', 'upper limit: E_unit x m90 x c_vis'),
                 ('upper_limit_lo_W', 'W', 'with m90_lo'), ('upper_limit_hi_W', 'W', 'with m90_hi'),
                 ('upper_limit_no_decor_W', 'W', 'without the decorrelation factor'),
                 ('recovered_interior', '', 'recovered fraction above m90 of carriers starting away from edges and mask'),
                 ('recovered_near_edge', '', 'the same for tracks that leave the window during the block'),
                 ('recovered_near_mask', '', 'the same for carriers starting within three channels of the mask'),
                 ('fraction_near_edge', '', 'share of the draws whose track leaves the window'),
                 ('fraction_near_mask', '', 'share of the draws starting within three channels of the mask')],
                wrows))
    srows = [dict(system=r['system'], position_conditional=r['pos_cond'], n_windows=r['n_windows'],
                  best_window_key=r['best_key'], eb=r['best_eb'], nu_lo_GHz=r['best_nu_lo_GHz'],
                  nu_hi_GHz=r['best_nu_hi_GHz'], array=r['best_array'], window_use=r['best_window_use'],
                  chan_width_Hz=r['chan_width_Hz'], dist_pc=r['dist_pc'], upper_limit_W=_f(r['ul6_W']),
                  upper_limit_lo_W=_f(r['ul6_lo_W']), upper_limit_hi_W=_f(r['ul6_hi_W']),
                  upper_limit_no_decor_W=_f(r['ul6_nodecor_W']), m90=_f(r['m6']),
                  best_window_reranked='1' if r['best_changed'] == 'True' else '0') for r in SL]
    out.append(('sensitivity/system_upper_limits.csv',
                ["Each system's upper limit: the smallest over its windows that give a limit "
                 "(sensitivity/window_upper_limits.csv).",
                 "The summaries the article prints (median, numbers at or below 1e15 and 1e16 W) are over the systems "
                 "whose position is secure (position_conditional 0)."],
                'best_window_key joins sensitivity/window_upper_limits.csv',
                [('system', '', 'stellar system'), ('position_conditional', '', '1: left out of the summaries'),
                 ('n_windows', '', 'windows that give a limit'), ('best_window_key', '', 'the window that sets the limit'),
                 ('eb', '', 'its block'), ('nu_lo_GHz', 'GHz', 'its lower edge'), ('nu_hi_GHz', 'GHz', 'its upper edge'),
                 ('array', '', '12m or 7m'), ('window_use', '', 'as published or re-extracted'),
                 ('chan_width_Hz', 'Hz', 'channel width'), ('dist_pc', 'pc', 'distance'),
                 ('upper_limit_W', 'W', 'upper limit'), ('upper_limit_lo_W', 'W', '5 per cent point from resampling'),
                 ('upper_limit_hi_W', 'W', '95 per cent point'),
                 ('upper_limit_no_decor_W', 'W', 'without the decorrelation factor'),
                 ('m90', '', '90 per cent multiple of the trigger power in that window'),
                 ('best_window_reranked', '', '1 where the window differs from the one deepest at the trigger')],
                srows))
    # injection records (one row per carrier)
    rrows = []
    with gzip.open(os.path.join(IN, 'frozen', 'injection_records.csv.gz'), 'rt') as fh:
        for r in csv.DictReader(fh):
            rrows.append(r)
    out.append(('sensitivity/injection_records.csv',
                ["Every injected carrier of the per-window calibration and whether it was recovered.",
                 "A carrier is a continuous tone with a constant drift, added to the stored dynamic spectrum at the star "
                 "before the per-integration baseline, at a start frequency uniform over the window's channels outside "
                 "the line mask and a drift uniform over the searched range; recovered (rec6) means an unattributed group "
                 "with T of at least 6 holds a channel within two of the start."],
                'window_row joins sensitivity/window_upper_limits.csv',
                [('window_row', '', 'the window'), ('seed', '', 'random seed of the window\'s draws'),
                 ('profile', '', 'own = the window\'s own channel response'),
                 ('f_over_ptrig', '', 'carrier power over the window\'s trigger power'),
                 ('start_chan', '', 'start channel (fractional: sub-channel phase)'),
                 ('drift_Hz_s', 'Hz/s', 'drift rate'), ('rec6', '', '1 if recovered at T >= 6'),
                 ('loc_T', '', 'largest statistic within two channels of the start'),
                 ('group_T', '', 'statistic of the group holding the carrier'),
                 ('group_attributed', '', '1 if that group is attributed by the line mask'),
                 ('becomes_crossing', '', '1 if the group is the window\'s largest above the trigger'),
                 ('ploc_over_ptrig', '', 'trigger power of the start channel over the window\'s'),
                 ('edge_chan', '', 'channels between the track and the nearer window edge'),
                 ('mask_dist_chan', '', 'channels from the start to the nearest masked channel')],
                rrows))
    crows = []
    with gzip.open(os.path.join(IN, 'frozen', 'window_channels.csv.gz'), 'rt') as fh:
        for r in csv.DictReader(fh):
            crows.append(r)
    out.append(('sensitivity/window_channels.csv',
                ["The channels of every calibrated window in the star's frame, with the line mask and the local trigger power.",
                 "ploc_rel is the trigger power of the channel (5 over the root of its summed inverse noise variance) "
                 "relative to the window's; a carrier starting there needs that much more power."],
                'window_key joins sensitivity/window_upper_limits.csv',
                [('window_key', '', 'the window'), ('channel', '', 'channel index'),
                 ('nu_star_GHz', 'GHz', 'channel frequency in the star\'s frame'),
                 ('masked', '', '1 inside the line mask'), ('ploc_rel', '', 'local trigger power over the window\'s')],
                crows))
    UM = json.load(open(os.path.join(base, 'unmask_r26.json')))['mask_intervals']
    out.append(('sensitivity/injection_mask_intervals.csv',
                ["The line mask in the star's frame as the injections and the prevalence bound apply it."],
                'frequencies compare with nu_star_GHz of sensitivity/window_channels.csv',
                [('lo_GHz', 'GHz', 'lower edge of a masked interval'), ('hi_GHz', 'GHz', 'upper edge')],
                [dict(lo_GHz=repr(float(a)), hi_GHz=repr(float(b))) for a, b in UM]))
    PAR = [('c_vis', repr(VAL['c_vis']), 'visibility-domain over dynamic-spectrum injection, 90 per cent power at T >= 6, '
            'on the 49 windows of the visibility campaign; multiplies every limit'),
           ('c_vis_lo', repr(VAL['c_vis_lo']), '2.5 per cent point'), ('c_vis_hi', repr(VAL['c_vis_hi']), '97.5 per cent point'),
           ('recovery_threshold_T', '6', 'a carrier counts when its group reaches this statistic'),
           ('association_channels', '2', 'the group must hold a channel within this many of the carrier\'s start'),
           ('group_threshold_T', '5', 'cells at or above the trigger, contiguous in frequency, form a group'),
           ('carriers_best_window', '4000', 'carriers injected in each system\'s best window'),
           ('carriers_other_window', '1500', 'carriers injected in every other window'),
           ('f_range_single', '1.5 10', 'carrier power drawn with ln f uniform between these multiples of the trigger '
            'power, windows without online channel averaging'),
           ('f_range_averaged', '0.9 10', 'the same for windows with online channel averaging'),
           ('seed_base', str(SEED_MAIN), 'seed of window_row i = seed_base + i'),
           ('prevalence_grid_GHz', '0.001', 'frequency grid of the prevalence bound (star\'s frame)'),
           ('prevalence_confidence', '0.95', 'the bound solves prod_i (1 - f C_i) = 1 - this'),
           ('n_injected_total', str(CRI['n_inj_main']), 'carriers in all windows')]
    out.append(('sensitivity/injection_parameters.csv',
                ["The settings of the per-window injection calibration and of the prevalence bound."],
                'read by code/upper_limits.py',
                [('parameter', '', 'name'), ('value', '', 'value'), ('meaning', '', 'what it is')],
                [dict(parameter=a, value=b, meaning=c) for a, b, c in PAR]))
    pc = list(csv.DictReader(open(_i('prevalence_curve.csv'))))
    out.append(('statistics/prevalence_curve.csv',
                ["The 95 per cent upper limit on the fraction of systems hosting a continuous carrier aimed at us, "
                 "against its EIRP, at a frequency uniform over each system's searched band outside the line mask."],
                'rebuilt by code/upper_limits.py',
                [('E_W', 'W', 'EIRP'), ('sum_c', '', 'summed per-system recovery probability'),
                 ('f95', '', 'the bound'), ('f95_no_decor', '', 'without the decorrelation factor'),
                 ('f95_decor_high', '', 'every power at the high end of the decorrelation range of the error budget'),
                 ('f95_decor_low', '', 'at the low end')],
                [dict(E_W=r['E'], sum_c=r['sum_c'], f95=r['f95'], f95_no_decor=r['f95_nodecor'],
                      f95_decor_high=r['f95_dechi'], f95_decor_low=r['f95_declo']) for r in pc]))
    return out
