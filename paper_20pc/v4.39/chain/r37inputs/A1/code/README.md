# r37-A1 code (canonical run location hyd-astra /data/work/astra-pa/SETI/r37/a1/{code,inputs,out,logs,data})
Order:
1. r37_recur_stat.py <plan> <out> [--vsys-extra f]   (hyd; census = chain r10inputs/recur_plan_v411.json; holdout = r11inputs/events/plan_holdout.json
   with --vsys-extra vsys_holdout_v412.json; lines = r20inputs/plan_lines_r20.json; HD 14055 own stems = results/A1/raw/plan_hd14055_own.json)
2. r37_swap.py <frozen record> <r37 out> <stationary record> [--variant mid_]   (asserts bit-exact reproduction of the frozen readings)
3. in a sandbox copy of the chain: install results/A1/stationary/* and run the generators (A1_repeat.md §3/§6)
4. r37_summary.py, r37_hd14055.py, r37_lines_holdout.py, r37_null.py  (run from the sandbox chain dir; epochs_r14 needed)
5. run_inj.sh -> r37_inject_stat.py (hyd), r37_inj_analyse.py <sepblocks.json> <inj dir> <out>
6. r37_macros.py results/A1  -> macros_A1.json
