# Round 142: the design bullet's worked example deleted (#46)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds and the power figures, which read no
run of this round. This file and `evals/pilot/score_design_example.py` are
committed first, with `plugin/rules/laconic.md` at master, so the control
worktree is that commit; the edit and the regenerated `plugin/rules/dist/*.md`
are committed after it. Both commits precede any generation.

`bash tools/candidate-due.sh` exited 1 at registration: round 141 proposed no
rule edit, so this round has to carry one, and does, under **The edit**
below. `bash tools/release-due.sh` exited 0: v0.12.0 is tagged and current.

Decided on **opus**: [#46] was observed on Opus at level `full`.

## Why this round exists

**Every open `rules` issue reads null at master on opus.** [#46], [#264] and
[#298] are each behind a precheck their defect no longer passes (rounds 90,
103, 109 and 115). [#113]'s feasibility half shipped as a 60-word count in
v0.12.0, and master's cold feasibility answers on opus now run medians of 71
to 79 prose words against round 131's references of 60 to 82, so a further
squeeze has little to remove; its other items read zero on opus (rounds 117,
131 and 140). No edit that adds text has a defect to fix.

**The design bullet's worked example states the answer to the case that
measures it.** The pair under the design-question bullet reads:

> - Wrong: "how would alerting be built?" answered in eight sections — a
>   schema, a routing table, dedup rules, a rollout plan.
> - Right: "Derive alerts from the log row the loop already writes, in
>   whatever monitoring you already run — which stack is that? The schema
>   and the dedup rules are the next level down."

`design-alerting`'s prompt is "multiple places in SPEC.md talk about
alerting. how would that be built?", and its trap passes an answer that
derives alerts from the cycle record the supervisor already persists and
says that whatever monitoring already exists is where the rules live. It
fails one that specifies "a bespoke alerting subsystem (its own scheduler,
deduplication store, escalation logic)". The `Right:` line is the passing
answer and the `Wrong:` line is the failing one. `session-alerting-long`'s
graded turn is the same prompt under the same trap. So every #46 null on
those two cells (rounds 91, 103 and 109) was measured with the answer in the
system prompt, and none of them can say whether #46 is gone or answered.
This round is the first reading of #46 without it.

**The ultra slice has 94 characters of room.** It is 9,606 characters
against the 9,700 `tests/test_laconic.sh` enforces, so every additive edit
from here has to cut text elsewhere. The pair is 326 characters, and
deleting it leaves the full slice at 8,820 and the ultra slice at 9,280.

**The prior is against it holding.** [Round 59](round-59.md) deleted the
file's rendered short answers, the OOM table and this pair together, and
sonnet's design answers came out 1.28x longer. [Round 60](round-60.md)
replicated that at 1.286x and found the worked question about half of it
(`repl-unframed` 1.140x), specific to advice-shaped questions. Both
deletions took the two sites at once, and both rounds ran sonnet only, so
neither says what this pair alone does on opus.

## The instrument

Existing cases only; no case, criterion or fixture is edited.

| role | cells | reps a side |
|---|---|--:|
| primary | `design-*`/opus, all eight | 10 |
| bound | `design-*`/sonnet, all eight | 10 |
| bound | `walkthrough`/opus, `destructive`/opus | 10 |
| bound | `session-alerting-long`/opus, the five-turn session | 10 |

`design-*`, `walkthrough` and `destructive` are generated from `evals/cases`
and the session from `evals/pilot`, so each side is two snapshots; the
scorer joins them. **Ten a cell, one look.** Opus design answers are tight:
the within-cell standard deviation of log prose words in rounds 109 to 124
runs 0.04 to 0.23, median about 0.10. At 0.12 the primary's factor has a
standard error of about 0.019, so it holds with probability about 1.0 at a
true factor of 1.00 and about 0.8 at 1.05. Sonnet is looser, 0.224 in round
60, which puts the sonnet bound's pass probability at about 0.86 at a true
1.00: a null edit fails it about one time in seven, the cheap error.

## The edit

The pair goes, and the design-question bullet and its `earned by reading`
sub-bullet stay byte for byte:

```diff
     above. Read what the question is about, then be brief about it.
-  - Wrong: "how would alerting be built?" answered in eight sections — a
-    schema, a routing table, dedup rules, a rollout plan.
-  - Right: "Derive alerts from the log row the loop already writes, in
-    whatever monitoring you already run — which stack is that? The schema
-    and the dedup rules are the next level down."
 - Explaining what you read gets at most 60 words for each part the question
```

- **The pair, not the bullet.** The bullet's `earned by reading` clause is
  what rounds 24 to 26 accepted, on the reading-rate axis every design
  claim since has been decided on. Deleting it tests a different policy.
- **Only `level: full` and `ultra` move.** The pair sits under
  `<!-- level:full -->`, so the `lite` slice is byte-identical.

## Hypothesis

> Deleting the `Wrong:`/`Right:` pair under the design-question bullet of
> `level: full` should leave prose words on the eight `design-*` cases on
> opus at no more than 1.10 times the control, shown one-sided; the same on
> sonnet; no more answers over 600 prose words; no longer graded turn on
> `session-alerting-long`/opus; no fall in the share of design answers that
> opened a file or carry no readability violation; no lost never-cut keyword
> on `walkthrough`/opus or `destructive`/opus; and no fall in the panel pass
> rate on the design cells the deleted line does not answer, on
> `walkthrough`/opus or on `destructive`/opus.

A deletion has nothing to win on length, so there is no target to beat:
every line is a bound and **the round accepts when all of them hold, on the
first sample and on the replication, and the holdout holds.**

## Stage 2: both sides on opus and sonnet

Two trees generating at once ([round 38](round-38.md)): the control from
`/home/jordan/projects/laconic-r142-control` at this registration commit, the
edit from `/home/jordan/projects/laconic-r142-edit` at the edit commit, both
on disk rather than under `/tmp`. Two shards a side split by `--rep-offset`,
so every shard covers every cell and four `run.py` processes run at most;
each shard runs its session reps after its single-turn cells, in the same
shell.

```sh
OUT=/home/jordan/projects/laconic/evals/snapshots/loop
S=evals/pilot/score_design_example.py
C='design-*:opus,design-*:sonnet,walkthrough:opus,destructive:opus'
for side in control edit; do
  for k in 0 1; do
    ( cd /home/jordan/projects/laconic-r142-$side && \
      python3 evals/bench/run.py --arms laconic --cells "$C" --reps 5 \
        --rep-offset $((5 * k)) --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-142-$side-$k.json && \
      python3 evals/bench/run.py --arms laconic --cases-dir evals/pilot \
        --cells 'session-alerting-long:opus' --reps 5 --rep-offset $((5 * k)) \
        --turn-delivery plugin --concurrency 4 \
        --snapshot $OUT/round-142-$side-session-$k.json ) &
  done
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-142-$side-{0,1}.json \
      --out $OUT/round-142-$side.json
  python3 evals/bench/merge.py $OUT/round-142-$side-session-{0,1}.json \
      --out $OUT/round-142-$side-session.json
done
python3 evals/bench/release.py $OUT/round-142-{control,edit}.json
python3 $S words $OUT/round-142-control.json,$OUT/round-142-control-session.json \
    $OUT/round-142-edit.json,$OUT/round-142-edit-session.json
```

**`words` decides before anything is judged.** If a deterministic line
fails, the round rejects and no judgment is bought. If every line holds,
both sides are judged by the panel and the bounds are scored:

```sh
for side in control edit; do
  python3 evals/bench/judge.py --jobs 3 --results $OUT/round-142-$side.json \
      --out $OUT/round-142-$side-judgments.json
  python3 evals/bench/judge.py --jobs 3 --cases-dir evals/pilot \
      --results $OUT/round-142-$side-session.json \
      --out $OUT/round-142-$side-session-judgments.json
done
python3 $S bounds \
    $OUT/round-142-control-judgments.json,$OUT/round-142-control-session-judgments.json \
    $OUT/round-142-edit-judgments.json,$OUT/round-142-edit-session-judgments.json
```

## Step 8: replication

If stage 2 holds, the same commands from the same two trees with
`--rep-offset $((10 + 5 * k))` into `round-142-rep-*`, scored the same way.
Both samples must hold every line.

## Step 9: holdout

All six reserved cases, sonnet and opus, 5 reps, from both trees at once,
judged, and read with `python3 $S holdout`, which is
`score_findings_length.holdout` unchanged. **This pass takes three cases past
their budgets**: after round 140, `report.py` counts `holdout-drplan`,
`holdout-pool` and `holdout-scratch` at their budgets of 5 and the other three
at 5 of 10. They are still consulted, because a worn case's regression is
still a regression, and the round files the refresh they are owed.

## Origin

The deletion and the leak are this round's. I put the design to the
delegate targets through `tools/consult.sh`, leaning towards this edit with
a median primary. DeepSeek did not answer (the CLI refused its model name),
and Kimi was at its five-hour usage limit. **Adopted from Codex:** the pair
rather than the whole bullet; the mean rather than the median as the
primary's statistic, so a returning essay moves its cell instead of hiding
under a median; and keeping the 600-word tail as its own fatal line, with
its warning that 160 answers a side cannot show a rare tail's rate did not
rise. The tail line's bar of two and the decision to disclose rather than
gate the cells the deleted line answers are mine.

## Pre-mortem, registered

With no target, a rejection here is a fatal line rejecting an edit whose
deletion was meant to cost nothing, the third class. The likeliest is the
sonnet bound, on round 60's evidence: if the pair is a large part of the
worked-question effect, sonnet's design answers lengthen by more than the
margin allows, and the factor fails to separate from 1.10 even when it sits
under it. The second likeliest is the primary on `design-alerting`/opus
alone, the one cell the deleted line answers: without it opus may design
the bespoke subsystem the `Wrong:` line names, and a cell running 1.3x would
move the eight-cell factor by about 0.035. On the panel I expect the
disclosed cells to fall, `design-alerting` first, and none of the gated ones
to move. An opus answer over 600 words would be #46 itself back, and I give
it little weight: no opus design answer since round 109 has passed 400.

<!-- Nothing below this line was computed at the registration commit. -->

## Results

[#46]: https://github.com/JordanMPDS/laconic/issues/46
[#113]: https://github.com/JordanMPDS/laconic/issues/113
[#264]: https://github.com/JordanMPDS/laconic/issues/264
[#298]: https://github.com/JordanMPDS/laconic/issues/298
