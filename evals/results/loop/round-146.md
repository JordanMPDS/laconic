# Round 146: what round 143's primary can detect on sonnet's cold feasibility cells (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds. This file and
`evals/pilot/power_feasible.py` are committed before the scorer reads any
master answer.

**This round proposes no rule edit.** It generates nothing and judges
nothing: every figure comes from five master samples already committed.

`bash tools/candidate-due.sh` exited 0 at registration (round 145 carried a
candidate), and `bash tools/release-due.sh` exited 0: v0.12.0 is tagged and
current. Round 147 owes a candidate.

## Why this round exists

Three candidate rounds on [#615] have been scored by one primary, round
143's: per cell, the median of log prose words; the mean over
`coldfeasible-{replay,shadow,state}`/sonnet of edit minus control; a
one-sided stratified permutation of the side label; pass at p < 0.05 **and**
a factor of 0.90 or under, at 20 answers a cell a side.

| round | edit | factor | one-sided p |
|---|---|--:|--:|
| [143](round-143.md) | closing clause, *"and nothing else"* | 0.839 | 0.102 |
| [144](round-144.md) | a rendered `Right:` answer | 1.309 | 0.975 |
| [145](round-145.md) | consequences in one sentence | 0.922 | 0.227 |

Round 143 cleared the margin and failed on p alone. Nobody has asked what
the primary can detect at 20 reps. Round 144's comment on [#615] said that
master's own spread across samples is what a further wording has to be sized
against, and round 145 was registered without sizing it.

Two features of these cells make that question less routine than it looks:

- **Master's samples spread widely at one rules text and one release.**
  Across its five samples, master's cell medians run 91.0 to 143.5 prose
  words on `replay`, 80.5 to 121.0 on `shadow` and 87.5 to 127.0 on `state`.
  Rounds 144 and 145's controls were generated an hour apart.
- **The answers come in two shapes.** About a third carry a list, at a
  median of 146 to 162 prose words, and the rest sit at 74 to 89 (rounds
  143 and 145's tallies). Where rounds 143 and 145 moved anything, they did
  it by removing lists rather than by shortening either shape. A median of a
  two-shape mixture moves along one shape's quantiles as the share of the
  other falls, so the registered statistic may see less of that mechanism
  than a mean would.

## The instrument

Master's five samples of the three cold cells on sonnet, every record at
`rules_cksum` 1360837473 and CLI 2.1.332, 80 answers a cell pooled:

| snapshot | generated (UTC) | answers a cell |
|---|---|--:|
| `round-140-edit.json` | 2026-11-29 07:58 to 08:17 | 10 |
| `round-140-rep-edit.json` | 2026-11-29 12:39 to 12:59 | 10 |
| `round-143-control.json` | 2026-11-29 19:05 to 19:22 | 20 |
| `round-144-control.json` | 2026-11-29 23:16 to 23:34 | 20 |
| `round-145-control.json` | 2026-11-30 00:15 to 00:33 | 20 |

Round 140's edit sides are master byte for byte; it shipped them.
`power_feasible.py` refuses any sample at other rules. It reads prose words
with `score_compression.words` and the list flag with
`score_feasible_closed.has_list`, both as rounds 143 to 145 scored them.

Four measures, seed 146:

1. **Drift.** Do master's per-sample cell medians spread more than sampling
   explains? Answers are permuted across the five samples within each cell,
   sample sizes kept, 20,000 times; the statistic is the sum over cells of
   the variance of the per-sample medians of log words. The same on mean log
   words and on list share is disclosed.
2. **Asymptote.** The factor each statistic reads at infinite reps when an
   edit lowers each cell's list share to `s` times master's, for `s` of
   0.75, 0.50, 0.25 and 0, and changes nothing else: the pooled answers split
   by `has_list`, each shape kept as it is.
3. **Power.** How often round 143's primary passes, at 10, 20, 40 and 60
   answers a cell a side, 2,000 simulated rounds a point. Both sides are
   drawn with replacement from the pooled master answers of each cell. The
   edit side is drawn two ways: **scale**, every answer's prose words times
   `f` for `f` of 1.00, 0.95, 0.90, 0.85 and 0.80; and **share**, each cell's
   list share times `s` as in measure 2, each shape drawn from its own pooled
   answers. Each simulated round runs the registered permutation at 2,000
   resamples, stopped once p can no longer reach 0.05, and fails without one
   if its factor misses 0.90. Run once with the registered median and once
   with mean log words in its place, same gate. Round 143's own factor,
   0.839, is run at 20 reps on the scale model.
4. **Block, disclosed.** The scale grid's `f` of 1.00 and 0.85 at 20 reps,
   with both sides of each simulated round drawn from one master sample of
   20 a cell, chosen at random. If master drifts between samples, this is
   nearer the variance a simultaneous round sees than the pooled draw.

At 2,000 simulated rounds a power figure carries a Monte Carlo standard
error of at most 0.011.

## Decision rules, registered

The design effects are **scale `f` = 0.85** and **share `s` = 0.25**: an
edit worth a round lowers prose words by about the amount round 143 read, or
removes three of every four lists. The 0.90 column is not a design effect,
because a gate that needs the observed factor at or under its own true value
passes about half the time there at any reps.

- **D1, the statistic.** Round 147, if it is on [#615], scores mean log
  words in place of the median when either holds, and keeps the median
  otherwise:
  - at 20 reps, mean log words' power exceeds the median's by at least 0.10
    at **both** design effects, and its pass rate at `f` = 1.00 is 0.07 or
    under; or
  - the median's asymptote at `s` = 0 is above 0.90, so no number of reps
    lets it pass an edit that removes every list and nothing else, while
    mean log words' is at or under 0.90, with the same null condition.
- **D2, the reps.** Round 147, if it is on [#615], buys the smallest reps in
  the grid at which D1's statistic reaches power 0.80 at both design
  effects. If none reaches it by 60, this round records that the registered
  margin cannot be bought at 60 answers a cell a side on these three cells,
  and a round on [#615] has to change the margin or the cells before it is
  registered, saying which.
- **D3, round 143.** If the registered median's power at round 143's factor,
  0.839, at 20 reps is under 0.50, round 143's rejection is recorded as
  uninformative about an effect of the size it read: its edit is not shown
  ineffective. At 0.50 or over, as informative. Round 143's verdict does not
  change either way, and nothing here is a re-score of it; a re-test of its
  edit would be a new round, registered as one.
- **D4, drift.** If measure 1 reads p < 0.05, master's spread between
  samples exceeds sampling at one rules text and one release, so a median
  compared with an earlier sample's, such as round 144's *"above all four
  master readings"*, is not evidence about an edit, and the pooled power
  grid is conservative against a simultaneous round, since it carries
  between-sample variance that simultaneity cancels. At p of 0.05 or over,
  the round records no detectable drift, which is not a finding of none:
  five samples of 10 and 20 is little to detect it with.

## Origin

The question is round 144's, which named master's spread as what a further
wording has to be sized against. I put the design to the delegate targets
through `tools/consult.sh`, naming the edit side's generative model as the
part I was least sure of. DeepSeek did not answer, twice. **Adopted from
Kimi:** the share model and the asymptote, on the argument that a median of
a two-shape mixture moves along one shape's quantiles as the other's share
falls and may never reach the gate under the mechanism the edits act
through; designing on 0.85 rather than 0.90 because of the cap at the
margin; and the block draw as the bracket on pooled draws that carry
between-sample variance. **Adopted from Codex:** running both models and
keeping the median unless mean log words is materially better under both,
which is D1's first clause, and reading the drift test as a warning about
archive-based power rather than about simultaneous rounds, which is D4.
**Not adopted:** Codex's 100,000 permutations a simulated round, because a
pass needs only whether p is under 0.05 and 2,000 resamples resolve that
to about 0.005; and Kimi's decomposition of rounds 143 and 145 into share
and within-shape shifts, because it reads edit sides and this round reads
only master.

## Pre-mortem, registered

The likeliest way this round misleads is that its power figures are
conditional on 80 answers a cell from 16 hours of one release: the pool
fixes each cell's list share and both shapes, and an edit's real
distribution is neither scaled master nor master with fewer lists. Rounds
that use D2's number inherit that. Next is that the drift test reads p
over 0.05 at five small samples and is read as homogeneity, which D4 forbids
but a later reader may not. I expect the registered median to read under
0.50 at round 143's factor, and mean log words to beat it under the share
model and not under the scale model, which would leave D1 on its second
clause.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

Zero calls. The scorer's first run refused every sample, because
`rules_cksum` is stored as a string and `MASTER` was an integer; the
comparison now reads both as strings, which changes no statistic. The grid
then ran in 19 minutes on four processes.

```
## drift: master's samples, per cell
   sample                       replay   n median lists  shadow   n median lists  state    n median lists
   round-140-edit.json                   10  143.2  6/10           10   99.7  4/10           10  105.4  1/10
   round-140-rep-edit.json               10  137.0  6/10           10  107.5  4/10           10   91.5  3/10
   round-143-control.json                20   91.0  6/20           20  105.5  7/20           20   95.0  7/20
   round-144-control.json                20  108.5  7/20           20   80.5  4/20           20  125.3 12/20
   round-145-control.json                20  122.5  9/20           20  121.0  5/20           20   87.5  5/20
   median log words   statistic 0.0615  permutation p = 0.8093  (decides D4)
   mean log words     statistic 0.0245  permutation p = 0.5825  (disclosed)
   list share         statistic 15.9084  permutation p = 0.2028  (disclosed)
## asymptote: population factor when list share falls to s x master's
   median s=0.75 0.921  s=0.50 0.851  s=0.25 0.812  s=0.00 0.794
   mean   s=0.75 0.954  s=0.50 0.911  s=0.25 0.869  s=0.00 0.830
## power: median statistic, pooled master answers, 2000 simulated rounds a point
   scale f=1.00  f=0.95  f=0.90  f=0.85  f=0.80
   n=10   0.052   0.099   0.166   0.285   0.412
   n=20   0.046   0.106   0.205   0.367   0.542
   n=40   0.052   0.121   0.286   0.483   0.704
   n=60   0.051   0.159   0.327   0.575   0.786
   share s=0.75  s=0.50  s=0.25  s=0.00
   n=10   0.108   0.186   0.327   0.462
   n=20   0.130   0.276   0.495   0.671
   n=40   0.183   0.414   0.700   0.882
   n=60   0.225   0.533   0.815   0.944
   smallest n at power 0.80: scale 0.85 -> none <= 60, share 0.25 -> 60
   round 143's factor 0.839 at n=20: 0.414
   block (disclosed), n=20: f=1.00 0.058  f=0.85 0.376
## power: mean statistic, pooled master answers, 2000 simulated rounds a point
   scale f=1.00  f=0.95  f=0.90  f=0.85  f=0.80
   n=10   0.054   0.119   0.239   0.452   0.675
   n=20   0.049   0.170   0.384   0.691   0.912
   n=40   0.022   0.164   0.510   0.858   0.985
   n=60   0.009   0.111   0.525   0.920   0.998
   share s=0.75  s=0.50  s=0.25  s=0.00
   n=10   0.117   0.212   0.388   0.595
   n=20   0.154   0.349   0.604   0.852
   n=40   0.140   0.412   0.747   0.941
   n=60   0.095   0.368   0.798   0.981
   smallest n at power 0.80: scale 0.85 -> 40, share 0.25 -> none <= 60
   round 143's factor 0.839 at n=20: 0.753
   block (disclosed), n=20: f=1.00 0.041  f=0.85 0.688
```

### The rules, applied

- **D1: mean log words replaces the median.** Its first clause holds. At 20
  reps mean log words passes 0.691 against the median's 0.367 at scale
  0.85, +0.324, and 0.604 against 0.495 at share 0.25, +0.109, with a pass
  rate of 0.049 at `f` = 1.00. The second clause does not: the median's
  asymptote at `s` = 0 is 0.794, under the margin.
- **D2: the margin cannot be bought at 60 a side on these cells.** Mean log
  words reaches 0.80 at scale 0.85 by 40 reps (0.858) and does not at share
  0.25 by 60 (0.798, within one Monte Carlo standard error of the bar, and
  read as the rule is written). The median fails the other way round: 0.815
  at share 0.25 by 60, and 0.575 at scale 0.85. A round on [#615] has to
  change the margin or the cells before it is registered, and say which.
- **D3: round 143's rejection is uninformative.** The registered median
  passes 0.414 of rounds at round 143's factor, 0.839, at 20 reps. Its
  closing clause is not shown ineffective, and its verdict stands.
- **D4: no detectable drift.** p = 0.809 on the medians. Master's spread of
  91.0 to 143.2 on `replay` is within what samples of 10 and 20 from one
  distribution produce. The block draw agrees: 0.376 and 0.688 against the
  pooled 0.367 and 0.691.

### Disclosed, deciding nothing

- **Why the margin binds.** On the share model, mean log words' asymptote
  is 0.869 at `s` = 0.25 and 0.911 at 0.50, so the gate sits close to the
  effect's own value. Past 40 reps its power stops rising at 0.25 and falls
  at 0.50 and 0.75, because the observed factor concentrates on a true value
  above 0.90. The registered 0.90 margin is a statement about effect size
  that these effects only just meet; reps do not fix that.
- **The median moves more than the mean under list removal**, 0.794
  against 0.830 at `s` = 0, which is the opposite of the argument the share
  model was adopted on. With a third of answers listing, master's median
  sits high in the no-list shape and falls through it as lists go. The
  median still loses on power at 20 reps under the share model, because a
  median of a two-shape sample is the noisier estimator.
- **The pre-mortem got one of three.** The median read under 0.50 at round
  143's factor, as predicted. Mean log words beat it under both models, not
  only under share, and by most under scale; and D1 fired on its first
  clause, not its second.

## Result

A measuring round, so nothing is accepted or rejected. At round 143's
instrument, 20 answers a cell a side and the registered median, the primary
detects an edit that shortens sonnet's cold feasibility answers by 15% about
one time in three, and the one round that read an effect that size
(round 143, factor 0.839) was rejected on a test that passes it 0.41 of the
time. Master's sample-to-sample spread shows no drift beyond sampling,
which five small samples can only fail to detect. Mean log words is the
better statistic at both design effects at every rep count up to 40.
Neither statistic reaches power 0.80 at both design effects at 60
answers a cell under the 0.90 margin, so round 147, if it is on [#615], has
to register a different margin or more cells, and score mean log words.

[#615]: https://github.com/JordanMPDS/laconic/issues/615
