#!/usr/bin/env python3
"""Round 147: round 143's closing clause, re-tested on mean log words (#615).

    python3 evals/pilot/score_feasible_mean.py power <master-snapshot.json>...
    python3 evals/pilot/score_feasible_mean.py words <control.json> <edit.json>
    python3 evals/pilot/score_feasible_mean.py longer <control.json> <edit.json>
    python3 evals/pilot/score_feasible_mean.py readability <control.json> <edit.json>
    python3 evals/pilot/score_feasible_mean.py nevercut <control.json> <edit.json>
    python3 evals/pilot/score_feasible_mean.py bounds <control-judgments.json> <edit-judgments.json>
    python3 evals/pilot/score_feasible_mean.py holdout <control-judgments.json> <edit-judgments.json>
    python3 evals/pilot/score_feasible_mean.py --selftest

`score_feasible_closed.py` with the one change round 146's D1 makes: a cell's
prose words are summarised by the **mean** of their logs rather than the
median, in the primary and in the `longer` bound alike. Cells, permutation,
alpha and every other bar are round 143's.

**`power`**, run at registration on master's committed samples only: mean log
words' pass rate at `REPS` answers a cell a side for each margin in
`MARGINS`, at round 146's two design effects (`scale` 0.85, `share` 0.25) and
at the null, through `power_feasible`'s simulation unchanged. It prints the
margin the registered rule picks: the strictest at which both design effects
reach `POWER_BAR` and the null passes at most `NULL_BAR`, at the smallest
reps that have one.

**Primary, `words`:** a one-sided stratified permutation of the side label
within each `TARGET` cell on mean log prose words, seed `SEED`, alpha 0.05,
**and** the factor, exp of the mean over cells of the edit-minus-control
mean log words, at `MARGIN` or under. It also discloses round 143's table
and each cell's own factor, deciding nothing.
"""

import math
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import power_feasible as pf  # noqa: E402
import score_feasible_closed as sfc  # noqa: E402
import score_findings_length as sfl  # noqa: E402
from score_compression import words  # noqa: E402
from score_settled import stratified  # noqa: E402

SEED = 147
MARGIN = 0.92
CENTRE = statistics.fmean
MARGINS = (0.90, 0.92, 0.93, 0.95)
REPS = (40, 60)
EFFECTS = (("scale", 1.00), ("scale", 0.85), ("share", 0.25))
POWER_BAR = pf.POWER_BAR
NULL_BAR = 0.07
TARGET, LONGER = sfc.TARGET, sfc.LONGER
logs = sfc.logs


def sweep(pool, sims=pf.SIMS, resamples=pf.RESAMPLES, jobs=4):
    keys = [(n, m, model, e) for n in REPS for m in MARGINS
            for model, e in EFFECTS]
    args = [("mean", n, model, e, [pool], sims, resamples,
             SEED * 100003 + i, m) for i, (n, m, model, e) in enumerate(keys)]
    with Pool(jobs) as p:
        rates = p.map(pf.point, args, chunksize=1)
    return dict(zip(keys, rates))


def choose(res):
    """(reps, margin) the registered rule picks, or None."""
    for n in REPS:
        ok = [m for m in MARGINS
              if res[(n, m, "scale", 1.00)] <= NULL_BAR
              and res[(n, m, "scale", 0.85)] >= POWER_BAR
              and res[(n, m, "share", 0.25)] >= POWER_BAR]
        if ok:
            return n, min(ok)
    return None


def power(paths, sims=pf.SIMS, resamples=pf.RESAMPLES, jobs=4):
    samples = pf.load(paths)
    for name, s in samples:
        print("%-28s %s" % (name, "  ".join(
            "%s %d" % (c[0], len(s[c])) for c in TARGET)))
    res = sweep(pf.pooled(samples), sims, resamples, jobs)
    print("## power: mean log words, pooled master answers, %d simulated"
          " rounds a point" % sims)
    print("   %-6s %-6s %s" % ("reps", "margin", "  ".join(
        "%s %.2f" % e for e in EFFECTS)))
    for n in REPS:
        for m in MARGINS:
            print("   n=%-4d %-6.2f %s" % (n, m, "  ".join(
                "%10.3f" % res[(n, m) + e] for e in EFFECTS)))
    pick = choose(res)
    print("   rule picks: %s" % ("none" if pick is None else
                                 "n=%d, margin %.2f" % pick))
    return res, pick


def primary(control, edit, resamples=sfl.RESAMPLES):
    print("## Primary: mean log prose words fall on coldfeasible-*/sonnet,"
          " one-sided")
    pairs = []
    for c in TARGET:
        cr, er = control.get(c, []), edit.get(c, [])
        a, b = logs(cr), logs(er)
        pairs.append((a, b))
        print("   %-26s control n=%2d median %5.1f  edit n=%2d median %5.1f"
              "  cell factor %s" % (
                  "/".join(c), len(cr), sfl.median([words(r) for r in cr]),
                  len(er), sfl.median([words(r) for r in er]),
                  "%.3f" % math.exp(CENTRE(b) - CENTRE(a)) if a and b
                  else "-"))
    if any(not a or not b for a, b in pairs):
        print("   a cell is empty on one side: the primary is not scored")
        return False
    obs, p = stratified(pairs, seed=SEED, resamples=resamples, centre=CENTRE)
    factor = math.exp(obs)
    ok = p < sfl.ALPHA and factor <= MARGIN
    print("   mean log ratio %.3f (factor %.3f, needs <= %.2f)  one-sided"
          " p = %.5f  %s" % (obs, factor, MARGIN, p,
                             "PASSES" if ok else "fails"))
    return ok


def longer(control, edit, resamples=sfl.RESAMPLES):
    print("## Bound (fatal): mean log prose words may not rise")
    ok = True
    for name, cells in LONGER:
        pairs = [(logs(edit.get(c, [])), logs(control.get(c, [])))
                 for c in cells]
        if any(not a or not b for a, b in pairs):
            print("   %-22s a cell is empty on one side: not scored" % name)
            ok = False
            continue
        obs, p = stratified(pairs, seed=SEED, resamples=resamples,
                            centre=CENTRE)
        fired = p < sfl.ALPHA
        ok &= not fired
        print("   %-22s mean log ratio %.3f (factor %.3f)  one-sided p = %.5f"
              "  %s" % (name, -obs, math.exp(-obs), p,
                        "FIRES" if fired else "holds"))
    return ok


def selftest():
    def snap(cells, lengths, text="Word "):
        return {c: [{"text": text * n} for n in lengths] for c in cells}

    long_ = snap(TARGET, [110 + i for i in range(40)])
    assert primary(long_, snap(TARGET, [85 + i for i in range(40)]),
                   resamples=2000)
    # Significant, and short of the margin: about 0.96.
    assert not primary(long_, snap(TARGET, [105 + i for i in range(40)]),
                       resamples=2000)
    assert not primary(long_, long_, resamples=2000)
    assert not primary(long_, {}, resamples=2000)
    # The mean sees a fall the median cannot: two shapes, the long one going.
    two = [80 + i % 5 for i in range(26)] + [150 + i for i in range(14)]
    fewer = [80 + i % 5 for i in range(38)] + [150, 151]
    assert sfl.median(two) < 85 and sfl.median(fewer) < 85
    assert primary(snap(TARGET, two), snap(TARGET, fewer), resamples=2000)
    flat = {c: [{"text": "Word " * 80}] * 10
            for _, cells in LONGER for c in cells}
    assert longer(flat, flat, resamples=2000)
    for name, cells in LONGER:
        risen = dict(flat)
        risen.update(snap(cells, [140 + i for i in range(10)]))
        assert not longer(flat, risen, resamples=2000), name
    res = {(n, m, model, e): 0.0 for n in REPS for m in MARGINS
           for model, e in EFFECTS}
    assert choose(res) is None
    for m in (0.93, 0.95):
        res[(60, m, "scale", 0.85)] = res[(60, m, "share", 0.25)] = 0.85
    assert choose(res) == (60, 0.93)
    res[(40, 0.95, "scale", 0.85)] = res[(40, 0.95, "share", 0.25)] = 0.81
    assert choose(res) == (40, 0.95)
    res[(40, 0.95, "scale", 1.00)] = 0.08
    assert choose(res) == (60, 0.93)
    assert MARGIN in MARGINS and len(TARGET) == 3
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
        return 0
    if len(argv) >= 2 and argv[0] == "power":
        power(argv[1:])
        return 0
    if len(argv) == 3 and argv[0] in ("words", "longer", "readability",
                                      "nevercut"):
        (cm, c), (em, e) = sfl.runs(argv[1]), sfl.runs(argv[2])
        for name, m in (("control", cm), ("edit", em)):
            print("%-8s rules_cksum %s  cli %s" % (
                name, m.get("rules_cksum"), m.get("claude_cli_version")))
        if cm.get("rules_cksum") == em.get("rules_cksum"):
            print("!! both sides share rules_cksum: this is not a contrast")
            return 1
        if argv[0] == "words":
            ok = primary(c, e)
            sfc.disclose(c, e)
            return 0 if ok else 1
        fn = {"longer": longer, "readability": sfc.readability,
              "nevercut": sfc.nevercut}[argv[0]]
        return 0 if fn(c, e) else 1
    if len(argv) == 3 and argv[0] in ("bounds", "holdout"):
        fn = sfc.bounds if argv[0] == "bounds" else sfl.holdout
        return 0 if fn(sfl.tally(argv[1]), sfl.tally(argv[2])) else 1
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
