# r42inputs/P3 — FREEZE_r42 section 5 (WP-B2 step 7): further star-free 7 m fields

Rule (frozen before any step-7 computation): one fresh ALMA obscore query on the day step 7 starts, date and sha256
recorded before any field is read; R1a criteria 1-3 and 6 unchanged; one EB per MOUS (smallest public ASDM), size cap
<= 30 GB; every MOUS of R1 rows 1-73 excluded; ascending ASDM size; at most 200 fields; stop only at 200 or 48 h.

| file | content |
|---|---|
| obscore_p3_20261209.xml.meta.json | the query: text, service, UTC 2026-12-09T20:41:57-20:42:46Z, 129,358 rows, sha256 of the VOTable 7db6e89c… |
| (not in git) obscore_p3_20261209.xml.gz | the query result, 40.5 MB, sha256 d16de104…84d9 (astra-climate /data/paper_build/r42/p3/query/; deposit copy: see manifest) |
| code/p3_query.py | the query program |
| code/p3_select.py | the selection (R1 a_query.py + a_select.py filters verbatim; size cap 30 GB; rows 1-73 excluded) |
| code/p3_diag.py, p3_diag.txt | count of MOUS after each criterion |
| p3_mous_eligible.csv / p3_mous_sizes.csv / p3_selected.csv | eligible MOUS outside rows 1-73 / ASDM sizes / the step-7 field list — all EMPTY |
| p3_selected.meta.json | counts + sha256 of the three csv files |
| p3_extra_fields.json | per-window rows (pc_test.json format) of processed step-7 fields — none |
| p3_manifest.csv | deposit manifest of this lane |

Result: the fresh query gives 1,330 member OUSs meeting criteria 1-2 (7 m only, Band 6/7, single pointing, science,
a window <= 1,000 kHz); 74 of them are extragalactic (Active galaxies 67, Galaxy evolution 6, Cosmology 1), all
public; 73 have on-source time >= 600 s — exactly the 73 MOUS of R1 rows 1-73 (whose smallest ASDMs are all
<= 2.9 GB, so the 30 GB cap adds nothing). The rule therefore selects NO further field; step 7 is complete with 0
fields. The "additional fields" row = rows 46-73 alone.
