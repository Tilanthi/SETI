#!/usr/bin/env python3
"""Stream an ALMA ASDM tar from the archive and keep only the small XML tables needed for LO1/sideband.

    python3 asdm_meta.py PROJECT EB OUTDIR [maxGB]
The archive serves <project>_uid___<eb>.asdm.sdm.tar without byte ranges, so the tar is read as a stream
and the connection is closed as soon as Receiver.xml, SpectralWindow.xml, DataDescription.xml, Main.xml? (no:
Main is big-ish but fine) and ConfigDescription.xml have been seen, or when the first ASDMBinary member
arrives after the XML set (members are in directory order). Nothing but the XML files is written.
"""
import sys, os, tarfile, urllib.request, time, json
PROJ, EB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MAXB = float(sys.argv[4] if len(sys.argv) > 4 else 3.0) * 1e9
WANT = {'Receiver.xml', 'SpectralWindow.xml', 'DataDescription.xml', 'ConfigDescription.xml',
        'ExecBlock.xml', 'Scan.xml', 'Field.xml', 'Source.xml', 'Antenna.xml'}
MIRRORS = ['https://almascience.eso.org', 'https://almascience.nrao.edu', 'https://almascience.nao.ac.jp']


class Counting:
    def __init__(self, f): self.f, self.n = f, 0
    def read(self, k=-1):
        b = self.f.read(k); self.n += len(b)
        if self.n > MAXB: raise RuntimeError('byte cap reached')
        return b


def run(mirror):
    url = '%s/dataPortal/%s_uid___%s.asdm.sdm.tar' % (mirror, PROJ, EB)
    r = urllib.request.urlopen(url, timeout=120)
    cs = Counting(r)
    got = {}
    t0 = time.time()
    try:
        with tarfile.open(fileobj=cs, mode='r|') as tf:
            for m in tf:
                base = os.path.basename(m.name)
                if m.isfile() and base in WANT and 'ASDMBinary' not in m.name:
                    got[base] = tf.extractfile(m).read()
                if {'Receiver.xml', 'SpectralWindow.xml', 'DataDescription.xml'} <= set(got) and \
                        ('ASDMBinary' in m.name or len(got) == len(WANT)):
                    break
    finally:
        r.close()
    return got, cs.n, time.time() - t0, url


os.makedirs(OUT, exist_ok=True)
err = None
for mi in MIRRORS:
    try:
        got, nb, dt, url = run(mi)
        break
    except Exception as e:  # noqa
        err = repr(e); got = None
if not got:
    json.dump(dict(eb=EB, project=PROJ, ok=False, error=err), open(os.path.join(OUT, EB + '.meta.json'), 'w'))
    print(EB, 'FAILED', err); sys.exit(1)
d = os.path.join(OUT, EB); os.makedirs(d, exist_ok=True)
for k, v in got.items():
    open(os.path.join(d, k), 'wb').write(v)
json.dump(dict(eb=EB, project=PROJ, ok=True, bytes_read=nb, seconds=round(dt, 1), url=url, files=sorted(got)),
          open(os.path.join(OUT, EB + '.meta.json'), 'w'))
print(EB, 'ok', sorted(got), '%.1f MB read in %.0f s' % (nb / 1e6, dt))
