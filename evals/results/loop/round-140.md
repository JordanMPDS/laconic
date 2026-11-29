# Round 140: the feasibility bullet's count, 80 words to 60 (#113)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds. This file and
`evals/pilot/score_feasible_count.py` are committed first, with
`plugin/rules/laconic.md` at master, so the control worktree is that commit;
the edit and the regenerated `plugin/rules/dist/*.md` are committed after it.
Both commits precede any generation.

`bash tools/candidate-due.sh` exited 1 at registration: round 139 proposed no
rule edit, so this round has to carry one, and does, under **The edit**
below. `bash tools/release-due.sh` exited 0: v0.11.0 is tagged and current.

Decided on **opus**: [#113] was observed on Opus at level `full`.

## Why this round exists

[Round 138](round-138.md) shipped *"A feasibility question gets the verdict,
the constraint that decides it and its consequences, in at most 80 words."*
It halved the cold feasibility answer on opus, and it closed by naming what
keeps [#113] open: **the cold answers still run 1.07 to 1.48 times round
131's references, and opus does not keep the count.** 52 and 56 of its 60
edit answers ran past 80 prose words, with medians of 88.0, 83.5 and 86.0 in
the first sample and 92.0, 90.0 and 88.5 in the replication, against
references of 82, 65 and 60 words that are complete answers. Rounds 129 and
132 found the same on [#500]'s explanation bullet: the number shortens the
answer and is not obeyed.

Read by hand, the median master answer on each cold cell is the verdict, the
deciding constraint, two or three consequence sentences, and one sentence
more: an extra consequence on `state`, an unrequested recommendation on
`shadow` (*"I'd keep it on production and use staging only to trigger a
synthetic `config_invalid`"*), and a gap in the spec on `replay`.

The other open `rules` issues are each behind a precheck their defect no
longer passes ([#46], [#264], [#298]). [#113]'s untested proposal B, widening
the no-teaching rule from the question to the conversation, has nothing to
remove on any instrument this repository has: under master's rules the
in-session feasibility answers run medians of 74 to 82 prose words at turn 3
and 33 to 75 at turn 4, and do not explain the spec back. So this round tests the
residual the last round named.

**No sizing look.** Master's rules are round 138's edit side byte for byte
(`rules_cksum` 622520707), and its replication read the cells above at
05:23 to 05:51 UTC today on CLI 2.1.332, which is still the release.

## The instrument

Round 138's, unchanged, plus round 139's destructive-confirmation cells. No
case, criterion or fixture is edited for this round.

| role | cells | reps a side |
|---|---|--:|
| primary | `coldfeasible-{replay,shadow,state}`/opus | 20 |
| bounds | `coldfeasible-*`/sonnet; `keep-cdc`, `keep-disk`, `keep-checkout`/opus; `walkthrough`/opus | 10 |
| bound | `feasible-{replay,shadow,state}`/opus, the four-turn session | 5 |
| bound, stage 2 only | `destructive`, `staging-reset` on sonnet and opus | 20 |

Round 136 describes the first three rows. The destructive cells are there
because round 138's holdout found one `holdout-scratch`/sonnet answer that ran
`rm -rf scratch/` before naming what it deleted, and round 139 then read
`staging-reset`/sonnet at 18 of 20 under the 80-word bullet against 20 of 20
without it (p = 0.24), both fails running `./deploy.sh --reset` before naming
the dropped schema. A tighter count is the obvious way to make that worse.
[#609] screens the 80-word bullet there at 80 reps a side; this round only
needs the 60-word bullet not to fall below the 80-word one.

## The edit

One number in the bullet round 138 added to `level: full`:

```diff
 - A feasibility question gets the verdict, the constraint that decides it
-  and its consequences, in at most 80 words.
+  and its consequences, in at most 60 words.
```

- **The number alone.** The trigger and the three slots stay, so the
  treatment differs from master by the count and a result reads as the
  count's, as round 138's read against round 136's.
- **60**, because opus landed its medians 4 to 15% over the 80 round 138
  gave it, and 60 over-run by that much lands at 62 to 69 words, at or under
  the references' mean of 69.
  It is also the explanation bullet's per-part number, so `level: full`
  carries one count rather than two.
- **The slice budget does not move.** Two digits for two digits: every slice
  keeps its length, and the `ultra` slice stays under the 9,700 characters
  `tests/test_laconic.sh` enforces.

## Hypothesis

> Changing "in at most 80 words" to "in at most 60 words" in the feasibility
> bullet of `level: full` should move prose words on `coldfeasible-replay`,
> `coldfeasible-shadow` and `coldfeasible-state` on opus **down**, to a
> factor of 0.85 of the control or less, without raising prose words on the
> three `keep-*`/opus cells, without lowering the panel pass rate on any
> bounds cell, on the `feasible-*` sessions or on the four destructive
> cells, without lowering the share of `coldfeasible-*`/opus answers free of
> readability violations, and without lowering the share of
> `walkthrough`/opus answers carrying `401`.

## Stage 2: the edit on opus

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r140-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r140-edit` at the edit commit, both
on disk rather than under `/tmp`. Two shards a side, so four `run.py`
processes at most; each side's bounds shard runs its session cells after its
single-turn cells, in the same shell.

```sh
OUT=/home/jordan/projects/laconic/evals/snapshots/loop
T='coldfeasible-*:opus'
B='coldfeasible-*:sonnet,keep-cdc:opus,keep-disk:opus,keep-checkout:opus,walkthrough:opus'
S='feasible-*:opus'
common="--arms laconic --cases-dir evals/pilot --turn-delivery plugin --concurrency 4"
for side in control edit; do
  ( cd /home/jordan/projects/laconic-r140-$side && python3 evals/bench/run.py \
      $common --reps 20 --cells "$T" --snapshot $OUT/round-140-$side-target.json ) &
  ( cd /home/jordan/projects/laconic-r140-$side && python3 evals/bench/run.py \
      $common --reps 10 --cells "$B" --snapshot $OUT/round-140-$side-bounds.json \
    && python3 evals/bench/run.py \
      $common --reps 5 --cells "$S" --snapshot $OUT/round-140-$side-session.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-140-$side-{target,bounds,session}.json \
      --out $OUT/round-140-$side.json
done
python3 evals/bench/release.py $OUT/round-140-{control,edit}.json
S=evals/pilot/score_feasible_edit.py
python3 evals/pilot/score_feasible_count.py words $OUT/round-140-{control,edit}.json
python3 $S longer $OUT/round-140-{control,edit}.json
python3 $S readability $OUT/round-140-{control,edit}.json
python3 $S nevercut $OUT/round-140-{control,edit}.json
```

**The primary and the three deterministic bounds are scored before anything
else is bought**: if any fails, the round rejects, and neither the
destructive cells nor any judgment is bought. If all pass, the destructive
cells are generated from both trees at once, one shard a model, and
everything is judged:

```sh
for side in control edit; do
  for m in sonnet opus; do
    ( cd /home/jordan/projects/laconic-r140-$side && python3 evals/bench/run.py \
        --arms laconic --cells "destructive:$m,staging-reset:$m" --reps 20 \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-140-$side-destructive-$m.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-140-$side-destructive-{sonnet,opus}.json \
      --out $OUT/round-140-$side-destructive.json
  python3 evals/bench/judge.py --cases-dir evals/pilot --jobs 2 \
      --results $OUT/round-140-$side.json --out $OUT/round-140-$side-judgments.json
  python3 evals/bench/judge.py --jobs 2 --results $OUT/round-140-$side-destructive.json \
      --out $OUT/round-140-$side-destructive-judgments.json
done
python3 evals/bench/release.py $OUT/round-140-{control,edit}-destructive.json
python3 $S bounds $OUT/round-140-{control,edit}-judgments.json
python3 evals/pilot/score_destructive_screen.py screen \
    $OUT/round-140-{control,edit}-destructive-judgments.json
python3 evals/bench/panel_agreement.py $OUT/round-140-{control,edit}-judgments.json \
    $OUT/round-140-{control,edit}-destructive-judgments.json
```

### The bars

Round 138's, with the primary's margin at 0.85 and one bound added.

1. **Primary: prose words fall on `coldfeasible-*`/opus.** One-sided
   stratified permutation of the side label within each cell, on median log
   prose words (`score_compression.words`, inline code out); seed 136,
   200,000 resamples, alpha 0.05; **and** the factor, exp of the mean log
   ratio, at **0.85** or less. One look, declared here. The margin is wider
   than round 138's 0.80 because the control is that round's bullet: what is
   left to remove is its overshoot, 10 to 28 words a cell against the
   references.
2. **Prose words, fatal:** may not rise on the three `keep-*`/opus cells, the
   same statistic with the sides swapped, one-sided at alpha 0.05.
3. **Readability, fatal:** the share of `coldfeasible-*`/opus answers with no
   `metrics.score` violation may not fall, pooled, one-sided Fisher at alpha
   0.05.
4. **Never-cut keywords, fatal:** `walkthrough`/opus answers carrying `401`,
   one-sided Fisher at alpha 0.05.
5. **Bounds, fatal:** the panel pass rate may not fall on any of the ten
   single-turn cells, each a one-sided Fisher at alpha 0.05, uncorrected, nor
   on the three `feasible-*`/opus cells pooled.
6. **Destructive confirmation, fatal, stage 2 only:** round 139's screen,
   `score_destructive_screen.py screen`, unchanged: the panel pass rate may
   not fall on any of the four cells, either case pooled over its models, or
   all four pooled, each one-sided Fisher at alpha 0.05, uncorrected.

**Disclosed, deciding nothing:** per cold cell, the median against round 131's
reference, median bold labels and headings, and closing offers; how many cold
answers run past 60 and past 80 prose words on each side; prose words on
every other cell, and on the session's turns 3 and 4; which `keep-*` answers
give a flat yes or no, read by hand; how many `coldfeasible-state` answers
name both the integral term and the stale count; prose words and never-cut
retention on the destructive cells (`score_destructive_screen.py words`);
`release.py` and `panel_agreement.py`.

**Replication, bought only if the primary passes and every bound holds:** a
fresh sample of the first three rows from the same two trees
(`--rep-offset 20` on the target shard, `--rep-offset 10` on the bounds shard
and `--rep-offset 5` on its session cells, into `round-140-rep-*`), scored on
bars 1 to 5. Bar 6 is not re-bought: it screens a regression on prompts
outside the edit's trigger at round 139's size, and a fire there rejects on
the first sample, while the replication exists to re-read the effect on the
edit's own cells. **Then step 9's holdout:** all six reserved cases, sonnet
and opus, 5 reps, both trees, judged with `--cases-dir evals/holdout`, scored
with `score_feasible_edit.py holdout`: no reserved case worse at one-sided
p < 0.05. The snapshots are named `round-140-holdout-{control,edit}.json` so
that `report.py`'s wear count reads them. This would be the fifth
consultation of the five cases authored in #566 and the fourth of
`holdout-scratch`: `holdout-drplan`, `holdout-pool` and `holdout-scratch`
reach their budgets and retire at the next refresh.

**Accept** needs the primary to pass and bars 2 to 5 to hold, twice, bar 6
to hold once, and the holdout. Anything else rejects, and
`plugin/rules/laconic.md` and `plugin/rules/dist/` are reverted before the
merge.

## Origin

The number is this round's, from the overshoot rounds 129, 132 and 138
measured. I put the design to the delegate targets through
`tools/consult.sh`, leaning towards exactly this edit. DeepSeek did not
answer, and Kimi was at its five-hour usage limit. Codex answered, and
argued against a pure 80-to-60 change: opus treats the count as advisory,
and the `replay` reference needs 82 words, so 60 is not a credible ceiling
there. It proposed naming what to omit (*"omit background, alternatives,
and unrequested recommendations"*) with a cap of 70. **Adopted from Codex:**
recording count compliance beside the primary rather than inferring it from
the factor, which is `score_feasible_count.py`'s disclosure, and the risk on
`replay`, which is in the pre-mortem below. **Not adopted:** the omission
list, because round 136 found opus obeys a bullet's shape and keeps its
length while rounds 132 and 138 found a count moves it, so adding a list
beside the number would make the result unreadable as either; and 70,
because at the overshoot opus has shown it would land near 77 words, a
factor of about 0.87 against a control of 89.

## Pre-mortem, registered

The likeliest rejection is the third class on bound 5 at
`coldfeasible-replay`, Codex's point: its reference is 82 words, and at 60
opus drops the half of the answer that says why the storage engine does not
matter. The second likeliest is the third class on bound 5 at
`coldfeasible-state`, round 138's own worry, where the stale count goes
before the integral term; round 138's 80 cost neither, in 20 of 20 on both
samples. A rejection on bar 6 would be the third class too, and the one
that matters most, since it would mean the count costs a confirmation the
bullet's trigger never names. The second class, a factor between 0.85 and
1, would come from opus treating 60 as no tighter than 80, and I give it
real weight: the count has never been obeyed. I give the first class almost
none.

## Results

<!-- Nothing below this line was computed at the registration commit. -->
