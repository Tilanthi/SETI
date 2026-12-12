#!/bin/bash
# gate_v437.sh -- r37-B0: the LEAN v4.37 gate.  Invariant checks only; no check pins wording.
# Run from chain/ after make_v437.sh (which typesets the PDF).  Exit = number of failed checks.
#   DRIVES=1  also run drives_v437.sh (the generator drive battery of v4.36 gate.sh, ~I class)
#   SELF=0    skip the gates' own drives (each new v437 check is driven to fail on wrong input)
# Checks (B0 brief task 3; Glenn Part D):
#   L  LaTeX: 0 errors, 0 undefined control sequences, 0 undefined refs/cites, 0 multiply defined,
#      0 overfull boxes > 1 pt, no "??" in the PDF text
#   N  no hand-typed numbers in the v4.37 prose (nohand_v437.py; allowlist printed)
#   A  identity audit on the v4.37 macro set: audit_numbers_v385 (staleness + every asserted identity),
#      macrosyn, synmacro, twinmacro, partition_r25, macrosource, roundcollide, orphanround, fragstale,
#      numbers_check --check
#   H  headline consistency across abstract / Results / Conclusions / tables (headline_v437.py)
#   X  no appendix and no appendix reference; Gen-AI disclosure + validation statement; Part-D ack fix
#      (frontback_v437.py)
#   B  abstract as ASCII arXiv metadata <= 1920 chars, ASCII only, no LaTeX (absascii_v437.py)
#   D  deposit: zverify.py V1-V13 (V11 = reproduce.py on the frozen deposit reproduces its tables);
#      pycompile (every shipped .py compiles)
#   R  reference layer (generic): labelcheck, xrefcheck, citegate, retired, requestsweep
cd "$(dirname "$0")" || exit 99
_bt="${TMPDIR:-/tmp}/gate437.$(pwd -P | sha1sum | cut -c1-10)"
rm -rf "$_bt" && mkdir -p "$_bt" && export TMPDIR="$_bt"
trap 'rm -rf "$TMPDIR"' EXIT
export SOURCE_DATE_EPOCH=1577836800 FORCE_SOURCE_DATE=1 PYTHONDONTWRITEBYTECODE=1
V=technosignatures_40pc_v4.42
[ -s $V.tex ] || { echo "gate_v437: $V.tex missing"; exit 98; }
GATEFAIL=0; FAILED=""
g() { local name="$1"; shift; "$@"; local rc=$?
      if [ $rc -ne 0 ]; then GATEFAIL=$((GATEFAIL+1)); FAILED="$FAILED $name"; echo "    ^^^ GATE FAILED: $name (exit $rc)"; fi; return 0; }
# a drive must FAIL (non-zero) and must not crash
mustfail() { local name="$1"; shift; local out; out=$("$@" 2>&1); local rc=$?
      if printf '%s\n' "$out" | grep -q '^Traceback'; then echo "    drive RAISED: $name"; GATEFAIL=$((GATEFAIL+1)); FAILED="$FAILED $name"; return 0; fi
      if [ $rc -eq 0 ]; then echo "    ^^^ DRIVE DID NOT FIRE: $name"; GATEFAIL=$((GATEFAIL+1)); FAILED="$FAILED $name"; fi; return 0; }
t0=$(date +%s)
echo "--- L: typeset (pdflatex x3) and the LaTeX log ---"
for i in 1 2 3; do pdflatex -interaction=nonstopmode $V.tex > /dev/null 2>&1; done
pdftotext $V.pdf "$TMPDIR/pdf.txt" 2>/dev/null
g latex python3 - "$V" "$TMPDIR/pdf.txt" <<'PYEOF'
import re, sys
v, ptxt = sys.argv[1], sys.argv[2]
log = open(v + '.log', errors='ignore').read()
pg = re.findall(r'Output written.*\((\d+) pages?', log)
err = re.findall(r'^! .*', log, re.M)
und = re.findall(r'Undefined control sequence', log)
ref = re.findall(r'Warning: (?:Reference|Citation)[^\n]*', log)
mul = re.findall(r'multiply defined', log)
ovf = re.findall(r'(Overfull \\[hv]box \((\d+\.?\d*)pt too \w+\)[^\n]*)', log)
big = [o for o, x in ovf if float(x) > 1.0]
qq = open(ptxt, errors='ignore').read().count('??') if pg else 0
print('latex: %s pages; %d error(s), %d undefined control sequence(s), %d undefined ref/cite, %d multiply defined, '
      '%d overfull > 1pt (%d overfull in all), %d "??"' % (pg[-1] if pg else 'NO', len(err), len(und), len(ref),
                                                           len(mul), len(big), len(ovf), qq))
for x in (err + ref + big)[:12]: print('   ', x)
sys.exit(1 if (not pg or err or und or ref or mul or big or qq) else 0)
PYEOF
echo "--- N: no hand-typed numbers in the v4.37 prose ---"
g nohand python3 nohand_v437.py $V.tex --list
if [ "${SELF:-1}" = 1 ]; then for d in 1 2; do mustfail nohand_drive$d python3 nohand_v437.py $V.tex --drive $d; done; fi
echo "--- A: identity audit on the v4.37 macro set ---"
g audit_numbers python3 audit_numbers_v385.py
g macrosyn python3 macrosyn.py
g synmacro python3 synmacro.py
g twinmacro python3 twinmacro.py
g partition python3 partition_r25.py
g macrosource python3 macrosource.py
g roundcollide python3 roundcollide.py
g orphanround python3 orphanround.py
g fragstale python3 fragstale.py
g numbers_check python3 numbers_check.py --check
echo "--- H: headline consistency ---"
g headline python3 headline_v437.py $V.pdf ${HEADLINE_ARGS:-}
if [ "${SELF:-1}" = 1 ]; then for d in 1 2; do mustfail headline_drive$d python3 headline_v437.py $V.pdf --allow-unset --drive $d; done; fi
echo "--- X: no appendix; Gen-AI disclosure; validation statement; acknowledgements fix ---"
g frontback python3 frontback_v437.py $V.pdf
if [ "${SELF:-1}" = 1 ]; then for d in 1 2 3 4; do mustfail frontback_drive$d python3 frontback_v437.py $V.pdf --drive $d; done; fi
echo "--- B: abstract as arXiv metadata ---"
g absascii python3 absascii_v437.py $V.pdf
if [ "${SELF:-1}" = 1 ]; then for d in 1 2 3; do mustfail absascii_drive$d python3 absascii_v437.py $V.pdf --drive $d; done; fi
echo "--- W: r42 gates (slots, history words, arXiv abstract <= 1,500 characters, no appendix) ---"
g w42gate python3 w42gate.py
if [ "${SELF:-1}" = 1 ]; then for d in 1 2 3 4; do mustfail w42gate_drive$d python3 w42gate.py --drive $d; done; fi
echo "--- D: deposit (zverify V1-V13; V11 = reproduce.py on the frozen deposit) and code ---"
g zverify python3 zverify.py
g pycompile python3 pycompile.py
echo "--- R: reference layer ---"
g labelcheck python3 labelcheck.py "$V.tex" --aux "$V.aux"
g xrefcheck python3 xrefcheck.py
g citegate python3 citegate.py
g retired python3 retired.py
g requestsweep python3 requestsweep.py
if [ "${DRIVES:-0}" = 1 ]; then
  echo "--- the generator drive battery (drives_v437.sh) ---"
  g drives env MANUSCRIPT_VIEW=legacy bash drives_v437.sh   # the generators' own drives, in the view make_v437 ran them
fi
echo "==========================================================="
echo "gate_v437: $(( $(date +%s)-t0 )) s; PDF $(md5sum $V.pdf | cut -c1-12)"
if [ $GATEFAIL -eq 0 ]; then echo "gate_v437.sh: ALL CHECKS PASS"; else echo "gate_v437.sh: $GATEFAIL CHECK(S) FAILED:$FAILED"; fi
exit $GATEFAIL
