#!/usr/bin/env python3
"""r37-A2 task 1 (Claude C6): which time base sets the drift step, and the
largest end-to-end drift mismatch between two trials, from the search products.

Search (seti_drift_search_generic.py l.453-455): span = dt.max() - dt.min() over
the integrations it KEEPS (timestamps, i.e. integration centres); step =
chanw / span / 2; trials arange(-dmax, dmax + step, step).  A carrier midway
between two trials differs from each by step/2, so over the track the search
fits (first to last kept integration = span) it drifts step/2 * span / chanw
= 0.25 channel from the nearer trial.

Inputs (hyd-astra): cat_rows_matched.json = catalogue rows joined to their
product _result.json (by eb + window edges).  Output gridmismatch.json.
"""
import json, sys
import numpy as np
C = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'cat_rows_matched.json'))
out = {}
for cls in 'AB':
    A = [o for o in C if o['search_class'] == cls and o['match'] != 'none']
    nA = sum(1 for o in C if o['search_class'] == cls)
    e2e = np.array([o['res_drift_step_Hz_s'] * o['res_time_span_s'] / o['res_chanwidth_Hz'] / 2 for o in A])
    # including half an integration either side (the carrier also moves during the first and last dump)
    tint = np.array([o['on_source_s'] and float(o['on_source_s']) / max(float(o['n_int'] or 0) or 1, 1) for o in A], dtype=float)
    span = np.array([o['res_time_span_s'] for o in A])
    nint = np.array([o['res_n_int'] for o in A], dtype=float)
    dtmed = span / np.maximum(nint - 1, 1)
    e2e_edges = e2e * (span + dtmed) / span
    onsrc_gt_span = int(sum(float(o['on_source_s']) > o['res_time_span_s'] for o in A))

    def I(x):
        try:
            return int(float(x))
        except Exception:
            return -1
    gh = np.array([float(o['drift_max_Hz_s']) / (I(o['n_drift_trials']) - 1) * float(o['on_source_s']) / float(o['chanw_Hz'])
                   if I(o['n_drift_trials']) > 1 else 0 for o in A])
    out[cls] = dict(n_catalogue=nA, n_matched_products=len(A),
                    e2e_mismatch_chan_min=float(e2e.min()), e2e_mismatch_chan_max=float(e2e.max()),
                    n_tracks_longer_than_step_base=int(np.sum(e2e > 0.25 + 1e-9)),
                    e2e_incl_half_dump_each_end_max=float(e2e_edges.max()),
                    e2e_incl_half_dump_each_end_median=float(np.median(e2e_edges)),
                    n_catalogue_on_source_gt_span=onsrc_gt_span,
                    published_DriftGridFineHalf_recomputed=float(gh.max()),
                    n_catalogue_ndrift_ne_product=int(sum(I(o['n_drift_trials']) != int(o['res_n_drift_trials']) for o in A)),
                    n_catalogue_nint_ne_product=int(sum(I(o['n_int']) != int(o['res_n_int']) for o in A)))
json.dump(out, open('gridmismatch.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
