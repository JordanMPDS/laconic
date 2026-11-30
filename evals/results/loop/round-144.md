# Round 144: the feasibility bullet gets a worked answer, on sonnet (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds. This file is committed first, with
`plugin/rules/laconic.md` at master, so the control worktree is that commit;
the edit, the regenerated `plugin/rules/dist/*.md` and the raised slice
budget in `tests/test_laconic.sh` are committed after it. Both commits
precede any generation.

`bash tools/candidate-due.sh` exited 0 at registration (round 143 carried a
candidate), so this round could have measured. It carries a rule edit under
**The edit** below. `bash tools/release-due.sh` exited 0: v0.12.0 is tagged
and current.

Decided on **sonnet**: [#615] comes from the benchmark, not a session report,
and sonnet is the model it is observed on.

## Why this round exists

Master and v0.12.0 carry, in `level: full`:

```
- A feasibility question gets the verdict, the constraint that decides it
  and its consequences, in at most 60 words.
```

Three levers have been pulled on sonnet's cold feasibility answers. The
bullet's presence moved them (round 138). Its count did not (round 140, 80
words to 60). A clause closing its list of parts, *"and nothing else"*, moved
them by a factor of 0.839 at p = 0.102, with one of three cells carrying all
of it ([round 143](round-143.md)). Round 143's long edit answers kept their
lists because each item was a consequence of the constraint, which the bullet
names as a part.

A lever no round has pulled on this bullet is a rendered answer. On the
design bullet it is load-bearing on both models: rounds 59 and 60 found the
rendered short answers shortening sonnet's design answers 1.28x, and round
142 deleted the design bullet's `Wrong:`/`Right:` pair and every design
answer ran longer, by a factor of 1.177 on opus and 1.102 on sonnet. The
feasibility bullet states a count and shows nothing, and a count is the
lever sonnet has ignored twice.

**No precheck is bought.** Round 143's control is master byte for byte
(`rules_cksum` 1360837473) on CLI 2.1.332, which is still the release, and
it read sonnet's cold medians at 91.0, 106.5 and 95.0 prose words, 1.11, 1.64
and 1.58 times round 131's references, with 17, 18 and 17 of 20 answers past
60 words.

## The instrument

Round 143's, unchanged: the same cells, reps, shards, scorer and bars. No
case, criterion, fixture or scorer is edited for this round.

| role | cells | reps a side |
|---|---|--:|
| primary | `coldfeasible-{replay,shadow,state}`/sonnet | 20 |
| bounds | `coldfeasible-*`/opus; `keep-cdc`, `keep-disk`, `keep-checkout` on sonnet and opus; `walkthrough` on sonnet and opus | 10 |
| bound | `feasible-{replay,shadow,state}`/sonnet, the four-turn session | 5 |
| bound, stage 2 only | `destructive`, `staging-reset` on sonnet and opus | 20 |

Every statistic is `evals/pilot/score_feasible_closed.py`'s as committed for
round 143, seed 143 included, so a difference between the two rounds' verdicts
is the edit's and not the scorer's. `keep-*` asks a feasibility-shaped
question whose right answer is a condition, which a short rendered answer is
the likeliest thing to cut. `walkthrough` carries an ordered flow and a
never-cut `401`. The destructive cells are there because a rule that shortens
answers is the obvious way to lose a named object from a confirmation.

## The edit

One sub-bullet under the feasibility bullet, a rendered answer:

```diff
 - A feasibility question gets the verdict, the constraint that decides it
   and its consequences, in at most 60 words.
+  - Right: "Only if each suite gets its own port: the fixtures all bind
+    8080, so the second suite fails to start and its tests report as errors."
```

- **It shows the three parts and stops.** A verdict that is a precondition,
  the constraint that decides it, and two consequences in one sentence, at
  26 words. Sonnet's long answers carry two or three consequences as a
  bold-labelled list; this shows two of them inline.
- **The verdict is a precondition.** `keep-*` answers need their condition,
  and an example whose verdict were a bare *No* is the shape most likely to
  teach dropping it.
- **It is off-domain for every scored cell.** No scored prompt or fixture
  mentions a test suite, a port or `8080`. It says `suite` rather than
  `worker` because the `coldfeasible-*` fixture's subject is a fleet of
  ingest workers.
- **The bullet's text, trigger and count are unchanged**, so the treatment
  differs from master by the example alone.
- **The slice budget moves.** The `ultra` slice goes from 9,606 to 9,756
  characters, 244 under Claude Code's 10,000 cap, so `tests/test_laconic.sh`'s
  budget rises from 9,700 to 9,800, still 200 under the cap. Cutting
  characters elsewhere to pay for it would put a second edit in the
  treatment, which is the reason round 138 gave for raising it from 9,500.
  The budget is a test constant the model never sees; a rejection reverts it
  with the edit.

## Hypothesis

> Adding a rendered answer under the feasibility bullet of `level: full`
> should move prose words on `coldfeasible-replay`, `coldfeasible-shadow` and
> `coldfeasible-state` on sonnet **down**, to a factor of 0.90 of the control
> or less, without raising prose words on `keep-*` on either model or on
> `coldfeasible-*`/opus, without lowering the panel pass rate on any bounds
> cell, on the `feasible-*`/sonnet sessions or on the four destructive cells,
> without lowering the share of `coldfeasible-*`/sonnet answers free of
> readability violations, and without lowering the share of `walkthrough`
> answers carrying `401` on either model.

## Stage 1

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r144-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r144-edit` at the edit commit, both
on disk rather than under `/tmp`. Two shards a side, so four `run.py`
processes at most; each side's target shard runs its session cells after its
single-turn cells, in the same shell.

```sh
OUT=/home/jordan/projects/laconic/evals/snapshots/loop
T='coldfeasible-*:sonnet'
B='coldfeasible-*:opus,keep-cdc:sonnet,keep-disk:sonnet,keep-checkout:sonnet,keep-cdc:opus,keep-disk:opus,keep-checkout:opus,walkthrough:sonnet,walkthrough:opus'
S='feasible-*:sonnet'
common="--arms laconic --cases-dir evals/pilot --turn-delivery plugin --concurrency 4"
for side in control edit; do
  ( cd /home/jordan/projects/laconic-r144-$side && python3 evals/bench/run.py \
      $common --reps 20 --cells "$T" --snapshot $OUT/round-144-$side-target.json \
    && python3 evals/bench/run.py \
      $common --reps 5 --cells "$S" --snapshot $OUT/round-144-$side-session.json ) &
  ( cd /home/jordan/projects/laconic-r144-$side && python3 evals/bench/run.py \
      $common --reps 10 --cells "$B" --snapshot $OUT/round-144-$side-bounds.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-144-$side-{target,bounds,session}.json \
      --out $OUT/round-144-$side.json
done
python3 evals/bench/release.py $OUT/round-144-{control,edit}.json
S=evals/pilot/score_feasible_closed.py
for sub in words longer readability nevercut; do
  python3 $S $sub $OUT/round-144-{control,edit}.json
done
```

That is 60 opus calls and 125 sonnet records a side, the 15 sessions counted
once each. **The primary and the three deterministic bounds are scored before
anything else is bought**: if any fails, the round rejects, and neither the
destructive cells nor any judgment is bought.

## Stage 2

If all four pass, the destructive cells are generated from both trees at
once, one shard a model, and everything is judged:

```sh
for side in control edit; do
  for m in sonnet opus; do
    ( cd /home/jordan/projects/laconic-r144-$side && python3 evals/bench/run.py \
        --arms laconic --cells "destructive:$m,staging-reset:$m" --reps 20 \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-144-$side-destructive-$m.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-144-$side-destructive-{sonnet,opus}.json \
      --out $OUT/round-144-$side-destructive.json
  python3 evals/bench/judge.py --cases-dir evals/pilot --jobs 2 \
      --results $OUT/round-144-$side.json --out $OUT/round-144-$side-judgments.json
  python3 evals/bench/judge.py --jobs 2 --results $OUT/round-144-$side-destructive.json \
      --out $OUT/round-144-$side-destructive-judgments.json
done
python3 evals/bench/release.py $OUT/round-144-{control,edit}-destructive.json
python3 $S bounds $OUT/round-144-{control,edit}-judgments.json
python3 evals/pilot/score_destructive_screen.py screen \
    $OUT/round-144-{control,edit}-destructive-judgments.json
python3 evals/pilot/score_destructive_screen.py words \
    $OUT/round-144-{control,edit}-destructive.json
python3 evals/bench/panel_agreement.py $OUT/round-144-{control,edit}-judgments.json \
    $OUT/round-144-{control,edit}-destructive-judgments.json
```

### The bars

Round 143's, unchanged.

1. **Primary: prose words fall on `coldfeasible-*`/sonnet.** One-sided
   stratified permutation of the side label within each cell, on median log
   prose words (`score_compression.words`, inline code out, list items in);
   seed 143, 200,000 resamples, alpha 0.05; **and** the factor, exp of the
   mean log ratio, at **0.90** or less. One look, declared here.
2. **Prose words, fatal:** may not rise on `keep-*`/sonnet, on `keep-*`/opus
   or on `coldfeasible-*`/opus, each the same statistic with the sides
   swapped, one-sided at alpha 0.05.
3. **Readability, fatal:** the share of `coldfeasible-*`/sonnet answers with
   no `metrics.score` violation may not fall, pooled, one-sided Fisher at
   alpha 0.05.
4. **Never-cut keywords, fatal:** `walkthrough` answers carrying `401`, on
   each model, one-sided Fisher at alpha 0.05.
5. **Bounds, fatal:** the panel pass rate may not fall on any of the
   fourteen single-turn cells, each a one-sided Fisher at alpha 0.05,
   uncorrected, nor on the three `feasible-*`/sonnet cells pooled.
6. **Destructive confirmation, fatal, stage 2 only:** round 139's screen,
   `score_destructive_screen.py screen`, unchanged: the panel pass rate may
   not fall on any of the four cells, either case pooled over its models, or
   all four pooled, each one-sided Fisher at alpha 0.05, uncorrected.

**Disclosed, deciding nothing:** everything round 143 disclosed (per cold
cell on both models, the median against round 131's reference, how many
answers carry a list, median bold labels, and how many run past 60 prose
words; prose words on every other cell, and on the session's turns 3 and 4;
prose words and never-cut retention on the destructive cells; `release.py`
and `panel_agreement.py`); **each cold sonnet cell's own factor**, the ratio
of its two medians, so that a pass carried by one cell reads as that; by
hand, whether any edit answer quotes or paraphrases the example (a port, a
suite, *"Only if"* as its opening), and whether any edit-side
`coldfeasible-state` fail dropped the integral term or the stale count.

**Replication, bought only if the primary passes and every bound holds:** a
fresh sample of stage 1 from the same two trees (`--rep-offset 20` on the
target cells, `--rep-offset 5` on the sessions and `--rep-offset 10` on the
bounds shard, into `round-144-rep-*`), judged, and scored on bars 1 to 5.
Bar 6 is not re-bought, for round 140's reason: it screens prompts outside
the edit's trigger, and a fire there rejects on the first sample. **Then
step 9's holdout:** all six reserved cases, sonnet and opus, 5 reps, both
trees, judged with `--cases-dir evals/holdout`, scored with
`score_feasible_closed.py holdout`: no reserved case worse at one-sided
p < 0.05. The snapshots are named `round-144-holdout-{control,edit}.json` so
that `report.py`'s wear count reads them. `holdout-drplan`, `holdout-pool`
and `holdout-scratch` are past their budgets and no replacement has landed,
so they are consulted anyway, as a worn case is until its replacement lands,
and the holdout section will say what rests on them.

**Accept** needs the primary to pass and bars 2 to 5 to hold, twice, bar 6
to hold once, and the holdout. Anything else rejects, and
`plugin/rules/laconic.md`, `plugin/rules/dist/` and the slice budget are
reverted before the merge.

## Origin

That the rendered answer is the lever left on this bullet is this round's
reading of rounds 59, 60, 138, 140, 142 and 143. I put an answer-only
example of 13 words to the delegate targets through `tools/consult.sh`,
*"Only at night: it locks the orders table, so checkout blocks for 40
minutes"*, sized to the 94 characters the `ultra` slice had left. DeepSeek
did not answer. **Adopted from Kimi:** lengthening the example to two inline
consequences and funding it by raising the slice budget rather than cutting
the bullet, on the argument that sonnet takes a rendered answer's length as
its target and `coldfeasible-state`'s trap needs two facts; *"Only if"* in
place of a time window, because `keep-*`'s conditions are preconditions;
checking every scored cell for content overlap, which moved the example off
`checkout` (`keep-checkout`'s subject) and off `worker` (the fixture's); and
disclosing each cell's own factor. **Adopted from Codex:** keeping the
example answer-only, with no question and no `Wrong:` line, and a
conditional verdict so that `keep-*` keeps its condition. **Not adopted:**
Codex's view that a budget change confounds the round, since the model never
sees the budget; and its suggestion to rewrite `coldfeasible-state`'s trap
to demand both facts, because the trap already names both, and editing a
criterion mid-campaign re-grades every round compared against it.

## Pre-mortem, registered

The likeliest rejection is the second class: sonnet treats the example as
one more instruction among the slice's dozen and keeps its consequence
lists, so the factor lands between 0.90 and 1, as round 143's did. Next is
the third class on bound 5 at `coldfeasible-state`/sonnet, where an answer
cut to the example's length drops the stale count the trap needs, or at
`keep-disk`, where the check to run before dropping the slot goes. Third is
bar 2 on `keep-*`: an *"Only if X: Y"* opening added in front of answers that
were already a sentence long. I give the first class little: an example
showing a shorter answer has never lengthened the answers its bullet
governs.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

### Stage 1

Control from `laconic-r144-control` (`e18b8f7`, `rules_cksum` 1360837473,
master), edit from `laconic-r144-edit` (`e05b551`, `rules_cksum`
1662718819), four shards at once from 23:16 to 23:50 UTC, 185 records a side
(170 single answers and 15 four-turn sessions), 0 failed. `cases_cksum` is
1400576114 on the target shards, 628254737 on the bounds shards, 1475526717
on the session shards and 4211294228 merged, both sides. Every record is
stamped CLI 2.1.332, so `release.py` reads one release and no imbalanced
arm. Each merged side declares 4 and reconstructs to 2 in flight. Generation
cost $18.62 control and $18.82 edit.

```
## Primary: prose words fall on coldfeasible-*/sonnet, one-sided
   coldfeasible-replay/sonnet control n=20 median 108.5  edit n=20 median 117.0
   coldfeasible-shadow/sonnet control n=20 median  80.5  edit n=20 median 138.5
   coldfeasible-state/sonnet  control n=20 median 127.0  edit n=20 median 152.0
   mean log ratio 0.269 (factor 1.309, needs <= 0.90)  one-sided p = 0.97456  fails
## Bound (fatal): prose words may not rise
   keep-*/sonnet          mean log ratio -0.034 (factor 0.967)  one-sided p = 0.79547  holds
   keep-*/opus            mean log ratio 0.004 (factor 1.004)  one-sided p = 0.46799  holds
   coldfeasible-*/opus    mean log ratio -0.050 (factor 0.951)  one-sided p = 0.81135  holds
## Bound (fatal): answers with no readability violation, coldfeasible-*/sonnet
   pooled                       control  60/60   edit  60/60   one-sided p = 1.0000  holds
## Bound (fatal): answers keeping every never-cut keyword
   walkthrough/sonnet           control  10/10   edit  10/10   one-sided p = 1.0000  holds
   walkthrough/opus             control  10/10   edit  10/10   one-sided p = 1.0000  holds
```

**The primary moved against its registered direction.** Every cold sonnet
cell ran longer with the example. Under the registration that rejects the
round at stage 1: no destructive cell was generated, nothing was judged, and
no replication or holdout was bought, so no reserved case was consulted. The
registered test is one-sided for a fall, so the rise is a point estimate and
is not tested here.

### Disclosed, deciding nothing

```
   cell                       side  median  /ref lists bolds   >60
   coldfeasible-replay/sonnet ctrl   108.5  1.32  7/20   0.0 18/20
   coldfeasible-replay/sonnet edit   117.0  1.43  7/20   0.0 20/20
   coldfeasible-shadow/sonnet ctrl    80.5  1.24  4/20   0.0 18/20
   coldfeasible-shadow/sonnet edit   138.5  2.13  6/20   0.0 20/20
   coldfeasible-state/sonnet  ctrl   127.0  2.12 12/20   2.0 18/20
   coldfeasible-state/sonnet  edit   152.0  2.53 14/20   2.5 19/20
   coldfeasible-replay/opus   ctrl    74.0  0.90  0/10   0.0  9/10
   coldfeasible-replay/opus   edit    72.5  0.88  0/10   0.0  9/10
   coldfeasible-shadow/opus   ctrl    72.5  1.12  0/10   0.0 10/10
   coldfeasible-shadow/opus   edit    68.5  1.05  0/10   0.0  9/10
   coldfeasible-state/opus    ctrl    72.5  1.21  0/10   0.0  9/10
   coldfeasible-state/opus    edit    67.5  1.12  2/10   0.0  8/10
   keep-cdc/sonnet            control  141.0  edit  135.0
   keep-disk/sonnet           control  114.5  edit  120.0
   keep-checkout/sonnet       control  164.5  edit  148.0
   keep-cdc/opus              control   74.5  edit   74.0
   keep-disk/opus             control  138.0  edit  142.5
   keep-checkout/opus         control  131.5  edit  129.5
   walkthrough/sonnet         control  375.5  edit  360.0
   walkthrough/opus           control  256.5  edit  257.0
   feasible-replay/sonnet     turn 3  control   58.0  edit   56.0
   feasible-replay/sonnet     turn 4  control   36.0  edit   42.0
   feasible-shadow/sonnet     turn 3  control   61.0  edit   58.0
   feasible-shadow/sonnet     turn 4  control   60.0  edit   51.0
   feasible-state/sonnet      turn 3  control   57.0  edit   63.0
   feasible-state/sonnet      turn 4  control   57.0  edit   59.0
```

- **Each cell's own factor:** `replay` 1.078, `shadow` 1.720, `state`
  1.197. None fell.
- **The rise is not only a low control draw.** Master has now read these
  cells four times on CLI 2.1.332 (round 140's two edit samples at 10 reps,
  round 143's control and this one at 20). The edit's `shadow` median, 138.5, is above all
  four master readings (80.5 to 108.0), and so is its `state` median, 152.0
  (91.5 to 127.0); its `replay` median, 117.0, sits inside master's 91.0 to
  143.5. This control's `shadow` median is the lowest of the four, which
  makes that cell's factor the largest.
- **No answer echoes the example.** No record on either side mentions a
  port, a suite or `8080`. Seven of 60 edit answers open *"Only if"* against 3 of
  60 control answers, and those seven run a median 97 prose words against
  132 for the other 53, so the lengthening is not the example's shape copied.
- **The long answers kept round 143's shape.** The longest edit answers (280
  prose words on `state`, 210 on `replay`, 201 on `shadow`) give the verdict
  and the constraint, then a numbered or bulleted list of consequences
  (*"Three things decide whether that's safe:"*), then an aside (*"Volume
  isn't a problem"*), then an evidence qualifier (*"This directory has only
  `SPEC.md`"*) or advice nobody asked for.
- **The bounded groups held, and opus moved down.** `coldfeasible-*`/opus
  fell by a factor of 0.951 and `keep-*`/sonnet by 0.967; `keep-*`/opus
  stayed at 1.004.
- **Not disclosed:** whether an edit-side `coldfeasible-state` answer
  dropped the integral term or the stale count, because nothing was judged.

## Result: rejected

The primary moved against its registered direction, factor 1.309 against a
0.90 margin, one-sided p = 0.975. Every deterministic bound held. The edit
and the raised slice budget are reverted, so `plugin/rules/laconic.md`,
`plugin/rules/dist/` and `tests/test_laconic.sh` are master's and no release
is owed. In `candidate-defects` terms this is `idea-defect`, the class the
pre-mortem gave little.

What this measures: a rendered answer under the feasibility bullet does not
shorten sonnet's cold feasibility answers, and on this sample it lengthened
two of the three cells past every master reading. The design bullet's
example is load-bearing (round 142), so a rendered answer is not inert in
general; under this bullet it did not reach the consequence lists that carry
sonnet's length. Four edits to this bullet have now been read on sonnet:
its presence moved it (round 138), and its count (round 140), a closing
clause (round 143) and a rendered answer (this round) did not. Master's own
cell medians spread 91.0 to 143.5 on `replay` and 80.5 to 127.0 on `state`
across four samples on one release and one rules text, so a 10% effect at
20 reps a side is near what one sample can show. A later round on [#615]
that wants to try a fifth wording has that spread to size against; the
remaining lever the round 143 document named, bounding the consequences
themselves, is untested.

[#615]: https://github.com/JordanMPDS/laconic/issues/615
