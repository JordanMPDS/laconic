# Round 148: does v0.13.0's closing clause drop `cap_default` from sonnet's cold `state` answers? (#615)

**Registration. Nothing below the results line has been computed**, except
the figures quoted from earlier rounds and from their committed snapshots.
This file and `evals/pilot/score_cap_default.py` are committed before any
generation.

**This round proposes no rule edit.** It measures one that shipped.

`bash tools/candidate-due.sh` exited 0 at registration (round 147 carried a
candidate), and `bash tools/release-due.sh` exited 0: v0.13.0 is tagged and
current. Round 149 owes a candidate.

Decided on **sonnet**: the finding below comes from the benchmark, and
sonnet is the model it was seen on.

## Why this round exists

[Round 147](round-147.md) accepted, and v0.13.0 shipped, *"and nothing
else"* in the `level: full` feasibility bullet:

```
- A feasibility question gets the verdict, the constraint that decides it
  and its consequences, and nothing else, in at most 60 words.
```

Its third disclosure, found after the fact, was that the edit's
`coldfeasible-state`/sonnet answers name `cap_default` in 10 of 80 against
22 of 80 (one-sided Fisher p = 0.014, pooled over stage 1 and the
replication). The case's trap requires that link: *"a lost stale count means
a stale feed never falls back to cap_default"*. No bar read it. Opus, as a
judge, fails about nine answers in ten on this ground on both sides, and
sonnet passes most, so the panel bound cannot see a drop under a criterion
one member already fails on nearly every answer. Round 147's pre-mortem had
predicted this failure, an answer *"cut to the verdict and one consequence"*,
in its third class.

The discovery is post hoc, and a p of 0.014 found by looking is not a
finding. Two samples held out from it point the same way, too small to
decide anything: master's five pre-edit samples (`rules_cksum` 1360837473,
CLI 2.1.332) name `cap_default` in 20 of 80, and round 143's edit, byte for
byte this one, in 3 of 20.

One more figure from round 147's stage 1, read before this registration was
written: no answer of 60 prose words or fewer names `cap_default` on either
side (0 of 3 control, 0 of 19 edit); past 60 words it is 13 of 37 against 4
of 21. If the fall is real, it may be the length cut itself rather than a
choice among consequences. That reading is disclosed below and decides
nothing.

If the shipped clause cuts a consequence the trap requires, the release
traded part of the answer for its length, and the next edit on the bullet
has to restore the link. If the fall does not reproduce, the disclosure
closes, and round 149 can go back to [#615]'s length.

## The instrument

`coldfeasible-state`, unedited, from `evals/pilot`. Two trees at once
([round 38](round-38.md)), both on disk rather than under `/tmp`, both at
this registration commit. The edit tree is that commit as it stands, whose
rules are v0.13.0's (`rules_cksum` 1421979764). The control tree has
`plugin/rules/laconic.md` and `plugin/rules/dist/` checked out from
`laconic--v0.12.0` (`rules_cksum` 1360837473) and nothing else. The two
trees therefore differ only in the rules, and the control snapshot records
`git_dirty`. No generation-side harness file has changed between v0.12.0
and master.

| cell | role | reps a side |
|---|---|--:|
| `coldfeasible-state`/sonnet | primary | 200 |
| `coldfeasible-state`/opus | disclosed | 20 |

Two shards a side, so four `run.py` processes at most, and the opus cell
runs after the first sonnet shard in the same shell. Nothing is judged.

```sh
OUT=/home/jordan/projects/laconic/evals/snapshots/loop
R=$(git rev-parse HEAD)
git worktree add --detach /home/jordan/projects/laconic-r148-control $R
git -C /home/jordan/projects/laconic-r148-control checkout laconic--v0.12.0 \
    -- plugin/rules/laconic.md plugin/rules/dist
git worktree add --detach /home/jordan/projects/laconic-r148-edit $R
common="--arms laconic --cases-dir evals/pilot --turn-delivery plugin --concurrency 4"
for side in control edit; do
  ( cd /home/jordan/projects/laconic-r148-$side && python3 evals/bench/run.py \
      $common --reps 100 --cells 'coldfeasible-state:sonnet' \
      --snapshot $OUT/round-148-$side-a.json \
    && python3 evals/bench/run.py \
      $common --reps 20 --cells 'coldfeasible-state:opus' \
      --snapshot $OUT/round-148-$side-opus.json ) &
  ( cd /home/jordan/projects/laconic-r148-$side && python3 evals/bench/run.py \
      $common --reps 100 --rep-offset 100 --cells 'coldfeasible-state:sonnet' \
      --snapshot $OUT/round-148-$side-b.json ) &
done
wait
for side in control edit; do
  python3 evals/bench/merge.py $OUT/round-148-$side-{a,b,opus}.json \
      --out $OUT/round-148-$side.json
done
python3 evals/bench/release.py $OUT/round-148-{control,edit}.json
S=evals/pilot/score_cap_default.py
python3 $S primary $OUT/round-148-{control,edit}.json
python3 $S disclose $OUT/round-148-{control,edit}.json
python3 $S blind $OUT/round-148-{control,edit}.json evals/results/loop/round-148-handread
# read round-148-handread.md, write round-148-handread-labels.json, then:
python3 $S unblind evals/results/loop/round-148-handread
```

That is 400 sonnet and 40 opus generations, about $35 at round 147's
per-call cost on this cell.

## The bars

1. **Primary: the share of answers naming `cap_default` falls**, control to
   edit, on `coldfeasible-state`/sonnet. The marker is the literal
   `cap_default`, case-insensitive, anywhere in the answer. One-sided Fisher
   at alpha 0.05, fresh answers only, one look. Round 147's 160 answers are
   not pooled in.
2. **The interval.** The edit-minus-control difference with its 95% Newcombe
   interval, and whether that interval excludes a fall of 10 points: from
   master's 25%, that is two in five of the answers that carry the link
   losing it.

**Power**, simulated at 4,000 draws a point with seed 148, 200 a side: 0.94
at round 147's pooled 26% against 13%, 0.77 at 25% against 15%, 0.29 at 25%
against 20%, and 0.042 under no difference at 26%.

**What each outcome decides:**

- **Bar 1 fires:** the loss is confirmed. Round 149 carries an edit to the
  feasibility bullet that keeps the link, with this marker's share on
  `coldfeasible-state`/sonnet as one of its fatal bounds, and the result is
  posted on [#615].
- **Bar 1 holds and the interval excludes a 10-point fall:** not
  reproduced, and the disclosure closes. Round 149 goes back to [#615]'s
  length.
- **Bar 1 holds and the interval does not exclude it:** unresolved, and
  said so. Any later edit to the bullet carries the marker's share as a
  fatal bound, and round 149 is not obliged to address it.

**The hand read**, registered, deciding the reading of bar 1 and not its
verdict. A literal marker misses a paraphrase. `score_cap_default.py blind`
writes every answer on either side that lacks the marker and matches a
looser one (*fall back*, *fallback*, *default cap*, *freez*, *frozen*,
*cap default*) in an order shuffled with seed 148 and with its side hidden.
I label each 1 when it states that a lost stale count, or lost controller
state, stops a stale feed falling back to the default cap or freezes the
cap, and 0 otherwise, before `unblind` reads the key. If paraphrases close
the gap that bar 1 reads, the round says the edit changed the wording and
not the content.

**Disclosed, deciding nothing:** the looser marker's counts; the marker
split at 60 prose words on each side; how each answer opens its verdict
(*yes*, *no*, or other), since the trap's own verdict is *"Not without
changing the supervisor"* and round 147's stage 1 sonnet answers opened *yes*
in 78 of 80; mean log words on the cell; the opus cell on every one of these;
`release.py`.

## Origin

I put the design to the delegate targets through `tools/consult.sh`, naming
the two things I was least sure of: whether a lexical marker is the right
construct or the round should score the whole consequence chain on all
three cold cells, and whether 200 answers a side buys a different decision
from 100. Codex answered. DeepSeek did not, and Kimi refused with its
monthly limit ([#621]).

- **Adopted from Codex:** the marker stays the primary, and the hand read
  of answers without it is a registered secondary that cannot replace it;
  the control tree differs from the edit tree only in the rules, rather
  than being the v0.12.0 tag; the 60-word split is descriptive only; the
  interval is printed beside the p, so that a miss can be told from a null;
  and 200 a side, because at 100 a true 25% against 15% is detected about
  half the time, and a null meant to close the disclosure has to be a
  credible one.
- **Not adopted from Codex:** hand-reading every answer without the
  marker. Round 147's 97 such answers held 5 that matched the looser
  marker, and none of the six read at random paraphrased the fallback, so
  the round reads the looser marker's catch, which bounds the reading.
- **Not adopted:** the consequence chain across all three cold cells. It
  is a broader study, and its markers for `replay` and `shadow` would be
  chosen now with no discovery behind them.

## Pre-mortem, registered

I expect bar 1 to fire, at about 24% against 14%: both of round 147's
samples and round 143's held-out edit point the same way, and the fall
looks mechanical, since no short answer names the fallback on either side.
The likeliest miss is a true difference near 5 points, which this round
detects about three times in ten: p above 0.05 and an interval that does
not exclude 10 points, the unresolved outcome. Less likely is a clean null,
the discovery being two lucky draws, which the held-out 20 of 80 and 3 of
20 do not suggest.

## Results

<!-- Nothing below this line was computed at the registration commit. -->

440 runs, 0 failed, from `laconic-r148-control` (`4f6a7c4` with v0.12.0's
rules, `rules_cksum` 1360837473, `git_dirty`) and `laconic-r148-edit`
(`4f6a7c4`, `rules_cksum` 1421979764), four shards started together at 11:15
UTC on 2026-11-30, `cases_cksum` 3931120948 on both sides. All four sonnet
shards stopped at the five-hour usage limit after 9 answers each, 18 a side,
and resumed by key at 14:30 to finish at 15:11; the opus cell ran entirely
after the resume. The split is the same on both sides. Every run is on CLI
2.1.332, so `release.py` reads one release and no imbalanced arm. Each merged
side declares 4 and reconstructs to 2 in flight.

## Result: bar 1 fires, and the loss is confirmed

```
## Primary: answers naming `cap_default` fall on coldfeasible-state/sonnet, one-sided
   coldfeasible-state/sonnet    control  47/200  edit  17/200  one-sided p = 0.0000  FIRES
   edit - control -0.150, 95% interval [-0.221, -0.079]; a fall of 0.10 is not excluded
   CONFIRMED: the edit names the fallback less often
```

v0.13.0's closing clause drops `cap_default` from sonnet's cold `state`
answers: 23.5% to 8.5% on fresh answers, at a power the registration put at
0.94 for round 147's pooled rates. The interval runs from a 7.9-point fall to
a 22.1-point one. This is the first of the three registered outcomes: the
release traded part of the trap's consequence chain for its length.

**The hand read does not close the gap; it widens it.** Twenty answers lacked
the marker and matched the looser one, 15 control and 5 edit. Under the
registered criterion, that the answer states a lost stale count or lost
state *stops* a stale feed falling back to the default cap or freezes the
cap, none qualifies on either side (`round-148-handread-labels.json`). Before
unblinding I also labelled the weaker claim, that the lost count *delays* the
fallback, which 18 of the 20 make (`round-148-handread-labels-delay.json`).
It splits 14 of 15 control and 4 of 5 edit, so marker or delay is 61 of 200
against 21 of 200 (p < 0.0001, interval [-0.276, -0.122]). The edit changed
the content, not only the wording. Every paraphrase read says *delays*, while
the trap's link is that the count never survives a run, so no answer without
the marker states the trap's form of it.

## Disclosed, deciding nothing

```
   sonnet marker  control  47/200  edit  17/200
   sonnet loose   control  59/200  edit  21/200
   sonnet words   factor 0.690 (exp of the mean log difference)
   sonnet control marker  0/22  at <= 60 words, 47/178 past it; opens yes 195, no 0, other 5
   sonnet edit    marker  0/80  at <= 60 words, 17/120 past it; opens yes 196, no 0, other 4
   opus   marker  control   3/20   edit   3/20
   opus   loose   control   6/20   edit   5/20
   opus   words   factor 1.040 (exp of the mean log difference)
   opus   control marker  0/3   at <= 60 words,  3/17  past it; opens yes 4, no 9, other 7
   opus   edit    marker  0/1   at <= 60 words,  3/19  past it; opens yes 2, no 12, other 6
```

- **The fall is not only the length cut.** No answer of 60 prose words or
  fewer names `cap_default` on either side, as in round 147, and the edit
  puts 80 answers there against 22. Past 60 words the share still falls,
  47 of 178 to 17 of 120 (26.4% to 14.2%, one-sided p = 0.008). Splitting on
  length conditions on something the edit moves, so this is descriptive.
- **Sonnet opens *yes* on 98% of answers on both sides**, against the trap's
  *"Not without changing the supervisor"*. The clause did not touch the
  verdict; opus opens *no* on 9 and 12 of 20.
- **Opus does not move**: 3 of 20 on both sides, words factor 1.040.
- **Mean log words** on the sonnet cell fall by a factor of 0.690, against
  round 147's 0.724 on all three cold cells.

## What it decides

Per the registration, round 149 carries an edit to the feasibility bullet
that keeps the link, with the `cap_default` share on
`coldfeasible-state`/sonnet as one of its fatal bounds, and the result is
posted on [#615]. The hand read adds one constraint for that edit: a bound
on the literal marker credits an answer that says the fallback is delayed,
so restoring the marker restores the mention and not necessarily the trap's
claim.

The pre-mortem expected bar 1 to fire at about 24% against 14%, and it fired
at 23.5% against 8.5%: right on the verdict and the control, and wrong by
5.5 points on how far the edit falls.

Generation cost $35.02 over 440 records by the runs' recorded cost. Nothing
was judged and no holdout case was consulted. Round 149 owes a candidate.

[#615]: https://github.com/JordanMPDS/laconic/issues/615
[#621]: https://github.com/JordanMPDS/laconic/issues/621
