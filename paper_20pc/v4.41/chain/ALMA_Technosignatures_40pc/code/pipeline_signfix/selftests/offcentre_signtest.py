#!/usr/bin/env python3
r"""Off-centre sign self-test of the extractor.

Runs the extractor's OWN block reader (_init / _do_block of the program given) on synthetic visibilities, with casatools
replaced by an in-memory table, so no CASA and no data are needed:
  1. SKY:       a 1 Jy point source at (l0, m0) = (+6", +4") from the phase centre, written in the CASA/ALMA convention
                V = S exp(+2 pi i (u l0 + v m0) nu / c) (the convention CASA's ft() writes into MODEL_DATA); the program
                must read ~1 Jy at (l0, m0) and ~0 at the reflected point (-l0, -m0).
  2. INJECTION: an empty sky with the program's own injected 1 Jy tone at the star (l0, m0); it must be read at the star.
  3. AGREEMENT: the injected tone and the analytic source of 1. must give the same visibilities.
    python3 offcentre_signtest.py PATH/TO/seti_extract_generic.py   -> exit 0 if the program reads the sky at (l, m)
The as-run program in code/pipeline/extraction/ FAILS test 1 and test 3 (it reads the reflected point) and passes 2
(its injection is reflected too, which is why the injection campaigns could not see it).  The corrected copy in
code/pipeline_signfix/extraction/ passes all three.
"""
import importlib.util
import os
import sys
import types

import numpy as np

C = 299792458.0
ARCSEC = np.pi / 180.0 / 3600.0
L0, M0 = 6.0 * ARCSEC, 4.0 * ARCSEC
FREQS = 230.0e9 + 0.5e6 * np.arange(8)
CH = 3
rng = np.random.default_rng(20261205)
NANT = 12
xy = rng.uniform(-300.0, 300.0, size=(NANT, 2))
a1, a2 = np.triu_indices(NANT, 1)
NROW = a1.size
UVW = np.zeros((3, NROW))
UVW[0] = xy[a2, 0] - xy[a1, 0]
UVW[1] = xy[a2, 1] - xy[a1, 1]


def sky_vis(l0, m0, S=1.0):
    """CASA convention: V(u, v, nu) = S exp(+2 pi i (u l0 + v m0) nu / c)"""
    ph = 2j * np.pi * FREQS[:, None] / C * (UVW[0][None, :] * l0 + UVW[1][None, :] * m0)
    return (S * np.exp(ph))[None, :, :]              # (npol, nchan, nrow)


class _Table:
    DATA = None

    def open(self, *a, **k):
        return True

    def getcol(self, name, i0=0, n=-1):
        cols = dict(UVW=UVW, DATA=_Table.DATA, FLAG=np.zeros(_Table.DATA.shape, bool),
                    ANTENNA1=a1, ANTENNA2=a2, WEIGHT=np.ones((1, NROW)))
        return cols[name]

    def close(self):
        pass


def load(path):
    sys.modules['casatools'] = types.SimpleNamespace(table=_Table)
    sys.argv = [path, 'SELFTEST']
    for k, v in dict(SETI_TARGET_DIR='/nonexistent', SETI_STAR_RA='0', SETI_STAR_DEC='0', SETI_STAR_PMRA='0',
                     SETI_STAR_PMDEC='0', SETI_STAR_PARALLAX='10').items():
        os.environ.setdefault(k, v)
    spec = importlib.util.spec_from_file_location('extractor_under_test', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(mod, data, inject=None):
    _Table.DATA = data.astype(np.complex64)
    lm = {0: (np.array([L0, -L0, 0.0]), np.array([M0, -M0, 0.0]))}
    mod._G = getattr(mod, '_G', {}) if hasattr(mod, '_G') else {}
    mod._init(FREQS, lm, 'synthetic.ms', {0: (L0, M0)}, inject, False)
    _idx, out, _w = mod._do_block((0, NROW, 0, 0.0, 0))
    return out[:, CH]                               # (at the star, at the reflected point, at the phase centre)


def main(path):
    mod = load(path)
    star, mirror, centre = read(mod, sky_vis(L0, M0))
    ok1 = abs(star - 1.0) < 0.02 and abs(mirror) < 0.2
    print('1 SKY        read %.3f Jy at (l0,m0), %.3f Jy at (-l0,-m0)  %s' % (star, mirror, 'PASS' if ok1 else 'FAIL'))
    star_i, mirror_i, _ = read(mod, np.zeros((1, FREQS.size, NROW)), inject=(1.0, 0.0, FREQS[CH]))
    ok2 = abs(star_i - 1.0) < 0.02 and abs(mirror_i) < 0.2
    print('2 INJECTION  read %.3f Jy at (l0,m0), %.3f Jy at (-l0,-m0)  %s' % (star_i, mirror_i, 'PASS' if ok2 else 'FAIL'))
    ok3 = abs(star_i - star) < 0.02
    print('3 AGREEMENT  injected tone and CASA-convention source read alike at the star: %s' % ('PASS' if ok3 else 'FAIL'))
    return 0 if (ok1 and ok2 and ok3) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
