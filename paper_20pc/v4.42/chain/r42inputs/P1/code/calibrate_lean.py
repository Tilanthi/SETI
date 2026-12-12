# R1 r40 LEAN COPY of calibrate_generic.py (record chain): only the per-EB download/import/apply/split block of the
# pipeline (calapply) path is replaced (see "R1 r40 LEAN"); the legacy scriptForCalibration path is unchanged.
#!/usr/bin/env python3
"""
Generic, auto-detecting ALMA calibration-replay pipeline for the 100-star
SETI search. Generalises the three project-specific pipelines built for
the TRAPPIST-1 work (Band 3/6/7) into one script that works across
arbitrary ALMA projects without per-project hand-tuning, since this run
processes ~100 different projects unattended.

Auto-detected per EB (no hardcoded field/spw/calibrator names):
  - the target field: whichever field has TARGET intent in calapply.txt
  - science spws: parsed directly from calapply.txt's own spw='...' list
    (the pipeline's own calibration already excludes WVR/pointing/SQLD
    windows from this list, so it is a reliable, generic indicator)
  - calibrator field identities: classified by INTENT (BANDPASS/AMPLITUDE
    vs PHASE), not by name, since these vary per EB even within one
    project (found during the TRAPPIST-1 Band-6/7 follow-up work)
  - a stale/partial ASDM extraction directory is detected and re-extracted
    rather than silently trusted (found during the TRAPPIST-1 work)

On any failure this exits with a non-zero code and a clear log message;
the calling driver is expected to log the failure and move on to the next
target rather than treat it as fatal to the whole run.

Runs everything through the shared resource governor (nice/ionice, disk
and load checks) -- see governor.sh.

Usage: calibrate_generic.py <target_dir> <mous_uid> <max_cores>
  target_dir: e.g. /data/work/astra-pa/SETI/r39/T5/targets/tau_Cet
  mous_uid:   e.g. uid://A001/X121/X3b9
"""
import os, re, sys, glob, json, time, shutil, subprocess, tarfile

TARGET_DIR = sys.argv[1]
MOUS = sys.argv[2]
MAX_CORES = int(sys.argv[3]) if len(sys.argv) > 3 else 8

RAW = f'{TARGET_DIR}/raw'
WORK = f'{TARGET_DIR}/work'
PROD = f'{TARGET_DIR}/products'
LOGD = f'{TARGET_DIR}/logs'
for d in (RAW, WORK, PROD, LOGD):
    os.makedirs(d, exist_ok=True)

STATUS = f'{LOGD}/calibrate_status.json'
os.environ.setdefault('CASASITECONFIG', '/data/work/astra-pa/SETI/r39/T5/home/.casa/config.py')
os.environ.setdefault('OMP_NUM_THREADS', '1')

rec = {'mous': MOUS, 'target_dir': TARGET_DIR, 'ebs': {}, 'errors': []}


def save():
    json.dump(rec, open(STATUS, 'w'), indent=1)


def log(msg):
    print(f'[calibrate_generic] {msg}', flush=True)


def fail(msg):
    log(f'FATAL: {msg}')
    rec['errors'].append(msg)
    rec['done'] = False
    save()
    sys.exit(1)


# ---------------------------------------------------------------- download
def mous_to_pathstub(m):
    # uid://A001/X121/X3b9 -> A001_X121_X3b9  (matches ALMA's own file naming)
    return m.replace('uid://', '').replace('/', '_')


from astroquery.alma import Alma
import warnings
warnings.filterwarnings('ignore')
Alma.archive_url = 'https://almascience.eso.org'


def alma_file_list(mous):
    info = Alma.get_data_info(mous, expand_tarfiles=False)
    asdm, aux, sizes = [], None, {}
    for row in info:
        u = str(row['access_url'])
        fname = u.split('/')[-1]
        # astropy Table columns can be masked (missing value for some
        # rows), which raises numpy.ma.core.MaskError on int() rather than
        # a plain ValueError/TypeError -- catch broadly here (any failure
        # just means "size unknown", handled cautiously downstream), since
        # this function must never itself be why a target fails outright.
        try:
            v = row['content_length']
            if hasattr(v, 'mask') and bool(getattr(v, 'mask', False)):
                sizes[fname] = None
            else:
                sizes[fname] = int(v)
        except Exception:
            sizes[fname] = None
        if u.endswith('.asdm.sdm.tar'):
            asdm.append(fname)
        elif u.endswith('_auxiliary.tar'):
            aux = fname
    return asdm, aux, sizes


def free_bytes(path='/data'):
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize


def gentle_download(fname, destdir):
    """Single-mirror, modest-concurrency, watchdog-protected download --
    deliberately gentler than the multi-mirror/high-concurrency downloader
    built for the TRAPPIST-1 work, since this run must minimise its
    footprint on shared infrastructure, not maximise throughput.

    2026-09-05 fix: a prior version always passed -c (resume) to aria2c on
    every retry. If a partial/control file is stale or the server returns
    416 (Range Not Satisfiable) for a resume attempt, every subsequent
    retry re-attempts the exact same broken resume and fails identically
    -- this was found to be the single largest cause of permanent-skip
    failures in the survey (25/61, 41%). Fix: on any failed attempt,
    delete the partial file and its .aria2 control file before retrying,
    so the next attempt is a clean, non-resumed download rather than a
    repeat of a broken resume."""
    out = f'{destdir}/{fname}'
    if os.path.exists(out) and not os.path.exists(out + '.aria2'):
        return out
    mirror = 'https://almascience.nao.ac.jp/dataPortal'
    for attempt in range(1, 6):
        # 2026-09-14: escalate to a single, non-ranged stream after two
        # failures.  -x4/-s4/-c make aria2c issue byte-range requests; the
        # data portal answers 416 for some files, so every attempt failed
        # identically no matter how often the stale partial was cleared.
        # A request with no Range header returns 200, so attempts 3+ drop
        # the splitting and the resume flag entirely.
        if attempt <= 2:
            speed = ['-x4', '-s4', '-c']
        else:
            speed = ['-x1', '-s1', '--max-concurrent-downloads=1',
                     '--always-resume=false', '--allow-overwrite=true']
            log(f'{fname}: attempt {attempt} falling back to a single '
                f'non-ranged stream (416-class failure)')
        cmd = (['nice', '-n', '19', 'ionice', '-c3', 'aria2c']
               + speed
               + ['-k20M', '--file-allocation=none',
                  '--console-log-level=warn', '--max-tries=6',
                  '--retry-wait=15', '--lowest-speed-limit=512K',
                  '--connect-timeout=15', '--timeout=30',
                  '-d', destdir, '-o', fname, f'{mirror}/{fname}'])
        subprocess.run(cmd, check=False)
        if os.path.exists(out) and not os.path.exists(out + '.aria2'):
            return out
        log(f'download attempt {attempt} incomplete for {fname}, retrying '
            f'(clearing any stale partial/resume state first)')
        # Always clear stale partial/control state before retrying -- a
        # partial file that failed to complete should not be blindly
        # resumed again. This is the fix for the diagnosed 416
        # (Range Not Satisfiable) failure class, where -c kept resuming
        # from the same broken offset every retry and failed identically
        # 5/5 times; safe in general since aria2c simply starts fresh.
        # (Deliberately NOT using capture_output=True here -- aria2c's
        # live stdout/stderr streaming into this process's own stdout is
        # relied on for progress monitoring of large, genuinely slow
        # downloads; capturing it would hide that.)
        for stale in (out, out + '.aria2'):
            try:
                if os.path.exists(stale):
                    os.remove(stale)
            except OSError as e:
                log(f'could not remove stale file {stale}: {e}')
        time.sleep(10)
    fail(f'could not download {fname} after 5 attempts')



# R1 r40 LEAN: whole-file downloads (the auxiliary tar; legacy-path ASDM tars) through asdm_fetch's parallel ranged
# reader (4 connections over the three mirrors) instead of one curl stream; same bytes.
def gentle_download(fname, destdir):  # noqa: F811
    import asdm_fetch as _AFd
    out = f'{destdir}/{fname}'
    if os.path.exists(out):
        return out
    if fname.endswith('_auxiliary.tar') and glob.glob(f'{WORK}/aux/**/calibration/*', recursive=True):
        # resume after a restart: the auxiliary tar was extracted before (the record code then finds the extraction
        # valid and only removes this placeholder)
        open(out, 'w').close()
        log(f'aux {fname}: extraction already present (resume), not downloaded again')
        return out
    for attempt in range(3):
        try:
            Fd = _AFd.Fetcher(fname, destdir, mirror=os.environ.get('R1_MIRROR') or None)
            c = _AFd.PConn(Fd.url, 0, Fd.size)
            with open(out + '.part', 'wb') as fh:
                c.copy_to(Fd.size, fh)
            c.close()
            os.replace(out + '.part', out)
            log(f'download {fname}: {Fd.size/1e9:.2f} GB (parallel ranged)')
            return out
        except Exception as e:
            log(f'download attempt {attempt} failed for {fname}: {e}')
            time.sleep(20)
    fail(f'could not download {fname}')

t0 = time.time()
asdm_files, aux_file, asdm_sizes = alma_file_list(MOUS)
if not asdm_files:
    fail(f'no ASDM files found for MOUS {MOUS}')
log(f'{len(asdm_files)} EB(s) for {MOUS}, aux={aux_file}')
# Cap the number of execution blocks actually calibrated per target. This
# survey is explicitly a secondary/background task across 100 targets --
# some targets have dozens of archival EBs, and fully calibrating every
# one of them would let a single richly-observed target dominate the
# whole run's compute/disk/time budget at the expense of the other 99.
# A handful of EBs is already enough integration time for a first-pass
# narrowband search and a usable continuum map; depth beyond that is a
# candidate for later, targeted follow-up rather than the first pass.
MAX_EBS = int(os.environ.get('SETI_MAX_EBS_PER_TARGET', '3'))
if len(asdm_files) > MAX_EBS:
    log(f'capping to the first {MAX_EBS} of {len(asdm_files)} EBs '
        f'(SETI_MAX_EBS_PER_TARGET) to bound this target\'s resource use')
    asdm_files = asdm_files[:MAX_EBS]

# --- size-aware download budget (added after the PDS 70 incident, where a
# single richly-observed target's EBs were individually tens of GB each --
# the 3-EB *count* cap alone let one target consume the disk's entire free
# headroom in a single download, since nothing checked cumulative BYTES
# before/during downloading, only free space once at target-start). Query
# each candidate EB's real size (ALMA exposes this via content_length,
# no download needed) and skip any EB that would breach either a hard
# per-target download ceiling or the shared floor with a safety margin,
# rather than trusting a fixed EB *count* to bound worst-case size.
# Tightened 2026-08-27 after TW Hya: a ~37 GB raw download (correctly
# bounded by the budget below) still expanded to ~133 GB of working data
# during import/calibration/split (~3.6x) plus another ~49 GB left in
# products/ -- ASDM-to-MS conversion and multi-step CASA processing (import
# -> flag -> mstransform -> applycal -> split) each keep their own copy of
# the data along the way. The budget below governs raw DOWNLOAD bytes only;
# it was not accounting for this multiplication, so a "safe" 40 GB download
# could still balloon past several times that in practice. Lowered the cap
# and raised the margin so worst-case peak footprint per target stays
# comfortably bounded even accounting for this expansion.
#
# Rebalanced 2026-08-28: the 25 GB cap over-corrected and started rejecting
# EVERY EB for targets whose individual execution blocks are themselves
# 35-41 GB (e.g. LP 876-10) -- an entirely legitimate, safe download given
# 300+ GB is typically free, just larger than the fixed cap allowed even
# for a single EB. The SAFETY_MARGIN_GB check (compared against *current*
# free disk, not a fixed total) is the check that actually prevents a
# repeat of the TW Hya incident; the fixed cap only needs to stop
# *multiple* large EBs stacking up unboundedly, so raising it back to
# comfortably cover one large EB while still capping well below what 3
# such EBs would sum to is the correct balance.
# Raised 2026-08-31 per Glenn's explicit instruction ("you can exceed the
# self-imposed download-budget cap if need be") after 4 targets -- HD 69830,
# GJ14, G 3-14, 1RXS J0336+3118 -- were found permanently skipped purely
# because their only available EB(s) are 50-80 GB each, just above the
# previous 45 GB cap (largest single-EB minimum required: GJ14's 66.9 GB).
# This fixed cap is NOT the only safety net -- the SAFETY_MARGIN_GB check
# just below independently verifies against REAL, live free disk space at
# download time (currently 340+ GB free, so an 85 GB cap leaves a huge
# margin under that check too), and the outer driver's EMERGENCY_FREE_GB
# watchdog (80 GB, polled every 30s during processing) remains the final
# backstop against the ~3.6x on-disk expansion these large downloads
# undergo during import/calibration/split. Raised just enough to cover the
# 4 known cases with headroom, not opened up unboundedly.
# 2026-09-18: ported in from the epoch_extension copy so that ONE file can
# serve both callers. The two had diverged, and the divergence cost 11 blocks:
# the 2026-09-14 sys.path fix below was applied here but never to the copy the
# sweep driver actually executes, so every early-cycle block that reached the
# legacy replay died on ModuleNotFoundError. A no-op when unset.
_ONLY = os.environ.get('SETI_ONLY_EB')
if _ONLY:
    asdm_files = [f for f in asdm_files if _ONLY in f]
    log('SETI_ONLY_EB=%s -> %d EB(s) kept' % (_ONLY, len(asdm_files)))
MAX_TARGET_DOWNLOAD_GB = float(os.environ.get('SETI_MAX_TARGET_DOWNLOAD_GB', '85'))
SAFETY_MARGIN_GB = float(os.environ.get('SETI_DOWNLOAD_SAFETY_MARGIN_GB', '100'))
downloaded_bytes = 0
kept = []
for fn in asdm_files:
    sz = asdm_sizes.get(fn)
    free_now_gb = free_bytes() / 1e9
    if sz is None:
        # Unknown size (e.g. a masked/missing archive metadata field) --
        # fail closed rather than silently trusting it: only proceed if
        # the FULL per-target budget still fits under the current free
        # margin, since we have no upper bound on what this file might
        # be. (Not purely theoretical -- this is exactly the metadata gap
        # hit on some of PDS 70's 33 candidate MOUS during the incident
        # that motivated this whole size-aware rewrite.)
        if (free_now_gb - SAFETY_MARGIN_GB) < (MAX_TARGET_DOWNLOAD_GB - downloaded_bytes / 1e9):
            log(f'  SKIPPING {fn}: size unknown (archive metadata gap) and '
                f'not enough margin ({free_now_gb:.0f} GB free) to safely '
                f'assume worst-case size -- treat this MOUS as unusable '
                f'rather than risk it')
            continue
        log(f'  WARNING: no size metadata for {fn}, proceeding cautiously '
            f'(budget/margin checked against a worst-case assumption; '
            f'also covered by the outer driver\'s live disk watchdog)')
    else:
        sz_gb = sz / 1e9
        if (downloaded_bytes + sz) / 1e9 > MAX_TARGET_DOWNLOAD_GB:
            log(f'  SKIPPING {fn} ({sz_gb:.1f} GB): would exceed this target\'s '
                f'{MAX_TARGET_DOWNLOAD_GB:.0f} GB download budget '
                f'({downloaded_bytes/1e9:.1f} GB already queued)')
            continue
        if (free_now_gb - sz_gb) < SAFETY_MARGIN_GB:
            log(f'  SKIPPING {fn} ({sz_gb:.1f} GB): only {free_now_gb:.0f} GB free, '
                f'downloading it would leave < {SAFETY_MARGIN_GB:.0f} GB safety margin')
            continue
    kept.append(fn)
    downloaded_bytes += sz or 0
asdm_files = kept
if not asdm_files:
    fail(f'no EB of {MOUS} fits within the per-target download budget/safety margin')
log(f'download budget: {len(asdm_files)} EB(s) kept, '
    f'~{downloaded_bytes/1e9:.1f} GB planned (cap {MAX_TARGET_DOWNLOAD_GB:.0f} GB)')
rec['n_ebs'] = len(asdm_files)
save()

# Fixed 2026-08-31 after finding this crash live (LP 649-72, G 70-43,
# G 70-44): if this MOUS's file listing has no "_auxiliary.tar" entry at
# all, alma_file_list() leaves aux_file as None -- previously this was
# passed straight into gentle_download(), which embeds the raw fname
# argument into its subprocess.run() command list, crashing with an
# opaque "TypeError: expected str, bytes or os.PathLike object, not
# NoneType" from deep inside fork_exec rather than a clear, actionable
# message. A missing auxiliary tar means there is no calibration/
# directory to extract at all, which is functionally the same situation
# as the "no casa_commands.log found" case already handled gracefully
# below -- fail with an equally clear, correctly-categorised message
# instead of an uncaught exception.
if aux_file is None:
    fail(f'no auxiliary tar (_auxiliary.tar) found in the file listing for '
         f'{MOUS} -- no calibration/ directory available to extract, likely '
         f'a non-standard or pre-pipeline delivery format for this MOUS')

aux_path = gentle_download(aux_file, RAW)
extract_root = f'{WORK}/aux'


def _extraction_looks_valid(root):
    """A directory tree only counts as a valid, complete previous
    extraction if it has BOTH a calibration/ dir AND something usable
    inside it (a casa_commands.log to replay, or a calapply.txt-driven
    per-EB caltable setup) -- not merely the calibration/ dir's mere
    presence.

    2026-09-05 fix: a directory that has calibration/ but is missing
    script/ or log/ (e.g. because a PRIOR run of this script was killed
    mid-extraction by the driver's wall-clock watchdog, a container
    restart, or any other abrupt termination that bypassed
    process_one_target.sh's own "rm -rf raw work" cleanup) was being
    silently treated as "already extracted, nothing to do" on every
    subsequent retry -- clearing a target's FAILED marker/summary-cache
    entry does NOT touch raw/work directory *contents*, and
    process_one_target.sh's `mkdir -p "$TDIR"/{raw,work,...}` preserves
    any pre-existing files/dirs rather than cleaning them. This
    masqueraded as a permanent "no casa_commands.log found"
    data-availability limitation for datasets that in fact have a
    perfectly good commands log -- independently verified against the
    live ALMA archive for several affected targets (e.g.
    2018.1.01833.S/uid___A001_X133d_X36a2 downloads and extracts cleanly
    via the exact same aria2c invocation used here, byte-identical to a
    plain curl fetch, and contains
    script/*.hifa_calimage.casa_commands.log all along) -- this was
    always a stale-extraction bug, not a genuine format gap, for cases
    like that one."""
    caldirs_ = glob.glob(f'{root}/**/calibration', recursive=True)
    if not caldirs_:
        return False
    mousdir_ = os.path.dirname(caldirs_[0])
    has_cmdlog = bool(
        glob.glob(f'{mousdir_}/**/*calimage*commands.log', recursive=True) or
        glob.glob(f'{mousdir_}/**/*.casa_commands.log', recursive=True) or
        glob.glob(f'{mousdir_}/**/*commands.log', recursive=True))
    has_calapply = bool(glob.glob(f'{caldirs_[0]}/*.ms.calapply.txt'))
    return has_cmdlog or has_calapply


if not _extraction_looks_valid(extract_root):
    shutil.rmtree(extract_root, ignore_errors=True)
    os.makedirs(extract_root, exist_ok=True)
    subprocess.run(['tar', 'xf', aux_path, '-C', extract_root], check=True)
os.remove(aux_path)
log(f'extract_aux: {time.time()-t0:.0f}s')

caldirs = glob.glob(f'{extract_root}/**/calibration', recursive=True)
if not caldirs:
    fail('no calibration/ directory found in auxiliary tar -- this MOUS may '
         'predate ALMA pipeline calibration or use a non-standard delivery')
CALSRC = caldirs[0]
MOUSDIR = os.path.dirname(CALSRC)
# The casa_commands.log naming convention varies across pipeline/cycle
# versions -- e.g. "<MOUS>.hifa_calimage.casa_commands.log" (newer,
# TRAPPIST-1-era projects) vs plain "<MOUS>.casa_commands.log" (older
# projects, e.g. Cycle 4/2016). Try progressively more permissive patterns
# rather than a single hardcoded one; prefer a calimage-tagged one if
# several are present (it is the one containing the full calibration
# recipe, as opposed to e.g. a science-imaging-only commands log).
# 2026-09-05 fix: the casa_commands.log lives under different subdirectory
# names depending on delivery format -- 'log/' in some deliveries, 'script/'
# in others (found live: 2018.1.01833.S/.../script/*.hifa_calimage.casa_
# commands.log has no 'log/' dir at all, only calibration/qa/script/ -- this
# was silently mis-diagnosed as no casa_commands.log found for every MOUS
# using this delivery convention, when the file was present all along).
# Search recursively under MOUSDIR instead of assuming one fixed subdirectory
# name, trying the same three patterns in the same preference order.
cmdlogs = (glob.glob(f'{MOUSDIR}/**/*calimage*commands.log', recursive=True) or
           glob.glob(f'{MOUSDIR}/**/*.casa_commands.log', recursive=True) or
           glob.glob(f'{MOUSDIR}/**/*commands.log', recursive=True))
# 2026-09-06 addition: some genuinely older deliveries (pre-dating the
# automated pipeline's casa_commands.log/calapply.txt convention
# entirely -- Cycle-1/2/3-era manual reductions) instead ship a
# per-EB "*.ms.scriptForCalibration.py" containing the FULL, standalone,
# hand-written calibration recipe as literal CASA task calls -- and,
# critically, package every table those calls WOULD produce (WVR, Tsys,
# antpos, bandpass, phase, flux -- confirmed by direct inspection of a
# real delivery, 2015.1.01308.S) as already-computed artifacts in the
# same *.calibration.tgz caught by patch 1. So nothing needs to be
# SOLVED, only the apply/flag/split steps need to be REPLAYED, in
# original order, against pre-existing tables -- no calibration
# derivation, no gaincal/bandpass/setjy re-run. Detect this case instead
# of failing immediately; the per-EB loop below decides whether a given
# EB actually has a matching script.
legacy_scripts = glob.glob(f'{MOUSDIR}/**/*.ms.scriptForCalibration.py', recursive=True)
if not cmdlogs and not legacy_scripts:
    fail('no casa_commands.log found -- cannot auto-replay calibration')
CMDLOG = None
if cmdlogs:
    cmdlogs.sort(key=lambda p: ('calimage' not in p, p))
    CMDLOG = cmdlogs[0]
    log(f'using commands log: {CMDLOG}')
else:
    log(f'no casa_commands.log/calapply.txt found, but {len(legacy_scripts)} '
        f'legacy scriptForCalibration.py file(s) found -- will attempt '
        f'per-EB legacy replay')
CALDIR = f'{WORK}/caltables'
if not os.path.isdir(CALDIR):
    os.makedirs(CALDIR, exist_ok=True)
    # Different ALMA deliveries package the actual .tbl caltables under
    # different filenames -- some as "<MOUS>.caltables.tgz" (per-EB), some
    # as "<MOUS>.session_N.caltables.tar.gz" (session-level, e.g. older
    # Cycle-1/2 deliveries such as AU Mic's 2012.1.00198.S). Catch both,
    # rather than a single hardcoded pattern -- missing this class of file
    # silently leaves referenced .tbl paths nonexistent and applycal fails
    # on every EB for the whole MOUS.
    caltgz = (glob.glob(f'{CALSRC}/*.caltables.tgz') +
              glob.glob(f'{CALSRC}/*.caltables.tar.gz') +
              glob.glob(f'{CALSRC}/*.calibration.tgz'))
    # 2026-09-06 addition: older ("scriptForCalibration.py"-convention)
    # deliveries package ALL calibration tables (early WVR/Tsys/antpos
    # AND late bandpass/gain/flux) per-EB as "<EB>.calibration.tgz",
    # rather than the modern per-stage "*.caltables.tgz" naming. Adding
    # it here means these tables land in the same shared CALDIR the
    # legacy-replay path below expects, via the existing extraction
    # loop -- no separate extraction logic needed.
    if not caltgz:
        log(f'  WARNING: no *.caltables.tgz / *.caltables.tar.gz found in '
            f'{CALSRC} -- if applycal fails with "table does not exist", '
            f'this MOUS uses a caltable packaging convention not yet handled')
    for tgz in caltgz:
        with tarfile.open(tgz) as tf:
            tf.extractall(CALDIR)
log(f'calibration dir: {CALSRC}')


def _strip_comment(line):
    """Strip a trailing '#' comment from a line, but ONLY outside of
    single/double-quoted string literals. A naive line.split('#',1)[0]
    corrupts legitimate values containing a literal '#' character -- e.g.
    ALMA intent strings like 'CALIBRATE_BANDPASS#ON_SOURCE' -- found live
    (2026-09-06) while fixing parse_statements() for scriptForCalibration.py
    replay (see below); this correctly leaves those untouched while still
    stripping genuine end-of-line comments."""
    in_str = None
    for i, ch in enumerate(line):
        if in_str:
            if ch == in_str:
                in_str = None
        elif ch in ("'", '"'):
            in_str = ch
        elif ch == '#':
            return line[:i]
    return line


def parse_statements(path):
    # 2026-09-06 fix: this function was originally written for the flat,
    # machine-generated casa_commands.log format (every real statement
    # starts at column 0, one per physical-logical line, no control flow).
    # Applied unmodified to a legacy scriptForCalibration.py file, it
    # SILENTLY found ZERO replayable statements every time: those files
    # wrap every real CASA task call in an indented
    # "if(mystep in thesteps):" block, so `re.match(r'^[a-z_]+\(', line)`
    # (anchored at column 0) never matches the indented call lines at all
    # -- confirmed live on Wolf 219's real script (2015.1.00783.S): 0/19
    # statements recognised before this fix, 22 real flagdata/applycal/
    # split calls correctly found after it. Fixed by matching against the
    # STRIPPED line instead of the raw (possibly-indented) line. Also
    # strips inline '#' comments per statement (needed because these
    # scripts, unlike casa_commands.log, put comments like "field='0', #
    # J0510+1800" mid-statement; naively joining continuation lines
    # without stripping them first left the comment text of the FIRST
    # physical line syntactically swallowing the rest of the joined
    # statement when exec()'d) -- using the string-literal-aware
    # _strip_comment() above so a legitimate '#' inside a quoted value is
    # never touched. Verified byte-for-byte identical output on a real
    # casa_commands.log (1851/1851 statements, zero differences) before
    # deploying -- this function is shared with the modern-pipeline path
    # and must not regress it.
    out, cur = [], None
    for line in open(path):
        line = _strip_comment(line)
        stripped = line.strip()
        if not stripped:
            continue
        if cur is None:
            # 2026-09-06 further fix: broadened from the original
            # '^[a-z_]+\(' (function-call-only) to also recognise the
            # START of a plain assignment statement ('name = ...', not
            # '=='), needed for scriptForCalibration.py's own helper
            # variables (tsysmap = tsysspwmap(...), calspwmap = {...},
            # listOfIntents = [...]) that later KEEP_PREFIXES statements
            # reference by name -- confirmed these were previously never
            # even entering `stmts` at all (not just filtered out
            # afterward). Verified byte-for-byte no change on a real
            # casa_commands.log (which never contains bare assignment
            # lines) before deploying.
            if re.match(r'^[a-zA-Z_]\w*\s*(\(|=(?!=))', stripped):
                cur = stripped
            else:
                continue
        else:
            cur += ' ' + stripped
        # 2026-09-06 further fix: track [] and {} bracket balance too, not
        # just (). A dict/list literal spanning multiple physical lines
        # (e.g. listOfIntents' 8-line list) has ZERO parens, so the
        # original ()-only check considered it "complete" after just the
        # first physical line, truncating it -- confirmed live: this
        # broke the very listOfIntents capture this fix exists for, until
        # this was added too.
        if (cur.count('(') - cur.count(')') <= 0 and
                cur.count('[') - cur.count(']') <= 0 and
                cur.count('{') - cur.count('}') <= 0):
            out.append(re.sub(r'\s+', ' ', cur))
            cur = None
    return out


from casatasks import importasdm, applycal, split, flagdata, mstransform, listobs

pathstub_map = {mous_to_pathstub(MOUS.split('/')[-1]): None}  # unused placeholder

processed = []
for asdm_fname in asdm_files:
    # EB identifier: e.g. "2013.1.00588.S_uid___A002_X..._X....asdm.sdm.tar"
    m = re.search(r'uid___(A00\d_[^.]+)\.asdm\.sdm\.tar', asdm_fname)
    if not m:
        rec['errors'].append(f'unparseable filename {asdm_fname}, skipped')
        continue
    EB = m.group(1)
    _resume_ms = f'{PROD}/{EB}_target.ms'
    if os.path.isdir(_resume_ms) and os.path.exists(f'{_resume_ms}/table.dat'):
        log(f'--- EB {EB} --- already calibrated (found {_resume_ms}), skipping re-download/re-cal')
        processed.append(dict(eb=EB, ms=_resume_ms, spws=None, target_field=None))
        rec['ebs'][EB] = dict(ms=_resume_ms, spws=None, target_field=None,
                               ok=True, resumed_from_existing=True)
        save()
        continue
    log(f'--- EB {EB} ---')
    t0 = time.time()
    ASDMD = f'{WORK}/asdm_{EB}'
    MS = f'{WORK}/uid___{EB}.ms'
    CMP = f'{WORK}/{EB}_compact.ms'

    calapply_path = f'{CALSRC}/uid___{EB}.ms.calapply.txt'
    if not os.path.exists(calapply_path):
        # 2026-09-06: fall back to a legacy scriptForCalibration.py
        # replay before giving up on this EB -- see the cmdlogs/
        # legacy_scripts detection above. This handles the
        # pre-automated-pipeline delivery convention where every
        # calibration table is already pre-computed in *.calibration.tgz
        # and only needs to be APPLIED (flagdata/applycal/split, in the
        # script's own original order), not re-derived.
        legacy_matches = glob.glob(
            f'{MOUSDIR}/**/uid___{EB}.ms.scriptForCalibration.py', recursive=True)
        if not legacy_matches:
            rec['errors'].append(f'{EB}: no calapply.txt and no matching '
                                  f'scriptForCalibration.py, skipped')
            continue
        script_path = legacy_matches[0]
        log(f'  no calapply.txt; using legacy scriptForCalibration.py: '
            f'{script_path}')
        if os.environ.get('P1_LEGACY_LEAN') == '1':
            # ======================================================== P1 r42 LEAN LEGACY (scriptForCalibration blocks)
            # Adapted from P2 r42's lean-legacy block.  The record replays the delivered script on a full import (peak
            # 4.5-6.5 x raw).  Here only the TARGET-scan BDFs of the fields near the star are fetched (asdm_fetch; a batch
            # ends at a scan boundary), imported lazily per batch (all ASDM tables are imported whole, so field and spw
            # ids are the record's), the record's own replay list (same filters: flagdata/applycal/split/os.system/
            # assignments; solves skipped, tables from <EB>.calibration.tgz) is executed on each batch INCLUDING the
            # script's final split to .ms.split.cal, and each window is then split out exactly as select_finest_spw.py
            # does (split, spw=i, datacolumn='data', keepflags=False).  SEGMENTED: each batch's window MSs go to the
            # segment callback and are deleted; otherwise the batch parts are concatenated.
            import asdm_fetch as _AF, math as _m
            from casatools import table as _tbl
            from casatasks import concat as _concat
            ASDMD = f'{WORK}/asdm_{EB}'
            shutil.rmtree(ASDMD, ignore_errors=True); os.makedirs(ASDMD, exist_ok=True)
            F = _AF.Fetcher(asdm_fname, ASDMD, mirror=os.environ.get('R1_MIRROR') or None)
            F.head(); F.tail()
            _fx = open(f'{ASDMD}/Field.xml').read(); _fid = {}
            for _m2 in re.finditer(r'<row>(.*?)</row>', _fx, re.S):
                _r = _m2.group(1)
                _id = int(re.search(r'<fieldId>\s*Field_(\d+)\s*</fieldId>', _r).group(1))
                _nm = re.search(r'<fieldName>\s*(.*?)\s*</fieldName>', _r).group(1)
                _rd = [float(x) for x in re.search(r'<referenceDir>\s*(.*?)\s*</referenceDir>', _r, re.S).group(1).split()[3:5]]
                _fid[_id] = (_nm, _rd)
            F.plan([str(i) for i in _fid])
            _sr = os.environ.get('R1_STAR_RADEC'); _rad = float(os.environ.get('R1_FIELD_RADIUS_ARCSEC', '0') or 0)
            def _sep(rd):
                _sa, _sd = [_m.radians(float(x)) for x in _sr.split(',')]
                return _m.degrees(_m.acos(max(-1, min(1, _m.sin(_sd) * _m.sin(rd[1]) + _m.cos(_sd) * _m.cos(rd[1]) * _m.cos(rd[0] - _sa))))) * 3600
            _tids = sorted({int(r['fid'].replace('Field_', '')) for r in F.rows if 'OBSERVE_TARGET' in r['intent']})
            if _sr and _rad > 0:
                _tids = [i for i in _tids if _sep(_fid[i][1]) <= _rad]
            pl = F.plan([str(i) for i in _tids])
            log(f'  P1 LEAN LEGACY plan: target field ids {_tids}; {pl["n_keep"]} of {pl["n_rows"]} BDFs, scans {pl["scans"]}, kept frac {pl["kept_frac"]}')
            if not pl['n_keep']:
                rec['errors'].append(f'{EB}: no TARGET BDF near the star (legacy)'); continue
            _raw = F.size / 1e9; _kept = _raw * pl['kept_frac']
            _maxpk = float(os.environ.get('R1_MAX_PEAK_GB', '1e9'))
            _wf = float(os.environ.get('P1_WF_GB', '2'))
            _fac = float(os.environ.get('P1_LEGACY_FACTOR', '9'))       # peak per batch ~ factor x batch BDF bytes
            SEGMENT = (os.environ.get('P1_SEGMENT', '0') == '1') or (_fac * _kept + 3 > _maxpk)
            _sb = float(os.environ.get('P1_SEG_BATCH_GB', '0') or 0) or max(0.5, min(10.0, (_maxpk - 3.0 - _wf) / _fac))
            BATCH = (_sb if SEGMENT else 1e6) * 1e9
            json.dump(dict(raw_GB=_raw, kept_GB=_kept, segmented=SEGMENT, seg_batch_GB=_sb if SEGMENT else None, legacy_lean=True,
                           peak_GB=(_fac * min(_sb, _kept) + 3 + _wf) if SEGMENT else _fac * _kept + 3),
                      open(f'{LOGD}/peak_estimate.json', 'w'))
            log(f'  P1 LEAN LEGACY: raw {_raw:.1f} GB kept {_kept:.1f} GB; segmented {SEGMENT} batch {BATCH/1e9:.2f} GB')
            if SEGMENT:
                _mx = open(f'{ASDMD}/Main.xml').read(); _tw = 0.0; _tn = 0.0; _fon = {}
                for _m3 in re.finditer(r'<row>(.*?)</row>', _mx, re.S):
                    _r = _m3.group(1)
                    _bd = re.search(r'entityId="([^"]+)"', re.search(r'<dataUID>(.*?)</dataUID>', _r, re.S).group(1)).group(1)
                    _bd = _bd.replace('uid://', 'uid___').replace('/', '_').replace(':', '_')
                    if _bd not in F.want_bdf:
                        continue
                    _t = float(re.search(r'<time>\s*(\d+)\s*</time>', _r).group(1)) / 1e9
                    _iv = float(re.search(r'<interval>\s*(\d+)\s*</interval>', _r).group(1)) / 1e9
                    _ni = int(re.search(r'<numIntegration>\s*(\d+)\s*</numIntegration>', _r).group(1))
                    _fd = int(re.search(r'<fieldId>\s*Field_(\d+)\s*</fieldId>', _r).group(1))
                    _tw += (_t + 0.5 * _iv) * _ni; _tn += _ni; _fon[_fd] = _fon.get(_fd, 0.0) + _iv
                json.dump(dict(eb=EB, tmid_asdm_s=(_tw / _tn if _tn else None), n_int_asdm=_tn,
                               fields=[dict(asdm_field=k, name=_fid[k][0], ra_rad=_fid[k][1][0], dec_rad=_fid[k][1][1],
                                            t_on_asdm_s=v) for k, v in sorted(_fon.items())],
                               want_bdf=sorted(F.want_bdf), seg_batch_GB=_sb), open(f'{LOGD}/seg_meta.json', 'w'), indent=1)
            for tgz in glob.glob(f'{CALSRC}/uid___{EB}.calibration.tgz'):
                marker = f'{CALDIR}/.extracted_{os.path.basename(tgz)}'
                if not os.path.exists(marker):
                    with tarfile.open(tgz) as tf:
                        tf.extractall(CALDIR)
                    open(marker, 'w').write('ok')
            stmts = parse_statements(script_path)
            _SKIP = ('gencal(', 'gaincal(', 'bandpass(', 'setjy(', 'fluxscale(', 'plotms(', 'plotcal(', 'es.',
                     'importasdm(', 'listobs(', 'flagmanager(')
            _KEEP = ('flagdata(', 'applycal(', 'split(', 'os.system(', 'flagcmd(')  # record's list + flagcmd apply (online flags, ruling R1)
            _are = re.compile(r'^\w+\s*=\s*(tsysspwmap\(|[\{\[])')
            replay_stmts = [s for s in stmts if (s.startswith(_KEEP) or _are.match(s)) and not s.startswith(_SKIP)
                            and not (s.startswith('flagcmd(') and "action='apply'" not in s.replace('"', "'").replace(' ', ''))]
            _cs = list(glob.glob(f'{CALDIR}/uid___{EB}*'))
            for _sub in list(_cs):
                if os.path.isdir(_sub) and os.path.basename(_sub) == f'uid___{EB}.calibration':
                    _cs.extend(glob.glob(f'{_sub}/uid___{EB}*'))
            for tbl_path in [p for p in _cs if not os.path.basename(p).endswith('flagversions')]:
                lp = f'{WORK}/{os.path.basename(tbl_path)}'
                if not os.path.exists(lp):
                    os.symlink(tbl_path, lp)
            for _cand in (os.path.dirname(os.path.abspath(__file__)),):
                if _cand not in sys.path:
                    sys.path.insert(0, _cand)
            from _tsysspwmap_legacy import tsysspwmap as _legacy_tsysspwmap
            want_freqs = [float(x) for x in os.environ.get('R1_SPW_FREQS', '').split(',') if x.strip()]
            off = F.first_bdf_off; b = 0; parts = {}; spwinfo = {}; _tl = time.time()
            MSL = f'{WORK}/uid___{EB}.ms'          # the script's own name (its statements use it)
            while True:
                before = set(F.kept_bdf)
                st, off = F.stream(off, BATCH)
                newb = F.kept_bdf - before
                scans_b = sorted({r['scan'] for r in F.rows if r['bdf'] in newb})
                log(f'  P1 LEGACY batch {b}: {len(newb)} BDFs, scans {scans_b}, stream {st}; {F.stats["bytes_kept"]/1e9:.2f} GB kept, {time.time()-_tl:.0f}s')
                if scans_b:
                    for p_ in glob.glob(f'{WORK}/uid___{EB}.ms*'):
                        if not os.path.islink(p_):
                            shutil.rmtree(p_, ignore_errors=True)
                    # a fresh process state per batch: the script's MS name is fixed, so close every cached table first
                    try:
                        _tbl().clearlocks()
                    except Exception:
                        pass
                    importasdm(asdm=ASDMD, vis=MSL,
                               asis='SBSummary ExecBlock Antenna Station Receiver Source CalAtmosphere CalWVR CalPointing',
                               bdfflags=True, lazy=True, process_caldevice=False, with_pointing_correction=True,
                               ocorr_mode='ca', flagbackup=False, overwrite=True, scans='0:' + ','.join(str(s) for s in scans_b))
                    def _split_lean(**kw):
                        # the script's final split selects calibrator AND target intents; in target-only data the
                        # calibrator states do not exist and split raises -- keep the intents present (= the target rows the
                        # record's split keeps)
                        try:
                            return split(**kw)
                        except Exception as e_:
                            if 'State Expression' not in str(e_) or not kw.get('intent'):
                                raise
                            _t = _tbl(); _t.open(os.path.join(WORK, kw['vis']) + '/STATE'); _om = set(','.join(_t.getcol('OBS_MODE')).split(',')); _t.close()
                            _keep = [x for x in str(kw['intent']).split(',') if x in _om]
                            log(f'  P1 LEGACY split: intents absent from target-only data dropped -> {_keep}')
                            if not _keep:
                                raise
                            shutil.rmtree(os.path.join(WORK, kw.get('outputvis', '')), ignore_errors=True) if kw.get('outputvis') else None
                            kw['intent'] = ','.join(_keep)
                            return split(**kw)
                    _ns = {'flagdata': flagdata, 'applycal': applycal, 'split': _split_lean, 'os': os,
                           'flagcmd': __import__('casatasks').flagcmd,
                           'tsysspwmap': _legacy_tsysspwmap, 'True': True, 'False': False}
                    cwd_before = os.getcwd(); os.chdir(WORK); okc = 0
                    try:
                        for stmt in replay_stmts:
                            py = re.sub(r'(?<=[=,\[\s])T(?=[,\)\s])', 'True', stmt)
                            py = re.sub(r'(?<=[=,\[\s])F(?=[,\)\s])', 'False', py)
                            if py.startswith('split('):
                                _mo = re.search(r"outputvis\s*=\s*'([^']+)'", py)
                                if _mo:
                                    shutil.rmtree(_mo.group(1), ignore_errors=True); shutil.rmtree(_mo.group(1) + '.flagversions', ignore_errors=True)
                            try:
                                exec(py, _ns); okc += 1
                            except Exception as e:
                                log(f'  legacy replay statement skipped ({str(e)[:120]}): {py[:100]}')
                    finally:
                        os.chdir(cwd_before)
                    FIN = (glob.glob(f'{WORK}/uid___{EB}.ms.split.cal') or glob.glob(f'{WORK}/uid___{EB}.ms.split'))
                    log(f'  P1 LEGACY batch {b}: {okc}/{len(replay_stmts)} statements; final {FIN[:1]}')
                    if not FIN or not os.path.exists(FIN[0] + '/table.dat'):
                        rec['errors'].append(f'{EB}: legacy replay produced no final MS'); fail(f'{EB}: legacy replay produced no final MS')
                    _t = _tbl(); _t.open(FIN[0] + '/SPECTRAL_WINDOW')
                    for i in range(_t.nrows()):
                        fr = _t.getcell('CHAN_FREQ', i); cw = abs(float(_t.getcell('CHAN_WIDTH', i)[0]))
                        if len(fr) < 8 or (want_freqs and not any(fr.min() / 1e9 - 0.02 <= f <= fr.max() / 1e9 for f in want_freqs)):
                            continue
                        spwinfo[i] = dict(orig=i, nch=len(fr), cw=cw, lo=float(fr.min()), hi=float(fr.max()))
                    _t.close()
                    for i, v in spwinfo.items():
                        outp = f'{WORK}/{EB}_spw{i}_b{b}.ms'
                        shutil.rmtree(outp, ignore_errors=True)
                        try:
                            split(vis=FIN[0], outputvis=outp, spw=str(i), datacolumn='data', keepflags=False)
                            parts.setdefault(i, []).append(outp)
                        except Exception as e:
                            log(f'  P1 LEGACY spw{i} batch {b}: no data ({e})')
                            shutil.rmtree(outp, ignore_errors=True)
                    for p_ in glob.glob(f'{WORK}/uid___{EB}.ms*'):
                        if not os.path.islink(p_):
                            shutil.rmtree(p_, ignore_errors=True)
                    for bd in newb:
                        try:
                            os.remove(f'{ASDMD}/ASDMBinary/{bd}')
                        except OSError:
                            pass
                    if SEGMENT:
                        _ri = min(k for k, r in enumerate(F.rows) if r['bdf'] in newb)
                        _seg = dict(seg='r%05d' % _ri, batch=b, bdfs=sorted(newb), scans=scans_b,
                                    parts={str(i): ps_[-1] for i, ps_ in parts.items() if ps_ and ps_[-1].endswith(f'_b{b}.ms')})
                        json.dump(_seg, open(f'{LOGD}/seg_current.json', 'w'), indent=1)
                        _rc = subprocess.run([sys.executable, os.environ['P1_SEGMENT_CB'], TARGET_DIR, f'{LOGD}/seg_current.json'],
                                             stdout=open(f'{LOGD}/seg_cb.log', 'a'), stderr=subprocess.STDOUT).returncode
                        for i, ps_ in parts.items():
                            for p_ in ps_:
                                shutil.rmtree(p_, ignore_errors=True)
                        parts = {}
                        if _rc != 0:
                            fail(f'segment callback failed for {_seg["seg"]}')
                        log(f'  P1 LEGACY segment {_seg["seg"]} extracted ({len(newb)} BDFs): {time.time()-_tl:.0f}s')
                b += 1
                if st == 'end' or not scans_b:
                    break
            shutil.rmtree(ASDMD, ignore_errors=True)
            spw_list = []
            for i, v in sorted(spwinfo.items(), key=lambda kv: kv[1]['cw']):
                if SEGMENT:
                    spw_list.append(dict(eb=EB, ms=None, spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'], freq_lo_GHz=v['lo'] / 1e9,
                                         freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig'], segmented=True))
                    continue
                ps = parts.get(i, [])
                if not ps:
                    continue
                out = f'{PROD}/{EB}_spw{i}_search.ms'
                shutil.rmtree(out, ignore_errors=True)
                if len(ps) == 1:
                    shutil.move(ps[0], out)
                else:
                    _concat(vis=ps, concatvis=out, copypointing=False)
                    for p in ps:
                        shutil.rmtree(p, ignore_errors=True)
                spw_list.append(dict(eb=EB, ms=out, spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'], freq_lo_GHz=v['lo'] / 1e9,
                                     freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig']))
            json.dump(dict(spw_list=spw_list, lean=True, legacy_lean=True, fetch=F.stats, batches=b, segmented=SEGMENT),
                      open(f'{LOGD}/spw_list.json', 'w'), indent=1)
            log(f'  P1 LEAN LEGACY done: {len(spw_list)} windows, {time.time()-_tl:.0f}s')
            processed.append(dict(eb=EB, ms=None, spws=None, target_field=_tids))
            rec['ebs'][EB] = dict(ms=None, ok=True, legacy_lean=True)
            save()
            continue

        # --- import (identical logic/params to the modern path's import
        # section below, duplicated here since the legacy branch skips
        # over that section entirely) ---
        tar_fname = asdm_fname
        _sz = asdm_sizes.get(tar_fname)
        _free_gb = free_bytes() / 1e9
        if _sz and (_free_gb - _sz / 1e9) < SAFETY_MARGIN_GB:
            rec['errors'].append(f'{EB}: aborted before download -- only '
                                  f'{_free_gb:.0f} GB free, this EB is '
                                  f'{_sz/1e9:.1f} GB (safety margin breach)')
            continue
        tar_path = gentle_download(tar_fname, RAW)
        if not glob.glob(f'{ASDMD}/**/ASDM.xml', recursive=True):
            shutil.rmtree(ASDMD, ignore_errors=True)
            os.makedirs(ASDMD, exist_ok=True)
            subprocess.run(['tar', 'xf', tar_path, '-C', ASDMD], check=True)
        hits = glob.glob(f'{ASDMD}/**/ASDM.xml', recursive=True)
        if not hits:
            rec['errors'].append(f'{EB}: ASDM extraction failed (legacy path), skipped')
            os.remove(tar_path)
            continue
        asdm_dir = os.path.dirname(hits[0])
        os.remove(tar_path)
        if not glob.glob(f'{MS}/.import_ok'):
            shutil.rmtree(MS, ignore_errors=True)
            shutil.rmtree(MS + '.flagversions', ignore_errors=True)
            try:
                importasdm(asdm=asdm_dir, vis=MS,
                           asis='SBSummary ExecBlock Antenna Station Receiver Source '
                                'CalAtmosphere CalWVR CalPointing',
                           bdfflags=True, lazy=False, process_caldevice=False,
                           with_pointing_correction=True, ocorr_mode='ca',
                           flagbackup=False, overwrite=True)
                open(f'{MS}/.import_ok', 'w').write('ok')
            except Exception as e:
                rec['errors'].append(f'{EB}: importasdm failed (legacy path): {e}')
                shutil.rmtree(ASDMD, ignore_errors=True)
                continue
        shutil.rmtree(ASDMD, ignore_errors=True)
        log(f'  importasdm (legacy path): {time.time()-t0:.0f}s')

        # --- extract this EB's pre-computed calibration tables, if not
        # already done by the shared *.calibration.tgz handling above ---
        legacy_cal_tgz = glob.glob(f'{CALSRC}/uid___{EB}.calibration.tgz')
        for tgz in legacy_cal_tgz:
            marker = f'{CALDIR}/.extracted_{os.path.basename(tgz)}'
            if not os.path.exists(marker):
                with tarfile.open(tgz) as tf:
                    tf.extractall(CALDIR)
                open(marker, 'w').write('ok')

        # --- replay: extract every statement from the script, keep only
        # flagging/apply/split calls (importasdm already done above;
        # gencal/gaincal/bandpass/setjy/fluxscale deliberately SKIPPED --
        # their outputs already exist as pre-computed tables, verified by
        # direct inspection of a real delivery before this code was
        # written; re-running them would at best be redundant and at
        # worst produce a different, non-reproducible solve) ---
        stmts = parse_statements(script_path)
        SKIP_PREFIXES = ('gencal(', 'gaincal(', 'bandpass(', 'setjy(',
                          'fluxscale(', 'plotms(', 'plotcal(', 'es.',
                          'importasdm(', 'listobs(', 'flagmanager(')
        KEEP_PREFIXES = ('flagdata(', 'applycal(', 'split(', 'os.system(')
        # 2026-09-06 addition: some applycal/split calls reference helper
        # variables (a Tsys spw-mapping list, a literal dict/list of
        # constants) computed by OTHER statements earlier in the same
        # script step -- confirmed live on Wolf 219: `tsysmap =
        # tsysspwmap(...)`, `calspwmap = {0: [...], ...}`,
        # `listOfIntents = [...]`. These were previously dropped entirely
        # (not matching flagdata/applycal/split), causing every
        # downstream statement referencing them to fail with a Python
        # NameError. Capture them too: (a) literal dict/list assignments
        # (`name = {...}` / `name = [...]`) are pure data, zero execution
        # risk; (b) `tsysspwmap(...)` calls are a deterministic, standard
        # ALMA bookkeeping computation over an EXISTING (already-computed)
        # Tsys table -- not a re-derivation of any calibration solution --
        # ported verbatim in logic from the canonical NRAO
        # casarecipes/almahelpers.py (not installed in this CASA build) in
        # _tsysspwmap_legacy.py, verified against real archival data
        # before being trusted here. Deliberately NOT a general "keep
        # anything not explicitly skipped" policy -- only these two
        # specific, well-understood, low-risk patterns.
        _assign_re = re.compile(r'^\w+\s*=\s*(tsysspwmap\(|[\{\[])')
        replay_stmts = [s for s in stmts
                        if (s.startswith(KEEP_PREFIXES) or _assign_re.match(s))
                        and not s.startswith(SKIP_PREFIXES)]
        if not replay_stmts:
            rec['errors'].append(f'{EB}: legacy script has no replayable '
                                  f'flagdata/applycal/split statements, skipped')
            continue
        log(f'  legacy replay: {len(replay_stmts)} flagdata/applycal/split '
            f'statements to replay in original order')

        # Symlink this EB's tables into WORK under the bare names the
        # script's own (relative-path) statements reference -- MS is
        # already at WORK/uid___{EB}.ms, matching the script's own
        # working-directory convention exactly.
        # 2026-09-06 fix: some *.calibration.tgz archives extract to a
        # NESTED "<EB>.calibration/" subdirectory containing the actual
        # per-table files (e.g. "<EB>.calibration/<EB>.ms.tsys"), rather
        # than depositing the tables flat in CALDIR directly -- confirmed
        # live on Wolf 219 (2015.1.00783.S). The original glob only
        # matched (and symlinked) the CONTAINER directory itself under its
        # own name, never the individual files the script's statements
        # actually reference by their bare names (e.g. "<EB>.ms.tsys" as
        # a top-level name in WORK) -- so every applycal call referencing
        # such a table failed with "path must exist" even though the
        # genuine, correct table was sitting one directory level deeper.
        # Descend one level into any "<EB>.calibration"-named directory
        # and symlink its contents individually too, in addition to the
        # flat case (harmless no-op if CALDIR already has flat files).
        # 2026-09-06 fix (6th legacy-mechanism bug, found live on Wolf 219
        # EB A002_Xb25e1a_Xed74): some *.calibration.tgz archives bundle
        # not just the genuine calibration TABLES (bandpass, tsys, wvr,
        # phase_inf, etc.) but also a stray copy of the ORIGINAL PI's own
        # \.ms.split.flagversions\/\.ms.flagversions\/\.ms.split.cal.flagversions        # directories from THEIR OWN interactive reduction session --
        # confirmed live by directly inspecting the real tgz contents
        # (uid___...calibration/uid___...ms.split.flagversions is a real
        # top-level entry alongside the genuine caltables). The broad glob
        # above symlinks these in along with the real tables, so by the
        # time our OWN fresh split() call runs, WORK/<EB>.ms.split.flagversions
        # is already a symlink to the PI's bundled one -- split() then
        # fails immediately with lready exists\ on its very FIRST ever
        # invocation of this run, even on a fully clean re-run, since the
        # collision comes from the calibration.tgz itself, not from any
        # leftover state of ours. These bundled flagversions dirs are not
        # calibration tables at all (nothing in KEEP_PREFIXES/replay
        # reads from them) and we always want OUR OWN fresh flag history
        # from replaying flagdata/split in original order, not the PI's
        # -- so exclude anything ending in lagversions\ from the
        # symlink set entirely (both the flat and one-level-nested cases).
        _cal_sources = list(glob.glob(f'{CALDIR}/uid___{EB}*'))
        for _sub in list(_cal_sources):
            if os.path.isdir(_sub) and os.path.basename(_sub) == f'uid___{EB}.calibration':
                _cal_sources.extend(glob.glob(f'{_sub}/uid___{EB}*'))
        _cal_sources = [p for p in _cal_sources if not os.path.basename(p).endswith('flagversions')]
        for tbl_path in _cal_sources:
            link_path = f'{WORK}/{os.path.basename(tbl_path)}'
            if not os.path.exists(link_path):
                os.symlink(tbl_path, link_path)

        cwd_before = os.getcwd()
        os.chdir(WORK)
        ok_count = 0
        # 2026-09-06 fix: this exec() namespace MUST be created ONCE, here,
        # and reused across every statement in the loop below -- creating
        # a brand-new dict literal INSIDE the loop body (the original
        # code) meant every assignment (tsysmap = tsysspwmap(...),
        # calspwmap = {...}, listOfIntents = [...]) was thrown away the
        # instant its own exec() call returned, so every LATER statement
        # referencing that name failed with NameError -- confirmed live:
        # the assignment statements themselves executed and incremented
        # ok_count with no error, yet every applycal/split call needing
        # their result still failed, which only makes sense if each
        # exec() call was scoped independently.
        # 2026-09-14 fix: this bare import only resolves if /data/work/astra-pa/SETI/r39/T5/bin is on
        # sys.path, which is not guaranteed once the caller has chdir-ed into the
        # target directory (and is not the case when this runs under CASA).  The
        # branch is exercised only by early-cycle data, so the fault lay dormant
        # until three 2012-cycle blocks reached it and failed with
        # ModuleNotFoundError.  Pin the directory explicitly.
        import sys as _sys
        # abspath does NOT resolve symlinks, so a symlinked entry point would
        # pin the wrong directory; pin both, plus the known home of the helper.
        for _cand in (os.path.dirname(os.path.abspath(__file__)),
                      os.path.dirname(os.path.realpath(__file__)),
                      '/data/work/astra-pa/SETI/r39/T5/bin'):
            if _cand and _cand not in _sys.path:
                _sys.path.insert(0, _cand)
        from _tsysspwmap_legacy import tsysspwmap as _legacy_tsysspwmap
        _legacy_ns = {
            'flagdata': flagdata, 'applycal': applycal, 'split': split,
            'os': os, 'tsysspwmap': _legacy_tsysspwmap,
            'True': True, 'False': False,
        }
        try:
            for stmt in replay_stmts:
                # Python-2 bare T/F shortcuts used throughout these older
                # scripts (confirmed live: 'calwt = T', 'flagbackup = F').
                py_stmt = re.sub(r'(?<=[=,\[\s])T(?=[,\)\s])', 'True', stmt)
                py_stmt = re.sub(r'(?<=[=,\[\s])F(?=[,\)\s])', 'False', py_stmt)
                # 2026-09-06 fix: these scripts' own cleanup
                # (`os.system('rm -rf <name>.ms.split')`) only removes the
                # MAIN output MS, not the companion "<name>.flagversions"
                # directory CASA's split() creates alongside it -- if an
                # earlier attempt (this session's testing, or a genuinely
                # interrupted prior run) got as far as creating that
                # sibling before failing/being killed, every subsequent
                # attempt's split() call fails outright with "flagversions
                # ... already exists. Please delete it." even on an
                # otherwise fully clean re-run. Confirmed live on Wolf 219
                # (2015.1.00783.S) -- the script never anticipates this
                # because a human interactively re-running cells in a
                # live CASA session would just delete it manually.
                # Proactively clean both the target MS and its
                # flagversions sibling before every `split(...)` call,
                # matching what a human operator would routinely do.
                if py_stmt.startswith('split('):
                    _m = re.search(r"outputvis\s*=\s*'([^']+)'", py_stmt)
                    if _m:
                        shutil.rmtree(_m.group(1), ignore_errors=True)
                        shutil.rmtree(_m.group(1) + '.flagversions', ignore_errors=True)
                try:
                    exec(py_stmt, _legacy_ns)
                    ok_count += 1
                except Exception as e:
                    log(f'  legacy replay statement skipped ({e}): {py_stmt[:100]}')
        finally:
            os.chdir(cwd_before)
        log(f'  legacy replay: {ok_count}/{len(replay_stmts)} statements executed '
            f'without error')
        if ok_count == 0:
            rec['errors'].append(f'{EB}: all legacy replay statements failed, skipped')
            continue

        # The script's own final split (per direct inspection, named
        # "<EB>.ms.split.cal") is the calibrated product -- copy/rename it
        # to the exact path/convention the rest of this pipeline expects
        # (PROD/{EB}_target.ms), so everything downstream (narrowband
        # search, continuum mapping) runs completely unmodified.
        legacy_final_candidates = (
            glob.glob(f'{WORK}/uid___{EB}.ms.split.cal') or
            glob.glob(f'{WORK}/uid___{EB}.ms.split'))
        if not legacy_final_candidates:
            rec['errors'].append(f'{EB}: legacy replay ran but produced no '
                                  f'final calibrated MS (looked for '
                                  f'uid___{EB}.ms.split.cal / .ms.split), skipped')
            continue
        legacy_out = legacy_final_candidates[0]
        out_ms = f'{PROD}/{EB}_target.ms'
        shutil.rmtree(out_ms, ignore_errors=True)
        shutil.copytree(legacy_out, out_ms)
        log(f'  legacy replay: final MS copied to {out_ms}')
        # 2026-09-07 fix: once the final calibrated MS is safely copied to
        # PROD, every intermediate copy left behind in WORK by the legacy
        # replay (the raw imported "<EB>.ms", the intermediate
        # "<EB>.ms.split", and "<EB>.ms.split.cal" if distinct from
        # legacy_out) is now fully redundant -- select_finest_spw.py and
        # everything downstream only ever reads from PROD, never WORK
        # (confirmed by direct inspection). Found live on Wolf 219 (this
        # SAME MOUS/legacy script, 2015.1.00783.S): these redundant copies
        # totalled 257G for just 2 EBs and stalled the disk governor for
        # ~20min before a MANUAL one-off cleanup unblocked it. That manual
        # fix was never turned into a code change, and the same MOUS
        # recurred here (a sibling star in the same 7-object mosaic,
        # PM_J03433+1958) -- this time nobody caught it before the
        # dedicated EMERGENCY disk-kill threshold (80GB) fired mid-run,
        # a genuinely avoidable transient failure. Proactively reclaim
        # these intermediates for EVERY EB right after its own final MS
        # is safely copied out, not just at whole-target completion/failure.
        for _stale in glob.glob(f'{WORK}/uid___{EB}.ms*'):
            if os.path.abspath(_stale) == os.path.abspath(legacy_out):
                continue
            shutil.rmtree(_stale, ignore_errors=True)
        log(f'  legacy replay: reclaimed intermediate WORK copies for {EB}')
        processed.append(dict(eb=EB, ms=out_ms, spws=None, target_field=None))
        rec['ebs'][EB] = dict(ms=out_ms, spws=None, target_field=None, ok=True,
                               legacy_scriptforcal_replay=True)
        save()
        continue
    calapply_txt = open(calapply_path).read()
    pairs = re.findall(r"field='([^']*)', intent='([^']+)'", calapply_txt)
    by_intent = {}
    for f, intent in pairs:
        for tag in intent.split(','):
            by_intent.setdefault(tag, set()).add(f)
    # field='' happens in some (older/other-pipeline-version) deliveries --
    # the calapply.txt simply doesn't spell out field names explicitly.
    # Don't trust an empty string as a real field name; fall back to
    # MS-native STATE-table introspection (below, after import) in that
    # case, which is robust regardless of calapply.txt formatting quirks.
    target_fields_txt = {f for f in by_intent.get('TARGET', set()) if f}
    # spw selections appear as comma lists ("17,21,23,25"), tilde ranges
    # ("0~23"), or a mix ("0~5,10,12~15") depending on delivery/pipeline
    # version -- expand all forms generically rather than assuming one.
    spw_lists = re.findall(r"spw='([0-9,~]+)'", calapply_txt)
    if not spw_lists:
        rec['errors'].append(f'{EB}: no spw selection found, skipped')
        continue
    SPWS = set()
    for s in spw_lists:
        for tok in s.split(','):
            if '~' in tok:
                lo, hi = tok.split('~')
                SPWS.update(range(int(lo), int(hi) + 1))
            elif tok:
                SPWS.add(int(tok))
    SPWS = sorted(SPWS)
    SPW_STR = ','.join(str(x) for x in SPWS)
    log(f'  spws={SPW_STR}  (target field TBD: '
        f'{"from calapply.txt" if target_fields_txt else "from MS STATE table after import"})')

    # ================================================================ R1 r40 LEAN (replaces download/import/
    # mstransform/applycal/split of the record path; calibration content unchanged):
    #  1. selective fetch: only the BDFs of TARGET scans of the target field(s) are written (asdm_fetch.py);
    #  2. lazy importasdm of those scans (same import options as the record);
    #  3. the record's flag replay (same statements);
    #  4. ONE mstransform per searched spw with the delivered calapply applied on the fly (docallib; the same
    #     tables/gainfield/interp/spwmap/calwt as the record's applycal), field = target, keepflags False,
    #     cross-correlations only -- i.e. the record's split(corrected) + select_finest_spw split in one step;
    #  5. blocks larger than R1_BATCH_GB of target BDFs are processed in batches and the per-spw parts concatenated.
    # Per-spw outputs are named with the record's reindexed spw number (position in the calapply spw list), so
    # product names match the stored products.
    import asdm_fetch as _AF
    from casatasks import concat as _concat
    from casatasks.private.callibrary import applycaltocallib as _a2c
    from casatools import table as _tbl
    ASDMD = f'{WORK}/asdm_{EB}'
    _prog = f'{ASDMD}/.r1_progress.json'
    _resume = None
    if os.path.exists(_prog):
        try:
            _resume = json.load(open(_prog))
        except Exception:
            _resume = None
    if _resume is None:
        shutil.rmtree(ASDMD, ignore_errors=True)
    os.makedirs(ASDMD, exist_ok=True)
    _tl = time.time()
    F = _AF.Fetcher(asdm_fname, ASDMD, mirror=os.environ.get('R1_MIRROR') or None)
    if _resume and _resume.get('tables_ok'):
        # after a restart: the tables are here; continue the BDF stream where it stopped
        F.first_bdf_off = _resume['first_bdf_off']; F.root = _resume.get('root')
        log(f'  LEAN resume: tables present, stream continues at {_resume.get("next_off")}')
    else:
        F.head(); F.tail()
        json.dump(dict(tables_ok=True, first_bdf_off=F.first_bdf_off, root=F.root, next_off=F.first_bdf_off),
                  open(_prog, 'w'))
    if target_fields_txt:
        target_fields = {x.strip().strip('"').strip("'") for f in target_fields_txt for x in f.split(',') if x.strip()}
    else:
        target_fields = {r['field'] for r in [] }
        import re as _re
        _sx = open(f'{ASDMD}/Scan.xml').read()
        _ff = {}
        for _m in _re.finditer(r'<row>(.*?)</row>', open(f'{ASDMD}/Field.xml').read(), _re.S):
            _ff[_re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', _m.group(1)).group(1)] = \
                _re.search(r'<fieldName>\s*(.*?)\s*</fieldName>', _m.group(1)).group(1)
        _tsc = set()
        for _m in _re.finditer(r'<row>(.*?)</row>', _sx, _re.S):
            if 'OBSERVE_TARGET' in _m.group(1):
                _tsc.add(int(_re.search(r'<scanNumber>\s*(\d+)', _m.group(1)).group(1)))
        for _m in _re.finditer(r'<row>(.*?)</row>', open(f'{ASDMD}/Main.xml').read(), _re.S):
            if int(_re.search(r'<scanNumber>\s*(\d+)', _m.group(1)).group(1)) in _tsc:
                target_fields.add(_ff[_re.search(r'<fieldId>\s*(\S+)\s*</fieldId>', _m.group(1)).group(1)])
    # map the target fields (names or MS ids) to ASDM Field ids; optionally keep only the fields whose pointing lies
    # within R1_FIELD_RADIUS_ARCSEC of the star (R1_STAR_RADEC) -- a superset of what the extractor's own FIELDSEL keeps
    # (primary-beam response >= 0.05 at the star), so the searched data are unchanged
    import re as _re2, math as _m
    _fx = open(f'{ASDMD}/Field.xml').read()
    _fid = {}
    for _m2 in _re2.finditer(r'<row>(.*?)</row>', _fx, _re2.S):
        _r = _m2.group(1)
        _id = _re2.search(r'<fieldId>\s*Field_(\d+)\s*</fieldId>', _r).group(1)
        _nm = _re2.search(r'<fieldName>\s*(.*?)\s*</fieldName>', _r).group(1)
        _rd = [float(x) for x in _re2.search(r'<referenceDir>\s*(.*?)\s*</referenceDir>', _r, _re2.S).group(1).split()[3:5]]
        _fid[int(_id)] = (_nm, _rd)
    _tids = sorted(i for i, (nm, rd) in _fid.items() if nm in target_fields or str(i) in target_fields)
    _sr = os.environ.get('R1_STAR_RADEC'); _rad = float(os.environ.get('R1_FIELD_RADIUS_ARCSEC', '0') or 0)
    if _sr and _rad > 0:
        _sa, _sd = [_m.radians(float(x)) for x in _sr.split(',')]
        def _sep(rd):
            return _m.degrees(_m.acos(max(-1, min(1, _m.sin(_sd) * _m.sin(rd[1]) + _m.cos(_sd) * _m.cos(rd[1]) * _m.cos(rd[0] - _sa))))) * 3600
        _all = list(_tids)
        _tids = [i for i in _tids if _sep(_fid[i][1]) <= _rad]
        log(f'  LEAN field radius {_rad:.1f}": {len(_tids)} of {len(_all)} target fields kept')
    if not _tids:
        rec['errors'].append(f'{EB}: no target field near the star'); continue
    pl = F.plan([str(i) for i in _tids])
    TFIELD = ','.join(str(i) for i in _tids)
    target_fields = set(target_fields) | {str(i) for i in _tids}
    log(f'  LEAN plan: target field(s) {TFIELD}; {pl["n_keep"]} of {pl["n_rows"]} BDFs, scans {pl["scans"]}')
    if not pl['n_keep']:
        rec['errors'].append(f'{EB}: no TARGET BDF for {TFIELD}'); continue
    # disk feasibility before any BDF is fetched: kept bytes ~ archive size x (Main-table dataSize fraction of the target
    # rows); the per-spw MSs hold ~2x the kept BDF bytes (complex float vs the BDF's integer words)
    _raw = F.size / 1e9
    _kept = _raw * pl['kept_frac']
    _maxpk = float(os.environ.get('R1_MAX_PEAK_GB', '1e9'))
    _batch = float(os.environ.get('R1_BATCH_GB', '1e6'))
    _defer = os.environ.get('R1_DEFER_TRANSFORM') == '1'
    _pk_defer = _kept + 2.0 * _kept + 3
    _pk_batch = min(_kept, 10.0) + 2.0 * _kept + 3
    log(f'  LEAN disk estimate: raw {_raw:.1f} GB, kept {_kept:.1f} GB (dataSize fraction {pl["kept_frac"]}); '
        f'peak deferred {_pk_defer:.1f} / batched {_pk_batch:.1f} GB; allowed {_maxpk:.1f} GB')
    json.dump(dict(raw_GB=_raw, kept_GB=_kept, peak_deferred_GB=_pk_defer, peak_batched_GB=_pk_batch,
                   peak_GB=(_pk_defer if (_defer and _pk_defer <= _maxpk) else _pk_batch)), open(f'{LOGD}/peak_estimate.json', 'w'))
    # ---- P1 r42: SEGMENTED mode (time segments of the target BDFs; each segment is calibrated, transformed and
    # extracted at the star + controls, then deleted; the per-segment dynamic spectra are joined before the search).
    # P1_SEGMENT=1 forces it, =auto uses it only when neither the deferred nor the batched path fits.
    _segm = os.environ.get('P1_SEGMENT', '0')
    SEGMENT = (_segm == '1') or (_segm == 'auto' and min(_pk_defer, _pk_batch) > _maxpk)
    if SEGMENT:
        _sb = float(os.environ.get('P1_SEG_BATCH_GB', '0') or 0)
        if _sb <= 0:
            _sb = max(1.0, min(10.0, (_maxpk - 3.0 - float(os.environ.get('P1_WF_GB', '2'))) / 3.0))
        os.environ['R1_DEFER_TRANSFORM'] = '0'; os.environ['R1_BATCH_GB'] = '%.3f' % _sb
        _pk_seg = 3.0 * min(_sb, _kept) + 3 + float(os.environ.get('P1_WF_GB', '2'))
        json.dump(dict(raw_GB=_raw, kept_GB=_kept, segmented=True, seg_batch_GB=_sb, peak_GB=_pk_seg),
                  open(f'{LOGD}/peak_estimate.json', 'w'))
        log(f'  P1 SEGMENTED mode: {_sb:.2f} GB of BDFs per segment, estimated peak {_pk_seg:.1f} GB')
        # ASDM-side metadata of the kept target rows (time-weighted mid-time, per-field on-source estimate), used by
        # the segment extractor to fix the block geometry before the first segment is read
        _mx = open(f'{ASDMD}/Main.xml').read()
        _tw = 0.0; _tn = 0.0; _fon = {}
        for _m3 in _re2.finditer(r'<row>(.*?)</row>', _mx, _re2.S):
            _r = _m3.group(1)
            _bd = _re2.search(r'entityId="([^"]+)"', _re2.search(r'<dataUID>(.*?)</dataUID>', _r, _re2.S).group(1)).group(1)
            _bd = _bd.replace('uid://', 'uid___').replace('/', '_').replace(':', '_')
            if _bd not in F.want_bdf:
                continue
            _t = float(_re2.search(r'<time>\s*(\d+)\s*</time>', _r).group(1)) / 1e9
            _iv = float(_re2.search(r'<interval>\s*(\d+)\s*</interval>', _r).group(1)) / 1e9
            _ni = int(_re2.search(r'<numIntegration>\s*(\d+)\s*</numIntegration>', _r).group(1))
            _fd = int(_re2.search(r'<fieldId>\s*Field_(\d+)\s*</fieldId>', _r).group(1))
            _tw += (_t + 0.5 * _iv) * _ni; _tn += _ni
            _fon[_fd] = _fon.get(_fd, 0.0) + _iv
        json.dump(dict(eb=EB, tmid_asdm_s=(_tw / _tn if _tn else None), n_int_asdm=_tn,
                       fields=[dict(asdm_field=k, name=_fid[k][0], ra_rad=_fid[k][1][0], dec_rad=_fid[k][1][1],
                                    t_on_asdm_s=v) for k, v in sorted(_fon.items())],
                       want_bdf=sorted(F.want_bdf), seg_batch_GB=_sb), open(f'{LOGD}/seg_meta.json', 'w'), indent=1)
    elif _defer and _pk_defer > _maxpk and _pk_batch <= _maxpk:
        os.environ['R1_DEFER_TRANSFORM'] = '0'; os.environ['R1_BATCH_GB'] = '10'
        log('  LEAN switch to batched mode (10 GB of BDFs per batch)')
    elif min(_pk_defer, _pk_batch) > _maxpk:
        rec['errors'].append(f'{EB}: TOO_LARGE estimated peak {_pk_batch:.1f} GB > allowed {_maxpk:.1f} GB')
        log(f'  LEAN TOO_LARGE: estimated peak {_pk_batch:.1f} GB > allowed {_maxpk:.1f} GB -- not fetched')
        json.dump(dict(raw_GB=_raw, kept_GB=_kept, peak_batched_GB=_pk_batch, allowed_GB=_maxpk),
                  open(f'{LOGD}/TOO_LARGE.json', 'w'))
        continue

    # callib from the calapply applycal calls (same rewrite as the record path)
    txt = calapply_txt
    txt = re.sub(r"vis='[^']*'", 'vis=VIS', txt)
    txt = re.sub(r"'/[^']*/working/([^']*)'", r"'" + CALDIR + r"/\1'", txt)
    txt = re.sub(r"'(uid___[^']+\.tbl)'", r"'" + CALDIR + r"/\1'", txt)
    txt = re.sub(r"intent='[^']*',\s*", '', txt)
    calls = [l for l in txt.splitlines() if l.startswith('applycal(')]
    CALLIB = f'{WORK}/{EB}.callib.txt'
    if os.path.exists(CALLIB):
        os.remove(CALLIB)
    _cap = []
    for c in calls:
        exec(c, {'applycal': lambda **kw: _cap.append(kw), 'VIS': None, 'True': True, 'False': False})
    n_cl = 0
    # the record applied the calls in order with intent removed, so for the target rows the LAST call whose field
    # selection includes the target (or is empty) is the one whose correction ends in CORRECTED_DATA
    _match = []
    for kw in _cap:
        flds = [x.strip().strip('"').strip("'") for x in str(kw.get('field', '')).split(',') if x.strip()]
        if flds and not (set(flds) & target_fields):
            continue
        _match.append(kw)
    for kw in _match[-1:]:
        flds = [x.strip().strip('"').strip("'") for x in str(kw.get('field', '')).split(',') if x.strip()]
        _a2c(CALLIB, append=os.path.exists(CALLIB), field=TFIELD if flds else '', spw=kw.get('spw', ''),
             gaintable=kw.get('gaintable', ''), gainfield=kw.get('gainfield', ''), interp=kw.get('interp', ''),
             spwmap=kw.get('spwmap', []), calwt=kw.get('calwt', True))
        n_cl += 1
    if not n_cl:
        rec['errors'].append(f'{EB}: no applycal call for the target field'); continue
    log(f'  LEAN callib: last of {len(_match)} applycal calls selecting the target ({len(_cap)} in calapply)')

    # which spws: every calapply spw (record numbering i = position in SPWS), optionally restricted by
    # R1_SPW_FREQS (comma list of window lower edges in GHz, +-0.05 GHz)
    want_freqs = [float(x) for x in os.environ.get('R1_SPW_FREQS', '').split(',') if x.strip()]
    BATCH = float(os.environ.get('R1_BATCH_GB', '1e6')) * 1e9
    DEFER = os.environ.get('R1_DEFER_TRANSFORM') == '1'
    deferred = False
    off = F.first_bdf_off
    F.progress_file = _prog
    if _resume and _resume.get('next_off'):
        off = _resume['next_off']
        F.kept_bdf = {os.path.basename(p) for p in glob.glob(f'{ASDMD}/ASDMBinary/*') if not p.endswith('.part')}
    parts = {}
    spwinfo = {}
    b = 0
    while True:
        before = set(F.kept_bdf) if b > 0 or not _resume else set()
        st, off = F.stream(off, BATCH)
        newb = F.kept_bdf - before
        scans_b = sorted({r['scan'] for r in F.rows if r['bdf'] in newb})
        log(f'  LEAN batch {b}: {len(newb)} BDFs, scans {scans_b}, stream {st} at {off}; '
            f'{F.stats["bytes_kept"]/1e9:.2f} GB kept of {F.stats["bytes_read"]/1e9:.2f} GB read, {time.time()-_tl:.0f}s')
        if scans_b:
            # P1 r42: a NEW lazy-MS name per batch -- the process keeps the previous batch's lazy MS in its table cache, and
            # re-creating a table of the same name made the next import read the deleted BDFs of the previous batch
            MSb = f'{WORK}/uid___{EB}.ms' if b == 0 else f'{WORK}/uid___{EB}_b{b}.ms'
            shutil.rmtree(MSb, ignore_errors=True); shutil.rmtree(MSb + '.flagversions', ignore_errors=True)
            importasdm(asdm=ASDMD, vis=MSb,
                       asis='SBSummary ExecBlock Antenna Station Receiver Source '
                            'CalAtmosphere CalWVR CalPointing',
                       bdfflags=True, lazy=True, process_caldevice=False,
                       with_pointing_correction=True, ocorr_mode='ca',
                       flagbackup=False, overwrite=True, scans='0:' + ','.join(str(s) for s in scans_b),
                       savecmds=True, outfile=f'{WORK}/uid___{EB}.flagcmds.txt')   # P1 r42 (ruling R1): online flags
            log(f'  LEAN importasdm (lazy) batch {b}: {time.time()-_tl:.0f}s')
            stmts = parse_statements(CMDLOG)
            mine = [s for s in stmts if s.startswith('flagdata(')
                    and f"vis='uid___{EB}.ms'" in s
                    and "mode='summary'" not in s and ".tbl'" not in s]
            for s in mine:
                s2 = s.replace(f"vis='uid___{EB}.ms'", 'vis=VIS').replace(f"inpfile='uid___{EB}.flagcmds.txt'", f"inpfile='{WORK}/uid___{EB}.flagcmds.txt'")
                try:
                    exec(s2, {'flagdata': flagdata, 'VIS': MSb, 'True': True, 'False': False})
                except Exception as e:
                    log(f'  flagdata replay skipped ({e})')
            if not spwinfo:
                _t = _tbl(); _t.open(MSb + '/SPECTRAL_WINDOW')
                for i, s in enumerate(SPWS):
                    fr = _t.getcell('CHAN_FREQ', s); cw = abs(float(_t.getcell('CHAN_WIDTH', s)[0]))
                    spwinfo[i] = dict(orig=s, nch=len(fr), cw=cw, lo=float(fr.min()), hi=float(fr.max()))
                _t.close()
                for i, v in list(spwinfo.items()):
                    if v['nch'] < 8 or (want_freqs and not any(v['lo'] / 1e9 - 0.02 <= f <= v['hi'] / 1e9 for f in want_freqs)):
                        spwinfo.pop(i)
                log(f'  LEAN spws searched (record index: orig): {[(i, v["orig"]) for i, v in spwinfo.items()]}')
            if DEFER and st == 'end':
                # deferred mode (single batch): keep the lazy MS + its BDFs; r1_transform.py makes each spw's MS just before
                # that spw is extracted and r1_run_eb deletes it right after (peak = BDFs + one spw + waterfall)
                json.dump(dict(ms=MSb, tfield=TFIELD, callib=CALLIB, asdm=ASDMD,
                               spwinfo={str(i): v for i, v in spwinfo.items()}), open(f'{LOGD}/lazy_state.json', 'w'), indent=1)
                deferred = True
                break
            for i, v in spwinfo.items():
                outp = f'{WORK}/{EB}_spw{i}_b{b}.ms'
                shutil.rmtree(outp, ignore_errors=True)
                try:
                    mstransform(vis=MSb, outputvis=outp, field=TFIELD, spw=str(v['orig']), docallib=True,
                                callib=CALLIB, datacolumn='corrected', keepflags=False, antenna='*&*',
                                reindex=True)
                    parts.setdefault(i, []).append(outp)
                except Exception as e:
                    log(f'  LEAN mstransform spw{i} batch {b} failed: {e}')
                    shutil.rmtree(outp, ignore_errors=True)
            log(f'  LEAN mstransform batch {b}: {time.time()-_tl:.0f}s')
            shutil.rmtree(MSb, ignore_errors=True); shutil.rmtree(MSb + '.flagversions', ignore_errors=True)
            if SEGMENT:
                # name the segment by the row index (Main table order) of its first BDF: restart-safe and unique
                _ri = min(k for k, r in enumerate(F.rows) if r['bdf'] in newb)
                _seg = dict(seg='r%05d' % _ri, batch=b, bdfs=sorted(newb), scans=scans_b,
                            parts={str(i): ps_[-1] for i, ps_ in parts.items() if ps_ and ps_[-1].endswith(f'_b{b}.ms')})
                json.dump(_seg, open(f'{LOGD}/seg_current.json', 'w'), indent=1)
                _rc = subprocess.run([sys.executable, os.environ['P1_SEGMENT_CB'], TARGET_DIR, f'{LOGD}/seg_current.json'],
                                     stdout=open(f'{LOGD}/seg_cb.log', 'a'), stderr=subprocess.STDOUT).returncode
                for i, ps_ in parts.items():
                    for p_ in ps_:
                        shutil.rmtree(p_, ignore_errors=True); shutil.rmtree(p_ + '.flagversions', ignore_errors=True)
                parts = {}
                if _rc != 0:
                    log(f'  P1 segment {_seg["seg"]} callback FAILED rc {_rc}')
                    fail(f'segment callback failed for {_seg["seg"]}')
                log(f'  P1 segment {_seg["seg"]} extracted ({len(newb)} BDFs): {time.time()-_tl:.0f}s')
            for bd in newb:
                try:
                    os.remove(f'{ASDMD}/ASDMBinary/{bd}')
                except OSError:
                    pass
        b += 1
        if st == 'end' or not scans_b:
            break
    if not deferred:
        shutil.rmtree(ASDMD, ignore_errors=True)
    spw_list = []
    for i, v in sorted(spwinfo.items(), key=lambda kv: kv[1]['cw']):
        if SEGMENT:
            spw_list.append(dict(eb=EB, ms=None, spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'], freq_lo_GHz=v['lo'] / 1e9,
                                 freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig'], segmented=True))
            continue
        if deferred:
            spw_list.append(dict(eb=EB, ms=f'{PROD}/{EB}_spw{i}_search.ms', spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'],
                                 freq_lo_GHz=v['lo'] / 1e9, freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig'], deferred=True))
            continue
        ps = parts.get(i, [])
        if not ps:
            continue
        out = f'{PROD}/{EB}_spw{i}_search.ms'
        shutil.rmtree(out, ignore_errors=True)
        if len(ps) == 1:
            shutil.move(ps[0], out)
        else:
            _concat(vis=ps, concatvis=out, copypointing=False)
            for p in ps:
                shutil.rmtree(p, ignore_errors=True)
        spw_list.append(dict(eb=EB, ms=out, spw=i, chanwidth_Hz=v['cw'], n_chan=v['nch'],
                             freq_lo_GHz=v['lo'] / 1e9, freq_hi_GHz=v['hi'] / 1e9, spw_orig=v['orig']))
    json.dump(dict(spw_list=spw_list, lean=True, fetch=F.stats, batches=b, deferred=deferred, segmented=SEGMENT), open(f'{LOGD}/spw_list.json', 'w'), indent=1)
    log(f'  LEAN done: {len(spw_list)} spw MS, {time.time()-_tl:.0f}s, fetch {F.stats}')
    out_ms = None
    # ================================================================ R1 r40 LEAN END
    processed.append(dict(eb=EB, ms=out_ms, spws=SPWS, target_field=TFIELD))
    rec['ebs'][EB] = dict(ms=out_ms, spws=SPWS, target_field=TFIELD, ok=True)
    save()

rec['done'] = len(processed) > 0
rec['n_processed'] = len(processed)
save()
if not processed:
    fail('no execution blocks were successfully calibrated for this target')
log(f'COMPLETE: {len(processed)}/{len(asdm_files)} EB(s) calibrated -> {PROD}')
