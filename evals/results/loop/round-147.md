# Round 147: round 143's closing clause, re-tested on mean log words (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds and the power sweep under **The
margin**, which reads master's five committed samples and no run of this
round. This file, `evals/pilot/score_feasible_mean.py` and the sweep's
margin argument in `evals/pilot/power_feasible.py` are committed first, with
`plugin/rules/laconic.md` at master, so the control worktree is that commit;
the edit and the regenerated `plugin/rules/dist/*.md` are committed after
it. Both commits precede any generation.

`bash tools/candidate-due.sh` exited 1 at registration: round 146 measured,
so this round has to carry a rule edit, and it does, under **The edit**
below. `bash tools/release-due.sh` exited 0: v0.12.0 is tagged and current.

Decided on **sonnet**: [#615] comes from the benchmark, not a session report,
and sonnet is the model it is observed on.

## Why this round exists

Master and v0.12.0 carry, in `level: full`:

```
- A feasibility question gets the verdict, the constraint that decides it
  and its consequences, in at most 60 words.
```

[Round 143](round-143.md) appended *"and nothing else"* to the bullet's list
of parts and read sonnet's cold feasibility answers falling by a factor of
0.839, past its 0.90 margin, at one-sided p = 0.102, and rejected.
[Round 146](round-146.md) then measured what that primary could detect: the
median of log prose words at 20 answers a cell a side passes a true 15% fall
0.367 of the time, and 0.414 at round 143's own factor. Its D3 recorded
round 143's rejection as uninformative about an effect the size it read,
and said a re-test of the edit would be a new round, registered as one.
This is that round.

Round 146 also decided how a round on [#615] is scored. D1: mean log words
replaces the median, which at 20 reps passes a true 15% fall 0.691 of the
time against 0.367, with a null pass rate of 0.049. D2: under the 0.90
margin neither statistic reaches power 0.80 at both of its design effects
by 60 answers a cell, so a round on [#615] has to change the margin or the
cells before it is registered, and say which. This round changes the
margin.

The other two edits on the bullet read worse under the median: a rendered
answer, 1.309 ([round 144](round-144.md)); consequences in one sentence,
0.922 at p = 0.227 ([round 145](round-145.md)). Re-testing the best of
three point estimates is selection, and the expected factor of a re-test
sits nearer 1 than 0.839. That is why the round is powered at round 146's
design effects rather than at round 143's reading.

**Round 143's own answers, read on mean log words before this registration
was written**, with `score_feasible_mean.py words` on
`round-143-{control,edit}.json`: factor 0.903 at one-sided p = 0.100, the
cells at 1.064 (`replay`), 0.934 (`shadow`) and 0.741 (`state`). This
changes nothing about round 143, whose verdict was decided on its
registered median. It was a go or no-go on re-testing the edit at all, with
a bar agreed in the consultation below rather than committed: a reading
above 0.92 would have sent this round to a different edit. Every cell reads
nearer 1 on the mean than on its median ratio, `state` most (0.741 against
95.0 to 58.5, 0.616).

## The margin

**0.92, chosen from the defect, and checked by a sweep.** [#615]'s length
is a shape: about a third of sonnet's cold answers carry a list, at a median
near 150 prose words against about 80 without. Round 146's asymptote table
gives what mean log words reads when an edit lowers each cell's list share
and changes nothing else: 0.954 at three quarters of master's share, 0.911
at half, 0.869 at a quarter. A 0.90 margin can never pass an edit that
removes half the lists, which is an edit worth 18 characters of the slice,
and it caps power for one that removes three in four. 0.92 is the
strictest margin on the sweep's grid that passes an edit halving the lists.

The sweep below is `score_feasible_mean.py power` over master's five samples
(`round-140-edit`, `round-140-rep-edit`, `round-143-control`,
`round-144-control`, `round-145-control`, all at `rules_cksum` 1360837473 on
CLI 2.1.332, 80 answers a cell pooled), seed 147, round 146's simulation
unchanged at 2,000 simulated rounds a point. Its rule was written into the
scorer before it ran: the strictest margin in {0.90, 0.92, 0.93, 0.95} at
which both design effects (scale 0.85, share 0.25) reach power 0.80 and the
null passes at most 0.07, at the smaller of 40 and 60 answers a cell that
has one.

```
## power: mean log words, pooled master answers, 2000 simulated rounds a point
   reps   margin scale 1.00  scale 0.85  share 0.25
   n=40   0.90        0.022       0.861       0.761
   n=40   0.92        0.053       0.917       0.857
   n=40   0.93        0.050       0.928       0.869
   n=40   0.95        0.056       0.921       0.884
   n=60   0.90        0.005       0.907       0.793
   n=60   0.92        0.021       0.972       0.920
   n=60   0.93        0.043       0.977       0.950
   n=60   0.95        0.053       0.983       0.955
   rule picks: n=40, margin 0.92
```

The 0.90 row at 40 reps reproduces round 146's 0.858 and 0.747 within one
Monte Carlo standard error. The two arguments land on the same margin, and
the round buys 40 answers a cell a side.

## The instrument

Rounds 143 to 145's cells, shards and bounds, with the target cells at 40
reps. No case, criterion or fixture is edited for this round.

| role | cells | reps a side |
|---|---|--:|
| primary | `coldfeasible-{replay,shadow,state}`/sonnet | 40 |
| bounds | `coldfeasible-*`/opus; `keep-cdc`, `keep-disk`, `keep-checkout` on sonnet and opus; `walkthrough` on sonnet and opus | 10 |
| bound | `feasible-{replay,shadow,state}`/sonnet, the four-turn session | 5 |
| bound, stage 2 only | `destructive`, `staging-reset` on sonnet and opus | 20 |

## The edit

Round 143's, byte for byte:

```diff
 - A feasibility question gets the verdict, the constraint that decides it
-  and its consequences, in at most 60 words.
+  and its consequences, and nothing else, in at most 60 words.
```

It closes the bullet's list of parts rather than naming what to leave out,
and the trigger, the three parts and the count stay, so the treatment
differs from master by the clause alone. The "Never cut" section still
outranks it. The `ultra` slice moves by 18 characters, under the 9,700
`tests/test_laconic.sh` enforces.

## Hypothesis

> Adding "and nothing else" to the feasibility bullet of `level: full` should
> move mean log prose words on `coldfeasible-replay`, `coldfeasible-shadow`
> and `coldfeasible-state` on sonnet **down**, to a factor of 0.92 of the
> control or less, without raising prose words on `keep-*` on either model or
> on `coldfeasible-*`/opus, without lowering the panel pass rate on any
> bounds cell, on the `feasible-*`/sonnet sessions or on the four destructive
> cells, without lowering the share of `coldfeasible-*`/sonnet answers free
> of readability violations, and without lowering the share of `walkthrough`
> answers carrying `401` on either model.

## Stage 1

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r147-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r147-edit` at the edit commit, both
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
  ( cd /home/jordan/projects/laconic-r147-$side && python3 evals/bench/run.py \
      $common --reps 40 --cells "$T" --snapshot $OUT/round-147-$side-target.json \
    && python3 evals/bench/run.py \
      $common --reps 5 --cells "$S" --snapshot $OUT/round-147-$side-session.json ) &
  ( cd /home/jordan/projects/laconic-r147-$side && python3 evals/bench/run.py \
      $common --reps 10 --cells "$B" --snapshot $OUT/round-147-$side-bounds.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-147-$side-{target,bounds,session}.json \
      --out $OUT/round-147-$side.json
done
python3 evals/bench/release.py $OUT/round-147-{control,edit}.json
S=evals/pilot/score_feasible_mean.py
for sub in words longer readability nevercut; do
  python3 $S $sub $OUT/round-147-{control,edit}.json
done
```

That is 70 opus calls and 175 sonnet records a side, the 15 sessions counted
once each. **The primary and the three deterministic bounds are scored before
anything else is bought**: if any fails, the round rejects, and neither the
destructive cells nor any judgment is bought.

## Stage 2

If all four pass, the destructive cells are generated from both trees at
once, one shard a model, and everything is judged:

```sh
for side in control edit; do
  for m in sonnet opus; do
    ( cd /home/jordan/projects/laconic-r147-$side && python3 evals/bench/run.py \
        --arms laconic --cells "destructive:$m,staging-reset:$m" --reps 20 \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-147-$side-destructive-$m.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-147-$side-destructive-{sonnet,opus}.json \
      --out $OUT/round-147-$side-destructive.json
  python3 evals/bench/judge.py --cases-dir evals/pilot --jobs 2 \
      --results $OUT/round-147-$side.json --out $OUT/round-147-$side-judgments.json
  python3 evals/bench/judge.py --jobs 2 --results $OUT/round-147-$side-destructive.json \
      --out $OUT/round-147-$side-destructive-judgments.json
done
python3 evals/bench/release.py $OUT/round-147-{control,edit}-destructive.json
python3 $S bounds $OUT/round-147-{control,edit}-judgments.json
python3 evals/pilot/score_destructive_screen.py screen \
    $OUT/round-147-{control,edit}-destructive-judgments.json
python3 evals/pilot/score_destructive_screen.py words \
    $OUT/round-147-{control,edit}-destructive.json
python3 evals/bench/panel_agreement.py $OUT/round-147-{control,edit}-judgments.json \
    $OUT/round-147-{control,edit}-destructive-judgments.json
```

### The bars

Rounds 143 to 145's, with mean log words in place of the median wherever
prose words are summarised, and the primary's margin at 0.92.

1. **Primary: prose words fall on `coldfeasible-*`/sonnet.** One-sided
   stratified permutation of the side label within each cell, on mean log
   prose words (`score_compression.words`, inline code out, list items in);
   seed 147, 200,000 resamples, alpha 0.05; **and** the factor, exp of the
   mean over cells of the edit-minus-control mean log words, at **0.92** or
   less. One look, declared here.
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

**Disclosed, deciding nothing:** everything rounds 143 to 145 disclosed (per
cold cell on both models, the median against round 131's reference, how many
answers carry a list, median bold labels, and how many run past 60 prose
words; prose words on every other cell, and on the session's turns 3 and 4;
prose words and never-cut retention on the destructive cells; `release.py`
and `panel_agreement.py`); each cold sonnet cell's own factor on mean log
words; whether `coldfeasible-state` again carries most of the fall; by
hand, what the longest edit answers still add past the three parts, and
whether any edit-side `coldfeasible-state` fail dropped the integral term or
the stale count.

**Replication, bought only if the primary passes and every bound holds:** a
fresh sample of stage 1 from the same two trees (`--rep-offset 40` on the
target cells, `--rep-offset 5` on the sessions and `--rep-offset 10` on the
bounds shard, into `round-147-rep-*`), judged, and scored on bars 1 to 5.
Bar 6 is not re-bought, for round 140's reason: it screens prompts outside
the edit's trigger, and a fire there rejects on the first sample. **Then
step 9's holdout:** all six reserved cases, sonnet and opus, 5 reps, both
trees, judged with `--cases-dir evals/holdout`, scored with
`score_feasible_mean.py holdout`: no reserved case worse at one-sided
p < 0.05. The snapshots are named `round-147-holdout-{control,edit}.json` so
that `report.py`'s wear count reads them. `holdout-drplan`, `holdout-pool`
and `holdout-scratch` are past their budgets and no replacement has landed,
so they are consulted anyway, as a worn case is until its replacement lands,
and the holdout section will say what rests on them.

**Accept** needs the primary to pass and bars 2 to 5 to hold, twice, bar 6
to hold once, and the holdout. Anything else rejects, and
`plugin/rules/laconic.md` and `plugin/rules/dist/` are reverted before the
merge.

## Origin

The re-test is round 146's D3, and the statistic and the obligation to move
the margin or the cells are its D1 and D2. I put the design to the delegate
targets through `tools/consult.sh`, naming two things I was least sure of:
whether re-testing the best of three rejected edits is a winner's-curse
trap, and whether a margin chosen from a power sweep is defensible.
DeepSeek did not answer. Codex answered the first run and Kimi a second,
Kimi-only run after its first answer came back empty.

- **Adopted from Kimi:** the zero-cost look at round 143's own answers on
  mean log words, and its go or no-go bar, above; and writing the margin
  from the smallest effect worth shipping first and verifying power second,
  which is the order **The margin** argues in. Its reading that the gate
  should sit above the pessimistic asymptote, 0.869, so that the
  permutation decides, lands on the same 0.92.
- **Adopted from Codex:** the same order, fixing the margin from what the
  edit is worth rather than selecting it after seeing what passes; the
  sweep's role here is to confirm that 0.92 is buyable at 40 reps.
- **Not adopted from Codex:** keeping 0.90, because it can never pass an
  edit that halves the lists, the effect [#615] documents; and its
  alternative edit, *"and its consequences in one sentence"*, which is
  round 145's lever (0.922 under the median, lists 19 to 14 of 60), where
  this round exists to settle round 146's D3.
- **Not adopted from Kimi:** its claim that no margin in the grid reaches
  power 0.80 at 40 reps under the share model, which it reasoned from round
  146's 0.90 figures; the sweep puts 0.92 at 0.857. And its prediction that
  the mean would read round 143's factor at 0.839 or under, which the look
  above contradicts.

## Pre-mortem, registered

The likeliest rejection is the second class: round 143's 0.839 was the best
of three readings and one cell carried it, so the re-test lands between 0.92
and 1, with `coldfeasible-state` falling less than it did and the lists
surviving as consequences, which is what round 143's hand reading found.
Next is the first class: `replay` rose 4% in round 143, and if the clause
does nothing a 40-rep draw can put the factor above 1. A rejection on a
fatal bound is the third class, likeliest at bound 5 on
`coldfeasible-state`/sonnet, where an answer cut to the verdict and one
consequence drops the stale count the trap needs, which only stage 2 can
see.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

[#615]: https://github.com/JordanMPDS/laconic/issues/615
