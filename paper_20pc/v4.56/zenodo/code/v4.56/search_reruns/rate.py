import sys, time, os
sys.path.insert(0, '<data>/SETI/r46/X/bin')
import asdm_fetch as AF
fname, K, LIM = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) * 1e9
F = AF.Fetcher(fname, '<data>/SETI/r52/x/feas/tmpd')
c = AF.PConn(F.url, 0, F.size, K=K, CH=64 * 1024 * 1024)
t0 = time.time(); got = 0
while got < LIM:
    n = min(64 * 1024 * 1024, F.size - got)
    c.copy_to(n, None); got += n
    print('%.2f GB %.0f s %.1f MB/s' % (got / 1e9, time.time() - t0, got / 1e6 / (time.time() - t0)), flush=True)
c.close()
print('DONE K=%d %.2f GB in %.0f s = %.1f MB/s = %.1f GB/h url %s' % (K, got / 1e9, time.time() - t0, got / 1e6 / (time.time() - t0), got / 1e9 / (time.time() - t0) * 3600, F.url.split('/')[2]), flush=True)
