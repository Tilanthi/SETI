# r39inputs_I4 (r39-I4, review E3 M2: the repeat-test positive control)
- stat_lines.json: r37-A1 stationary repeat reader output for the 15 line crossings (hyd-astra
  /data/work/astra-pa/SETI/r37/a1/out/stat_lines.json, Dec 2; r37inputs/A1/code/r37_recur_stat.py on
  r20inputs plan_lines_r20.json). rows[] = per repeat window, first-integration anchor and mid-time anchor (mid_*),
  swept readings. i4_lines_r39.py check I4a: recombined with the record rule it reproduces
  r37inputs/A1/lines_holdout_stationary.json new_sep for all 15.
- badweight.json: the 27 products with the archived visibility-weight fault (hyd SETI/r8stack/badweight.json;
  count = r10inputs/badweight_v411.json n_products_flagged, check I4b). The census reader drops them
  (bad_weight_product); the lines chain did not (zeta2 Ret / HR 1010 repeat A002_Xc6b674_X28f5 spw0).
