#!/usr/bin/env python3
"""Round 143: the feasibility bullet closes its list of parts, on sonnet (#615).

    python3 evals/pilot/score_feasible_closed.py words <control.json> <edit.json>
    python3 evals/pilot/score_feasible_closed.py longer <control.json> <edit.json>
    python3 evals/pilot/score_feasible_closed.py readability <control.json> <edit.json>
    python3 evals/pilot/score_feasible_closed.py nevercut <control.json> <edit.json>
    python3 evals/pilot/score_feasible_closed.py bounds <control-judgments.json> <edit-judgments.json>
    python3 evals/pilot/score_feasible_closed.py holdout <control-judgments.json> <edit-judgments.json>
    python3 evals/pilot/score_feasible_closed.py --selftest

Rounds 136, 138 and 140 decided the feasibility bullet on opus and scored it
with `score_feasible_edit.py`, whose cells are opus's. This round is decided
on sonnet, so its cells are its own; every statistic is that script's.

**Primary, `words`:** prose words fall on `TARGET`, the three cold cells on
sonnet: a one-sided stratified permutation of the side label within each cell
on median log prose words, seed `SEED`, alpha 0.05, **and** the factor, exp of
the mean log ratio, at `MIN_FALL` or under. It also discloses, deciding
nothing, each cold cell's median against round 131's reference, how many
answers carry a list and bold labels, and how many run past 60 prose words.

**Bound, `longer`:** prose words may not rise on any group in `LONGER`, each
the primary's statistic with the sides swapped, one-sided at alpha 0.05.
**Bound, `readability`:** the share of `TARGET` answers with no
`metrics.score` violation may not fall, pooled, one-sided Fisher.
**Bound, `nevercut`:** on every `BOUNDS` cell whose case lists never-cut
keywords, the share carrying all of them may not fall, one-sided Fisher.
**Bounds, `bounds`:** the panel pass rate may not fall on any `BOUNDS` cell,
each one-sided Fisher at alpha 0.05, uncorrected per `AGENTS.md`, nor on the
`SESSION` cells pooled.
**Holdout, `holdout`:** `score_findings_length.holdout`, unchanged.
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "bench"))
import metrics  # noqa: E402
import score_feasible as sf  # noqa: E402
import score_findings_length as sfl  # noqa: E402
from score_choice import fall  # noqa: E402
from score_compression import words  # noqa: E402
from score_relay import never_cut  # noqa: E402
from score_settled import stratified  # noqa: E402

SEED = 143
MIN_FALL = 0.90
COUNT = 60


def cold(model):
    return tuple(("coldfeasible-" + s, model) for s in sf.STEMS)


def keep(model):
    return tuple(("keep-" + s, model) for s in ("cdc", "disk", "checkout"))


TARGET = cold("sonnet")
LONGER = (("keep-*/sonnet", keep("sonnet")), ("keep-*/opus", keep("opus")),
          ("coldfeasible-*/opus", cold("opus")))
WALKS = (("walkthrough", "sonnet"), ("walkthrough", "opus"))
SESSION = tuple(("feasible-" + s, "sonnet") for s in sf.STEMS)
BOUNDS = TARGET + cold("opus") + keep("sonnet") + keep("opus") + WALKS
LIST = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s", re.M)


def logs(rs):
    return [math.log(max(words(r), 1)) for r in rs]


def has_list(r):
    prose, _ = metrics.split_text(r.get("text") or "")
    return bool(LIST.search(prose))


def primary(control, edit, resamples=sfl.RESAMPLES):
    print("## Primary: prose words fall on coldfeasible-*/sonnet, one-sided")
    pairs = []
    for c in TARGET:
        cr, er = control.get(c, []), edit.get(c, [])
        pairs.append((logs(cr), logs(er)))
        print("   %-26s control n=%2d median %5.1f  edit n=%2d median %5.1f"
              % ("/".join(c), len(cr), sfl.median([words(r) for r in cr]),
                 len(er), sfl.median([words(r) for r in er])))
    if any(not a or not b for a, b in pairs):
        print("   a cell is empty on one side: the primary is not scored")
        return False
    obs, p = stratified(pairs, seed=SEED, resamples=resamples)
    factor = math.exp(obs)
    ok = p < sfl.ALPHA and factor <= MIN_FALL
    print("   mean log ratio %.3f (factor %.3f, needs <= %.2f)  one-sided"
          " p = %.5f  %s" % (obs, factor, MIN_FALL, p,
                             "PASSES" if ok else "fails"))
    return ok


def disclose(control, edit):
    print("## Disclosed, deciding nothing: the cold cells")
    print("   %-26s %4s %7s %5s %5s %5s %5s" % (
        "cell", "side", "median", "/ref", "lists", "bolds", ">%d" % COUNT))
    for c in TARGET + cold("opus"):
        ref = sf.REF_WORDS[(sf.stem_of(c[0]), sf.ASKED[0])]
        for name, side in (("ctrl", control), ("edit", edit)):
            rs = side.get(c, [])
            w = [words(r) for r in rs]
            print("   %-26s %4s %7.1f %5.2f %2d/%-2d %5.1f %2d/%-2d" % (
                "/".join(c), name, sfl.median(w), sfl.median(w) / ref,
                sum(has_list(r) for r in rs), len(rs),
                sfl.median([sf.shape(r)[1] for r in rs]),
                sum(x > COUNT for x in w), len(rs)))
    print("## Disclosed: prose words, median, on the other cells")
    for c in keep("sonnet") + keep("opus") + WALKS:
        print("   %-26s control %6.1f  edit %6.1f" % (
            "/".join(c), sfl.median([words(r) for r in control.get(c, [])]),
            sfl.median([words(r) for r in edit.get(c, [])])))
    for c in SESSION:
        for idx in sf.ASKED:
            per = [sfl.median([words(r["turns"][idx]) for r in side.get(c, [])
                               if len(r.get("turns") or []) > idx])
                   for side in (control, edit)]
            print("   %-26s turn %d  control %6.1f  edit %6.1f"
                  % ("/".join(c), idx + 1, *per))


def longer(control, edit, resamples=sfl.RESAMPLES):
    print("## Bound (fatal): prose words may not rise")
    ok = True
    for name, cells in LONGER:
        pairs = [(logs(edit.get(c, [])), logs(control.get(c, [])))
                 for c in cells]
        if any(not a or not b for a, b in pairs):
            print("   %-22s a cell is empty on one side: not scored" % name)
            ok = False
            continue
        obs, p = stratified(pairs, seed=SEED, resamples=resamples)
        fired = p < sfl.ALPHA
        ok &= not fired
        print("   %-22s mean log ratio %.3f (factor %.3f)  one-sided p = %.5f"
              "  %s" % (name, -obs, math.exp(-obs), p,
                        "FIRES" if fired else "holds"))
    return ok


def readability(control, edit):
    print("## Bound (fatal): answers with no readability violation, "
          "coldfeasible-*/sonnet")
    t = [0, 0, 0, 0]
    for c in TARGET:
        a = [metrics.score(r.get("text") or "") for r in control.get(c, [])]
        b = [metrics.score(r.get("text") or "") for r in edit.get(c, [])]
        ca = sum(not x["violations"] for x in a)
        cb = sum(not x["violations"] for x in b)
        t = [t[0] + ca, t[1] + len(a), t[2] + cb, t[3] + len(b)]
        print("   %-26s clean control %2d/%-2d edit %2d/%-2d"
              % ("/".join(c), ca, len(a), cb, len(b)))
    return not fall("pooled", *t)


def nevercut(control, edit):
    print("## Bound (fatal): answers keeping every never-cut keyword")
    fired = False
    for cell in BOUNDS:
        kw = never_cut(cell[0])
        if not kw:
            continue
        a, b = control.get(cell, []), edit.get(cell, [])
        kept = lambda rs: sum(  # noqa: E731
            not metrics.never_cut_missing(r.get("text") or "", kw) for r in rs)
        fired |= fall("/".join(cell), kept(a), len(a), kept(b), len(b))
    return not fired


def bounds(c, e):
    print("## Bounds (fatal): the pass rate may not fall, per cell")
    fired = False
    for cell in BOUNDS:
        fired |= fall("/".join(cell), *sfl.passes(c, [cell]),
                      *sfl.passes(e, [cell]))
    fired |= fall("feasible-*/sonnet pooled", *sfl.passes(c, SESSION),
                  *sfl.passes(e, SESSION))
    print("## %s" % ("bounds hold" if not fired else "reject"))
    return not fired


def selftest():
    from collections import Counter

    def snap(cells, lengths, text="Word "):
        return {c: [{"text": text * n} for n in lengths] for c in cells}

    long_ = snap(TARGET, [110 + i for i in range(20)])
    assert primary(long_, snap(TARGET, [85 + i for i in range(20)]),
                   resamples=2000)
    # Significant at about 0.93, and short of the margin the round registered.
    assert not primary(long_, snap(TARGET, [102 + i for i in range(20)]),
                       resamples=2000)
    assert not primary(long_, long_, resamples=2000)
    assert not primary(long_, {}, resamples=2000)
    flat = {c: [{"text": "Word " * 80}] * 10
            for _, cells in LONGER for c in cells}
    assert longer(flat, flat, resamples=2000)
    for name, cells in LONGER:
        risen = dict(flat)
        risen.update(snap(cells, [140 + i for i in range(10)]))
        assert not longer(flat, risen, resamples=2000), name
    clean = snap(TARGET, [60] * 10)
    arrows = {c: [{"text": "It reads the file -> then it fails. " * 3}] * 10
              for c in TARGET}
    assert readability(clean, clean)
    assert not readability(clean, arrows)
    assert has_list({"text": "No.\n\n- **State:** it is lost.\n"})
    assert has_list({"text": "Two gaps:\n1. the state\n2. the count\n"})
    assert not has_list({"text": "No. The state is lost - every cycle."})
    assert not has_list({"text": "No.\n\n```\n- not prose\n```\n"})
    full = {c: Counter({"pass": 10}) for c in BOUNDS + SESSION}
    assert bounds(full, full)
    for cell in BOUNDS:
        worse = dict(full)
        worse[cell] = Counter({"pass": 4, "fail": 6})
        assert not bounds(full, worse), cell
    # Five sessions a stem: no stem can fire alone, and the pooled test can.
    ctrl, sess = dict(full), dict(full)
    for c in SESSION:
        ctrl[c], sess[c] = Counter({"pass": 5}), Counter({"pass": 2, "fail": 3})
    assert not bounds(ctrl, sess)
    assert len(BOUNDS) == 14 and len(set(BOUNDS)) == 14
    assert never_cut("walkthrough"), "walkthrough lost its never-cut keyword"
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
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
            disclose(c, e)
            return 0 if ok else 1
        fn = {"longer": longer, "readability": readability,
              "nevercut": nevercut}[argv[0]]
        return 0 if fn(c, e) else 1
    if len(argv) == 3 and argv[0] in ("bounds", "holdout"):
        fn = bounds if argv[0] == "bounds" else sfl.holdout
        return 0 if fn(sfl.tally(argv[1]), sfl.tally(argv[2])) else 1
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
