#!/usr/bin/env python3
"""Round 140: the feasibility bullet's count goes from 80 words to 60 (#113).

    python3 evals/pilot/score_feasible_count.py words <control.json> <edit.json>
    python3 evals/pilot/score_feasible_count.py --selftest

Every other subcommand (`longer`, `readability`, `nevercut`, `bounds`,
`holdout`) is `score_feasible_edit.py`'s, unchanged, and is run from that
script. This one differs from it in two registered places only:

- **The primary's margin is `MIN_FALL` = 0.85**, not round 136's 0.80. The
  control here is round 138's bullet at 80 words, so the fall it has to beat
  is the overshoot that bullet left, not the unbounded answer it replaced.
- **`words` also prints count compliance**, deciding nothing: per cold cell,
  how many answers run past 60 and past 80 prose words on each side. Round
  138 found 52 and 56 of 60 opus answers past the 80 the rule names.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_feasible_edit as sfe  # noqa: E402
import score_findings_length as sfl  # noqa: E402
from score_compression import words  # noqa: E402

MIN_FALL = 0.85
COUNTS = (60, 80)


def compliance(control, edit):
    print("## Disclosed, deciding nothing: cold answers past each count")
    for c in sfe.TARGET + sfe.SONNET:
        row = []
        for side in (control, edit):
            w = [words(r) for r in side.get(c, [])]
            row.append("  ".join("%2d/%-2d >%d" % (sum(x > n for x in w), len(w), n)
                                 for n in COUNTS))
        print("   %-26s control %s   edit %s" % ("/".join(c), *row))


def selftest():
    sfe.MIN_FALL = MIN_FALL

    def snap(lengths):
        return {c: [{"text": "Word " * n} for n in lengths] for c in sfe.TARGET}

    ctrl = snap([86 + i % 8 for i in range(20)])
    assert sfe.primary(ctrl, snap([66 + i % 8 for i in range(20)]), resamples=2000)
    # A factor of about 0.84 passes this round's margin and would have failed
    # round 136's 0.80; about 0.88 is significant and still fails.
    assert sfe.primary(ctrl, snap([72 + i % 8 for i in range(20)]), resamples=2000)
    assert not sfe.primary(ctrl, snap([76 + i % 8 for i in range(20)]), resamples=2000)
    assert not sfe.primary(ctrl, ctrl, resamples=2000)
    compliance(ctrl, snap([55 + i for i in range(20)]))
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
        return 0
    if len(argv) == 3 and argv[0] == "words":
        sfe.MIN_FALL = MIN_FALL
        (cm, c), (em, e) = sfl.runs(argv[1]), sfl.runs(argv[2])
        for name, m in (("control", cm), ("edit", em)):
            print("%-8s rules_cksum %s  cli %s" % (
                name, m.get("rules_cksum"), m.get("claude_cli_version")))
        if cm.get("rules_cksum") == em.get("rules_cksum"):
            print("!! both sides share rules_cksum: this is not a contrast")
            return 1
        ok = sfe.primary(c, e)
        sfe.disclose(c, e)
        compliance(c, e)
        return 0 if ok else 1
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
