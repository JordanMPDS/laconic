#!/usr/bin/env python3
"""Round 146: what round 143's primary can detect on coldfeasible-*/sonnet (#615).

    python3 evals/pilot/power_feasible.py run <master-snapshot.json>...
    python3 evals/pilot/power_feasible.py --selftest

Generates nothing. It reads master's samples of `score_feasible_closed.TARGET`
(the three cold feasibility cells on sonnet), refuses any sample not at
`MASTER`, and prints four things:

- **`drift`**: whether master's per-sample cell medians spread more than
  sampling explains. A stratified permutation of answers across the samples
  within each cell, sizes kept; the statistic is the sum over cells of the
  variance of the per-sample medians of log prose words. The same on mean log
  words and on list share is disclosed.
- **`asymptote`**: the factor each statistic reads at infinite reps when an
  edit lowers each cell's list share to `s` times master's and changes nothing
  else, from the pooled master answers split by `has_list`.
- **`power`**: how often round 143's primary passes, p < `ALPHA` **and**
  factor at `MIN_FALL` or under, at `REPS` answers a cell a side, over `SIMS`
  simulated rounds a point. Both sides are drawn with replacement from the
  pooled master answers of each cell. The edit side is either every answer's
  prose words times `f` (`scale`) or each cell's list share times `s`, each
  stratum drawn from its own pooled answers (`share`). The registered median
  statistic and mean log words are both run, through the same permutation.
- **`block`**, disclosed: the `scale` grid at 20 reps with both sides drawn
  from one master sample of 20 a cell, chosen per simulated round, which is
  the variance a simultaneous round sees if master drifts between samples.

The permutation is `score_settled.stratified`'s, at `RESAMPLES` rather than
its 200,000, stopped once p can no longer fall under `ALPHA`; a simulated
round whose factor misses the margin is failed without one.
"""

import math
import random
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_feasible_closed as sfc  # noqa: E402
import score_findings_length as sfl  # noqa: E402
from score_compression import words  # noqa: E402

MASTER = 1360837473
SEED = 146
ALPHA = sfl.ALPHA
MIN_FALL = sfc.MIN_FALL
SIMS = 2000
RESAMPLES = 2000
DRIFT_RESAMPLES = 20000
REPS = (10, 20, 40, 60)
FACTORS = (1.00, 0.95, 0.90, 0.85, 0.80)
SHARES = (0.75, 0.50, 0.25, 0.0)
DESIGN = (("scale", 0.85), ("share", 0.25))
ROUND_143 = 0.839
CENTRES = (("median", statistics.median), ("mean", statistics.fmean))
POWER_BAR = 0.80


def load(paths):
    """[(name, {cell: [(log words, has_list), ...]})], one per master sample."""
    out = []
    for p in paths:
        meta, cells = sfl.runs(p)
        if str(meta.get("rules_cksum")) != str(MASTER):
            sys.exit("%s: rules_cksum %s is not master's %s"
                     % (p, meta.get("rules_cksum"), MASTER))
        out.append((Path(p).name, {c: [(math.log(max(words(r), 1)),
                                        sfc.has_list(r))
                                       for r in cells.get(c, [])]
                                   for c in sfc.TARGET}))
    return out


def pooled(samples):
    return {c: [a for _, s in samples for a in s[c]] for c in sfc.TARGET}


def drift_stat(groups, centre):
    return sum(statistics.pvariance([centre(g) for g in gs]) for gs in groups)


def share_stat(groups):
    t = 0.0
    for gs in groups:
        allv = [x for g in gs for x in g]
        q = sum(allv) / len(allv)
        if 0 < q < 1:
            t += sum(len(g) * (sum(g) / len(g) - q) ** 2 for g in gs) \
                / (q * (1 - q))
    return t


def permute_groups(groups, stat, resamples, rng):
    obs = stat(groups)
    hits = 0
    for _ in range(resamples):
        shuffled = []
        for gs in groups:
            pool = [x for g in gs for x in g]
            rng.shuffle(pool)
            cut, i = [], 0
            for g in gs:
                cut.append(pool[i:i + len(g)])
                i += len(g)
            shuffled.append(cut)
        if stat(shuffled) >= obs - 1e-12:
            hits += 1
    return obs, (hits + 1) / (resamples + 1)


def drift(samples, resamples=DRIFT_RESAMPLES):
    print("## drift: master's samples, per cell")
    print("   %-28s %s" % ("sample", "  ".join(
        "%-8s n median lists" % c[0].split("-")[1] for c in sfc.TARGET)))
    for name, s in samples:
        print("   %-28s %s" % (name, "  ".join(
            "%-8s %2d %6.1f %2d/%-2d" % (
                "", len(s[c]), math.exp(statistics.median([x for x, _ in s[c]])),
                sum(l for _, l in s[c]), len(s[c])) for c in sfc.TARGET)))
    logs = [[[x for x, _ in s[c]] for _, s in samples] for c in sfc.TARGET]
    lists = [[[int(l) for _, l in s[c]] for _, s in samples]
             for c in sfc.TARGET]
    out = {}
    for name, groups, stat in (
            ("median log words", logs,
             lambda g: drift_stat(g, statistics.median)),
            ("mean log words", logs, lambda g: drift_stat(g, statistics.fmean)),
            ("list share", lists, share_stat)):
        obs, p = permute_groups(groups, stat, resamples, random.Random(SEED))
        out[name] = p
        print("   %-18s statistic %.4f  permutation p = %.4f%s" % (
            name, obs, p, "  (decides D4)" if name.startswith("median") else
            "  (disclosed)"))
    return out


def weighted_median(pairs):
    pairs = sorted(pairs)
    total = sum(w for _, w in pairs)
    acc = 0.0
    for v, w in pairs:
        acc += w
        if acc >= total / 2 - 1e-12:
            return v
    return pairs[-1][0]


def asymptote(pool):
    print("## asymptote: population factor when list share falls to s x master's")
    rows = {}
    for cname, _ in CENTRES:
        row = []
        for s in SHARES:
            diffs = []
            for c in sfc.TARGET:
                L = [x for x, l in pool[c] if l]
                N = [x for x, l in pool[c] if not l]
                q = len(L) / len(pool[c])

                def centre(qq):
                    if cname == "mean":
                        return (qq * statistics.fmean(L) if L else 0) + \
                            ((1 - qq) * statistics.fmean(N) if N else 0)
                    return weighted_median(
                        [(x, qq / len(L)) for x in L] +
                        [(x, (1 - qq) / len(N)) for x in N])
                diffs.append(centre(q * s) - centre(q) if L and N else 0.0)
            row.append(math.exp(sum(diffs) / len(diffs)))
        rows[cname] = row
        print("   %-6s %s" % (cname, "  ".join(
            "s=%.2f %.3f" % (s, f) for s, f in zip(SHARES, row))))
    return rows


def draw(rng, pool, n, model, effect):
    if model == "scale":
        shift = math.log(effect)
        return [rng.choice(pool)[0] + shift for _ in range(n)]
    L = [x for x, l in pool if l]
    N = [x for x, l in pool if not l]
    q = len(L) / len(pool) * effect
    return [rng.choice(L) if L and rng.random() < q else rng.choice(N or L)
            for _ in range(n)]


def passes(pairs, centre, rng, resamples=RESAMPLES, margin=MIN_FALL):
    def stat(ps):
        return sum(centre(e) - centre(c) for c, e in ps) / len(ps)

    obs = stat(pairs)
    if math.exp(obs) > margin:
        return False
    limit = ALPHA * (resamples + 1) - 1
    hits = 0
    for _ in range(resamples):
        shuffled = []
        for c, e in pairs:
            pool = c + e
            rng.shuffle(pool)
            shuffled.append((pool[:len(c)], pool[len(c):]))
        if stat(shuffled) <= obs + 1e-9:
            hits += 1
            if hits >= limit:
                return False
    return (hits + 1) / (resamples + 1) < ALPHA


def point(args):
    """Pass rate of one grid point. Picklable, for the pool.

    An optional ninth element replaces the margin, for round 147's sweep.
    """
    cname, n, model, effect, source, sims, resamples, seed, *rest = args
    margin = rest[0] if rest else MIN_FALL
    centre = dict(CENTRES)[cname]
    rng = random.Random(seed)
    hit = 0
    for _ in range(sims):
        src = rng.choice(source)
        pairs = [([rng.choice(src[c])[0] for _ in range(n)],
                  draw(rng, src[c], n, model, effect)) for c in sfc.TARGET]
        hit += passes(pairs, centre, rng, resamples, margin)
    return hit / sims


def grid(pool, blocks, sims=SIMS, resamples=RESAMPLES, jobs=4):
    jobs_ = []
    for ci, (cname, _) in enumerate(CENTRES):
        for n in REPS:
            for model, effects in (("scale", FACTORS), ("share", SHARES)):
                for e in effects:
                    jobs_.append(("pooled", cname, n, model, e, [pool]))
        jobs_.append(("pooled", cname, 20, "scale", ROUND_143, [pool]))
        for e in (1.00, 0.85):
            jobs_.append(("block", cname, 20, "scale", e, blocks))
    args = [(j[1], j[2], j[3], j[4], j[5], sims, resamples,
             SEED * 100003 + i) for i, j in enumerate(jobs_)]
    with Pool(jobs) as p:
        rates = p.map(point, args, chunksize=1)
    return {j[:5]: r for j, r in zip(jobs_, rates)}


def report(res):
    out = {}
    for cname, _ in CENTRES:
        print("## power: %s statistic, pooled master answers, %d simulated"
              " rounds a point" % (cname, SIMS))
        for model, effects, lab in (("scale", FACTORS, "f"),
                                    ("share", SHARES, "s")):
            print("   %-5s %s" % (model, "  ".join(
                "%s=%.2f" % (lab, e) for e in effects)))
            for n in REPS:
                print("   n=%-3d %s" % (n, "  ".join(
                    "%6.3f" % res[("pooled", cname, n, model, e)]
                    for e in effects)))
        need = {}
        for model, e in DESIGN:
            ok = [n for n in REPS if res[("pooled", cname, n, model, e)]
                  >= POWER_BAR]
            need[model] = ok[0] if ok else None
        print("   smallest n at power %.2f: %s" % (POWER_BAR, ", ".join(
            "%s %.2f -> %s" % (m, e, need[m] if need[m] else "none <= %d"
                               % REPS[-1]) for m, e in DESIGN)))
        print("   round 143's factor %.3f at n=20: %.3f" % (
            ROUND_143, res[("pooled", cname, 20, "scale", ROUND_143)]))
        print("   block (disclosed), n=20: f=1.00 %.3f  f=0.85 %.3f" % (
            res[("block", cname, 20, "scale", 1.00)],
            res[("block", cname, 20, "scale", 0.85)]))
        out[cname] = need
    return out


def run(paths, sims=SIMS, resamples=RESAMPLES, drift_resamples=DRIFT_RESAMPLES,
        jobs=4):
    samples = load(paths)
    for name, s in samples:
        print("%-28s %s" % (name, "  ".join(
            "%s %d" % (c[0], len(s[c])) for c in sfc.TARGET)))
    pool = pooled(samples)
    blocks = [s for _, s in samples
              if all(len(s[c]) >= 20 for c in sfc.TARGET)]
    d = drift(samples, drift_resamples)
    a = asymptote(pool)
    res = grid(pool, blocks, sims, resamples, jobs)
    need = report(res)
    return d, a, res, need


def selftest():
    rng = random.Random(1)
    # Two strata a cell: a third at about 155 words with a list, the rest 80.
    pool = {c: [(math.log(155 * rng.uniform(0.8, 1.2)), True)
                for _ in range(27)] +
            [(math.log(80 * rng.uniform(0.8, 1.2)), False) for _ in range(53)]
            for c in sfc.TARGET}
    # The median moves less than the mean when only the list share falls.
    a = asymptote(pool)
    assert a["mean"][-1] < 0.85 and a["median"][-1] > a["mean"][-1], a
    assert all(x >= y - 1e-9 for x, y in zip(a["mean"], a["mean"][1:]))
    # Null: identical sides never pass on the factor margin.
    pairs = [([math.log(100)] * 20, [math.log(100)] * 20)] * 3
    assert not passes(pairs, statistics.median, rng, 200)
    # A clean halving passes.
    pairs = [([math.log(100 + i) for i in range(20)],
              [math.log(50 + i) for i in range(20)])] * 3
    assert passes(pairs, statistics.median, rng, 200)
    lo = point(("median", 20, "scale", 1.00, [pool], 40, 200, 7))
    hi = point(("median", 40, "scale", 0.70, [pool], 40, 200, 7))
    assert lo <= 0.1 and hi >= 0.8, (lo, hi)
    s = point(("mean", 20, "share", 0.0, [pool], 20, 200, 7))
    assert 0 <= s <= 1
    # Drift: identical groups do not fire, separated groups do.
    same = [[[math.log(80 + i % 7) for i in range(20)] for _ in range(3)]] * 3
    _, p = permute_groups(same, lambda g: drift_stat(g, statistics.median),
                          200, random.Random(2))
    assert p > 0.2, p
    far = [[[math.log(60 + i) for i in range(20)],
            [math.log(120 + i) for i in range(20)]]] * 3
    _, p = permute_groups(far, lambda g: drift_stat(g, statistics.median),
                          200, random.Random(2))
    assert p < 0.01, p
    assert share_stat([[[1, 0, 0], [1, 1, 0]]]) > 0
    assert weighted_median([(1, 0.2), (2, 0.2), (3, 0.6)]) == 3
    assert len(sfc.TARGET) == 3
    print("selftest: ok")


def main(argv):
    if argv == ["--selftest"]:
        selftest()
        return 0
    if len(argv) >= 2 and argv[0] == "run":
        run(argv[1:])
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
