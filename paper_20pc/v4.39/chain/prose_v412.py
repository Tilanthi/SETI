#!/usr/bin/env python3
r"""round 200 -> survey_numbers_round200.tex: the two quantities the abstract
and the conclusions need and no other generator publishes, plus the gates
that keep the front matter honest.

WHAT IT PUBLISHES

(1) \PrSysClassB -- the number of stellar systems carrying at least one
    Class B window.  R1-7 requires that wherever a headline sample size
    appears, the Class A experiment be given first and the supplementary
    Class B search second, each with its own counts.  The paper publishes
    \NWinA, \NWinB and \NSysClassA, and has never published the Class B
    system count, so conclusion 2 could not obey R1-7 without typing it.
    Measured here from the released catalogue on `system_id`, which is the
    key \NSysClassA is measured on; `star_name` gives 88, and the difference
    is the multiple systems -- this project's commonest defect wearing its
    usual clothes, so both are computed and the wrong one is used only to
    drive the check.

(2) \PrConfFactor -- the ENGLISH WORD for the ratio of the searched union
    bandwidth to the union over which an independent repeat exists.  \CvUnionA
    and \CvConfGHzDay are owned by round 185; if either moves, the word
    follows or P3 fails.  A sentence whose adverb is typed is a sentence
    that goes quietly wrong.  The abstract no longer quotes that ratio -- it
    states the confirmation scope in systems instead, which is the same point
    made in the units a reader can act on -- so the word is published for the
    body, and P3 now also asserts the invariant that made it meaningful: the
    union over which a repeat exists cannot exceed the union searched.

(3) \PrEbDateFirst and \PrEbDateLast -- the epochs of the first and the last
    execution block of the primary census.  The Acknowledgements must state
    them for ALMA's data-use policy, no generator published them, and so both
    were TYPED -- and the later one was WRONG BY A MONTH: the page said 2025
    June 11 where the last block in scope was observed on 2025 July 11.  They
    are now read, each block's epoch taken from the delivered measurement set
    where one survives and from the archive's own stamp otherwise.
    ** Both endpoints rest on a stamp the archive indexes by `asdm_uid`
    directly, so neither depends on the member-OUS resolution that is wrong
    for most of the blocks needing it, and P12 requires that to stay true. **

(4) \PrRankClause -- the whole sub-clause the abstract uses for the
    crossings that lead their own control fields, grammar included.  The
    count has been both one and two in the course of this analysis, so a
    typed "the two ... their own fields" goes wrong as soon as one of them
    turns out to sit near a catalogued transition after all, while a bare
    macro in its place typesets "1 unattributed crossing".  The clause is
    therefore emitted where the size of the set is known, the way
    \ProjCodeUnresClause and \HostActiveClause already are.

WHAT IT GATES

The four files of the front matter -- abstract, introduction, conclusions,
backmatter -- are the only ones a referee and most readers see in full, and
every existing gate in this build compares strings or numbers.  None reads
English.  So:

    P4  the abstract must say what class of transmitter non-recurrence
        excludes, and must not claim a generic one.  A single cell at a
        predicted stellar-frame frequency tests a carrier that holds that
        frequency and radiates at both epochs; a transmitter on an
        accelerating platform need not, which is the whole reason the
        search allows drift in the first place.  So the abstract must carry
        the operational clause, and the word "persistent" may appear in it
        only inside the denial.  The spatial rank may be named -- the
        crossings that lead their own control fields are named in the
        sentence saying they did not return -- but ONLY as an appositive of
        the non-recurrence statement, never as a result of its own, because
        the rank still gates no disposition;
    P9  the crossing total may never appear in the front matter without the
        subset arising in the block that fails the quality criterion, and
        the pooled \NCross must not appear in these four files at all: that
        pooling is the defect, and a gate that only checked the abstract
        would let the conclusions pool them instead;
    P10 the chance comparison must be stated as a CONSISTENCY and must not
        carry a floor.  The expectation is measured from the control
        positions, not from a Poisson model, so its honest interval is set
        by how well those positions stand in for the star; a floor derived
        from a Poisson scatter is the flattering figure and is withdrawn,
        and this check now refuses it rather than requiring it;
    P8c no macro whose value is English may be the FIRST TOKEN of a
        sentence in these four files.  A generated word is lower case by
        construction, so a sentence that opens on one typesets a
        misspelling that every other gate here passes: the value is right,
        the macro is right, and only the capital is missing.  It happened
        twice in one round -- `\MkNSODecideWord` in conclusion 4 and
        `\PrFlagXrossWord` in the abstract -- and the second was found by
        this check rather than by reading;
    P11 the Acknowledgements must not list the proposal codes, and the
        sentence that replaces the list must point at the appendix table
        that carries them.  ALMA's
        data-use policy needs the codes traceable; it does not need
        \NProjCodes of them set in type;
    P12 the published date span must cover every epoch held for a block in
        scope, and both endpoints must rest on an epoch no join could have
        moved -- a measurement set, or an archive stamp indexed by the
        block's own `asdm_uid`.  The span is a claim about a set, and this
        project's commonest bug is a set counted by a remembered number;
    P13 where a block's epoch can be measured from the delivered data, that
        measurement is what the span is built from, never the stored stamp.
        The stored stamps are wrong for most of the blocks the archive does
        not index by `asdm_uid`, so a span built from them would be a span
        built from a known-bad file; the check is not vacuous because the
        two disagree for a counted and non-zero number of blocks;
    P5  no reference to versions, revisions, referees or earlier text, and
        no "candidate" except inside Referee 1's own required phrase
        "candidate classification", which is about classifying events and
        not a level of the chain (R2-M10.3);
    P6  no typed number in the abstract or the introduction.  Scope is
        deliberately those two files: the backmatter legitimately carries
        dates, commit hashes and software versions, and a gate that had to
        whitelist all of those would whitelist anything.  The allow-list is
        the two definitional constants of the survey, 40 pc and 30 GHz,
        both of which appear in the title or in the sample definition;
    P7  the abstract must label its headline bandwidth "union bandwidth"
        (R2-M6), because the defect there was the label and not the macro.

Rule 9: every check is driven to fail on purpose; `--drive N` writes
survey_numbers_round200_driveN.tex and never a production path, including
`--drive 0`, which perturbs nothing.
"""
import csv
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = 200

DRIVE = None
for _i, _a in enumerate(sys.argv):
    if _a == '--drive':
        DRIVE = int(sys.argv[_i + 1])
SUF = '' if DRIVE is None else '_drive%d' % DRIVE

#: written as a literal so that `roundcollide` and `macrosyn` can both see
#: which round this generator claims.  A template-built name is invisible to
#: the second of those.
OUT_NAME = 'survey_numbers_round200%s.tex' % SUF
OUT_PATH = os.path.join(HERE, 'numbers', OUT_NAME)

MINE = ('abstract.tex', '01_intro.tex', '07_conclusions.tex',
        '08_backmatter.tex')
#: P6's scope and its allow-list.  See the module docstring.
NUMSCOPE = ('abstract.tex', '01_intro.tex')
NUMOK = {'40', '30'}

#: P5.  Tokens that cannot be innocent in a paper presented as new work.
#: "version" alone is not here: the Software section properly records exact
#: software versions, and a gate that forbade the word would be wrong.
BADVOICE = ('referee', 'revision', 'revised', 'we now', 'as corrected',
            'it should be noted', 'previously', 'earlier version',
            'this version', 'in the previous', 'updated version')
#: the one permitted occurrence of the word the chain no longer uses.
CANDOK = 'candidate classification'

#: ★★★★ P5's ONE ALLOW-ZONE, AND WHY IT HAS TO EXIST.
#: OJA *mandates* a generative-AI declaration in the acknowledgements and in
#: the same breath *bans* direct evidence of generative AI in the text.  The
#: declaration this paper now carries says "They also drafted text, which the
#: authors revised" -- a statement about the authors editing machine-drafted
#: prose, which is exactly what the journal asks to be declared, and which
#: contains BADVOICE's token `revised`.  So P5 was right about the token and
#: wrong about the sentence, and it failed the build on the one paragraph the
#: journal requires.
#: The fix is the pattern `sourcesweep.py` already uses for the same
#: paragraph, copied rather than reinvented: a zone bounded by the
#: declaration's own run-in heading and the next sectioning command, inside
#: which the voice tokens are not findings.  Keyed on the HEADING and not on
#: a filename, because a gate keyed on `08_backmatter.tex` goes blind the day
#: the back matter is renamed, and this project has had two gates fail that
#: way.
#: ★★ AND THE ALLOWANCE IS CLOSED AT BOTH ENDS BY P5b, which requires the
#: declaration to be present EXACTLY ONCE.  Without that clause the zone is a
#: hole: deleting the declaration would make P5 pass while the paper became
#: unacceptable to the journal for the opposite reason, and doubling it would
#: mean the acknowledgements say it twice.  Both directions are driven.
DECL_OPEN = re.compile(r'Use of generative artificial intelligence', re.I)
DECL_SHUT = re.compile(r'\\(?:section|subsection|appendix)\b'
                       r'|\\end\s*\{document\}|\\bibitem', re.I)


def genai_zones(text):
    """Every span of the mandated declaration in `text`, in order.

    A list rather than one span so that P5b can count them: the empty list
    is a finding, and two spans are a different finding.
    """
    out = []
    for m in DECL_OPEN.finditer(text):
        shut = DECL_SHUT.search(text, m.end())
        out.append((m.start(), shut.start() if shut else len(text)))
    return out

OUT, fail = [], []


def m(name, val):
    assert name.isalpha(), (
        'a LaTeX macro name may contain letters only: %r' % name)
    assert not any(x.startswith('\\newcommand{\\%s}' % name) for x in OUT), name
    OUT.append('\\newcommand{\\%s}{%s}' % (name, val))


def ck(label, cond, detail=''):
    print('  %-70s %s  %s' % (label, 'PASS' if cond else 'FAIL', detail))
    if not cond:
        fail.append(label)


def texval(name):
    """Read a macro out of the published macro layer; last definition wins."""
    pat = re.compile(r'\\(?:provide|renew|new)command\{?\\%s\}?\{([^}]*)\}'
                     % name)
    got = None
    for f in sorted(os.listdir(os.path.join(HERE, 'numbers'))):
        if not (f.startswith('survey_numbers') and f.endswith('.tex')):
            continue
        if f.endswith('_drive%s.tex' % (DRIVE,)) if DRIVE is not None else False:
            continue
        if re.search(r'_drive\d+\.tex$', f):
            continue             # never read a driven product, ours or anyone's
        if f == 'survey_numbers_round%d.tex' % ROUND:
            continue             # never read our own previous output
        for mm in pat.finditer(open(os.path.join(HERE, 'numbers', f),
                                    errors='ignore').read()):
            if mm.group(1).strip():
                got = mm.group(1).strip()
    return got


def prose(fname):
    """One of my section files as the typeset paragraph roughly sees it:
    comments gone, and the bodies of the commands that carry identifiers
    rather than prose gone with them."""
    t = open(os.path.join(HERE, 'sections', fname), errors='ignore').read()
    t = re.sub(r'(?m)^\s*%.*$', '', t)
    t = re.sub(r'(?<!\\)%.*$', '', t, flags=re.M)
    #: ONE SPACE.  Every string test below is a test on the typeset
    #: paragraph, and the source wraps: "the pre-defined\nindependent-"
    #: and "For candidate\nclassification" both read as two words on the
    #: page and as something with a newline in it in the file.  A gate that
    #: searched the raw source would pass P4 and P5 by accident, which is
    #: exactly the class of silent pass this generator exists to prevent.
    return ' '.join(t.split())


def sentences(t):
    """The sentences of a paragraph, split only where a full stop is followed
    by space -- so a decimal point is not a sentence boundary."""
    return [x for x in re.split(r'(?<=[.])\s+', t) if x.strip()]


def stripped(t):
    """`prose` with citations, labels, refs, identifiers and maths removed,
    which is what P6 may legitimately look for digits in."""
    t = re.sub(r'\\(?:cite[a-zA-Z]*|ref|label|input|texttt|url)\s*'
               r'(?:\[[^\]]*\])*\{[^}]*\}', ' ', t)
    t = re.sub(r'\$[^$]*\$', ' ', t)
    #: an ALMA band number is a name, not a measurement: "Band~3" is no
    #: more a typed quantity than "CO(3-2)" is.  Nothing else in these two
    #: files may carry a digit.
    t = re.sub(r'Band~?\d+', ' ', t)
    return t


# ------------------------------------------------------------- the catalogue
CAT = list(csv.DictReader(open(os.path.join(
    HERE, 'per_target_results_v3.99.csv'))))
A = [r for r in CAT if r['search_class'] == 'A']
B = [r for r in CAT if r['search_class'] == 'B']
if DRIVE == 1:
    #: P1 only.  Dropping ALL of class B would also break P2, and a drive
    #: that fires two checks does not demonstrate either of them: one row
    #: is enough to stop the partition closing and leaves every system in
    #: place.
    B = B[1:]


def syst(rows):
    return len({r['system_id'] for r in rows})


SYS_B = syst(B)
SYS_B_BYNAME = len({r['star_name'] for r in B})
if DRIVE == 2:
    SYS_B = SYS_B_BYNAME                    # P2: the star-blind key again

# -------------------------------------------------------- the two bandwidths
UNION_A = float(texval('CvUnionA'))
CONF_A = float(texval('CvConfGHzDay'))
if DRIVE == 3:
    UNION_A = UNION_A * 3.0                 # P3: the word stops being true
RATIO = UNION_A / CONF_A
WORD = {2: 'twice', 3: 'three times', 4: 'four times'}.get(int(round(RATIO)))

# --------------------------------------------- the census date span (P12, P13)
#: `epochfix_v415.json` carries a measured epoch for every block whose
#: measurement set survives; `epochs_v386.json` carries the archive's stamp for
#: every block of the primary census, together with how it was obtained --
#: `block` where the archive indexes the block by its own `asdm_uid`, `ous`
#: where it had to be resolved through the member observing unit, which returns
#: that unit's earliest block and is therefore wrong for most of them.
EPM = {k: v[0] for k, v in json.load(open(os.path.join(
    HERE, 'epochfix_v415.json')))['measured_epochs'].items()}
_E386 = json.load(open(os.path.join(HERE, 'epochs_v386.json')))
EPS, EPSRC = _E386['mjd'], _E386['source']
#: the epoch this paper uses for each block IN SCOPE: measured where measured.
EP = {k: EPM.get(k, v) for k, v in EPS.items()}
#: the blocks for which both exist and disagree by more than a minute.  P13 is
#: vacuous without them, so they are counted rather than assumed.
#: an hour, which is a different observation rather than a different
#: convention for stamping one: the stored stamps differ from the measured
#: epoch by a few seconds to a few minutes for every block, and by more than
#: an hour only where the member-OUS resolution returned another block.
EPTOL = 1 / 24.
EPDIFF = sorted(k for k in EPS if k in EPM and abs(EPM[k] - EPS[k]) > EPTOL)
#: ...and the same count restricted to the stamps the archive DID index by
#: `asdm_uid`, which is the calibration of how far an unmeasurable endpoint
#: can be trusted.  It is not zero: 5 of the 55 are wrong too, two of them by
#: more than 220 days, so `source == 'block'` is reported and never asserted.
EPBLK = sorted(k for k in EPS if k in EPM and EPSRC.get(k) == 'block')
EPBLKBAD = [k for k in EPBLK if abs(EPM[k] - EPS[k]) > EPTOL]
if DRIVE == 16:
    #: P12: the span computed over all but the latest block, which is how a
    #: set comes to be summarised by something that is not its own extent.
    EP.pop(max(EP, key=EP.get))
if DRIVE == 17:
    EP = dict(EPS)                          # P13: the known-bad stamps again


def _date(mjd):
    """An MJD as the Acknowledgements set it: '2013 October~6'."""
    d = datetime.date(1858, 11, 17) + datetime.timedelta(days=float(mjd))
    return '%d %s~%d' % (d.year, d.strftime('%B'), d.day)


EBFIRST, EBLAST = min(EP, key=EP.get), max(EP, key=EP.get)

# ------------------------------------------------- small counts, as words
#: A sentence that begins "2 of the 36 are brighter..." is a sentence no
#: astronomer would write, and the only reason this paper wrote it is that
#: the quantity is a macro and the macro holds a numeral.  So the WORD is
#: generated from the number, the way round 175 generates \BqFactor, and
#: P8 holds the two together.  Typing "two" beside a macro that says 2
#: would be the same defect as typing the 2.
WORDS = {0: 'no', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five',
         6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
RANK_N = int(texval('NUnattrRankFlagged'))
FLAG_N = int(texval('BqFailNCross'))
#: the crossings that fall on transitions of the one species the mask
#: leaves out.  Conclusion 4 opens a clause on this count and needs the
#: word, not the numeral -- and round 986 ALREADY EMITS IT as
#: \SoNCrossWord.  A second name for it here would be this project's
#: commonest defect wearing a new coat, so it is read back and checked
#: rather than re-derived.
#: ★ v4.26 (A3, option (a)): re-pointed from round 330's \MkNSODecide,
#: which is retired with the note category it counted.  `sosight_r25.py`
#: owns these three crossings now.
SO_N = int(texval('SoNCross'))
RANK_W = WORDS.get(RANK_N)
FLAG_W = WORDS.get(FLAG_N)
SO_W = texval('SoNCrossWord')
if DRIVE == 8:
    RANK_W = WORDS[RANK_N + 1]              # P8: the word stops matching
if DRIVE == 14:
    SO_W = WORDS[SO_N + 1]                  # P8: round 986's word disagrees

#: ...and the clause, grammar and all.  See docstring (3).  The number is
#: never set in type here either: the singular branch says "the one", so
#: the clause reads as English for a set of one, of two or of none.
#: The size of the control ring was named inside this clause until the
#: abstract was cut to six quantities.  It is a property of the method, it
#: is stated in S4.1 beside the statistic it belongs to and again in S5.4,
#: and the clause reads as English without it; the wording here is now the
#: one S5.4's own heading uses, so the abstract and that section name one
#: thing one way.
RANK_SINGULAR = r'the one that leads its own control field'
RANK_PLURAL = r'the \PrRankWord{} that lead their own control fields'
RANK_NONE = r'no crossing that leads its own control field'
BRANCH = {0: RANK_NONE}.get(RANK_N,
                            RANK_SINGULAR if RANK_N == 1 else RANK_PLURAL)
if DRIVE == 9:
    #: P8b: emit the clause written for the OTHER set size, which is how
    #: "2 unattributed crossing" and "the one ... their own fields" both
    #: reached a page in this project.
    BRANCH = RANK_PLURAL if BRANCH is RANK_SINGULAR else RANK_SINGULAR
RANK_CLAUSE = BRANCH

# ------------------------------------------------------------- the four files
TEXT = {f: prose(f) for f in MINE}
#: ★ r27 (Ruling 16): P9's section half reads the WHOLE PAPER, not the
#: conclusions.  The invariant is that the crossing total, wherever it is a
#: result, carries the subset from the block failing the quality criterion;
#: which section states it is a matter of placement, and the accounting has
#: left the conclusions for Sec. 2 and Sec. 4.3, where it is derived.
PAPER = {f: prose(f) for f in sorted(os.listdir(os.path.join(HERE, 'sections')))
         if f.endswith('.tex') and f not in MINE}


def perturb(fname, pattern, repl, want=1):
    r"""Apply a drive's perturbation to one of my files AND REQUIRE IT TO
    LAND.  Every one of the prose drives below rewrites a quoted phrase, and
    a quoted phrase is a hostage to the next edit of the sentence: drive 12
    was already rewritten once for exactly this reason, and the other four
    were still literal `str.replace` calls, which return the string
    unchanged and raise nothing when the sentence has moved on.  A drive
    that silently stops perturbing leaves a gate that is never known to
    work, and this generator exists to stop that class of failure in the
    prose rather than create it in its own harness.  `pattern` is a regex;
    the substitution count must be exactly `want`."""
    _D = TEXT if fname in TEXT else PAPER
    new, n = re.subn(pattern, repl.replace('\\', '\\\\'), _D[fname])
    assert n == want, (
        'drive %s made %d of %d substitutions in %s, so it is not driving '
        'its check any more -- the sentence it quotes has been reworded'
        % (DRIVE, n, want, fname))
    _D[fname] = new


if DRIVE == 18:
    #: ★ v4.26, FOR P4's OTHER BRANCH: the quantified exclusion put back into
    #: the abstract WITHOUT the class it excludes and without the disclaimer,
    #: which is the claim both referees objected to and the one the
    #: conditional branch of P4 exists to catch the moment it returns.
    #: ★★ RE-POINTED (v4.26, r26-abs) with drive 4 and for the same reason:
    #: the quoted sentence was withdrawn on measurement.  Keyed on the
    #: single-cell statement that replaced it, which is the one this
    #: perturbation has to sit beside to be the defect.
    #: ★ RE-POINTED (r27-abstract): the single-cell sentence left the
    #: abstract -- the confirmation sentence now says what the criterion can
    #: confirm -- so the claim is put back beside the plain negative result.
    #: ★ RE-POINTED (r28-abstract, v4.29): the negative sentence is now
    #: "No carrier is detected or confirmed."; keyed on the whole sentence.
    perturb('abstract.tex',
            r'No\s+carrier\s+is\s+detected\s+or\s+confirmed[^.]*\.',
            r'None of the \RcNExcl{} returned to its predicted cell, which '
            r'excludes a persistent transmitter. No carrier is detected or '
            r'confirmed: a non-detection, not an exclusion.')
if DRIVE == 4:
    #: P4: the operational clause goes and the generic claim replaces it,
    #: which is the sentence both referees objected to.
    #: ★ RE-POINTED (r19): the old pattern quoted "a carrier HOLDING its
    #: stellar-frame frequency", which is the one description P4 itself now
    #: forbids, so this drive could never fire again -- `perturb` raised
    #: instead of driving.  Filed by `r19-abstract` in
    #: `referee_r19/queue/QUEUE_r19-abstract.md` and applied here because
    #: this round's abstract edit moves the same sentence: a drive is
    #: re-pointed in the edit that moves the sentence it quotes.
    #: ★ RE-POINTED (r20-final, with the abstract rewritten to R1's 200-word
    #: request and R2's 1600-character one): the sentence now gives the
    #: permitted displacement as a RANGE with its median (R2-1e), so a
    #: pattern quoting the single median matched nothing and `perturb()`
    #: raised instead of driving.  Keyed on the operational clause itself.
    #: ★ RE-POINTED (v4.22): the operational statement is now the predicted
    #: stellar-frame cell rather than a velocity tolerance -- P4 accepts
    #: either, and the drive removes whichever one is there together with
    #: the disclaimer, which is the defect: a generic claim in place of an
    #: operational one.
    #: ★ RE-POINTED (v4.23, r22-finish): this round's shortening puts a FULL
    #: STOP between the null statement and the clause saying what it
    #: excludes ("... predicted stellar-frame cell. For \HjNPowerHi{} of
    #: \RcNExcl{} that excludes ..."), and `[^.]*?` cannot cross a full
    #: stop, so the pattern matched nothing and `perturb()` raised instead
    #: of driving.  It spans sentences now and is keyed on the two strings
    #: P4 itself requires -- the operational statement and the disclaimer --
    #: so the pattern can only expire when the check does.
    #: ★★★ RE-POINTED (v4.26), AND THIS TIME THE SENTENCE DID NOT MOVE --
    #: IT LEFT.  The abstract no longer claims an exclusion from
    #: non-recurrence at all: the window-level repeat result and the pair
    #: test are the recurrence result there, and the quantified single-cell
    #: exclusion is made where it is measured.  So the old pattern matched
    #: nothing and `perturb()` raised.  P4 is two-sided now (see the clause),
    #: and the perturbation that reaches the branch in force is the one an
    #: editor would make: put the generic claim back, unqualified, which is
    #: the sentence both referees objected to in the first place.
    #: ★★ RE-POINTED (v4.26, r26-abs): the sentence this quoted is gone.
    #: "Nothing recurs above chance" was withdrawn on measurement, not for
    #: length -- counted over distinct windows the repeat search gives 17 of
    #: 212 against 11.3 expected (P = 0.05), so the absence of an excess is
    #: no longer supported and the paragraph does not claim one.  A drive
    #: keyed on a withdrawn sentence demonstrates nothing, so this one is
    #: keyed on the sentence that replaced it.
    #: ★ RE-POINTED (r27-abstract) with the confirmation sentence.
    #: ★ RE-POINTED (r28-abstract, v4.29): the confirmation limits now open
    #: "Confirmation needs a repeat observation"; the generic claim is put
    #: in front of that sentence.
    #: ★ RE-POINTED (v4.32): "Confirmation needs a same-frequency repeat";
    #: keyed on the two words that open the sentence.
    #: ★ RE-POINTED (v4.34, R1-1/author's abstract order): the confirmation sentence left the abstract (question →
    #: found → excluded/possible); the generic claim is put in front of the coverage sentence that follows the negative.
    #: ★ RE-POINTED (v4.36, R1-abs/R2-5): the coverage sentence became the three-limit confirmation sentence
    #: ("Confirmation is limited by repeat coverage (\ZcNoRepNoSep{} systems lack ..."); the generic claim is put
    #: in front of it, keyed on its opening words.
    perturb('abstract.tex',
            r'Confirmation\s+is\s+limited\s+by',
            r'The repeats exclude a persistent carrier. '
            r'Confirmation is limited by')
if DRIVE == 19:
    #: ★ v4.26 (r26-abs), FOR P9's RELOCATED BRANCH: the disclosure removed
    #: where the total is a result.  This is the deletion a length pass
    #: would make, and it is the defect R1-5 reported in the first place --
    #: the total pooled, with no sign that a quarter of it comes from one
    #: execution block that fails the quality criterion.
    #: Re-pointed with the conclusions rewrite: the pattern quoted a clause
    #: ("which all come from the single execution block ... of Appendix")
    #: that v4.27 had already reworded, so this drive RAISED instead of
    #: driving.  Keyed now on the description alone, which is the thing P9
    #: requires, and not on the words around it.
    #: ★ r27 (Ruling 16): the accounting left the conclusions; the drive
    #: now strips the description from EVERY place that gives the total as
    #: a result (Sec. 2 and Sec. 4.3), because P9 rightly passes while any
    #: one of them still carries it.
    #: ★ GEN (v4.29 fold): the sentences this drive quoted were reworded or removed when ALMA's flags emptied the
    #: flagged subset (05_results' sec:bdblock went), so it raised instead of driving.  Keyed now on the rule P9
    #: applies -- the quality-criterion phrase -- and not on any sentence: every occurrence is stripped from every
    #: file that quotes the total, and P9's subset is forced non-empty (below), so the carrying requirement is live.
    for _fn in sorted(set(TEXT) | set(PAPER)):
        _D = TEXT if _fn in TEXT else PAPER
        _D[_fn] = re.sub(r'fail(?:s|ing) (?:a|the)\s+(?:data-)?quality\s+criterion', 'is elsewhere', _D[_fn])
if DRIVE == 20:
    #: ★ v4.26 (r26-abs), FOR P9's ABSTRACT HALF, WHICH IS NOW AN IMPLICATION
    #: AND NOT A PRESENCE TEST: the total put back into the abstract bare,
    #: without the flagged subset.  That is the one way the abstract can
    #: still get this wrong, and it is what an editor restoring "scale" to
    #: the paragraph would write.
    #: ★ RE-POINTED (r27-abstract): the abstract now QUOTES the total, with
    #: its flagged subset, so appending a second bare total no longer breaks
    #: the implication -- the subset is still there.  The edit that reaches
    #: it is the one a length pass would make: drop the subset.
    # GEN (v4.29 fold): with the flagged subset empty the abstract quotes the total bare by right (the
    # coordinator's T-11), which IS the state this drive plants; P9's subset is forced live for drives 19/20, so
    # the bare total must fire.  The old phrase is stripped only if it is still there.
    _pat20 = (r',\s+\\EvNCrossFlag\{\}\s+in\s+one\s+block\s+failing\s+the\s+'
              r'quality\s+criterion\.')
    if re.search(_pat20, TEXT['abstract.tex']):
        perturb('abstract.tex', _pat20, r'.')
if DRIVE == 5:
    TEXT['01_intro.tex'] += ' We now report the revised search.'
if DRIVE == 6:
    NUMOK = set()                           # P6: the allow-list is the check
if DRIVE == 7:
    #: P7: a bandwidth named and not labelled, which is R2-M6's defect put
    #: back.  The abstract quotes the Class A union again -- Referee 1 asked
    #: for the extent explicitly, in disjoint intervals -- so the drive
    #: strips the label and leaves the figure, which is the defect itself.
    #: ★ RE-POINTED TWICE, AND THE SECOND RE-POINT TURNED IT BACK.  A
    #: shortening took the union bandwidth out of the paragraph, leaving
    #: nothing to strip, so the drive was turned around to PUT an unlabelled
    #: bandwidth in; the author then restored the clause, the figure and its
    #: label are both in the opening sentence again, and the drive that
    #: inserted one would no longer fail P7 at all -- the restored label
    #: satisfies it wherever the inserted figure sits.  So the drive strips
    #: the LABEL and leaves the FIGURE, which is R2-M6's defect itself and
    #: the form this drive had before the clause went missing.
    #: ►► THE LESSON IS THE DRIVE'S, NOT THE CLAUSE'S: a drive keyed on
    #: wording stops demonstrating the moment the wording moves, and
    #: `perturb()` raises rather than passing silently so that it says so.
    #: ★ RE-POINTED (r28-abstract) with P7's restatement: the label is now
    #: the interval count ("in \CovNIslands{} separate intervals"), so the
    #: drive strips that and leaves the figure -- the same defect.
    if 'union bandwidth' in TEXT['abstract.tex']:
        perturb('abstract.tex', r'union bandwidth', r'bandwidth')
    else:
        perturb('abstract.tex',
                r'\s+in\s+\\CovNIslands\{\}\s+(?:separate|disjoint)\s+intervals',
                r'')
if DRIVE == 10:
    #: P4's third clause: the rank clause detached from the statement it is
    #: an appositive of.  ★★★ RE-POINTED (v4.26): the abstract no longer
    #: carries the null statement the old pattern quoted, so `perturb()`
    #: raised instead of driving -- the sixth drive in this file to expire
    #: with the sentence it quoted.  The rank half of P4 is conditional on
    #: the clause being present, so the perturbation that reaches it is to
    #: INSERT the clause loose, beside a statement it is not an appositive
    #: of, which is exactly the defect: the spatial rank reported as a
    #: finding of its own.
    #: ★ RE-POINTED (r28-abstract, v4.29): the negative sentence is now
    #: "No carrier is detected or confirmed."; keyed on the whole sentence.
    perturb('abstract.tex',
            r'No\s+carrier\s+is\s+detected\s+or\s+confirmed[^.]*\.',
            r'No carrier is detected or confirmed, \PrRankClause{} among them.')
if DRIVE == 11:
    #: P9: the crossing total pooled, which is R1-5's objection exactly.
    #: ★ RE-POINTED (r20-final): the abstract now defines a threshold crossing
    #: in a clause (R2-1a), so the two words the old pattern joined are no
    #: longer adjacent.
    #: ★ RE-POINTED (v4.23, r22-finish), AND IT WAS DEAD BEFORE THIS ROUND
    #: TOUCHED IT -- dead on the pushed v4.22 tree, where "Of the
    #: \EvNCrossRaw{} threshold crossings" had already become "Of
    #: \EvNCrossRaw{} crossings".  Nothing in `make_all.sh` or `gate.sh`
    #: runs a drive, so a dead drive costs a build nothing and P9 simply
    #: went undemonstrated for a release.  Keyed on the macro alone.
    #: ★★★ RE-POINTED (v4.26, r26-abs): the abstract no longer quotes the
    #: crossing total at all -- Referee 1 S3 and Referee 2 B1 both remove
    #: the classification accounting -- so the pattern matched nothing and
    #: `perturb()` raised instead of driving.  The pooled macro is the
    #: defect wherever it appears in the front matter, and it is now
    #: inserted where the total IS a result, which is also the file P9's
    #: first branch reads.  Keyed on the item heading, which `censusacct`
    #: A4 requires to exist.
    #: ★ RE-POINTED (r28-text, `disc`): the Conclusions are plain prose now
    #: (Referee 1 sec. F), so the item heading this quoted is gone and
    #: `perturb()` raised instead of driving.  Keyed on the section label,
    #: which cannot move while the section exists; the perturbation is the
    #: same -- the pooled macro stated as a result in the conclusions.
    perturb('07_conclusions.tex',
            r'\\label\{sec:conclusions\}',
            r'\label{sec:conclusions} The search produced \NCross{} '
            r'crossings in all.')
if DRIVE == 12:
    #: P10: the withdrawn population floor put back, which is the sentence
    #: both referees objected to and the one Ruling 1 deleted.  Written as a
    #: pattern because the first version of this drive quoted a sentence
    #: verbatim and stopped firing the moment the sentence was reworded.
    #: ★★★★ RE-POINTED (r20-final), AND IT WAS ALREADY DEAD ON ARRIVAL: the
    #: pattern quoted "the remainder is consistent with chance to the control
    #: positions' accuracy", wording an earlier round had already replaced,
    #: so on the tree this pass inherited `perturb()` RAISED and P10 went
    #: undemonstrated -- the fifth drive in this file to expire against its
    #: own sentence.  Keyed now on the clause P10 requires rather than on the
    #: sentence that carries it.
    #: ★ RE-POINTED (v4.22) with the 200-word rewrite, and keyed on the
    #: CLAUSE P10 requires rather than on the sentence carrying it, which is
    #: what the note above already asked for.
    #: ★ RE-POINTED (v4.23, r22-finish): this round rewrote the sentence to
    #: "The \CeObs{} unattributed are consistent with chance against the
    #: control positions' \CeExp, which does not exclude \CeAddLim{} more",
    #: so the pattern's "crossings against the" and "added events;" were
    #: both gone and `perturb()` raised -- the SIXTH expiry of a drive in
    #: this file against its own sentence.  Anchored now on the three macros
    #: the sentence is built from and on nothing else: the first and last
    #: macro of the span, with the body free.
    perturb('abstract.tex',
            #: ★ RE-POINTED (v4.25).  The chance sentence has not opened
            #: with "The \CeObs{}" since the partition clause was folded
            #: into it, so this pattern matched nothing and P10 -- the
            #: clause that keeps the withdrawn population floor out of the
            #: abstract -- went undemonstrated.  Keyed on the three words
            #: P10 itself requires.
            #: ★★ RE-POINTED AGAIN (v4.26, r26-abs): Referee 1 S2.4 takes
            #: the added-population BOUND out of this paragraph, so the
            #: pattern's closing `\CeAddLim` was gone and `perturb()` raised
            #: -- the seventh expiry of a drive in this file against its own
            #: sentence.  The QUALIFICATION stays, unquantified ("does not
            #: exclude a smaller added population"), because `absreq_r17`'s
            #: B3 requires the chance sentence to say what it does not
            #: exclude and R1's own objection is to the NUMBER being read as
            #: an occurrence rate.  Keyed on the sentence's first and last
            #: words, with the body free, which is what the note above
            #: already asked for.
            #: ★ RE-POINTED (r27-abstract): the sentence now opens on its
            #: count and runs on, after a semicolon, into the second reading
            #: of the field.  Keyed on the count macro and the qualification.
            #: ★ RE-POINTED (r28-abstract, v4.29): "The other \CeObs{} are
            #: consistent with chance, ... a smaller added population."
            #: Keyed on the count macro and the qualification again.
            #: ★ RE-POINTED (v4.30, R2 M3): the qualification is now the
            #: bound itself, "... allows up to \CeAddLim{} further crossings."
            #: ★ RE-POINTED (v4.31): the clause now opens "Given the adopted line mask, the other \CeObs{}".
            #: ★ RE-POINTED (v4.32, round-31 R1-2): the allowance left the
            #: abstract, so the sentence now ends on its probability.
            #: ★ RE-POINTED (v4.34): the expectation moved inside the parenthesis, "(\CeExp{} expected from control
            #: positions, $P=\CeProbNull$)."; keyed on the count macro and the closing probability.
            r'[Tt]he\s+other\s+\\CeObs\{\}[\s\S]*?\$P=\\CeProbNull\$\)\.',
            r'Their number is no more numerous than chance predicts, a '
            r'comparison that could not see a population below about '
            r'\StFloor{} events.')
if DRIVE == 13:
    #: P11: the proposal-code list back in the Acknowledgements.
    #: ★ re-pointed with P11 itself: the sentence this drive used to quote
    #: ("are recorded block by block in the data release") no longer exists,
    #: and `perturb` would have raised rather than fired -- which is the
    #: right failure, but it is still a drive that no longer drives.
    #: ★ RE-POINTED (v4.23, r22-finish): also dead on the pushed v4.22 tree
    #: -- the clause after the pointer is now "each cited as
    #: \texttt{ADS/JAO.ALMA\#}" and "whose principal" has gone.  Keyed on the
    #: pointer P11 itself requires, which is the one string that cannot move
    #: without the check moving.
    perturb('08_backmatter.tex',
            r'listed in Table~\\ref\{tab:projcodes\}',
            r'listed here: \input{tab_projcodes_v400}')

ABS = TEXT['abstract.tex']
ACK = TEXT['08_backmatter.tex']

# ------------------------------------------------------------------ P1 .. P7
ck('P1 the two search classes partition the released catalogue',
   len(A) + len(B) == len(CAT) == int(texval('NWindows'))
   and len(A) == int(texval('NWinA')) and len(B) == int(texval('NWinB')),
   '%d A + %d B = %d' % (len(A), len(B), len(CAT)))

ck('P2 the system counts are keyed on system_id and nest in \\NSystems',
   syst(A) == int(texval('NSysClassA'))
   and SYS_B == syst(B)
   and syst(CAT) == int(texval('NSystems'))
   and int(texval('NSysClassA')) < SYS_B < syst(CAT),
   'A %d, B %d (by name %d), all %d'
   % (syst(A), SYS_B, SYS_B_BYNAME, syst(CAT)))

#: P3.  The pinned answer is GONE.  `WORD == 'twice'` was a typed number in a
#: gate: the confirmable union is measured and moves, and when it moves the
#: generated word is supposed to follow it -- a check that demanded one
#: particular word would have failed the build for the paper being right.
#: What is invariant is the inequality: a repeat can only exist where the
#: search went, so the confirmable union cannot exceed the searched one.
ck('P3 \\PrConfFactor is the English of \\CvUnionA/\\CvConfGHzDay and the '
   'confirmable union does not exceed the searched one',
   WORD is not None and 1.0 < RATIO < 4.5 and CONF_A < UNION_A,
   '%.3f/%.3f = %.2f -> %r' % (UNION_A, CONF_A, RATIO, WORD))

#: P4.  Three clauses, and the third is the one that keeps the rank in its
#: place: `\PrRankClause` may appear only inside the sentence that says
#: nothing returned, never as a finding of its own.
#: ★ THE OPERATIONAL CLAUSE IS NARROWER THAN IT WAS, AND THE GATE HAD TO
#: FOLLOW IT.  "inside the window searched" named the wrong interval: the
#: recurrence test reads ONE CELL at the frequency the first epoch predicts,
#: so what it permits is half a channel, not a window, and a reader was
#: entitled to think the whole window had been re-examined.  The abstract now
#: states the permitted stellar-frame displacement as a velocity, which is
#: both narrower and checkable, and the macro carrying it is required here so
#: that deleting the width leaves the claim unqualified and fails.
#: ★★★★ AND IT HAD TO FOLLOW IT A SECOND TIME, FOR THE OPPOSITE REASON:
#: THIS CLAUSE WAS PINNING THE ONE DESCRIPTION THE DATA RULE OUT.  The
#: pinned string was "holding its stellar-frame frequency to within", i.e. a
#: carrier that STAYS at one stellar-frame frequency -- and the fitted drifts
#: of the tested crossings (0.5 to 3.6 m s^-2) carry a carrier out of the
#: predicted cell in \ZtSxLeaveSec = 77 s.  The recurrence test reads the
#: crossing's own stellar-frame frequency RE-REGISTERED at the repeat epoch,
#: so what it excludes is a RETURN to that frequency and never a stability.
#: The gate was therefore enforcing the defect -- a prose gate pinned to a
#: sentence a later measurement falsified -- which is the species this
#: project found last round.  Only the verb moves: the permitted
#: displacement (\RqDvMed) and the radiating-through-both-epochs clause are
#: still required, so the property the check exists for is unchanged and
#: deleting the width still leaves the claim unqualified and still fails.
#: ★★★★ v4.22: `\RqDvMed` AND THE WIDTH ARE NO LONGER REQUIRED, AND THE
#: REASON IS THE SAME SPECIES AGAIN.  The operational statement the abstract
#: owes a reader is WHAT CLASS OF TRANSMITTER non-recurrence excludes -- one
#: that comes back to the cell its own discovery predicts, in the star's
#: frame, and radiates through both observations.  Naming the permitted
#: displacement in kilometres per second is one way of saying that and
#: naming the predicted cell is another, and this gate required the first
#: one by its exact words.  A gate that requires one wording of a statement
#: refuses every other wording of the same statement, which is how a check
#: becomes a defence of a sentence rather than of a property.  Either form
#: now satisfies it; the disclaimer and the both-observations clause are
#: still required unconditionally, so dropping the qualification still
#: fails.
_P4OPALT = (('stellar-frame frequency returns to within', r'\RqDvMed'),
            ('predicted stellar-frame cell',))
_P4OP = ('both observations',)
#: the SENTENCE the rank clause sits in, not a window of characters around
#: it: a window ending at the clause happily spans a full stop, so the first
#: version of this check passed its own drive.
_P4sent = [s for s in ABS.split('. ') if r'\PrRankClause' in s]
#: ★ AND THE THIRD CLAUSE HAD TO BE TIGHTENED, BECAUSE ITS OWN DRIVE STOPPED
#: FIRING.  It used to accept any sentence holding the rank clause and any of
#: the words "returned", "recur" or "present again" -- and the result sentence
#: now ALSO says that the line-attributed crossings DO recur, which is the
#: positive control.  So the loose version was satisfied by the half of the
#: sentence about the lines: drive 10 could detach the rank clause from the
#: null statement, leave it beside "do recur, as expected", and pass.  The
#: clause must sit in a sentence that states the NEGATIVE result about the
#: UNATTRIBUTED set, which is the only statement it is an appositive of.
#: ★ AND A FOURTH TIME, FOR THE DEFECT IN THE SENTENCE ITSELF: the null
#: statement was made over the whole unattributed set, one of which has no
#: repeat reading at all, so "none returned" was unsupported for it.  The
#: population the sentence may speak for is the one that was read, and the
#: gate now requires it to be named there -- drop the restriction and this
#: fires.
#: ★ AND A FIFTH TIME, v4.23: the shortening drops the words "unattributed
#: crossings" and leaves the macro naming the population, which is the
#: restriction this check exists to require -- so the noun phrase is optional
#: here and the macro is not.  Written this way the check cannot fail on an
#: abstract that satisfies it in fewer words, which is the trap the note
#: above describes from the other side.
_P4NULL = re.compile(r'[Nn]one of the \\RcNExclPoss\{\} '
                     r'(?:unattributed crossings )?with a repeat reading\s+'
                     r'(?:recurred|returned|was found again)')
#: ★ AND THE RANK HALF IS TWO-SIDED NOW, for the reason P7 already is: the
#: abstract may legitimately not mention the rank at all, and an abstract
#: that does not mention it cannot subordinate it.  What must never happen
#: is the clause appearing loose -- detached from the statement it is an
#: appositive of -- so the requirement is conditional on its presence and
#: the absent case is reported rather than passed over.
_P4sub = (not _P4sent) or (len(_P4sent) == 1
                           and _P4NULL.search(_P4sent[0]) is not None)
_P4opok = any(all(w in ABS for w in alt) for alt in _P4OPALT)
#: ★★★★ v4.26: P4 IS TWO-SIDED, FOR THE REASON P7 AND THIS CLAUSE'S OWN RANK
#: HALF ALREADY ARE.  It required the abstract to contain the operational
#: statement, the both-observations condition and the disclaimer -- that is,
#: it required the abstract to GO ON MAKING an exclusion claim from
#: non-recurrence.  This round's recurrence reframing withdraws that claim
#: from the abstract: the single-cell test assumes a carrier stationary in
#: the star's frame, every unattributed crossing has a fitted drift that
#: rules that model out, and the recurrence result the abstract reports is
#: now the window-level repeat search and the pair test, neither of which
#: excludes anything.  A gate written as a presence test would have failed
#: the build for the paper making a WEAKER claim, which is the shape of
#: defect this file has already corrected twice -- the pinned "holding its
#: stellar-frame frequency", and P7's bandwidth label.
#: ★★ What P4 protects is a property and not a sentence: THE ABSTRACT MAY NOT
#: SAY THAT NON-RECURRENCE EXCLUDES A TRANSMITTER WITHOUT SAYING WHICH ONE.
#: So where an exclusion claim is present every part of the qualification is
#: required exactly as before; where none is present nothing is overclaimed,
#: and what is forbidden instead is the loose form -- a sentence that speaks
#: of repeats or persistence and of excluding in one breath, or the word
#: `persistent' anywhere outside the full disclaimer.  Both branches are
#: driven: drive 18 puts the claim back without its qualification, drive 4
#: puts the generic claim back as prose, and drive 10 detaches the rank
#: clause from a statement it is not an appositive of.
#: ★★ THE TRIGGER IS AN EXCLUSION CLAIM AND NOT A MENTION OF RETURNING, and
#: the first version of it had that wrong.  It fired on `returned to', which
#: made a sentence DESCRIBING what a repeat can test -- that it assumes a
#: carrier which does not accelerate, the limitation this round's reports ask
#: to be stated -- demand the full exclusion disclaimer, i.e. the gate would
#: have forced an exclusion claim back into a paragraph that makes none.  A
#: trigger must be the claim, so it is: either one of the counts that only an
#: exclusion is quoted with, or a sentence that says `excludes' and speaks of
#: repeats, recurrence, returning or persistence in the same breath.
_P4LOOSE = [t for t in sentences(ABS)
            if re.search(r'exclud', t)
            and re.search(r'recur|repeat|return|persist', t)]
_P4CLAIM = (any(m in ABS for m in (r'\RcNExcl', r'\HjNPowerHi',
                                   r'\HjNPowerLo'))
            or bool(_P4LOOSE))
if _P4CLAIM:
    _P4ok = (all(w in ABS for w in _P4OP) and _P4opok
             and 'not a persistent transmitter of any kind' in ABS
             and ABS.count('persistent') == 1
             and _P4sub)
else:
    _P4ok = (not _P4LOOSE and 'persistent' not in ABS and _P4sub)
ck('P4 the abstract says what non-recurrence excludes WHERE IT CLAIMS AN '
   'EXCLUSION, claims no generic transmitter where it does not, and keeps '
   'the rank subordinate wherever the clause appears',
   _P4ok,
   'exclusion claim %s; operational %s; persistent x%d; loose %s; '
   'rank clause %s'
   % ('present' if _P4CLAIM else 'absent, the qualification carried where '
      'the exclusion is measured',
      'present' if _P4opok else 'absent',
      ABS.count('persistent'),
      _P4LOOSE or 'none',
      'absent' if not _P4sent else
      ('subordinate' if _P4sub else 'LOOSE')))

#: P5's sweep, with the mandated declaration's own span carved out of it.
#: The zone is computed on the same lower-cased string the tokens are sought
#: in, so the offsets cannot drift between the two.
_zones = {f: genai_zones(TEXT[f]) for f in MINE}
_ndecl = sum(len(z) for z in _zones.values())


def _outside_decl(f, tok):
    """True if `tok` occurs in `f` anywhere OUTSIDE the declaration."""
    low, zs = TEXT[f].lower(), _zones[f]
    i = low.find(tok)
    while i != -1:
        if not any(a <= i < b for a, b in zs):
            return True
        i = low.find(tok, i + 1)
    return False


_voice = sorted({(f, b) for f in MINE for b in BADVOICE
                 if _outside_decl(f, b)})
_cand = sorted({(f, TEXT[f].lower().count('candidate'))
                for f in MINE
                if TEXT[f].lower().count('candidate')
                != TEXT[f].lower().count(CANDOK)})
ck('P5 no version, revision, referee or stray "candidate" in the front '
   'matter, outside the mandated generative-AI declaration',
   not _voice and not _cand, '%s %s (declaration zone%s: %s)'
   % (_voice or '-', _cand or '-', '' if _ndecl == 1 else 's',
      ', '.join('%s %d:%d' % (f, a, b)
                for f in MINE for a, b in _zones[f]) or 'none'))

#: ★★ P5b CLOSES THE ALLOW-ZONE.  See the note beside DECL_OPEN: an
#: allowance whose subject may be absent is a hole, so the declaration the
#: journal mandates must be present exactly once.  Driven both ways --
#: removing the heading and duplicating it each fail this clause alone.
ck('P5b the generative-AI declaration OJA mandates is present exactly once, '
   'so the allow-zone above cannot be what makes P5 pass',
   _ndecl == 1,
   '%d declaration(s) matching %r' % (_ndecl, DECL_OPEN.pattern))

_digits = []
for f in NUMSCOPE:
    for d in re.findall(r'\d+(?:\.\d+)?', stripped(TEXT[f])):
        if d not in NUMOK:
            _digits.append((f, d))
ck('P6 no typed number in the abstract or the introduction',
   not _digits, '%s (allowed %s)'
   % (sorted(set(_digits)) or 'none', sorted(NUMOK) or 'nothing'))

#: P7 IS NOW TWO-SIDED.  It used to require the string, which made it a check
#: on a sentence rather than on the defect: the defect (R2-M6) was that a
#: bandwidth was named without saying it was a union of disconnected
#: intervals, and the abstract may legitimately quote no bandwidth at all --
#: as it now does, having given the confirmation scope in systems instead.
#: So: if a bandwidth is named here, by macro or by word, it is labelled a
#: union bandwidth; if none is named, nothing is claimed.  Both branches are
#: reported, and drive 7 reaches the failing one.
_BWMAC = ('CvUnionA', 'CvUnionB', 'UnionGHz', 'CvConfGHzDay', 'SysUnionAMed')
_bw = [n for n in _BWMAC if '\\%s' % n in ABS] + (
    ['the word'] if 'bandwidth' in ABS else [])
#: ★ RESTATED TO THE INVARIANT (r28-abstract, v4.29).  P7 required the two
#: words "union bandwidth", and the second report of round 28 names exactly
#: that phrase as a term the abstract uses without defining.  What R2-M6
#: asked for is that the figure not be read as one contiguous band: it is the
#: measure of a union of disjoint intervals.  A sentence that gives the
#: figure WITH the number of separate intervals it is made of says that in
#: plain words.  So the label is either the defined term or the interval
#: count, in the sentence that quotes the figure, said to be separate (or
#: disjoint) intervals.  Drive 7 strips whichever is there.
_P7IV = re.compile(r'\\CovNIslands\{\}\s+(?:separate|disjoint)\s+intervals')
_bwsent = [s for s in sentences(ABS)
           if any('\\%s' % n in s for n in _BWMAC) or 'bandwidth' in s]
_P7lab = ('union bandwidth' in ABS
          or (bool(_bwsent) and all(_P7IV.search(s) for s in _bwsent)))
ck('P7 a bandwidth named in the abstract is labelled a union bandwidth, or '
   'given with the number of separate intervals it is the union of',
   (not _bw) or _P7lab,
   'named by %s; labelled %s' % (_bw or 'nothing',
                                 'union bandwidth' if 'union bandwidth' in ABS
                                 else ('by its separate intervals' if _P7lab
                                       else False)))

ck('P8 the spelled-out counts are the English of the macros they stand for',
   RANK_W == WORDS.get(RANK_N) and FLAG_W == WORDS.get(FLAG_N)
   and SO_W == WORDS.get(SO_N)
   and None not in (RANK_W, FLAG_W, SO_W)
   and not any(x.startswith('\\newcommand{\\PrSOWord}') for x in OUT)
   and FLAG_N == int(texval('EvNCrossFlag')),
   '%s=%r %s=%r %s=%r (EvNCrossFlag %s)'
   % (RANK_N, RANK_W, FLAG_N, FLAG_W, SO_N, SO_W, texval('EvNCrossFlag')))

#: P8c.  THE DEFECT THIS CLAUSE EXISTS FOR REACHED A PAGE IN THIS ROUND,
#: TWICE, AND THE CHECK FOUND THE SECOND ONE.  Conclusion 4 opened a
#: sentence with \MkNSODecideWord and the page read "... and 34 do not.
#: three of the unattributed coincide with sulphur monoxide"; the abstract
#: then did the same with \PrFlagXrossWord.  No gate here could see either:
#: the value is right, the macro is right, the sentence parses, and only the
#: capital is missing.  A macro whose value is English is lower case by
#: construction -- it is written to sit mid-sentence -- so the rule is that
#: it may never be the first token of one.  The check is made over EVERY
#: macro these four files cite, with its value read out of the macro layer,
#: so it covers the word macros other generators own as well as mine and
#: covers a new one the moment a sentence cites it.
#: `texval` deliberately never reads this generator's own round file, so
#: the four macros it emits are invisible to it -- and three of them ARE the
#: lower-case words this check is about.  The first version of the check
#: looked only at those four; the second looked only at the macro layer and
#: so covered \MkNSODecideWord and lost all four of mine.  Both halves are
#: needed, and the in-memory value is the authority for anything emitted in
#: this run.
_OWNVALS = {'PrConfFactor': WORD, 'PrRankWord': RANK_W,
            'PrFlagXrossWord': FLAG_W, 'PrRankClause': RANK_CLAUSE,
            'PrSysClassB': '%d' % SYS_B}
_CITED = sorted({mm for f in MINE
                 for mm in re.findall(r'\\([A-Za-z]+)', TEXT[f])})
_LOWER = []
for _nm in _CITED:
    _v = _OWNVALS.get(_nm) or texval(_nm)
    if _v and _v[:1].isalpha() and _v[:1].islower():
        _LOWER.append(_nm)
#: and the coverage is asserted, because losing it is silent: every macro of
#: mine that IS a lower-case word and IS cited in these files must be in the
#: list the check searches for.  A macro a drive has deliberately made
#: unresolvable is exempt -- P3 and P8 are the checks for that -- and
#: \PrSysClassB is a count, not a word.
_OWNWORDS = {k for k, v in _OWNVALS.items()
             if v and v[:1].isalpha() and v[:1].islower()}
assert (_OWNWORDS & set(_CITED)) <= set(_LOWER), (
    'P8c lost sight of this generator\'s own word macros: %s'
    % sorted((_OWNWORDS & set(_CITED)) - set(_LOWER)))
_SENTSTART = re.compile(
    r'(?:(?<=[.!?])\s+|\A)\\(?:%s)\b' % '|'.join(_LOWER or ['never']))


def _sentence_initial():
    return sorted({(f, _SENTSTART.search(TEXT[f]).group(0).strip())
                   for f in MINE if _SENTSTART.search(TEXT[f])})


_opens = _sentence_initial()
if DRIVE == 15:
    #: the exact sentence that reached the page, put back.  A plain string
    #: swap, not a regex: `\MkNSODecideWord` begins `\M`, and `re` reads a
    #: backslash-letter it does not know as a bad escape and raises instead
    #: of driving -- which is how the first version of this drive failed.
    #: ...and it reached a page a THIRD time, in this round, in the rewritten
    #: conclusion 4, where this check caught it again before any reader did.
    #: The drive is the sentence as it was written, not as it was fixed.
    #: ★ RE-POINTED (v4.23, r22-finish), AND IT HAD BEEN DEAD SINCE THE
    #: SENTENCE CHANGED FILE: the species judgement now reads "Of those
    #: coincidences, \MkNSODecideWord{} are with ..." and lives in
    #: `05_results.tex`, which is OUTSIDE P8c's four front-matter files, so
    #: the assertion above raised on the pushed v4.22 tree and P8c went
    #: undemonstrated there too.  ★ A drive must perturb a file ITS OWN CHECK
    #: READS: re-pointing it at the sentence's new home would have been a
    #: drive that fires a check which never looks there.  Re-pointed instead
    #: at the one lower-case generated word the abstract cites, which is
    #: inside the scope, and the perturbation is the same defect -- the word
    #: made sentence-initial, where its lower case typesets as a
    #: misspelling.  "failing" is kept so that P9's clause still matches and
    #: this drive fires P8c alone.
    #: ★★★ RE-POINTED (v4.26) AND KEYED ON THE MACRO ALONE.  It quoted the
    #: two words on either side of the macro, and the abstract's rewrite
    #: moved them, so the assertion fired instead of the drive -- a drive
    #: pinned to a form of words expires with that form, for the eighth time
    #: in this file's history.  What this drive must do is make a lower-case
    #: generated word the first token of a sentence; where the macro sits in
    #: the paragraph is no part of that, so the perturbation is computed from
    #: the macro's own position and cannot expire while the macro is cited.
    #: The words `failing a quality criterion' are left intact so that P9's
    #: clause still matches and this drive fires P8c alone.
    #: ★★★ RE-POINTED (v4.26, r26-abs) AND IT CHANGED FILE, WHICH IS THE
    #: SECOND TIME.  The abstract cites no lower-case generated word at all
    #: now: the three that remain in the front matter (the Class B flagged
    #: count, the archival-tail count and the atmospheric one) are all in
    #: Sec. 6, because the classification accounting left the abstract on
    #: Referee 1 S3 and Referee 2 B1.  The assertion below fired instead of
    #: the drive, which is the right failure and still a drive that does not
    #: drive.  Re-pointed at the same macro in the file that still cites it
    #: -- inside P8c's four front-matter files, which is the condition the
    #: note of v4.23 sets -- and the perturbation is unchanged: the word
    #: made sentence-initial, where its lower case typesets as a
    #: misspelling.
    #: ★ RE-POINTED (r28-text, `disc`), AND IT HAD BEEN RAISING SINCE v4.28:
    #: the conclusions stopped citing \PrFlagXrossWord when the census
    #: accounting left them, so the assertion below fired instead of the
    #: drive and the gate (which only asks for a non-zero exit) could not tell
    #: the difference.  Now COMPUTED: the first lower-case generated word the
    #: conclusions cite, from P8c's own list, so it cannot expire while the
    #: conclusions cite any such word (wordcase's W1-historic is keyed the
    #: same way).
    #: ★ v4.31: the conclusions cite no lower-case generated word any more; the drive takes the first of
    #: P8c's own files that does (conclusions first), so it cannot expire while any of them cites one.
    _f15, _mac = next(((_ff, '\\' + _n) for _ff in ['07_conclusions.tex'] + sorted(MINE)
                       for _n in _LOWER if re.search(r'\\%s(?![A-Za-z])' % _n, TEXT[_ff])),
                      ('07_conclusions.tex', ''))
    if not _mac:
        #: none of P8c's files cites a lower-case generated word (v4.31): the drive puts one in -- a word macro
        #: of the layer, made sentence-initial in the conclusions -- and the check must see it.
        _nw = 'OmNFlagWord'
        assert (texval(_nw) or '')[:1].islower(), _nw
        _LOWER.append(_nw)
        _SENTSTART = re.compile(r'(?:(?<=[.!?])\s+|\A)\\(?:%s)\b' % '|'.join(_LOWER))
        _mac = '\\' + _nw
        _cut = TEXT[_f15].find('\\label{sec:conclusions}')
        _cut = TEXT[_f15].find('\n', _cut) + 1
        TEXT[_f15] = TEXT[_f15][:_cut] + 'Done. ' + _mac + '{} were left out. ' + TEXT[_f15][_cut:]
    _i = TEXT[_f15].find(_mac) if _mac else -1
    assert _i > 0, ('drive 15 is not driving: %s does not cite %s'
                    % (_f15, _mac))
    TEXT[_f15] = (TEXT[_f15][:_i].rstrip(' -,;:')
                  + '. ' + TEXT[_f15][_i:])
    _opens = _sentence_initial()
ck('P8c no generated English word opens a sentence, where its lower case '
   'would be typeset as a misspelling',
   not _opens,
   '%d of the %d macros cited here expand to lower-case English; '
   'sentence-initial %s' % (len(_LOWER), len(_CITED), _opens or 'none'))

ck('P8b \\PrRankClause is written for the size of the set it describes',
   (RANK_CLAUSE is RANK_SINGULAR) == (RANK_N == 1)
   and (RANK_CLAUSE is RANK_NONE) == (RANK_N == 0)
   and ('their own control fields' in RANK_CLAUSE) == (RANK_N > 1),
   '%d -> %s' % (RANK_N, 'singular' if RANK_CLAUSE is RANK_SINGULAR
                 else 'none' if RANK_CLAUSE is RANK_NONE else 'plural'))

#: P9.  The pooled total is the defect R1-5 names, so it is banned from all
#: four files and not only from the abstract: the conclusions pooled it too.
_pooled = sorted(f for f in MINE if r'\NCross' in TEXT[f])
#: ★★★★ v4.26 (r26-abs): P9 WAS A PRESENCE TEST ON THE ABSTRACT AND WOULD
#: HAVE FAILED THE BUILD FOR THE PAPER DOING WHAT BOTH REPORTS INSTRUCT.  It
#: required `\EvNCrossRaw` to be IN the abstract with the flagged subset
#: beside it; Referee 1's abstract instruction drops the crossing
#: classification accounting and Referee 2's B1 names the same material
#: "quality bookkeeping" and forbids it there.  So the requirement would have
#: forced the abstract to keep the very sentence the reports delete -- the
#: same shape of defect as the pinned "holding its stellar-frame frequency"
#: two clauses up, and as P7's bandwidth label.
#: ►► WHAT P9 PROTECTS IS A PROPERTY: THE TOTAL IS NEVER QUOTED AS A FINDING
#: WITHOUT THE SUBSET THAT ARISES IN THE BLOCK FAILING THE QUALITY CRITERION.
#: That property moved file, it was not dropped.  Sec. 6 item 3 states the
#: total, the Class B subset, the single execution block and the criterion in
#: one sentence (which `censusacct_r17`'s A4 independently requires of that
#: file), so the clause now READS Sec. 6 -- and the abstract half is kept as
#: an implication, two-sided: an abstract that does not quote the total
#: claims nothing, and one that quotes it must carry the subset with it.
#: ►► THE PHRASE IS MATCHED IN BOTH ITS FORMS.  Sec. 6 says "fails the
#: data-quality criterion" where the abstract said "failing a quality
#: criterion", and a clause that accepted only the second would have been
#: testing a hyphen.  Three branches, three drives: 11 (the pooled macro,
#: now inserted in Sec. 6), 19 (the disclosure removed where the total is a
#: result) and 20 (the total put back into the abstract bare).
_QUALPHRASE = r'fail(?:s|ing) (?:a|the) (?:data-)?quality criterion'
_ALL = dict(PAPER, **{f: TEXT[f] for f in MINE if f != 'abstract.tex'})
#: the data-availability statement names the deposited ledger's row count,
#: which is a description of a file and not a finding, so it is not a site
#: ★ r28 (Ruling R4): the census total \CsNCross is a crossing total too
#: (it holds the failing block's four), so it obeys the same rule, and the
#: failing block's own count \BqFailNCross is a statement of the subset.
_P9TOT = (r'\EvNCrossRaw', r'\CsNCross{}')
_p9files = sorted(f for f, _t in _ALL.items()
                  if any(x in _t for x in _P9TOT)
                  and f != '08_backmatter.tex')
_p9sec = bool(_p9files) and all(
    any(m in _ALL[f] for m in (r'\PrFlagXrossWord', r'\EvNCrossFlag',
                               r'\BqFailNCross',
                               r'\LdgNCrossB')) for f in _p9files) and any(
    re.search(_QUALPHRASE, _ALL[f]) is not None for f in _p9files)
_p9abs = (not any(x in ABS for x in _P9TOT)
          or ((r'\PrFlagXrossWord' in ABS or r'\EvNCrossFlag' in ABS)
              and re.search(_QUALPHRASE, ABS) is not None))
ck('P9 the crossing total always carries the flagged subset where it is '
   'given as a finding -- Sec. 6, with the block and the criterion named -- '
   'the abstract never quotes the total without it, and the pooled macro '
   'appears nowhere in the front matter',
   # GEN (v4.29 fold, E3): the flagged subset is the census's crossings in the block that fails the quality
   # criterion; ALMA's flags take all four (BD+05 1668 X28a8) below the trigger, so it is EMPTY and there is no
   # subset for the total to carry -- the text owner removed the subsection that named it.  The carrying
   # requirement holds while the subset is non-empty; the pooled-macro ban holds always (NEW drive 31).
   not (_pooled or (['drive'] if DRIVE == 31 else [])) and ((_p9sec and _p9abs)
                                                             or (int(texval('EvNCrossFlag') or 0) == 0 and DRIVE not in (19, 20))),
   'pooled in %s; flagged subset %s; Sec. 6 %s; abstract %s'
   % (_pooled or 'nothing', texval('EvNCrossFlag'), _p9sec,
      'does not quote the total' if r'\EvNCrossRaw' not in ABS
      else ('quotes it with the subset' if _p9abs else 'QUOTES IT BARE')))

#: P10.  THIS CHECK HAS BEEN REVERSED, and the reason is worth recording.
#: It used to REQUIRE the abstract to name the size of population the chance
#: comparison could not have registered, on the ground that "no more
#: numerous than chance predicts" reads as a stronger statement than it is.
#: The qualification it required was `about \StFloor{} events`, derived from
#: the Poisson scatter of the expectation -- and the expectation is not a
#: Poisson one.  It is measured from the control positions, whose standing
#: in for the star is established to a few tens of per cent, so the honest
#: interval is several times the Poisson width and the floor was the
#: flattering figure.  The expectation is now measured with that interval
#: and the floor is withdrawn, so the abstract must state the comparison as
#: a CONSISTENCY, with the accuracy of the control positions as its limit,
#: and must not reintroduce a floor, a Poisson scatter or any second
#: construction of the same comparison.  The macros of the withdrawn
#: derivation are named here so that citing one of them again fails here
#: rather than on the page.
_WITHDRAWN = (r'\StFloor', r'\StPois', r'\StExpChance')
_revived = [x for x in _WITHDRAWN if x in ABS]
ck('P10 the chance comparison is stated as a consistency, bounded by the '
   'accuracy of the control positions, with no population floor',
   'consistent with chance' in ABS
   and 'control positions' in ABS
   and not _revived
   and not re.search(r'could not (?:see|have seen|register)', ABS)
   and 'Poisson' not in ABS,
   'withdrawn macros %s' % (_revived or 'absent'))

#: P11.  The list is gone from the front matter; what must survive is a
#: POINTER, because ALMA's policy is about traceability and not about
#: typography.
#: ★★ v4.16, RE-POINTED, AND THE REASON IS THAT THIS CHECK WAS ENFORCING A
#: CLAIM THE PAPER NO LONGER MAKES.  It required the literal string "data
#: release" in the Acknowledgements.  Glenn's instruction removed the deposit
#: from the paper altogether, so the pointer it demanded pointed at nothing
#: that exists, and the codes -- which the policy requires to be traceable
#: FROM THE PUBLICATION -- were left nowhere at all.  They are now an
#: appendix table (tab:projcodes), which satisfies the policy without putting
#: \NProjCodes of them back into the front matter, and this clause asserts
#: that: the list is not set in the Acknowledgements, the count is, and the
#: Acknowledgements say where the codes are.  Same defect family as
#: `v352_calc.py`, which demanded the paper print a filename that resolved to
#: nothing -- a check that enforces the defect rather than one that cannot
#: fail.
_P11PTR = r'\ref{tab:projcodes}'
ck('P11 the Acknowledgements give the proposal-code count and point at the '
   'appendix table instead of listing the codes',
   'tab_projcodes' not in ACK
   and r'\NProjCodes' in ACK
   and _P11PTR in ACK,
   'list %s; count %s; pointer %s'
   % ('present' if 'tab_projcodes' in ACK else 'gone',
      'present' if r'\NProjCodes' in ACK else 'MISSING',
      'present' if _P11PTR in ACK else 'MISSING'))

#: P12 and P13.  The span is a statement about a set of 404 blocks, and the
#: two sets it must cover are read independently of the dict it is built from.
_allep = [EPS[k] for k in EPS] + [EPM[k] for k in EPM if k in EPS]
_span = (EP[EBFIRST], EP[EBLAST])
# RESTATED r37 (D8): the span is printed to the DAY and the measured epochs are now
# first-integration times (a stored start stamp can precede them by minutes on the
# same UT day), so coverage is tested on UT days (integer MJD).
_covers = all(int(_span[0]) <= int(v) <= int(_span[1]) for v in _allep)
#: the provenance of the two endpoints is REPORTED and not asserted.  A stamp
#: the archive indexed by `asdm_uid` is the best available evidence for a
#: block whose measurement set is gone, and it is right 51 times in 55 where
#: it can be checked -- which is a calibration, not a guarantee, and an
#: assertion that pretended otherwise would be an assertion about nothing.
ck('P12 the date span covers every epoch held for a block in scope, over '
   'exactly the blocks the paper says it searched',
   _covers and len(EP) == int(texval('NEB')),
   '%s to %s over %d blocks; endpoints %s; stamps indexed by asdm_uid agree '
   'with the delivered data for %d of %d checkable'
   % (_date(_span[0]), _date(_span[1]), len(EP),
      {k: ('measured' if k in EPM else EPSRC.get(k))
       for k in (EBFIRST, EBLAST)},
      len(EPBLK) - len(EPBLKBAD), len(EPBLK)))

ck('P13 the span is built from the measured epoch wherever one exists, not '
   'from the stored stamp, and the two disagree often enough for that to '
   'matter',
   all(abs(EP[k] - EPM[k]) < 1e-9 for k in EPM if k in EP) and len(EPDIFF) > 0,
   '%d measured, %d of them in scope, %d disagreeing with the stamp'
   % (len(EPM), len([k for k in EPM if k in EPS]), len(EPDIFF)))

# -------------------------------------------------------------------- output
m('PrSysClassB', '%d' % SYS_B)
m('PrEbDateFirst', _date(_span[0]))
m('PrEbDateLast', _date(_span[1]))
#: SYS_B_BYNAME is deliberately NOT published.  It is the wrong answer, it
#: exists to drive P2, and an emitted macro that no sentence references is
#: exactly what `retire_macros.py` deletes -- which is how a typed 403 once
#: survived in this build with no gate able to see it.
m('PrConfFactor', WORD or 'UNRESOLVED')
m('PrRankWord', RANK_W or 'UNRESOLVED')
m('PrFlagXrossWord', FLAG_W or 'UNRESOLVED')
m('PrRankClause', RANK_CLAUSE)

HDR = ['%% GENERATED by prose_v412.py -- do not hand-edit.',
       '%% round ' + str(ROUND) + ': the Class B system count, the word for '
       'the ratio of the',
       '%% searched union bandwidth to the confirmable one, the clause the '
       'abstract uses',
       '%% for the crossings that lead their own control fields, and the '
       'epochs of the',
       '%% first and last execution block of the primary census.']
with open(OUT_PATH, 'w') as fh:
    fh.write('\n'.join(HDR + sorted(OUT)) + '\n')
print('\nwrote %s: %d macros' % (OUT_NAME, len(OUT)))
if fail:
    print('FAILED: %s' % '; '.join(fail))
    raise SystemExit(1)
