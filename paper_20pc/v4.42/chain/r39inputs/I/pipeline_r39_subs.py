r"""r39-I: THE SIGN CORRECTION of the search pipeline (decision D-SIGN, coordinator 2026-12-04 17:05Z), as data.

ALMA/CASA visibilities of a point source of flux S at direction cosines (l, m) from the phase centre are
V = S exp(+2 pi i (u l + v m) nu / c) (verified with CASA 6.7 ft() of a 1 Jy point source; r39 T5/T7).  The as-run
extractor evaluated Re sum w V exp(+2 pi i (u l + v m) nu/c), i.e. the sky at (-l, -m), the point reflected through the
phase centre, and injected test carriers with exp(-2 pi i ...), at the same reflected point -- self-consistent, so the
injections could not see it.  The same sign is in the continuum map and the visibility test (visfit), and in the
visibility injector.  Each substitution below flips exactly one sign; nothing else changes.
"""
HEADER = ('# SIGN-CORRECTED COPY of the as-run program of the same name in code/pipeline/: the only change '
          'is the Fourier phase sign on the line(s) marked "SIGN FIX".\n')
SUBS = {
    'extraction/seti_extract_generic.py': [
        ("            ph = (-2j * np.pi * freqs[ich] / C_M_S) * (uvw[0] * ls + uvw[1] * ms_)\n",
         "            ph = (+2j * np.pi * freqs[ich] / C_M_S) * (uvw[0] * ls + uvw[1] * ms_)   # SIGN FIX (inject at (l,m))\n"),
        ("        ph = (2j * np.pi * nu / C_M_S) * (np.outer(u, l) + np.outer(v, m))\n",
         "        ph = (-2j * np.pi * nu / C_M_S) * (np.outer(u, l) + np.outer(v, m))   # SIGN FIX (read the sky at (l,m))\n")],
    'extraction/continuum_map_generic.py': [
        ("    ph = (2j * np.pi * freqs[:, None] / C_M_S) * (uvw[0] * l + uvw[1] * m)\n",
         "    ph = (-2j * np.pi * freqs[:, None] / C_M_S) * (uvw[0] * l + uvw[1] * m)   # SIGN FIX (read the sky at (l,m))\n")],
    'localisation/visfit_r7y.py': [
        ("    vr = v * np.exp(1j * phase)\n",
         "    vr = v * np.exp(-1j * phase)   # SIGN FIX (phase-rotate to (l,m))\n")],
    'injection/inject_vis_v401.py': [
        ("        ph = np.exp(-2j * math.pi * (nu_row / C)\n",
         "        ph = np.exp(+2j * math.pi * (nu_row / C)   # SIGN FIX (a source at (l0,m0) in the CASA convention)\n")],
}


def apply(rel, text):
    for old, new in SUBS[rel]:
        assert text.count(old) == 1, (rel, old)
        text = text.replace(old, new)
    lines = text.split('\n')
    k = 1 if lines and lines[0].startswith('#!') else 0
    lines.insert(k, HEADER.rstrip('\n'))
    return '\n'.join(lines)
