#!/usr/bin/env python3
"""R1 r40: selective ASDM fetch from the ALMA archive tar (lean calibration lane).

The archive serves each execution block as one ustar file and answers open-ended byte ranges ("bytes=N-").
The tar holds ASDM.xml and Main.xml first, then every ASDMBinary member (one BDF per subscan), then the other
tables.  We stream the tar once, keep every non-BDF member and only the BDFs whose Main-table rows belong to a
TARGET scan (the science field), and drop the rest without writing them.  Nothing is changed inside a kept file.

For blocks too large to hold at once, the BDFs are delivered in batches: the trailing tables are fetched first
(tail scan), then the stream stops whenever the kept BDF bytes of the current batch exceed the batch budget and
resumes from that offset for the next batch.

Library use:  F = Fetcher(url, outdir); F.head(); F.tail(); F.plan(target_field_names);
              F.stream(start_off, stop_bytes)  -> next offset or None.
"""
import os
import re
import sys
import json
import time
import urllib.request

MIRRORS = ['https://almascience.nrao.edu', 'https://almascience.nao.ac.jp', 'https://almascience.eso.org']
SKIP_RECONNECT = 600 * 1024 * 1024        # a reconnect costs ~10 s; only skip members larger than this


def octal(b):
    s = b.split(b'\0', 1)[0].strip()
    return int(s, 8) if s else 0


def is_header(blk):
    if len(blk) < 512 or blk[257:262] != b'ustar':
        return False
    try:
        chk = octal(blk[148:156])
    except ValueError:
        return False
    return chk == sum(blk[:148]) + 256 + sum(blk[156:])


ALT = {}          # url -> list of equivalent mirror urls (filled by Fetcher)


class Conn:
    def __init__(self, url, off):
        self.url, self.off = url, off
        urls = ALT.get(url, [url])
        k0 = urls.index(url) if url in urls else 0
        for att in range(9):
            u = urls[(k0 + att) % len(urls)]
            try:
                req = urllib.request.Request(u, headers={'Range': 'bytes=%d-' % off})
                self.r = urllib.request.urlopen(req, timeout=45)
                assert self.r.status in (200, 206), self.r.status
                if off and self.r.status != 206:
                    raise IOError('range ignored')
                return
            except Exception as e:  # noqa
                print('[asdm_fetch] open retry %d at %d (%s): %r' % (att, off, u.split('/')[2], e), flush=True)
                time.sleep(5 * (att // len(urls) + 1))
        raise IOError('cannot open %s at %d' % (url, off))

    def _chunk(self, want, pos):
        # one read; on a stall/reset -- or a connection trickling below R1_FETCH_MINRATE_MBS over 30 s -- reopen at the
        # absolute offset pos on the next mirror (resume); up to 12 times
        now = time.time()
        if not hasattr(self, '_tw'):
            self._tw, self._bw = now, 0
        if now - self._tw > 30:
            rate = self._bw / (now - self._tw)
            self._tw, self._bw = now, 0
            if rate < float(os.environ.get('R1_FETCH_MINRATE_MBS', 1.0)) * 1e6:
                urls = ALT.get(self.url, [self.url])
                nxt = urls[(urls.index(self.url) + 1) % len(urls)] if self.url in urls else self.url
                print('[asdm_fetch] slow (%.0f kB/s) at %d: switch to %s' % (rate / 1e3, pos, nxt.split('/')[2]), flush=True)
                self.close()
                Conn.__init__(self, nxt, pos)
                self._tw, self._bw = time.time(), 0
        for att in range(12):
            try:
                c = self.r.read(min(want, 1 << 18))
                if c:
                    self._bw += len(c)
                    return c
                raise IOError('EOF')
            except Exception as e:  # noqa
                urls = ALT.get(self.url, [self.url])
                nxt = urls[(urls.index(self.url) + 1) % len(urls)] if self.url in urls else self.url
                print('[asdm_fetch] stall/reset at %d (%r): reopen on %s' % (pos, e, nxt.split('/')[2]), flush=True)
                self.close()
                time.sleep(3)
                Conn.__init__(self, nxt, pos)
                self._tw, self._bw = time.time(), 0
        raise IOError('cannot resume at %d' % pos)

    def read(self, n):
        out = []
        got = 0
        base = self.off
        while got < n:
            c = self._chunk(min(n - got, 1 << 22), base + got)
            out.append(c); got += len(c)
        self.off = base + n
        return b''.join(out)

    def copy_to(self, n, fh):
        got = 0
        base = self.off
        while got < n:
            c = self._chunk(min(n - got, 1 << 22), base + got)
            if fh is not None:
                fh.write(c)
            got += len(c)
        self.off = base + n

    def close(self):
        try:
            self.r.close()
        except Exception:  # noqa
            pass


class PConn:
    """Sequential reader over K parallel ranged connections (chunks of CH bytes fetched ahead in threads)."""
    def __init__(self, url, off, size, K=None, CH=None):
        import concurrent.futures as cf
        from collections import deque
        self.url, self.off, self.size = url, off, size
        self.K = int(K or os.environ.get('R1_FETCH_K', 4))
        self.CH = int(CH or float(os.environ.get('R1_FETCH_CH_MB', 192)) * 1024 * 1024)
        self.ex = cf.ThreadPoolExecutor(self.K)
        self.q = deque()
        self.nxt = off
        self.buf = b''
        self.bpos = 0
        self.abort = False
        for _ in range(self.K):
            self._submit()

    def _get(self, start, n):
        urls = ALT.get(self.url, [self.url])
        c = Conn(urls[(start // self.CH) % len(urls)], start)
        try:
            out = []
            got = 0
            while got < n and not self.abort:
                d = c._chunk(n - got, start + got)
                out.append(d); got += len(d)
            return b''.join(out)
        finally:
            c.close()

    def _submit(self):
        if self.nxt >= self.size:
            return
        n = min(self.CH, self.size - self.nxt)
        self.q.append(self.ex.submit(self._get, self.nxt, n))
        self.nxt += n

    def _fill(self):
        while self.bpos >= len(self.buf):
            if not self.q:
                raise IOError('EOF at %d' % self.off)
            self.buf = self.q.popleft().result()
            self.bpos = 0
            self._submit()

    def read(self, n):
        out = []
        got = 0
        while got < n:
            self._fill()
            take = min(n - got, len(self.buf) - self.bpos)
            out.append(self.buf[self.bpos:self.bpos + take]); self.bpos += take; got += take
        self.off += n
        return b''.join(out)

    def copy_to(self, n, fh):
        got = 0
        while got < n:
            self._fill()
            take = min(n - got, len(self.buf) - self.bpos)
            if fh is not None:
                fh.write(self.buf[self.bpos:self.bpos + take])
            self.bpos += take; got += take
        self.off += n

    def close(self):
        self.abort = True
        for f in self.q:
            f.cancel()
        self.ex.shutdown(wait=False, cancel_futures=True)


class Fetcher:
    def __init__(self, fname, outdir, mirror=None):
        self.fname = fname
        self.outdir = outdir
        mirrors = [mirror] + [m for m in MIRRORS if m != mirror] if mirror else MIRRORS
        self.url, self.size = None, None
        for m in mirrors:
            u = '%s/dataPortal/%s' % (m, fname)
            try:
                req = urllib.request.Request(u, method='HEAD')
                with urllib.request.urlopen(req, timeout=120) as r:
                    self.size = int(r.headers['Content-Length'])
                self.url = u
                break
            except Exception as e:  # noqa
                print('[asdm_fetch] HEAD %s failed: %r' % (u, e), flush=True)
        if not self.url:
            raise IOError('no mirror serves %s' % fname)
        alts = [self.url] + ['%s/dataPortal/%s' % (m, fname) for m in MIRRORS if not self.url.startswith(m)]
        for u in alts:
            ALT[u] = alts
        self.root = None            # path prefix of the ASDM directory inside the tar
        self.first_bdf_off = None
        self.kept_bdf = set()
        self.stats = dict(bytes_read=0, bytes_kept=0, bdf_kept=0, bdf_skipped=0, reconnects=0)

    # -------------------------------------------------------------- helpers
    def _local(self, full):
        # strip everything up to and including the ASDM directory name (the dir that holds ASDM.xml)
        i = full.find(self.root) if self.root else -1
        rel = full[i + len(self.root):].lstrip('/') if i >= 0 else os.path.basename(full)
        return os.path.join(self.outdir, rel)

    def _members(self, conn, stop_at_bdf=False, stop_bytes=None, want=None, tables=True):
        """Iterate over members from conn's offset.  Yields nothing; writes wanted members.  Returns
        ('end'|'bdf'|'budget', offset)."""
        longname = None
        kept_now = 0
        while True:
            hoff = conn.off
            h = conn.read(512)
            if h == b'\0' * 512:
                return 'end', hoff
            if not is_header(h):
                raise IOError('bad tar header at %d' % hoff)
            name = h[:100].split(b'\0', 1)[0].decode('latin1')
            pre = h[345:500].split(b'\0', 1)[0].decode('latin1')
            full = (pre + '/' + name) if pre else name
            typ = h[156:157]
            sz = octal(h[124:136])
            pad = (-sz) % 512
            if full.endswith('@LongLink'):
                longname = conn.read(sz + pad)[:sz].split(b'\0', 1)[0].decode('latin1')
                lhoff = hoff                    # P1 r42: a stop must return the LongLink header's offset, not the
                continue                        # real header's (else the next stream reads a truncated name)
            if longname:
                full, longname = longname, None
                hoff = lhoff
            if typ == b'5' or full.endswith('/'):
                continue
            is_bdf = '/ASDMBinary/' in full
            if is_bdf and stop_at_bdf:
                if self.first_bdf_off is None:
                    self.first_bdf_off = hoff
                return 'bdf', hoff
            if not is_bdf and self.root is None and full.endswith('ASDM.xml'):
                self.root = full[:-len('ASDM.xml')].rstrip('/').split('/')[-1]
            keep = (want(os.path.basename(full)) if is_bdf else tables)
            if is_bdf and keep and stop_bytes is not None and kept_now > 0 and kept_now + sz > stop_bytes:
                # P1 r42: a batch ends only at a SCAN boundary (importasdm selects whole scans; a scan split across two
                # batches would make the second lazy import read BDFs already deleted)
                _sc = {r['bdf']: r['scan'] for r in getattr(self, 'rows', [])}
                if _sc.get(os.path.basename(full)) != getattr(self, '_last_scan', None):
                    return 'budget', hoff
            if is_bdf and keep:
                _sc = getattr(self, '_scan_of', None)
                if _sc is None:
                    _sc = self._scan_of = {r['bdf']: r['scan'] for r in getattr(self, 'rows', [])}
                _s = _sc.get(os.path.basename(full))
                if _s is not None and _s != getattr(self, '_last_scan', None):
                    done_ = getattr(self, '_done_scans', set())
                    if _s in done_:
                        raise IOError('scan %s reappears after its batch was closed (tar not in scan order)' % _s)
                    if getattr(self, '_last_scan', None) is not None:
                        done_.add(self._last_scan)
                    self._done_scans = done_
                    self._last_scan = _s
            if keep:
                p = self._local(full)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p + '.part', 'wb') as fh:
                    conn.copy_to(sz, fh)
                os.replace(p + '.part', p)
                conn.copy_to(pad, None)
                if is_bdf and getattr(self, 'progress_file', None):
                    try:
                        pr = json.load(open(self.progress_file))
                        pr['next_off'] = conn.off
                        json.dump(pr, open(self.progress_file + '.tmp', 'w'))
                        os.replace(self.progress_file + '.tmp', self.progress_file)
                    except Exception:  # noqa
                        pass
                self.stats['bytes_kept'] += sz
                if is_bdf:
                    kept_now += sz
                    self.stats['bdf_kept'] += 1
                    self.kept_bdf.add(os.path.basename(full))
            else:
                if is_bdf:
                    self.stats['bdf_skipped'] += 1
                if sz + pad > SKIP_RECONNECT and isinstance(conn, Conn):
                    nxt = conn.off + sz + pad
                    conn.close()
                    self.stats['reconnects'] += 1
                    conn.__init__(self.url, nxt)
                elif sz + pad > float(os.environ.get('P1_SKIP_PCONN_MB', 300)) * 1e6 and isinstance(conn, PConn):
                    # P1 r42: skip a large unwanted member by restarting the parallel reader after it (the R1 copy read
                    # every byte of every unwanted BDF through PConn)
                    nxt = conn.off + sz + pad
                    conn.close()
                    self.stats['reconnects'] += 1
                    conn.__init__(self.url, nxt, self.size)
                else:
                    conn.copy_to(sz + pad, None)
            self.stats['bytes_read'] = conn.off

    # -------------------------------------------------------------- phases
    def head(self):
        """ASDM.xml, Main.xml (and anything else before the first BDF)."""
        c = Conn(self.url, 0)
        try:
            st, off = self._members(c, stop_at_bdf=True)
        finally:
            c.close()
        return st, off

    def tail(self, tails_mb=(200, 800, 3000, 12000)):
        """All non-BDF members after the last BDF (the tables at the end of the tar)."""
        for tmb in tails_mb:
            off = max(self.first_bdf_off or 0, self.size - int(tmb * 1e6))
            off -= off % 512
            c = Conn(self.url, off)
            buf = b''
            pos = off
            seen_bdf = False
            got = []
            try:
                # find the first valid header by scanning 512-byte blocks
                while True:
                    blk = c.read(512)
                    if is_header(blk):
                        break
                    pos += 512
                    if pos >= self.size:
                        raise IOError('no header in tail')
                # rewind logically: re-open exactly at this header
                c.close()
                c = Conn(self.url, pos)
                longname = None
                while True:
                    hoff = c.off
                    h = c.read(512)
                    if h == b'\0' * 512:
                        break
                    if not is_header(h):
                        raise IOError('bad header in tail at %d' % hoff)
                    name = h[:100].split(b'\0', 1)[0].decode('latin1')
                    pre = h[345:500].split(b'\0', 1)[0].decode('latin1')
                    full = (pre + '/' + name) if pre else name
                    sz = octal(h[124:136]); pad = (-sz) % 512
                    if full.endswith('@LongLink'):
                        longname = c.read(sz + pad)[:sz].split(b'\0', 1)[0].decode('latin1')
                        continue
                    if longname:
                        full, longname = longname, None
                    if h[156:157] == b'5' or full.endswith('/'):
                        continue
                    if '/ASDMBinary/' in full:
                        seen_bdf = True
                        got = []          # tables only count after the LAST BDF
                        if sz + pad > SKIP_RECONNECT and isinstance(conn, Conn):
                            nxt = c.off + sz + pad; c.close(); c = Conn(self.url, nxt)
                        else:
                            c.copy_to(sz + pad, None)
                        continue
                    p = self._local(full)
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    with open(p, 'wb') as fh:
                        c.copy_to(sz, fh)
                    c.copy_to(pad, None)
                    got.append(os.path.basename(full))
            finally:
                c.close()
            if seen_bdf or off <= (self.first_bdf_off or 0):
                return got
        raise IOError('tail scan never reached the BDF region')

    def plan(self, target_names):
        """BDFs of TARGET scans of the named fields, from Main.xml + Field.xml + Scan.xml."""
        d = self.outdir
        field = {}
        for m in re.finditer(r'<row>(.*?)</row>', open(os.path.join(d, 'Field.xml')).read(), re.S):
            fid = re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', m.group(1)).group(1)
            fn = re.search(r'<fieldName>\s*(.*?)\s*</fieldName>', m.group(1)).group(1)
            field[fid] = fn
        scan_int = {}
        for m in re.finditer(r'<row>(.*?)</row>', open(os.path.join(d, 'Scan.xml')).read(), re.S):
            sn = int(re.search(r'<scanNumber>\s*(\d+)\s*</scanNumber>', m.group(1)).group(1))
            si = re.search(r'<scanIntent>\s*(.*?)\s*</scanIntent>', m.group(1), re.S)
            scan_int[sn] = si.group(1) if si else ''
        rows = []
        mx = open(os.path.join(d, 'Main.xml')).read()
        for m in re.finditer(r'<row>(.*?)</row>', mx, re.S):
            r = m.group(1)
            fid = re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', r).group(1)
            sn = int(re.search(r'<scanNumber>\s*(\d+)\s*</scanNumber>', r).group(1))
            uid = re.search(r'entityId="([^"]+)"', re.search(r'<dataUID>(.*?)</dataUID>', r, re.S).group(1)).group(1)
            bdf = uid.replace('uid://', 'uid___').replace('/', '_').replace(':', '_')
            ds = re.search(r'<dataSize>\s*(-?\d+)\s*</dataSize>', r)
            rows.append(dict(field=field.get(fid, fid), fid=fid, scan=sn, bdf=bdf, intent=scan_int.get(sn, ''),
                             size=max(0, int(ds.group(1))) if ds else 0))
        tn = set(target_names)
        # calapply.txt names the target by field NAME or by MS field id (= ASDM Field_<id>)
        ids = {'Field_%s' % t for t in tn if str(t).isdigit()}
        keep = [r for r in rows if (r['field'] in tn or r['fid'] in ids) and 'OBSERVE_TARGET' in r['intent']]
        self.want_bdf = {r['bdf'] for r in keep}
        self.target_scans = sorted({r['scan'] for r in keep})
        self.rows = rows
        tot = sum(r['size'] for r in rows)
        self.kept_frac = (sum(r['size'] for r in keep) / tot) if tot > 0 else 1.0
        return dict(n_rows=len(rows), n_keep=len(keep), scans=self.target_scans, kept_frac=round(self.kept_frac, 3),
                    fields=sorted({r['field'] for r in rows}))

    def stream(self, start_off, stop_bytes=None, tables=False):
        c = PConn(self.url, start_off, self.size)
        try:
            st, off = self._members(c, stop_bytes=stop_bytes, want=lambda b: b in self.want_bdf, tables=tables)
        finally:
            c.close()
        return st, off


if __name__ == '__main__':
    # CLI test: asdm_fetch.py FNAME OUTDIR TARGETFIELD[,..] [batch_GB]
    fname, outdir, tfs = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    F = Fetcher(fname, outdir)
    print('size', F.size, F.url)
    print('head', F.head(), F.root, time.time() - t0)
    print('tail', F.tail(), time.time() - t0)
    print('plan', json.dumps(F.plan(tfs))[:500])
    st, off = F.stream(F.first_bdf_off, None, tables=False)
    print('stream', st, off, F.stats, time.time() - t0)
