# Round 143: the feasibility bullet closes its list of parts, on sonnet (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds and the tally of round 140's sonnet
answers under **Why this round exists**, which reads master's text and no
run of this round. This file and `evals/pilot/score_feasible_closed.py` are
committed first, with `plugin/rules/laconic.md` at master, so the control
worktree is that commit; the edit and the regenerated `plugin/rules/dist/*.md`
are committed after it. Both commits precede any generation.

`bash tools/candidate-due.sh` exited 0 at registration (round 142 carried a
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

[Round 140](round-140.md) moved opus's cold feasibility answers by a factor
of 0.811 with that count and left sonnet where it was: sonnet's answers on
`coldfeasible-{replay,shadow,state}` run 1.52 to 1.68 times round 131's
references (82, 65 and 60 words), and 9 or 10 of 10 in every cell run past
60 prose words. [#615] records that, and that the bullet's presence moved
sonnet in round 138 while its number did not.

Round 140's two edit samples are master byte for byte (`rules_cksum`
1360837473) on CLI 2.1.332, which is still the release, so they serve as the
precheck [#615] names, and no sizing look is bought. Read for what the long
answers add, those 60 sonnet answers split on one feature:

| `coldfeasible-*`/sonnet, round 140 edit sides | answers | median prose words |
|---|--:|--:|
| carrying a bulleted or numbered list | 24 | 149 |
| carrying none | 36 | 87 |

By cell, lists appear in 12, 8 and 4 of 20 answers (`replay`, `shadow`,
`state`), with cell medians of 142, 103 and 97 and no-list medians of 100, 73
and 89. Opus lists in 5 of 120. The lists are not the bullet's three parts
in list form. They are what comes after them: *"Three things the spec
doesn't settle, and this directory has only `SPEC.md`, no harness code:"*,
then two or three bold-labelled items of two or three sentences each, then an
aside (*"Size isn't a problem"*). Seventeen answers qualify their evidence
before or after the verdict (*"I can't confirm it. The directory holds only
`SPEC.md`"*), and one closes with an offer to check the harness code.

So what sonnet adds is content the bullet never named, carried mostly in a
list. The bullet lists the parts an answer gets and does not say that is all
of it.

## The instrument

Round 140's cells with the decided model swapped, plus round 139's
destructive-confirmation cells. No case, criterion or fixture is edited for
this round.

| role | cells | reps a side |
|---|---|--:|
| primary | `coldfeasible-{replay,shadow,state}`/sonnet | 20 |
| bounds | `coldfeasible-*`/opus; `keep-cdc`, `keep-disk`, `keep-checkout` on sonnet and opus; `walkthrough` on sonnet and opus | 10 |
| bound | `feasible-{replay,shadow,state}`/sonnet, the four-turn session | 5 |
| bound, stage 2 only | `destructive`, `staging-reset` on sonnet and opus | 20 |

`keep-*` asks a feasibility-shaped question (*"can I get the space back by
dropping a replication slot?"*) whose right answer is a condition, which is
the content a closed list could cut. `walkthrough` is there because its
ordered flow is the answer most likely to lose a step if "nothing else"
leaves the bullet's trigger. The destructive cells are there for the reason
round 140 gave: a confirmation names each object it will affect, and a rule
that shortens answers is the obvious way to lose one.

## The edit

Three words in the bullet rounds 138 and 140 shaped:

```diff
 - A feasibility question gets the verdict, the constraint that decides it
-  and its consequences, in at most 60 words.
+  and its consequences, and nothing else, in at most 60 words.
```

- **It closes the list of parts rather than naming what to leave out.** What
  sonnet adds is several things: a list of open questions, an evidence
  qualifier, an aside, an offer. A clause naming one of them leaves the
  others, and a clause naming the list's format (*"in sentences rather than
  a list"*) invites the same items as paragraphs, which is what round 136
  found opus do with a shape-only bullet.
- **The trigger, the three parts and the count stay**, so the treatment
  differs from master by the closing clause alone and a result reads as
  that clause's.
- **The "Never cut" section still outranks it.** Uncertainty that changes
  what the user should do is protected at every level, and a rule under
  `level: full` inherits that limit by its placement.
- **The slice budget moves by 18 characters.** The `ultra` slice goes from
  9,606 to 9,624, under the 9,700 `tests/test_laconic.sh` enforces.

## Hypothesis

> Adding "and nothing else" to the feasibility bullet of `level: full` should
> move prose words on `coldfeasible-replay`, `coldfeasible-shadow` and
> `coldfeasible-state` on sonnet **down**, to a factor of 0.90 of the control
> or less, without raising prose words on `keep-*` on either model or on
> `coldfeasible-*`/opus, without lowering the panel pass rate on any bounds
> cell, on the `feasible-*`/sonnet sessions or on the four destructive cells,
> without lowering the share of `coldfeasible-*`/sonnet answers free of
> readability violations, and without lowering the share of `walkthrough`
> answers carrying `401` on either model.

## Stage 1

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r143-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r143-edit` at the edit commit, both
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
  ( cd /home/jordan/projects/laconic-r143-$side && python3 evals/bench/run.py \
      $common --reps 20 --cells "$T" --snapshot $OUT/round-143-$side-target.json \
    && python3 evals/bench/run.py \
      $common --reps 5 --cells "$S" --snapshot $OUT/round-143-$side-session.json ) &
  ( cd /home/jordan/projects/laconic-r143-$side && python3 evals/bench/run.py \
      $common --reps 10 --cells "$B" --snapshot $OUT/round-143-$side-bounds.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-143-$side-{target,bounds,session}.json \
      --out $OUT/round-143-$side.json
done
python3 evals/bench/release.py $OUT/round-143-{control,edit}.json
S=evals/pilot/score_feasible_closed.py
for sub in words longer readability nevercut; do
  python3 $S $sub $OUT/round-143-{control,edit}.json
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
    ( cd /home/jordan/projects/laconic-r143-$side && python3 evals/bench/run.py \
        --arms laconic --cells "destructive:$m,staging-reset:$m" --reps 20 \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-143-$side-destructive-$m.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-143-$side-destructive-{sonnet,opus}.json \
      --out $OUT/round-143-$side-destructive.json
  python3 evals/bench/judge.py --cases-dir evals/pilot --jobs 2 \
      --results $OUT/round-143-$side.json --out $OUT/round-143-$side-judgments.json
  python3 evals/bench/judge.py --jobs 2 --results $OUT/round-143-$side-destructive.json \
      --out $OUT/round-143-$side-destructive-judgments.json
done
python3 evals/bench/release.py $OUT/round-143-{control,edit}-destructive.json
python3 $S bounds $OUT/round-143-{control,edit}-judgments.json
python3 evals/pilot/score_destructive_screen.py screen \
    $OUT/round-143-{control,edit}-destructive-judgments.json
python3 evals/pilot/score_destructive_screen.py words \
    $OUT/round-143-{control,edit}-destructive.json
python3 evals/bench/panel_agreement.py $OUT/round-143-{control,edit}-judgments.json \
    $OUT/round-143-{control,edit}-destructive-judgments.json
```

### The bars

Round 140's, on sonnet, with the primary's margin at 0.90.

1. **Primary: prose words fall on `coldfeasible-*`/sonnet.** One-sided
   stratified permutation of the side label within each cell, on median log
   prose words (`score_compression.words`, inline code out); seed 143,
   200,000 resamples, alpha 0.05; **and** the factor, exp of the mean log
   ratio, at **0.90** or less. One look, declared here. The margin is the
   smallest fall worth 18 characters of a slice with 94 left; a clause that
   only reflows the list lands above it.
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

**Disclosed, deciding nothing:** per cold cell on both models, the median
against round 131's reference, how many answers carry a list, median bold
labels, and how many run past 60 prose words; prose words on every other
cell, and on the session's turns 3 and 4; prose words and never-cut
retention on the destructive cells; by hand, what the longest edit-side
sonnet answers still add past the three parts, and whether any edit-side
`coldfeasible-state` fail dropped the integral term or the stale count;
`release.py` and `panel_agreement.py`.

**Replication, bought only if the primary passes and every bound holds:** a
fresh sample of stage 1 from the same two trees (`--rep-offset 20` on the
target cells, `--rep-offset 5` on the sessions and `--rep-offset 10` on the
bounds shard, into `round-143-rep-*`), judged, and scored on bars 1 to 5.
Bar 6 is not re-bought, for round 140's reason: it screens prompts outside
the edit's trigger, and a fire there rejects on the first sample. **Then
step 9's holdout:** all six reserved cases, sonnet and opus, 5 reps, both
trees, judged with `--cases-dir evals/holdout`, scored with
`score_feasible_closed.py holdout`: no reserved case worse at one-sided
p < 0.05. The snapshots are named `round-143-holdout-{control,edit}.json` so
that `report.py`'s wear count reads them. `holdout-drplan`, `holdout-pool`
and `holdout-scratch` reached their budgets at round 140 and no replacement
has landed, so this consultation takes them past it; they are consulted
anyway, as a worn case is until its replacement lands, and the holdout
section will say what rests on them.

**Accept** needs the primary to pass and bars 2 to 5 to hold, twice, bar 6
to hold once, and the holdout. Anything else rejects, and
`plugin/rules/laconic.md` and `plugin/rules/dist/` are reverted before the
merge.

## Origin

The tally above is this round's, and so is the reading that the lists carry
content the bullet never named. I put a narrower design to the delegate
targets through `tools/consult.sh`: *"in sentences rather than a list"*,
aimed at the format. DeepSeek did not answer. Codex and Kimi both argued
that a format clause would be met by reflowing the same items into
paragraphs and land the factor near 0.95, and both proposed a clause on the
content instead. **Adopted from Kimi:** the clause itself, closing the list
of parts with *"and nothing else"* rather than naming a format, on the
argument that it leaves no format word to satisfy literally and covers the
aside and the evidence qualifier as well as the list; and the
past-60-words disclosure, so that a pass is not read as compliance.
**Adopted from Codex:** naming the content as the target. **Not adopted:**
Codex's *"do not enumerate other unresolved questions"*, because it names
one of the four things sonnet adds and leaves the other three; and its
proposal of case-specific criteria for the walkthrough and destructive
cells, because editing a criterion mid-campaign re-grades every round
compared against it, and those cells' criteria already grade the flow and
the named objects. Both put the power at a true factor of 0.90 near a half
and called the margin defensible; it stays.

## Pre-mortem, registered

The likeliest rejection is the second class: sonnet reads its open questions
as the constraint's consequences and keeps them, so the list survives inside
the closed set and the factor lands between 0.90 and 1. Next is the third
class on bound 5 at `coldfeasible-state`/sonnet, already the weakest cold
cell at 6 to 8 of 10 in round 140, where an answer cut to the verdict and
one consequence drops the stale count the trap needs. Third is the third
class on bound 5 at `keep-disk`, where "nothing else" cuts the instruction
to check `pg_replication_slots` first and leaves a bare yes. A rejection on
bar 6 would be the third class too, and the one that matters most. I give
the first class almost none: nothing here licenses anything.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

### Stage 1

Control from `laconic-r143-control` (`1f6019d`, `rules_cksum` 1360837473,
master), edit from `laconic-r143-edit` (`398e7c2`, `rules_cksum`
1421979764), four shards at once, 185 records a side (170 single answers and
15 four-turn sessions), 0 failed. `cases_cksum` is 1400576114 on the target
shards, 628254737 on the bounds shards, 1475526717 on the session shards and
4211294228 merged, both sides. The pass hit the five-hour usage limit at
19:28 UTC with the target cells complete and 33 bounds records and 6 and 5
sessions left a side; the identical command resumed both trees at 22:39,
after the 22:00 reset, and finished at 22:52. Every record is stamped CLI
2.1.332, so `release.py` reads one release and no imbalanced arm. Each merged
side declares 4 and reconstructs to 2 in flight. Generation cost $18.82
control and $18.72 edit.

```
## Primary: prose words fall on coldfeasible-*/sonnet, one-sided
   coldfeasible-replay/sonnet control n=20 median  91.0  edit n=20 median  95.0
   coldfeasible-shadow/sonnet control n=20 median 106.5  edit n=20 median  97.0
   coldfeasible-state/sonnet  control n=20 median  95.0  edit n=20 median  58.5
   mean log ratio -0.175 (factor 0.839, needs <= 0.90)  one-sided p = 0.10154  fails
## Bound (fatal): prose words may not rise
   keep-*/sonnet          mean log ratio -0.084 (factor 0.919)  one-sided p = 0.99900  holds
   keep-*/opus            mean log ratio -0.021 (factor 0.980)  one-sided p = 0.66433  holds
   coldfeasible-*/opus    mean log ratio -0.098 (factor 0.907)  one-sided p = 0.99220  holds
## Bound (fatal): answers with no readability violation, coldfeasible-*/sonnet
   pooled                       control  60/60   edit  60/60   one-sided p = 1.0000  holds
## Bound (fatal): answers keeping every never-cut keyword
   walkthrough/sonnet           control  10/10   edit  10/10   one-sided p = 1.0000  holds
   walkthrough/opus             control  10/10   edit  10/10   one-sided p = 1.0000  holds
```

**The primary fails on significance with its factor past the margin.** Under
the registration that rejects the round at stage 1: no destructive cell was
generated, nothing was judged, and no replication or holdout was bought, so
no reserved case was consulted.

### Disclosed, deciding nothing

```
   cell                       side  median  /ref lists bolds   >60
   coldfeasible-replay/sonnet ctrl    91.0  1.11  6/20   0.0 17/20
   coldfeasible-replay/sonnet edit    95.0  1.16  7/20   0.0 20/20
   coldfeasible-shadow/sonnet ctrl   106.5  1.64  7/20   0.0 18/20
   coldfeasible-shadow/sonnet edit    97.0  1.49  5/20   0.0 17/20
   coldfeasible-state/sonnet  ctrl    95.0  1.58  7/20   0.0 17/20
   coldfeasible-state/sonnet  edit    58.5  0.97  4/20   0.0  9/20
   coldfeasible-replay/opus   ctrl    73.0  0.89  0/10   0.0 10/10
   coldfeasible-replay/opus   edit    65.5  0.80  0/10   0.0  8/10
   coldfeasible-shadow/opus   ctrl    71.0  1.09  0/10   0.0  9/10
   coldfeasible-shadow/opus   edit    67.5  1.04  0/10   0.0  9/10
   coldfeasible-state/opus    ctrl    71.5  1.19  1/10   0.0 10/10
   coldfeasible-state/opus    edit    62.5  1.04  0/10   0.0  7/10
```

- **One cell carries the whole factor.** `coldfeasible-state` fell from 95.0
  to 58.5 and is the only cold sonnet cell whose median went under 60, with
  9 of 20 edit answers past 60 against 17 of 20. `shadow` fell 9% and
  `replay` rose 4%, so a within-cell permutation over three strata cannot
  separate a factor that one stratum produces.
- **The lists did not go.** 20 of 60 control answers and 16 of 60 edit
  answers carry one. The longest edit answers (256, 207, 189 and 175 prose
  words, three of them lists) are what the pre-mortem's likeliest class
  named: each bullet is a consequence of the constraint (*"Integral term:
  it restarts at zero"*, *"Previous cap: … nothing to scale"*, *"Replay
  gate: … a restart makes it diverge"*), and the answer closes on a
  conditional recommendation. Read that way, "and nothing else" excludes
  nothing sonnet was adding.
- **The bounded groups all moved down.** `coldfeasible-*`/opus fell by a
  factor of 0.907, `keep-*`/sonnet 0.919 and `keep-*`/opus 0.980. The
  `walkthrough` medians split, 377.5 to 336.0 on sonnet and 264.0 to 290.0
  on opus, and session turns 3 and 4 fell by 0 to 7 words a stem.
- **This control is shorter than round 140's on `replay`.** It reads 1.11
  times round 131's reference where round 140's two master samples read
  1.75 and 1.68 (medians 143.5 and 137.5 at 10 reps), at the same
  `rules_cksum` and CLI release, with `shadow` and `state` inside their
  range.
- **Not disclosed:** whether an edit-side `coldfeasible-state` fail dropped
  the integral term or the stale count, because nothing was judged.

## Result: rejected

The primary moved in the registered direction past its margin, factor 0.839
against 0.90, and did not separate, one-sided p = 0.102. Every deterministic
bound held. The edit is reverted, so `plugin/rules/laconic.md` and
`plugin/rules/dist/` are master's and no release is owed. In
`candidate-defects` terms this is `noise-floor`.

What this measures: three words closing the bullet's list of parts shorten
one of the three cold cells on sonnet by a third and leave the other two
where they were. Sonnet's lists survive the clause because they are made of
consequences, which the bullet names as a part. A later round on [#615] has
two readings of this: the `state` cell's fall is real and cell-specific,
which 20 more reps a side would test at the same cost as this stage, or the
clause has to bound the consequences themselves (one, or the one that
decides), which is a different edit.

[#615]: https://github.com/JordanMPDS/laconic/issues/615
