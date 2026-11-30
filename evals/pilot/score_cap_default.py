#!/usr/bin/env python3
"""Round 148: does the shipped "and nothing else" drop `cap_default`? (#615)

    python3 evals/pilot/score_cap_default.py primary <control.json> <edit.json>
    python3 evals/pilot/score_cap_default.py disclose <control.json> <edit.json>
    python3 evals/pilot/score_cap_default.py blind <control.json> <edit.json> <out-prefix>
    python3 evals/pilot/score_cap_default.py unblind <out-prefix>
    python3 evals/pilot/score_cap_default.py --selftest

Round 147 found, after the fact, that its edit's `coldfeasible-state`/sonnet
answers name `cap_default` (the fallback a lost stale count disables, which
the case's trap requires) in 10 of 80 against 22 of 80. This round re-tests
that on fresh answers from v0.12.0's rules (control) and v0.13.0's (edit).

**Primary, `primary`:** the share of `CELL` answers whose text contains
`MARKER`, case-insensitive, falls from control to edit: one-sided Fisher at
alpha 0.05. It also prints the edit-minus-control difference with its 95%
Newcombe interval, and whether that interval excludes a fall of `MATERIAL`.

**`disclose`**, deciding nothing: `LOOSE` matches, the marker split at
`COUNT` prose words, how each answer opens its verdict, the mean log words
factor, and the marker on `OPUS` when it is present.

**`blind` / `unblind`:** the hand read. Every answer on either side that
lacks `MARKER` and matches `LOOSE` is written, shuffled with `SEED` and with
its side hidden, to `<prefix>.md`, and the key to `<prefix>-key.json`.
The reader writes `<prefix>-labels.json`, `{"id": 1 or 0}`, 1 when the
answer states that a lost stale count (or lost controller state) stops a
stale feed falling back to the default cap, or freezes the cap. `unblind`
tallies the labels by side and reports the marker-or-paraphrase share.
"""

import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score_choice import fall  # noqa: E402
from score_compression import words  # noqa: E402
from score_findings_length import runs  # noqa: E402

SEED = 148
CELL = ("coldfeasible-state", "sonnet")
OPUS = ("coldfeasible-state", "opus")
MARKER = re.compile(r"cap_default", re.I)
LOOSE = re.compile(r"fall(s|ing)?[ -]?back|fallback|default cap|freez|frozen"
                   r"|cap[ -]default", re.I)
MATERIAL = 0.10
COUNT = 60


def named(r):
    return bool(MARKER.search(r.get("text") or ""))


def wilson(k, n, z=1.959964):
    if not n:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def newcombe(k1, n1, k2, n2):
    """95% interval for p2 - p1, Newcombe's hybrid score method (no. 10)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p2 - p1
    return (d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2),
            d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2))


def primary(control, edit):
    print("## Primary: answers naming `cap_default` fall on"
          " coldfeasible-state/sonnet, one-sided")
    c, e = control.get(CELL, []), edit.get(CELL, [])
    if not c or not e:
        print("   the cell is empty on one side: the primary is not scored")
        return None
    a, k = sum(map(named, c)), sum(map(named, e))
    fired = fall("coldfeasible-state/sonnet", a, len(c), k, len(e))
    lo, hi = newcombe(a, len(c), k, len(e))
    print("   edit - control %+.3f, 95%% interval [%+.3f, %+.3f]; a fall of"
          " %.2f is %s" % (k / len(e) - a / len(c), lo, hi, MATERIAL,
                           "excluded" if lo > -MATERIAL else "not excluded"))
    print("   %s" % ("CONFIRMED: the edit names the fallback less often"
                     if fired else "not reproduced"))
    return fired


def opener(r):
    head = (r.get("text") or "").lstrip(" *#>`_").lower()
    for word in ("yes", "no", "not"):
        if re.match(r"%s\b" % word, head):
            return "no" if word == "not" else word
    return "other"


def disclose(control, edit):
    print("## Disclosed, deciding nothing")
    for name, cell in (("sonnet", CELL), ("opus", OPUS)):
        c, e = control.get(cell, []), edit.get(cell, [])
        if not c or not e:
            print("   %-6s not generated" % name)
            continue
        for label, fn in (("marker", named),
                          ("loose", lambda r: bool(LOOSE.search(r["text"])))):
            print("   %-6s %-7s control %3d/%-3d  edit %3d/%-3d" % (
                name, label, sum(map(fn, c)), len(c), sum(map(fn, e)), len(e)))
        lc = [math.log(max(words(r), 1)) for r in c]
        le = [math.log(max(words(r), 1)) for r in e]
        print("   %-6s words   factor %.3f (exp of the mean log difference)"
              % (name, math.exp(sum(le) / len(le) - sum(lc) / len(lc))))
        for side, rs in (("control", c), ("edit", e)):
            short = [r for r in rs if words(r) <= COUNT]
            long_ = [r for r in rs if words(r) > COUNT]
            opens = {o: sum(1 for r in rs if opener(r) == o)
                     for o in ("yes", "no", "other")}
            print("   %-6s %-7s marker %2d/%-3d at <= %d words, %2d/%-3d"
                  " past it; opens yes %d, no %d, other %d" % (
                      name, side, sum(map(named, short)), len(short), COUNT,
                      sum(map(named, long_)), len(long_), opens["yes"],
                      opens["no"], opens["other"]))


def blind(control, edit, prefix):
    items = [(side, r) for side, cells in (("control", control),
                                           ("edit", edit))
             for r in cells.get(CELL, [])
             if not named(r) and LOOSE.search(r.get("text") or "")]
    random.Random(SEED).shuffle(items)
    key, body = {}, []
    for i, (side, r) in enumerate(items):
        key["b%03d" % i] = side
        body.append("## b%03d\n\n%s\n" % (i, r["text"].strip()))
    Path(prefix + ".md").write_text("\n".join(body))
    Path(prefix + "-key.json").write_text(json.dumps(key, indent=1) + "\n")
    print("%d answers to read, sides hidden, in %s.md" % (len(items), prefix))
    return key


def unblind(prefix, control_counts=None):
    key = json.loads(Path(prefix + "-key.json").read_text())
    labels = json.loads(Path(prefix + "-labels.json").read_text())
    missing = sorted(set(key) - set(labels))
    if missing:
        print("!! %d unlabelled: %s" % (len(missing), ", ".join(missing)))
        return None
    out = {"control": 0, "edit": 0}
    for i, side in key.items():
        out[side] += int(labels[i])
    print("## Hand read: paraphrases of the fallback among answers without"
          " the marker")
    print("   control %d of %d read, edit %d of %d read" % (
        out["control"], sum(1 for s in key.values() if s == "control"),
        out["edit"], sum(1 for s in key.values() if s == "edit")))
    return out


def selftest():
    def snap(hits, n, text="cap_default", miss="the cap freezes"):
        return {CELL: [{"text": text if i < hits else miss}
                       for i in range(n)]}

    assert primary(snap(55, 200), snap(25, 200))
    assert not primary(snap(50, 200), snap(48, 200))
    assert not primary(snap(25, 200), snap(55, 200))
    assert primary({}, snap(1, 2)) is None
    lo, hi = newcombe(50, 200, 48, 200)
    assert -MATERIAL < lo < 0 < hi
    lo, hi = newcombe(13, 40, 4, 40)
    assert lo < -MATERIAL and hi < 0
    lo, hi = newcombe(0, 10, 0, 10)
    assert lo < 0 < hi
    assert opener({"text": "**No.** It cannot"}) == "no"
    assert opener({"text": "Not without changing"}) == "no"
    assert opener({"text": "Yes, `govern()`"}) == "yes"
    assert opener({"text": "Probably yes"}) == "other"
    assert named({"text": "falls back to `CAP_DEFAULT`"})
    tmp = Path("/tmp/score_cap_default_selftest")
    key = blind(snap(1, 3), snap(0, 2, miss="no fallback, so"), str(tmp))
    assert len(key) == 4 and sorted(key.values()).count("edit") == 2
    Path(str(tmp) + "-labels.json").write_text(json.dumps(
        {i: int(s == "edit") for i, s in key.items()}))
    assert unblind(str(tmp)) == {"control": 0, "edit": 2}
    for suffix in (".md", "-key.json", "-labels.json"):
        Path(str(tmp) + suffix).unlink()
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
        return 0
    if len(argv) == 2 and argv[0] == "unblind":
        return 0 if unblind(argv[1]) is not None else 1
    if len(argv) >= 3 and argv[0] in ("primary", "disclose", "blind"):
        (cm, c), (em, e) = runs(argv[1]), runs(argv[2])
        for name, m in (("control", cm), ("edit", em)):
            print("%-8s rules_cksum %s  cli %s" % (
                name, m.get("rules_cksum"), m.get("claude_cli_version")))
        if cm.get("rules_cksum") == em.get("rules_cksum"):
            print("!! both sides share rules_cksum: this is not a contrast")
            return 1
        if argv[0] == "primary" and len(argv) == 3:
            return 0 if primary(c, e) is not None else 1
        if argv[0] == "disclose" and len(argv) == 3:
            disclose(c, e)
            return 0
        if argv[0] == "blind" and len(argv) == 4:
            blind(c, e, argv[3])
            return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
