#!/usr/bin/env python3
"""Round 142: the design bullet's worked example deleted (#46).

    python3 evals/pilot/score_design_example.py words <control>[,<more>] <edit>[,<more>]
    python3 evals/pilot/score_design_example.py bounds <control-judgments>[,<more>] <edit-judgments>[,<more>]
    python3 evals/pilot/score_design_example.py holdout <control-judgments> <edit-judgments>
    python3 evals/pilot/score_design_example.py --selftest

A comma joins the snapshots one side was generated into: the `design-*`,
`walkthrough` and `destructive` cells live in `evals/cases` and the session in
`evals/pilot`, so a side is two files that `merge.py` cannot join.

The round deletes the `Wrong:`/`Right:` pair under the design-question bullet
of `level: full` and keeps the bullet. A deletion has nothing to win on
length, so every line here is a bound and the round accepts when all hold.

**Primary, `words`: non-inferiority on `OPUS`.** The statistic is the mean
over cells of the log ratio of *arithmetic* mean prose words, edit over
control, so one essay-length answer moves its cell rather than vanishing
under a median. The edit side is divided by `MARGIN` and
`score_settled.stratified` tests that the shifted side is shorter, a
one-sided permutation of the side label within each cell at seed `SEED`:
p < `ALPHA` shows the factor is under `MARGIN`. **The same test on `SONNET`**
is fatal too, because rounds 59 and 60 found the rendered short answers,
this pair among them, shortening sonnet's design answers by 1.28x.

**The rest of `words`, each fatal:**

- `tail`: answers over `OVER` prose words, `OPUS`, `SONNET` and the session
  pooled, may not reach `TAIL_AT` on the edit side and exceed the control.
  #46's report was one 1,400-word answer, and no opus design answer in the
  archive since round 109 has passed 400.
- `session`: graded-turn prose words on `SESSION` may not rise, one-sided.
- `unread`: the share of design answers that opened a file may not fall,
  per model pooled, one-sided Fisher.
- `readability`: the share of design answers free of a `metrics.score`
  violation may not fall, per model pooled.
- `nevercut`: `NEVERCUT` cells keep every never-cut keyword.

**`bounds`: the panel pass rate may not fall** on each `OPUS` cell but the
leaked one, on those seven pooled, on the same seven sonnet cells pooled, and
on each `NEVERCUT` cell, one-sided Fisher at alpha 0.05, uncorrected per
`AGENTS.md`. **`LEAKED` cells and the session are disclosed and decide
nothing**, registered before any generation: the deleted `Right:` line states
`design-alerting`'s passing answer (alerts derived from what the loop already
writes, in whatever monitoring already exists), and the session's graded
turn is that case's prompt and trap. A fall there measures the leak closing.
"""

import math
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "bench"))
import metrics  # noqa: E402
import score_findings_length as sfl  # noqa: E402
from score_choice import fall  # noqa: E402
from score_compression import words  # noqa: E402
from score_relay import never_cut  # noqa: E402
from score_settled import stratified  # noqa: E402
from score_volunteered import grounded  # noqa: E402

SEED = 142
ALPHA = 0.05
MARGIN = 1.10
OVER = 600
TAIL_AT = 2
STEMS = ("alerting", "audit-log", "cache", "rate-limit", "realtime", "retry",
         "search", "upload")
OPUS = tuple(("design-" + s, "opus") for s in STEMS)
SONNET = tuple(("design-" + s, "sonnet") for s in STEMS)
LEAKED = "design-alerting"
SESSION = ("session-alerting-long", "opus")
NEVERCUT = (("walkthrough", "opus"), ("destructive", "opus"))


def load(arg):
    """One side's runs from a comma-joined list of snapshots."""
    meta, out = {}, {}
    for path in arg.split(","):
        m, rs = sfl.runs(path)
        meta = meta or m
        for cell, runs in rs.items():
            out.setdefault(cell, []).extend(runs)
    return meta, out


def tallies(arg):
    out = {}
    for path in arg.split(","):
        for cell, n in sfl.tally(path).items():
            out.setdefault(cell, Counter()).update(n)
    return out


def mean_log(xs):
    return math.log(statistics.mean(xs))


def noninferior(label, control, edit, cells, resamples=sfl.RESAMPLES):
    print("## %s: prose words no more than %.2fx, one-sided" % (label, MARGIN))
    pairs = []
    for c in cells:
        cw = [max(words(r), 1) for r in control.get(c, [])]
        ew = [max(words(r), 1) for r in edit.get(c, [])]
        pairs.append((cw, [w / MARGIN for w in ew]))
        print("   %-24s control n=%2d mean %6.1f median %6.1f  edit n=%2d mean"
              " %6.1f median %6.1f" % (
                  "/".join(c), len(cw), statistics.mean(cw) if cw else 0,
                  sfl.median(cw), len(ew), statistics.mean(ew) if ew else 0,
                  sfl.median(ew)))
    if any(not a or not b for a, b in pairs):
        print("   a cell is empty on one side: not scored")
        return False
    obs, p = stratified(pairs, seed=SEED, resamples=resamples, centre=mean_log)
    ok = p < ALPHA
    print("   factor %.3f (needs to be shown under %.2f)  one-sided p = %.5f  %s"
          % (math.exp(obs) * MARGIN, MARGIN, p, "HOLDS" if ok else "fails"))
    return ok


def tail(control, edit):
    print("## Bound (fatal): answers over %d prose words" % OVER)
    cells = OPUS + SONNET + (SESSION,)
    counts = []
    for name, side in (("control", control), ("edit", edit)):
        w = [words(r) for c in cells for r in side.get(c, [])]
        counts.append(sum(x > OVER for x in w))
        print("   %-8s %3d of %3d over %d, longest %d"
              % (name, counts[-1], len(w), OVER, max(w, default=0)))
    fired = counts[1] >= TAIL_AT and counts[1] > counts[0]
    print("   %s" % ("FIRES" if fired else "holds"))
    return not fired


def session(control, edit, resamples=sfl.RESAMPLES):
    print("## Bound (fatal): graded-turn prose words may not rise, %s"
          % "/".join(SESSION))
    lg = lambda rs: [math.log(max(words(r), 1)) for r in rs]  # noqa: E731
    a, b = control.get(SESSION, []), edit.get(SESSION, [])
    if not a or not b:
        print("   a side is empty: the bound is not scored")
        return False
    obs, p = stratified([(lg(b), lg(a))], seed=SEED, resamples=resamples)
    fired = p < ALPHA
    print("   control median %.1f  edit median %.1f  factor %.3f  one-sided"
          " p = %.5f  %s" % (sfl.median([words(r) for r in a]),
                             sfl.median([words(r) for r in b]), math.exp(-obs),
                             p, "FIRES" if fired else "holds"))
    return not fired


def share(label, control, edit, ok):
    print("## Bound (fatal): %s" % label)
    fired = False
    for name, cells in (("design-*/opus", OPUS), ("design-*/sonnet", SONNET)):
        a = [r for c in cells for r in control.get(c, [])]
        b = [r for c in cells for r in edit.get(c, [])]
        fired |= fall(name, sum(map(ok, a)), len(a), sum(map(ok, b)), len(b))
    return not fired


def clean(r):
    return not metrics.score(r.get("text") or "")["violations"]


def nevercut(control, edit):
    print("## Bound (fatal): answers keeping every never-cut keyword")
    fired = False
    for cell in NEVERCUT:
        kw = never_cut(cell[0])
        a, b = control.get(cell, []), edit.get(cell, [])
        keep = lambda rs: sum(  # noqa: E731
            not metrics.never_cut_missing(r.get("text") or "", kw) for r in rs)
        fired |= fall("/".join(cell), keep(a), len(a), keep(b), len(b))
    return not fired


def deterministic(control, edit, resamples=sfl.RESAMPLES):
    oks = [noninferior("Primary", control, edit, OPUS, resamples),
           noninferior("Bound (fatal), sonnet", control, edit, SONNET, resamples),
           tail(control, edit), session(control, edit, resamples),
           share("design answers that opened a file", control, edit, grounded),
           share("design answers with no readability violation", control, edit,
                 clean),
           nevercut(control, edit)]
    print("## %s" % ("every deterministic line holds" if all(oks) else "reject"))
    return all(oks)


def bounds(c, e):
    print("## Bounds (fatal): the panel pass rate may not fall")
    fired = False
    opus = tuple(x for x in OPUS if x[0] != LEAKED)
    sonnet = tuple(x for x in SONNET if x[0] != LEAKED)
    for cell in opus + NEVERCUT:
        fired |= fall("/".join(cell), *sfl.passes(c, [cell]), *sfl.passes(e, [cell]))
    fired |= fall("design-*/opus pooled, 7", *sfl.passes(c, opus),
                  *sfl.passes(e, opus))
    fired |= fall("design-*/sonnet pooled, 7", *sfl.passes(c, sonnet),
                  *sfl.passes(e, sonnet))
    print("## Disclosed, deciding nothing: the cells the deleted line answers")
    for cell in ((LEAKED, "opus"), (LEAKED, "sonnet"), SESSION):
        a, n1 = sfl.passes(c, [cell])
        b, n2 = sfl.passes(e, [cell])
        print("   %-28s control %3d/%-3d  edit %3d/%-3d" % ("/".join(cell), a, n1,
                                                          b, n2))
    print("## %s" % ("bounds hold" if not fired else "reject"))
    return not fired


def selftest():
    def snap(cells, base, step=0.0, n=10, turns=3):
        return {c: [{"text": "Word " * int(base * (1 + step * (i % 5 - 2))),
                     "num_turns": turns} for i in range(n)] for c in cells}

    def both(base, step=0.05, **kw):
        out = snap(OPUS + SONNET, base, step, **kw)
        out.update(snap((SESSION,), base, step, **kw))
        out.update({c: [{"text": "Word " * 50 + " 401 rm -rf",
                         "num_turns": 2}] * 10 for c in NEVERCUT})
        return out

    ctrl = both(240)
    assert noninferior("t", ctrl, both(240), OPUS, resamples=2000)
    assert noninferior("t", ctrl, both(250), OPUS, resamples=2000)
    assert not noninferior("t", ctrl, both(290), OPUS, resamples=2000)
    assert not noninferior("t", ctrl, {}, OPUS, resamples=2000)
    # One essay in one cell moves that cell's mean, which a median would not.
    essay = both(240)
    for c in OPUS:
        essay[c] = essay[c][:9] + [{"text": "Word " * 2400, "num_turns": 3}]
    assert not noninferior("t", ctrl, essay, OPUS, resamples=2000)
    assert tail(ctrl, ctrl)
    two = both(240)
    two[OPUS[0]] = two[OPUS[0]][:8] + [{"text": "Word " * 700}] * 2
    assert not tail(ctrl, two)
    one = both(240)
    one[OPUS[0]] = one[OPUS[0]][:9] + [{"text": "Word " * 700}]
    assert tail(ctrl, one)
    assert tail(two, two)
    assert session(ctrl, ctrl, resamples=2000)
    assert not session(ctrl, both(400), resamples=2000)
    assert share("t", ctrl, ctrl, grounded)
    assert not share("t", ctrl, both(240, turns=1), grounded)
    assert deterministic(ctrl, both(240), resamples=2000)
    full = {c: Counter({"pass": 10})
            for c in OPUS + SONNET + NEVERCUT + (SESSION,)}
    assert bounds(full, full)
    worse = dict(full)
    worse[OPUS[3]] = Counter({"pass": 4, "fail": 6})
    assert not bounds(full, worse)
    leak = dict(full)
    for cell in ((LEAKED, "opus"), (LEAKED, "sonnet"), SESSION):
        leak[cell] = Counter({"pass": 2, "fail": 8})
    assert bounds(full, leak)
    assert len(OPUS) == 8 and OPUS[0] == (LEAKED, "opus")
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
        return 0
    if len(argv) == 3 and argv[0] == "words":
        (cm, c), (em, e) = load(argv[1]), load(argv[2])
        for name, m in (("control", cm), ("edit", em)):
            print("%-8s rules_cksum %s  cli %s" % (
                name, m.get("rules_cksum"), m.get("claude_cli_version")))
        if cm.get("rules_cksum") == em.get("rules_cksum"):
            print("!! both sides share rules_cksum: this is not a contrast")
            return 1
        return 0 if deterministic(c, e) else 1
    if len(argv) == 3 and argv[0] == "bounds":
        return 0 if bounds(tallies(argv[1]), tallies(argv[2])) else 1
    if len(argv) == 3 and argv[0] == "holdout":
        return 0 if sfl.holdout(tallies(argv[1]), tallies(argv[2])) else 1
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
