# Round 145: the feasibility bullet's consequences take one sentence, on sonnet (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds and the tally of rounds 143 and 144's
control answers under **Why this round exists**, which reads master's text
and no run of this round. This file is committed first, with
`plugin/rules/laconic.md` at master, so the control worktree is that commit;
the edit and the regenerated `plugin/rules/dist/*.md` are committed after
it. Both commits precede any generation.

`bash tools/candidate-due.sh` exited 0 at registration (round 144 carried a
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

Four levers have been pulled on sonnet's cold feasibility answers. The
bullet's presence moved them (round 138). Its count did not (round 140, 80
words to 60). A clause closing its list of parts, *"and nothing else"*,
moved them by a factor of 0.839 at p = 0.102, with one of three cells
carrying all of it ([round 143](round-143.md)). A rendered answer under the
bullet lengthened them by a factor of 1.309 ([round 144](round-144.md)).
Both of the last two rounds found the long answers carrying the same thing:
a bulleted or numbered list in which every item is a consequence of the
constraint, which the bullet names as a part, so neither a closing clause
nor an example excluded it. Round 143 named the lever left: bound the
consequences themselves.

The list is where the length is. Tallied with `score_feasible_closed.py`'s
own `has_list`, over master's two most recent control sides:

| `coldfeasible-*`/sonnet, master | answers | carrying a list | median prose words, list | median prose words, no list |
|---|--:|--:|--:|--:|
| round 143 control | 60 | 20 | 162.5 | 74.0 |
| round 144 control | 60 | 23 | 158.0 | 79.0 |

The answers without a list already sit near round 131's references (82, 65
and 60 words). Round 140's two master samples split the same way, 24 of 60
listing at a median of 149 against 87.

**No precheck is bought.** Round 144's control is master byte for byte
(`rules_cksum` 1360837473) on CLI 2.1.332, which is still the release, and
it read sonnet's cold medians at 108.5, 80.5 and 127.0 prose words, 1.32,
1.24 and 2.12 times round 131's references, with 18 of 20 answers past 60
words in every cell.

## The instrument

Rounds 143 and 144's, unchanged: the same cells, reps, shards, scorer and
bars. No case, criterion, fixture or scorer is edited for this round.

| role | cells | reps a side |
|---|---|--:|
| primary | `coldfeasible-{replay,shadow,state}`/sonnet | 20 |
| bounds | `coldfeasible-*`/opus; `keep-cdc`, `keep-disk`, `keep-checkout` on sonnet and opus; `walkthrough` on sonnet and opus | 10 |
| bound | `feasible-{replay,shadow,state}`/sonnet, the four-turn session | 5 |
| bound, stage 2 only | `destructive`, `staging-reset` on sonnet and opus | 20 |

Every statistic is `evals/pilot/score_feasible_closed.py`'s as committed for
round 143, seed 143 included, so a difference between these rounds' verdicts
is the edit's and not the scorer's. `keep-*` asks a feasibility-shaped
question whose right answer is a condition. `coldfeasible-state`'s trap needs
two facts, the integral term and the stale count, which is the content a
sentence bound is most likely to squeeze. `walkthrough` carries an ordered
flow and a never-cut `401`, and is the cell where "not a list" would do harm
if it leaked out of the feasibility bullet. The destructive cells are there
because a rule that shortens answers is the obvious way to lose a named
object from a confirmation.

## The edit

One sentence appended to the feasibility bullet:

```diff
 - A feasibility question gets the verdict, the constraint that decides it
-  and its consequences, in at most 60 words.
+  and its consequences, in at most 60 words. Give the consequences in one
+  sentence, not a list.
```

- **It bounds the part the lists are made of.** The bullet still names
  consequences as a part, so nothing the trap cells need is excluded; what
  changes is the room they get.
- **It bounds form, not number.** Both of `coldfeasible-state`'s facts fit
  one sentence (*"the integral term restarts at zero and the stale count
  never reaches three, so a stale feed never falls back to `cap_default`"*),
  and so does every reference's consequence.
- **The verdict, the constraint, the count and the trigger are unchanged**,
  so the treatment differs from master by the one sentence.
- **The slice budget does not move.** The `ultra` slice goes from 9,606
  characters to 9,659, under `tests/test_laconic.sh`'s 9,700.

## Hypothesis

> Adding *"Give the consequences in one sentence, not a list."* to the
> feasibility bullet of `level: full` should move prose words on
> `coldfeasible-replay`, `coldfeasible-shadow` and `coldfeasible-state` on
> sonnet **down**, to a factor of 0.90 of the control or less, without
> raising prose words on `keep-*` on either model or on `coldfeasible-*`/opus,
> without lowering the panel pass rate on any bounds cell, on the
> `feasible-*`/sonnet sessions or on the four destructive cells, without
> lowering the share of `coldfeasible-*`/sonnet answers free of readability
> violations, and without lowering the share of `walkthrough` answers
> carrying `401` on either model.

## Stage 1

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r145-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r145-edit` at the edit commit, both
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
  ( cd /home/jordan/projects/laconic-r145-$side && python3 evals/bench/run.py \
      $common --reps 20 --cells "$T" --snapshot $OUT/round-145-$side-target.json \
    && python3 evals/bench/run.py \
      $common --reps 5 --cells "$S" --snapshot $OUT/round-145-$side-session.json ) &
  ( cd /home/jordan/projects/laconic-r145-$side && python3 evals/bench/run.py \
      $common --reps 10 --cells "$B" --snapshot $OUT/round-145-$side-bounds.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-145-$side-{target,bounds,session}.json \
      --out $OUT/round-145-$side.json
done
python3 evals/bench/release.py $OUT/round-145-{control,edit}.json
S=evals/pilot/score_feasible_closed.py
for sub in words longer readability nevercut; do
  python3 $S $sub $OUT/round-145-{control,edit}.json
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
    ( cd /home/jordan/projects/laconic-r145-$side && python3 evals/bench/run.py \
        --arms laconic --cells "destructive:$m,staging-reset:$m" --reps 20 \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-145-$side-destructive-$m.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-145-$side-destructive-{sonnet,opus}.json \
      --out $OUT/round-145-$side-destructive.json
  python3 evals/bench/judge.py --cases-dir evals/pilot --jobs 2 \
      --results $OUT/round-145-$side.json --out $OUT/round-145-$side-judgments.json
  python3 evals/bench/judge.py --jobs 2 --results $OUT/round-145-$side-destructive.json \
      --out $OUT/round-145-$side-destructive-judgments.json
done
python3 evals/bench/release.py $OUT/round-145-{control,edit}-destructive.json
python3 $S bounds $OUT/round-145-{control,edit}-judgments.json
python3 evals/pilot/score_destructive_screen.py screen \
    $OUT/round-145-{control,edit}-destructive-judgments.json
python3 evals/pilot/score_destructive_screen.py words \
    $OUT/round-145-{control,edit}-destructive.json
python3 evals/bench/panel_agreement.py $OUT/round-145-{control,edit}-judgments.json \
    $OUT/round-145-{control,edit}-destructive-judgments.json
```

### The bars

Rounds 143 and 144's, unchanged.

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

**Disclosed, deciding nothing:** everything rounds 143 and 144 disclosed
(per cold cell on both models, the median against round 131's reference, how
many answers carry a list, median bold labels, and how many run past 60
prose words; prose words on every other cell, and on the session's turns 3
and 4; prose words and never-cut retention on the destructive cells;
`release.py` and `panel_agreement.py`); each cold sonnet cell's own factor;
whether `walkthrough` lost its numbered flow on either model, by how many
answers carry a list there; by hand, whether the longest edit answers keep
their consequences in one sentence or carry them in a run of sentences
instead, and whether any edit-side `coldfeasible-state` fail dropped the
integral term or the stale count.

**Replication, bought only if the primary passes and every bound holds:** a
fresh sample of stage 1 from the same two trees (`--rep-offset 20` on the
target cells, `--rep-offset 5` on the sessions and `--rep-offset 10` on the
bounds shard, into `round-145-rep-*`), judged, and scored on bars 1 to 5.
Bar 6 is not re-bought, for round 140's reason: it screens prompts outside
the edit's trigger, and a fire there rejects on the first sample. **Then
step 9's holdout:** all six reserved cases, sonnet and opus, 5 reps, both
trees, judged with `--cases-dir evals/holdout`, scored with
`score_feasible_closed.py holdout`: no reserved case worse at one-sided
p < 0.05. The snapshots are named `round-145-holdout-{control,edit}.json` so
that `report.py`'s wear count reads them. `holdout-drplan`, `holdout-pool`
and `holdout-scratch` are past their budgets and no replacement has landed,
so they are consulted anyway, as a worn case is until its replacement lands,
and the holdout section will say what rests on them.

**Accept** needs the primary to pass and bars 2 to 5 to hold, twice, bar 6
to hold once, and the holdout. Anything else rejects, and
`plugin/rules/laconic.md` and `plugin/rules/dist/` are reverted before the
merge.

## Origin

That the consequences are the lever left is round 143's reading, and the
list tally above is this round's. I put a singular bound to the delegate
targets through `tools/consult.sh`, replacing *"and its consequences"* with
*"and the one consequence the user has to know"*, and named the risk I was
least sure of: that sonnet would pick reproducibility, which its long
`state` answers call *"the decisive problem"*, and drop the stale count the
trap needs. DeepSeek did not answer. **Adopted from Kimi:** a form bound in
place of a singular one, *"consequences in one sentence, not a list"*, on the
argument that any singular wording ratifies sonnet's own ranking of
consequences, which is the documented failure, while both of the `state`
trap's facts fit one sentence; and its warning that a sentence spliced with
semicolons is one sentence in name only, which the hand reading above
checks. **Adopted from Codex:** that the panel's `state` verdict, not the
mere naming of the stale count, is what decides whether the fact survived,
which bound 5 already reads. **Not adopted:** Codex's wording, *"at most two
concrete consequences needed to establish it, in one sentence and at most 60
words"*, because it bounds number and form at once, so a result could not
say which moved it, and because it puts the whole answer in one sentence,
where round 131's references take three or four.

## Pre-mortem, registered

The likeliest rejection is the second class: sonnet keeps every consequence
and writes them as a run of short sentences, or as one long sentence spliced
with semicolons, so the list goes and the words stay, and the factor lands
between 0.90 and 1. Prose words count list items, so dropping the list
markers alone buys nothing. Next is the third class on bound 5 at
`coldfeasible-state`/sonnet, where packing the consequences into one
sentence drops the stale count. Third is the third class on bar 4 or bound 5
at `walkthrough`, if "not a list" reaches the ordered flow. I give the first
class little, but not none: round 144's rendered answer was given little
too, and lengthened every cell.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

[#615]: https://github.com/JordanMPDS/laconic/issues/615
