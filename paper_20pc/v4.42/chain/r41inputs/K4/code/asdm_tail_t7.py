#!/usr/bin/env python3
"""T7 r39 copy of T3 asdm_tail.py (wanted tables changed for uvw reconstruction). Fetch the small ASDM tables (Receiver.xml, SpectralWindow.xml, ...) from the END of an ALMA archive ASDM tar.

    python3 asdm_tail.py PROJECT EB OUTDIR [tailMB ...]

The archive answers open-ended byte ranges ("bytes=N-") but not closed ones, and the ASDM tar stores
ASDM.xml and Main.xml, then every ASDMBinary member, then the remaining tables.  So the tail of the
tar is read from a 512-byte-aligned offset, scanned block by block for ustar headers, and the wanted
members are cut out of the stream; the connection is closed once they are in hand (or after the tail
budget).  Nothing else is stored.  Tries progressively larger tails.
"""
import sys, os, json, urllib.request, time
PROJ, EB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TAILS = [float(x) for x in sys.argv[4:]] or [60, 400, 1500]
WANT = {'Antenna.xml', 'Station.xml', 'Scan.xml', 'Field.xml', 'ExecBlock.xml', 'SpectralWindow.xml', 'Subscan.xml'}
NEED = {'Antenna.xml', 'Station.xml', 'Scan.xml', 'Field.xml'}
MIRRORS = ['https://almascience.eso.org', 'https://almascience.nao.ac.jp', 'https://almascience.nrao.edu']


def size_of(url):
    req = urllib.request.Request(url, method='HEAD')
    with urllib.request.urlopen(req, timeout=120) as r:
        return int(r.headers['Content-Length'])


def octal(b):
    s = b.split(b'\0', 1)[0].strip()
    return int(s, 8) if s else 0


def is_header(blk):
    if blk[257:262] != b'ustar':
        return False
    try:
        chk = octal(blk[148:156])
    except ValueError:
        return False
    return chk == sum(blk[:148]) + 256 + sum(blk[156:])


def scan(url, size, tail):
    off = max(0, size - int(tail * 1e6)); off -= off % 512
    req = urllib.request.Request(url, headers={'Range': 'bytes=%d-' % off})
    got, names = {}, []
    longname = [None]
    with urllib.request.urlopen(req, timeout=180) as r:
        assert r.status == 206, r.status
        buf = b''; pos = off   # absolute offset of buf[0]
        pending = None          # (name, size, bytes_so_far)
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            buf += chunk
            while True:
                if pending:
                    name, sz, acc = pending
                    take = min(len(buf), sz - len(acc))
                    acc += buf[:take]; buf = buf[take:]; pos += take
                    if len(acc) < sz:
                        pending = (name, sz, acc); break
                    if name == '@LongLink':
                        longname[0] = acc.split(b'\0', 1)[0].decode('latin1')
                    else:
                        got[name] = acc
                    pending = None
                    pad = (-sz) % 512
                    if len(buf) < pad: 
                        # skip padding lazily
                        pending = ('__pad__', pad - len(buf) if False else pad, b'') ; pending = None
                    skip = min(pad, len(buf)); buf = buf[skip:]; pos += skip
                    continue
                if len(buf) < 512:
                    break
                blk = buf[:512]
                if is_header(blk):
                    name = blk[:100].split(b'\0', 1)[0].decode('latin1')
                    pre = blk[345:500].split(b'\0', 1)[0].decode('latin1')
                    full = (pre + '/' + name) if pre else name
                    if longname[0] and not full.endswith('@LongLink'):
                        full = longname[0]; longname[0] = None
                    sz = octal(blk[124:136])
                    base = os.path.basename(full)
                    names.append((base, sz, pos)) if not full.endswith('@LongLink') else None
                    buf = buf[512:]; pos += 512
                    if full.endswith('@LongLink'):
                        pending = ('@LongLink', sz, b'')
                    elif base in WANT and 'ASDMBinary' not in full:
                        pending = (base, sz, b'')
                    else:
                        # skip the member's data (and its padding)
                        skipn = sz + ((-sz) % 512)
                        # consume what we have, remember the rest
                        if len(buf) >= skipn:
                            buf = buf[skipn:]; pos += skipn
                        else:
                            remaining = skipn - len(buf); pos += len(buf); buf = b''
                            while remaining > 0:
                                c = r.read(min(remaining, 1 << 22))
                                if not c:
                                    break
                                remaining -= len(c); pos += len(c)
                    continue
                buf = buf[512:]; pos += 512   # not a header (we started mid-member): step a block
            if NEED <= set(got) and len(got) >= len(WANT & {n for n, _, _ in names}):
                break
    return got, names


os.makedirs(OUT, exist_ok=True)
res = dict(eb=EB, project=PROJ, ok=False)
for mi in MIRRORS:
    url = '%s/dataPortal/%s_uid___%s.asdm.sdm.tar' % (mi, PROJ, EB)
    try:
        size = size_of(url)
    except Exception as e:  # noqa
        res['error'] = 'HEAD %s: %r' % (mi, e); continue
    for tail in TAILS:
        t0 = time.time()
        try:
            got, names = scan(url, size, tail)
        except Exception as e:  # noqa
            res['error'] = '%s tail %s: %r' % (mi, tail, e); break
        res.update(size=size, tail_MB=tail, seconds=round(time.time() - t0, 1), url=url,
                   members_seen=len(names), files=sorted(got), last_names=[n for n, _, _ in names][-30:], first_names=[n for n, _, _ in names][:5])
        if NEED <= set(got):
            d = os.path.join(OUT, EB); os.makedirs(d, exist_ok=True)
            for k, v in got.items():
                open(os.path.join(d, k), 'wb').write(v)
            res['ok'] = True; res.pop('error', None)
            break
    if res['ok']:
        break
json.dump(res, open(os.path.join(OUT, EB + '.meta.json'), 'w'), indent=1)
print(json.dumps(res))
