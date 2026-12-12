Provenance copies of the r37-A5 Phase-A scripts (container referee_r37/code/A5/), as run on the v4.36 chain + deposit.
They are NOT run by the build; ye_r37.py recomputes what it can from the chain and reads the frozen outputs in r37inputs/A5/.
make_macros_a5.py is stored as .py.txt: it globbed the v4.36 numbers/ layer by path and numbers_check.py would demand a repoint of code that never runs.
