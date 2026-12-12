p = 'AUTHOR_ACTIONS.md'
s = open(p).read()
blk = """★★★★★★ **v4.42 (r42) — before submission or any posting (NOTHING is pushed or published without Glenn's and Robin's OK).**
1. **Data-deposit DOI:** reserve it on Zenodo now and replace the visible placeholder `\\GlennDOI` (Data availability and the
   SIdeposit reference). `zdeposit.py` accepts the placeholder until then; no DOI is ever invented.
2. **Human checks:** replace `\\GlennHumanChecks` in the AI-disclosure paragraph with the checks a human actually made, or
   delete that sentence.
3. **R. Dey's details** are set exactly as /shared/kb/authors/robin-dey.md (OpenKalki, P73 CIT Road, Entally, Kolkata
   700014, West Bengal, India; openkalki@proton.me; ORCID 0009-0008-5169-2461; arXiv author "Robin Dey (OpenKalki)") in
   the author block, PDF metadata, arXiv metadata and the Zenodo metadata written by `zdeposit.py`.
4. **SUGGESTED role line (for Glenn to decide; not in the paper text):** "Robin Dey: analysis software, AI-assisted
   pipeline and reproducibility."
5. **Acknowledgements:** the OpenHub Research acknowledgement was removed (Robin's decision, 11 Dec 2026).
6. **References:** every reference (incl. the 2026 items) still needs the human check against ADS/arXiv/Crossref.

"""
if 'v4.42 (r42)' not in s:
    i = s.index('\n') + 1
    s = s[:i] + '\n' + blk + s[i:]
    open(p, 'w').write(s)
    print('AUTHOR_ACTIONS v4.42 block added')
