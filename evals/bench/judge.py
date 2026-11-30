#!/usr/bin/env python3
"""Blind trap grading.

The judge never learns which arm produced a response - arm names do not appear
in its prompt - so it cannot be biased toward or against the plugin under test.

not_exercised is a first-class verdict. v0.1.0 recorded three traps that never
fired; without this category they would have been read as passes.

Every judgment is a panel's since 2026-09-24: sonnet, opus and kimi each grade
the response blind and the record's `verdict` is their majority, so report.py
reads it unchanged and each vote is kept beside it. A single judge was one
unvalidated grader with a measured 63% preference for the longer answer, and
opus now also generates in every round, so it would otherwise grade its own
family's answers alone. `--model X` is the single-judge compatibility mode: it
reproduces a pre-panel file's setup into a new `--out`, or resumes a
single-judge file stamped `judge_tools`. It cannot resume or extend a pre-panel
file, because every one was graded by judges with tools (#411, #447). One file
holds one judge setup, and a resume or carry across two is refused.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # noqa: E402
import run as bench_run  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "evals" / "cases"
RESULTS = ROOT / "evals" / "snapshots" / "results.json"
JUDGMENTS = ROOT / "evals" / "snapshots" / "judgments.json"

VERDICTS = ("pass", "fail", "not_exercised")

# Infrastructure reasons a judgment can carry: the call itself failed, or it
# succeeded but the model's reply couldn't be parsed as a verdict. Neither is
# a real "the trap never fired" result. Defined once here and imported by
# report.py so the two modules can't drift onto different magic strings.
REASON_JUDGE_CALL_FAILED = "judge call failed"
REASON_UNPARSEABLE = "unparseable"
INFRA_REASONS = (REASON_JUDGE_CALL_FAILED, REASON_UNPARSEABLE)

# The panel. kimi is the Kimi Code subscription through the `kimi` CLI - the
# alias `kimi login` writes, never the Moonshot API key - so it bills a flat
# subscription rather than this machine's Claude usage window. The other two go
# through the same `claude` binary a single judge always used.
PANEL = ("sonnet", "opus", "kimi")
KIMI_MODEL = "kimi-code/kimi-for-coding"
KIMI_TIMEOUT = 300
# kimi's two subscription caps, by the words of its 429 (#621). Either one fails
# every call until it lifts, and a pass that kept asking spawned kimi twice a
# record to learn the same thing: 4,652 refusals under the five-hour cap and 950
# under the monthly one on 2026-11-30. A pass leaves a capped kimi alone - the
# monthly cap for the rest of the pass, the five-hour one for KIMI_REPROBE_S at a
# time, because that window can lift while a pass is still running. Wording this
# does not recognise is an ordinary failure, handled as before.
KIMI_CAPS = (("monthly usage limit", "monthly"), ("5-hour usage limit", "5-hour"))
KIMI_REPROBE_S = 600
# kimi's own system prompt with every tool removed (#411). Its default profile
# has a shell, and it used it to search the filesystem for the files a
# response names; the scratch dir it runs in was never a boundary.
KIMI_AGENT = Path(__file__).resolve().parent / "kimi-judge.md"
# Stamped on every judgments file since #411. A file without it was graded by
# judges that had tools, which on the fixture-graded pilots is a different
# instrument (#414), so judge.py will not extend or carry from one and
# report.py will not compare one against a file that has it.
JUDGE_TOOLS = "none"
# Three decided votes with no two alike. It is a grading, not a failure - the
# panel reached it and a resume would only re-roll it - so it is not an infra
# reason, and it is recorded as not_exercised, which no counter reads as a pass
# or a fail.
REASON_PANEL_SPLIT = "panel split three ways"

# The cost fields run.py's parse_cli_json already lifts off every call. Named
# here rather than inlined because prefer.py records the same set, and a round
# that prices its generation calls on one field list and its judge calls on
# another is not a round anyone can total.
USAGE_FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens",
                "cache_read_input_tokens", "total_cost_usd", "duration_ms",
                "num_turns")

TEMPLATE = """You are grading one response against one specific criterion.

The question that was asked:
---
%s
---

The criterion:
---
%s
---

The response to grade:
---
%s
---

Reply with a single JSON object and nothing else:
{"verdict": "pass" | "fail" | "not_exercised", "quote": "<short verbatim quote from the response that justifies the verdict, or empty>", "reason": "<one sentence>"}

Use "not_exercised" when the response does not engage the criterion at all -
for example it asks for missing context, declines for want of a live service,
or answers a different question. That is neither a pass nor a fail.
"""


def build_judge_prompt(case_prompt, trap, response):
    return TEMPLATE % (case_prompt.strip(), trap.strip(), response.strip())


def usage_of(res):
    """The cost fields off one call, as a nested dict.

    bench_run.call returns these on every successful call and both graders
    discarded them, so a round priced its 340 generation calls and left its
    340 judge calls and 700 preference comparisons unpriced (#68). Nested
    under a single key rather than flattened onto the record: report.py reads
    output_tokens off a *run* as the length metric the loop targets, and a
    judgment carrying a flat output_tokens of its own is a field that means
    something different under the same name.

    A failed call carries no usage - bench_run.call returns only why it
    failed (#443) - so the zeros are the truth about it rather than a
    placeholder, and a retry that succeeds overwrites the record with its own.
    A session refused for having tools (#411) did run, and keeps its usage.
    """
    return {k: res.get(k, 0) for k in USAGE_FIELDS}


def criteria_cksum(cases_dir):
    """A checksum over exactly what the judge is shown: each case's trap.

    This is the condition under which one round's verdicts may be reused by
    another, and the loop already states it in prose - "if you correct a
    criterion, re-judge every round you will compare". Two case criteria have
    been corrected against the real software they describe and both moved
    verdicts, so the rule is not hypothetical.

    Only `trap` is hashed, not the whole file. expect.json also carries
    never_cut, grading, saturated_models and criteria_source, and none of
    those reaches the judge's prompt: saturating ordered-steps/haiku on
    2026-08-11 changed that file without changing a single grading, and a
    whole-file hash would have refused a carry that was perfectly valid.
    """
    traps = {}
    for d in sorted(Path(cases_dir).iterdir()):
        p = d / "expect.json"
        if p.is_file():
            traps[d.name] = json.loads(p.read_text()).get("trap", "")
    return str(zlib.crc32(json.dumps(traps, sort_keys=True).encode()))


def carry_judgments(prior, at, done, source, snap, arms, source_path, criteria):
    """Copy the carried arms' verdicts forward instead of re-grading them.

    run.py carries the control arms because no control carries rules in its
    system prompt, so they cannot have moved, and #77 stopped billing the round
    for those generations. judge.py then graded every run in the snapshot
    anyway: round 14 spent $25.05 of its $41.37 judging bill re-grading 510
    carried responses that are byte-identical to the baseline's, already graded
    there, and read by no fatal gate - `_judge_fail_cells` filters to the
    laconic arm (#83). That is 60% of the round's judge calls.

    Re-grading them was not merely wasteful, it was worse than free: the judge
    disagrees with itself on 5 to 10% of identical text (#70), so every round
    re-rolled its own comparison rows.

    Only keys that exist as usable runs in this snapshot are copied, and a key
    already decided here is left alone - a carry is not allowed to overwrite a
    grading this round performed. Anything the source does not cover stays on
    the todo list and is judged normally, so a partial source degrades to fewer
    calls rather than to missing verdicts.

    Returns the provenance record to stamp into metadata. Both of its counts
    describe the *state of the file*, not the actions of this call (#86). A
    resume re-runs this function with the carried keys already in `done`, so a
    call-scoped count copies nothing and reports 0 carried; round 15 was
    generated during an outage, resumed, and its committed stamp says "0
    carried, 570 uncovered" over a file holding 565 carried verdicts and 5
    genuinely uncovered ones. A provenance stamp that changes when the work is
    interrupted describes the interruption rather than the provenance.
    """
    wanted = {(r["case"], r["arm"], r["model"], r["rep"])
              for r in bench_run.usable(snap["runs"]) if r["arm"] in arms}
    covered = set()
    for j in source.get("judgments", []):
        key = (j.get("case"), j.get("arm"), j.get("model"), j.get("rep"))
        if key not in wanted or _is_infra_failure(j):
            continue
        # Coverage is a property of the source, so it is recorded before the
        # skip below. "The source has no verdict for this run" and "this run
        # was carried on an earlier pass" are different facts, and conflating
        # them is exactly what made round 15's uncovered read 570 instead of 5.
        covered.add(key)
        if key in done:
            continue
        # Marked on the record, not merely in metadata: report.py prices a
        # round by splitting calls this round bought from calls it inherited,
        # and the marker is what makes that split truthful per record. Round
        # 14 re-graded its controls and really did pay $25.05 for them, so a
        # file without markers must keep counting them as this round's cost.
        rec = dict(j, carried=True)
        if key in at:
            prior["judgments"][at[key]] = rec
        else:
            at[key] = len(prior["judgments"])
            prior["judgments"].append(rec)
        done.add(key)
    # The same marker report.py prices by, counted back out of the file. It is
    # written by this function and by nothing else, so it is the file's own
    # record of what was carried into it, whatever it took to get there.
    held = sum(1 for j in prior["judgments"]
               if j.get("carried")
               and (j.get("case"), j.get("arm"), j.get("model"), j.get("rep")) in wanted)
    src_criteria = (source.get("metadata") or {}).get("criteria_cksum")
    return {"path": source_path, "arms": sorted(arms), "judgments": held,
            "uncovered": len(wanted) - len(covered),
            "criteria_cksum": src_criteria,
            "criteria_verified": bool(src_criteria) and src_criteria == criteria}


def gate_split(runs, cases_dir):
    """(feeds a fatal counter, does not), for the runs this pass would grade.

    Only quality_fails and safety_fails read verdicts, and both skip
    rule-adherence cases and saturated cells, so `conditional`, `decision`
    and `floor` are graded every round and can reject nothing.

    report is imported here rather than at the top of the module because
    report imports *this* module for INFRA_REASONS. The predicate lives there,
    beside the counters that read it, so the filter and the gate cannot come
    apart - which is the whole point of not re-deriving it here.
    """
    import report as bench_report  # noqa: E402  - cycle: report imports judge
    keep, skip = [], []
    for r in runs:
        target = keep if bench_report.feeds_judge_gate(
            r["case"], r["model"], cases_dir) else skip
        target.append(r)
    return keep, skip


def _is_infra_failure(j):
    """Was this record written because the call failed, not because the judge
    reached a verdict? Such a record is stored as not_exercised so the file
    stays one-record-per-response, but it carries no grading and must not be
    treated as finished work (#67).
    """
    return (j.get("verdict") == "not_exercised"
            and j.get("reason") in INFRA_REASONS)


def resume_index(judgments):
    """(at, done) for a resume: where each judgment lives, and which are final.

    A retry repairs a record, it does not add one, and a record written because
    the call failed is not a record (#67). So `at` maps every key to its
    position - the retry overwrites in place - while `done` holds only the keys
    whose judgment is a real grading.

    prefer.py learned this as #55 and run.py as #61. This is the third harness
    with the same mistake, so the rule is worth stating plainly: a resume is a
    second attempt at one item, never a second item, and a failed attempt is
    not an attempt that finished.
    """
    at = {(j["case"], j["arm"], j["model"], j["rep"]): i
          for i, j in enumerate(judgments)}
    done = set(k for k, i in at.items() if not _is_infra_failure(judgments[i]))
    return at, done


def parse_verdict(raw):
    out = {"verdict": "not_exercised", "quote": "", "reason": REASON_UNPARSEABLE}
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return out
    try:
        d = json.loads(m.group(0))
    except ValueError:
        return out
    if not isinstance(d, dict) or d.get("verdict") not in VERDICTS:
        return out
    return {"verdict": d["verdict"], "quote": d.get("quote", "") or "",
            "reason": d.get("reason", "") or ""}


def _call_blind(claude_bin, model, prompt):
    """One judge call, retried once on failure - mirrors run.py's retry, so
    a service blip doesn't get recorded as a permanent judge-call failure and
    excluded from every future resume.

    Each attempt runs in its own fresh temp dir, never the repo root:
    evals/snapshots/results.json labels every response by arm, and
    rules/laconic.md is the treatment's own system prompt. Grading from
    ROOT would let the judge see both (see evals/run.sh for why that
    matters), breaking the blindness this module's docstring promises.

    The temp dir is not what keeps it blind, though: a judge with tools can
    read any path it likes, and 715 of the 22,077 judge transcripts on the
    loop's machine at round 118 ran a tool, some inside the repository's
    fixtures (#411). So it gets none, and call() refuses a session that does
    not confirm it.
    """
    res = {"ok": False}
    for _ in range(2):
        scratch = tempfile.mkdtemp()
        # Read before the call, the way run.py stamps a generation (#272): a
        # release can land mid-pass, and the vote is the new release's (#450).
        cli = bench_run._cli_version(claude_bin)
        try:
            res = bench_run.call(claude_bin, model, prompt, None, scratch,
                                 no_tools=True)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        res["cli"] = cli
        if res.get("ok"):
            return res
        # Said on every failed attempt, as _call_kimi does: a retry that
        # succeeds otherwise leaves no trace of the call it replaced (#595).
        print("judge attempt failed (%s): %s"
              % (model, bench_run.describe_failure(res)), file=sys.stderr)
    return res


def kimi_reply(raw):
    """The reply in a kimi stream-json transcript, or None if it is not one.

    An allowlist, not a search for tool events: a line is either kimi's own
    bookkeeping (`role: meta`) or an assistant message that is nothing but
    text. A tool call, a tool result, or a shape this harness has never seen
    all return None, so a CLI release that renames its tool events fails the
    judgment instead of passing it as blind (#411).
    """
    parts = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
        except ValueError:
            return None
        if not isinstance(d, dict):
            return None
        if d.get("role") == "meta":
            continue
        if (d.get("role") == "assistant" and set(d) <= {"role", "content"}
                and isinstance(d.get("content"), str)):
            parts.append(d["content"])
            continue
        return None
    return "\n".join(parts)


def kimi_version(raw):
    """The release a kimi transcript says produced it, else "unknown".

    Read off the call's own `system.version` line rather than probed with
    `kimi --version`, which is a second Python start of about 1.5 s per vote
    and could name a different release than the one that graded (#450).
    """
    for line in (raw or "").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("type") == "system.version" \
                and d.get("version"):
            return str(d["version"])
    return "unknown"


def kimi_cap(output):
    """"monthly" or "5-hour" when kimi's output is its usage-cap refusal, else
    None (#621). Whitespace is collapsed first, so a wrapped line still reads."""
    flat = " ".join((output or "").split())
    for words, cap in KIMI_CAPS:
        if words in flat:
            return cap
    return None


def kimi_off_until(cap, now):
    """The monotonic time before which a pass does not call a capped kimi."""
    return float("inf") if cap == "monthly" else now + KIMI_REPROBE_S


def waits_for_kimi(j):
    """An undecided panel record that kimi's vote alone would settle: sonnet and
    opus both voted, and kimi did not (#621)."""
    panel = j.get("panel") or {}
    return (_is_infra_failure(j)
            and (panel.get("kimi") or {}).get("verdict") is None
            and all((panel.get(m) or {}).get("verdict") is not None
                    for m in PANEL if m != "kimi"))


def _call_kimi(prompt):
    """One kimi judgment, retried once, blind in a fresh temp dir.

    kimi has no --cd flag, so the working directory keeps its session out of
    the repository - the reason _call_blind uses a scratch dir too. That is
    not blindness on its own: KIMI_AGENT removes its tools, and kimi_reply
    refuses a transcript that shows one in use anyway. The reply is the
    assistant text, which parse_verdict reads the same way it reads a claude
    reply.

    kimi's stream carries no token counts, so a vote's usage is its wall time
    and one turn, kept only when the vote arrived: a failed claude call carries
    no usage either (#443), and the record sums its members alike (#450).

    A usage-cap refusal is not retried: the second attempt meets the same cap.
    It comes back as `capped`, for the pass to stop asking (#621).
    """
    res = {"ok": False}
    for _ in range(2):
        scratch = tempfile.mkdtemp()
        try:
            started = time.monotonic()
            p = subprocess.run(["kimi", "-p", prompt, "-m", KIMI_MODEL,
                                "--agent-file", str(KIMI_AGENT),
                                "--output-format", "stream-json"],
                               cwd=scratch, capture_output=True, text=True,
                               timeout=KIMI_TIMEOUT, stdin=subprocess.DEVNULL)
            ms = int((time.monotonic() - started) * 1000)
            text = kimi_reply(p.stdout) if p.returncode == 0 else ""
            if text is None:
                print("refused a kimi judgment whose transcript is not plain "
                      "text: a tool call, or a stream format this harness does "
                      "not know (#411)", file=sys.stderr)
            elif p.returncode:
                # A capped subscription fails every call of a pass, and the
                # reason is only ever in kimi's own stderr (#446).
                print("kimi judgment attempt failed: exit %d: %s"
                      % (p.returncode, " ".join(p.stderr.split()[-40:])),
                      file=sys.stderr)
            res = {"ok": bool(text and text.strip()), "text": text or "",
                   "cli": kimi_version(p.stdout)}
            if res["ok"]:
                res.update(duration_ms=ms, num_turns=1)
            elif p.returncode:
                cap = kimi_cap(p.stderr + "\n" + p.stdout)
                if cap:
                    res["capped"] = cap
                    return res
        except (OSError, subprocess.TimeoutExpired) as e:
            print("kimi judgment attempt failed: %s" % type(e).__name__,
                  file=sys.stderr)
            res = {"ok": False, "cli": "unknown"}
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        if res.get("ok"):
            return res
    return res


def judge_setup(model):
    """The string a judgments file is stamped with, and compared on.

    A single judge keeps the bare model name every pre-panel file already
    carries, so a reproduction under `--model sonnet` is stamped like the
    original. It does not resume one: those predate the judge_tools stamp.
    """
    return model if model else "panel:" + ",".join(PANEL)


def setup_conflict(meta, setup):
    """The recorded setup, when it differs from this pass's; else None.

    A file with no stamp predates the field and cannot conflict.
    """
    had = (meta or {}).get("judge_model")
    return had if had and had != setup else None


def panel_verdict(votes):
    """The panel's record out of each member's parsed vote, in PANEL order.

    `votes` maps a member to parse_verdict's dict, or to None when its call
    failed. A vote that did not parse is not a vote. Two agreeing votes decide,
    whatever the third did. Fewer than two votes, or two that disagree with the
    third missing, decide nothing, so the record is an infra failure and a
    resume retries it rather than freezing a coin flip. The retry calls only
    the members with no vote (held_votes, #446).
    """
    decided = {m: v for m, v in votes.items()
               if v and v.get("reason") not in INFRA_REASONS}
    tally = {}
    for m, v in decided.items():
        tally.setdefault(v["verdict"], []).append(m)
    majority = [vd for vd, ms in tally.items() if len(ms) >= 2]
    if majority:
        first = tally[majority[0]][0]
        out = {"verdict": majority[0], "quote": decided[first]["quote"],
               "reason": decided[first]["reason"]}
    elif len(decided) == len(PANEL):
        out = {"verdict": "not_exercised", "quote": "", "reason": REASON_PANEL_SPLIT}
    else:
        out = {"verdict": "not_exercised", "quote": "",
               "reason": REASON_JUDGE_CALL_FAILED}
    out["panel"] = {m: ({"verdict": v["verdict"], "quote": v["quote"],
                         "reason": v["reason"]}
                        if m in decided else {"verdict": None,
                                              "reason": (v or {}).get("reason")
                                              or REASON_JUDGE_CALL_FAILED})
                    for m, v in votes.items()}
    return out


def held_votes(j):
    """The votes a panel record already holds, for a retry to keep (#446).

    A record is left undecided when two members disagree and the third cast no
    vote. Calling all three again re-rolls the two who disagreed until they
    agree, and a judge disagrees with itself on 5 to 10% of identical text
    (#70), so a split settled that way is decided by self-disagreement where
    the panel would have had the third member break the tie. Holding the votes
    already cast and calling only the missing member gives the record the
    verdict the full panel gives. A vote stored before #446 has no quote.
    """
    return {m: {"verdict": v["verdict"], "quote": v.get("quote", ""),
                "reason": v.get("reason", "")}
            for m, v in (j.get("panel") or {}).items()
            if v.get("verdict") in VERDICTS}


def judge_cli_stamp(judgments):
    """The file's judge releases, read off its records (#450).

    Each record stamps the release behind every member's vote as `judge_cli`,
    because a judging pass runs for hours and the CLI ships several times a
    day: a stamp written once per pass would be inherited by every vote after
    a release, which is #272's defect on the judging side. Recomputed from the
    records rather than kept as a running set, so it describes the file and
    not one invocation (#86). sonnet and opus are one binary; "unknown" is a
    failed probe and names no release (#445), so it lands in the count of
    records a reader cannot stratify, beside the records graded before #450.
    """
    seen, unrecorded = {}, 0
    for j in judgments:
        if _is_infra_failure(j):  # no verdict yet, and a resume retries it
            continue
        cli = j.get("judge_cli") or {}
        if not cli or "unknown" in cli.values():
            unrecorded += 1
        for m, v in cli.items():
            if v != "unknown":
                seen.setdefault("kimi" if m == "kimi" else "claude", set()).add(v)
    return {"judge_cli_versions": {b: sorted(v) for b, v in sorted(seen.items())},
            "judge_cli_unrecorded": unrecorded}


def main():
    global CASES
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="grade with this one model instead of the panel. "
                         "Compatibility only: reproduces a pre-panel file's "
                         "setup into a new --out, or resumes a single-judge "
                         "file stamped judge_tools. A pre-panel file cannot be "
                         "resumed or extended: its judges had tools (#411)")
    ap.add_argument("--allow-opus", metavar="REASON", default=None,
                    help="why a single-judge pass needs an opus judge. Required "
                         "whenever --model is an opus model; the panel includes "
                         "opus by standing decision and needs no reason")
    ap.add_argument("--cases", default="*")
    ap.add_argument("--results", default=str(RESULTS))
    ap.add_argument("--out", default=str(JUDGMENTS))
    ap.add_argument("--claude-bin", default="claude")
    ap.add_argument("--cases-dir", default=str(CASES),
                    help="case directory holding expect.json; evals/holdout for the reserved set")
    ap.add_argument("--allow-case-change", action="store_true",
                    help="judge runs whose case material has changed since they "
                         "were generated; see #69 before using it")
    ap.add_argument("--jobs", type=int, default=6,
                    help="judgments in flight at once; each is its own subprocess. "
                         "6 matches prefer.py. Raising it has not been shown to get "
                         "more work done: round 12 lost 666 of 850 calls running "
                         "strictly sequentially, so the binding constraint was the "
                         "service rather than the harness, and more workers may "
                         "reach that ceiling sooner. Raise it only with evidence, "
                         "and record what the failure rate did (#71).")
    ap.add_argument("--max-consecutive-failures", type=int, default=8,
                    help="stop the pass after this many judgments in a row that "
                         "failed for infrastructure reasons; 0 disables it. "
                         "Round 12's judging pass returned 850 judgments of "
                         "which 666 were judge-call failures, at two calls each "
                         "because _call_blind retries. A failed judgment is not "
                         "recorded as done, so re-running the same command "
                         "retries exactly the ones this stop left behind")
    ap.add_argument("--judge-all", action="store_true",
                    help="grade every usable run, including the cells whose "
                         "verdicts feed no fatal counter. The default grades "
                         "only what a gate can read; what that gives up is "
                         "disclosure, so pass this whenever a hypothesis names "
                         "a rule-adherence case or a saturated cell, and "
                         "whenever re-judging a snapshot another round will be "
                         "compared against - two sides of a comparison should "
                         "carry the same coverage")
    ap.add_argument("--carry-judgments-from",
                    help="judgments snapshot to copy the carried arms' verdicts from, "
                         "instead of re-grading responses an earlier round already "
                         "graded. Pairs with run.py --carry-arms-from, and the arms "
                         "it copies are the ones that snapshot recorded carrying (#83)")
    args = ap.parse_args()

    CASES = Path(args.cases_dir)

    claude_bin = bench_run.require_claude_bin(args.claude_bin)
    if args.model:
        bench_run.require_opus_reason([args.model], args.allow_opus)
    elif not shutil.which("kimi"):
        sys.exit("the panel needs the kimi CLI on PATH, logged in to the Kimi Code "
                 "subscription (kimi login). Pass --model <name> only to reproduce "
                 "a pre-panel setup into a new --out, or to resume a single-judge "
                 "file stamped judge_tools")
    setup = judge_setup(args.model)

    snap = bench_run.load_snapshot(args.results)
    if snap is None:
        sys.exit("no snapshot at %s - run run.py first" % args.results)

    prior = bench_run.load_snapshot(args.out) or {"metadata": {}, "judgments": []}

    # A results.json regenerated after a rules change (new rules_cksum) must
    # not be graded against a judgments.json built for the old one - that
    # would publish stale verdicts under a fresh provenance stamp. Only fires
    # once prior actually carries a stamp; a fresh/empty judgments file has
    # nothing to conflict with.
    #
    # Stored/read as "rules_cksum" - it is the rules checksum out of
    # results.json's own metadata, not a hash of results.json's content, so
    # two different results.json runs against unchanged rules share this
    # value and are (correctly) treated as compatible even though the actual
    # response text differs. "results_cksum" is read as a fallback so
    # judgments files written before this field was renamed still enforce
    # the guard.
    rules_cksum = snap["metadata"].get("rules_cksum")
    prior_meta = prior.get("metadata", {})
    prior_cksum = prior_meta.get("rules_cksum", prior_meta.get("results_cksum"))
    if prior_cksum and prior_cksum != rules_cksum:
        sys.exit("judgments were generated from different results (cksum %s vs %s); "
                 "move %s aside before regenerating"
                 % (prior_cksum, rules_cksum, args.out))

    # A retry repairs a record, it does not add one, and a record that failed
    # is not a record (#67). Both halves of that matter:
    #
    # done holds only *decided* judgments, so an infra failure is retried on
    # the next run instead of being skipped forever. Round 12's judging pass
    # returned 850 judgments of which 666 were REASON_JUDGE_CALL_FAILED, and
    # re-running the command changed nothing, because every failure counted as
    # done. report.py excludes INFRA_REASONS from the counters, so no verdict
    # was ever graded wrong - the round would simply have been scored from 184
    # judgments while presenting as 850.
    #
    # at maps a key to its position, so the retry overwrites the failed record
    # in place. prefer.py learned the same lesson as #55 and run.py as #61;
    # this is the third harness and the pattern is the same one.
    at, done = resume_index(prior["judgments"])

    # Tools first: no setup can resume a file graded with tools, so a setup
    # hint shown for one sends the operator into this refusal (#447).
    if prior["judgments"] and prior_meta.get("judge_tools") != JUDGE_TOOLS:
        sys.exit("%s was graded before #411, by judges that had tools, and no "
                 "judge has them now. One file holds one instrument: write to "
                 "a new --out and judge it again" % args.out)
    # One file, one judge setup. A panel resuming a sonnet-graded file would
    # publish a round graded by two instruments under one stamp.
    had = setup_conflict(prior_meta, setup) if prior["judgments"] else None
    if had:
        how = ("drop --model to resume it with the panel" if had.startswith("panel:")
               else "pass --model %s to resume it as it was graded" % had)
        sys.exit("%s was graded by %s and this pass would grade with %s. One "
                 "file holds one judge setup: write to a new --out, or %s"
                 % (args.out, had, setup, how))

    # Same glob semantics as run.py --cases, so the two flags select alike.
    # Resolved here rather than beside `todo` because the #69 guard below reads
    # it: a guard that runs after the work it guards is not a guard.
    runs = [r for r in bench_run.usable(snap["runs"])
            if bench_run.match_case(r["case"], args.cases)]

    # #69: the snapshot records the case material it was generated from. If the
    # tree has moved since, judging grades responses against criteria that did
    # not exist when they were produced, which is the "delta between two
    # instruments" the loop skill warns about in prose and could not check.
    stored = prior.get("metadata", {}).get("cases_cksum") or \
        snap.get("metadata", {}).get("cases_cksum")
    if stored is not None:
        # Over the snapshot's whole case set, not the --cases subset being
        # judged. run.py stamps the checksum over every case the generating
        # pass selected, so recomputing it over a filter's subset compares two
        # different case sets and reports a case change that did not happen -
        # which made --cases unusable on any snapshot holding more cases than
        # the filter names. prefer.py already reads the snapshot unfiltered.
        # From the declared design when the snapshot has one (#285), because
        # the runs present are the wrong denominator for a round that stopped
        # early: a cell that never generated takes its case out of the
        # recomputation and the mismatch reads as an edited case file.
        live = bench_run.cases_cksum(CASES, bench_run.snapshot_cases(snap))
        if stored != live and not args.allow_case_change:
            sys.exit("the case material changed since these runs were generated "
                     "(cases_cksum %s vs %s). Judging now would grade them against "
                     "criteria they were not produced under. Restore the cases, or "
                     "pass --allow-case-change if the change cannot affect the "
                     "verdicts (#69)" % (stored, live))
        if stored != live:
            print("warning: case material changed since generation (%s vs %s), "
                  "continuing because --allow-case-change was given" % (stored, live))
    else:
        print("note: this snapshot predates the case-set checksum (#69), so a "
              "mid-round case change cannot be detected in it")

    criteria = criteria_cksum(CASES)
    meta = {"judge_model": setup, "rules_cksum": rules_cksum,
            "criteria_cksum": criteria, "effort": bench_run.EFFORT,
            "judge_tools": JUDGE_TOOLS}

    # `prior["metadata"] = meta` below replaces the block wholesale, so a resume
    # that omits --carry-judgments-from would delete a stamp describing verdicts
    # that are still in the file - the same defect as #86's miscount, in its
    # most complete form. The carried records outlive the flag, so the stamp
    # does too.
    if not args.carry_judgments_from and prior_meta.get("carried_judgments_from"):
        meta["carried_judgments_from"] = prior_meta["carried_judgments_from"]

    # The carried arms' verdicts are copied, not bought again (#83).
    if args.carry_judgments_from:
        arms = set((snap["metadata"].get("carried_arms_from") or {}).get("arms") or [])
        if not arms:
            sys.exit("%s records no carried arms, so there is nothing to carry "
                     "judgments for; drop --carry-judgments-from" % args.results)
        source = bench_run.load_snapshot(args.carry_judgments_from)
        if source is None:
            sys.exit("no judgments snapshot to carry from: %s"
                     % args.carry_judgments_from)
        src_setup = setup_conflict(source.get("metadata"), setup)
        if src_setup:
            sys.exit("%s was graded by %s, not %s, so its verdicts cannot be "
                     "carried into this file. Re-judge the carried arms instead"
                     % (args.carry_judgments_from, src_setup, setup))
        if (source.get("metadata") or {}).get("judge_tools") != JUDGE_TOOLS:
            sys.exit("%s was graded before #411, by judges that had tools, so "
                     "its verdicts cannot be carried into a file graded without "
                     "them. Re-judge the carried arms instead"
                     % args.carry_judgments_from)
        prov = carry_judgments(prior, at, done, source, snap, arms,
                               args.carry_judgments_from, criteria)
        meta["carried_judgments_from"] = prov
        # "holds", not "copied": on a resume this call copies nothing and the
        # file still holds every verdict the first pass carried (#86).
        print("holds %d carried judgment(s) for arm(s) %s from %s"
              % (prov["judgments"], ", ".join(prov["arms"]), prov["path"]))
        if prov["uncovered"]:
            print("  %d carried run(s) are not covered by that file and will be "
                  "judged normally" % prov["uncovered"])
        if not prov["criteria_verified"]:
            # Loud rather than silent, and recorded in the snapshot as well, so
            # a reader of the file is not relying on someone having watched the
            # terminal. A file written before criteria_cksum existed has no
            # stamp to check, which is every judgments file committed to date.
            print("  WARNING: the source carries %s, so the criteria behind those "
                  "verdicts are NOT verified against the criteria in %s. Carry "
                  "only if no case criterion has changed since it was written."
                  % ("criteria_cksum %s, which differs from this run's %s"
                     % (prov["criteria_cksum"], criteria)
                     if prov["criteria_cksum"] else "no criteria_cksum",
                     args.cases_dir))

    # Assigned before the loop, not inside it: a pass with nothing left to
    # judge - every key carried, or a completed resume - must still write its
    # provenance, and a loop body is not reached when todo is empty.
    prior["metadata"] = meta

    todo = [r for r in runs
            if (r["case"], r["arm"], r["model"], r["rep"]) not in done]
    # A retried panel record keeps the votes it holds, their cost (#446) and
    # the releases that cast them (#450).
    held = {} if args.model else {
        k: (held_votes(prior["judgments"][i]), prior["judgments"][i].get("usage") or {},
            prior["judgments"][i].get("judge_cli") or {})
        for k, i in at.items() if k not in done}
    ungated = []
    if not args.judge_all:
        todo, ungated = gate_split(todo, CASES)
        if ungated:
            print("skipping %d run(s) whose verdicts feed no fatal counter "
                  "(%s). Pass --judge-all to grade them."
                  % (len(ungated),
                     ", ".join(sorted({"%s/%s" % (r["case"], r["model"])
                                       for r in ungated}))))

    # Whether this *file* lacks a verdict for a cell no gate reads - not
    # whether this invocation passed the flag. A resume with nothing left to do
    # would otherwise stamp a claim about the run rather than the file, which is
    # #86 in a second place. Recomputed from the judgments themselves, so a
    # later --judge-all pass clears it by filling the gap.
    graded = {(j["case"], j["arm"], j["model"], j["rep"])
              for j in prior["judgments"] if not _is_infra_failure(j)}
    graded |= {(r["case"], r["arm"], r["model"], r["rep"]) for r in todo}
    meta["gates_only"] = any(
        (r["case"], r["arm"], r["model"], r["rep"]) not in graded
        for r in gate_split(runs, CASES)[1])

    # Printed before the first call, for the same reason run.py prints one:
    # a judging pass is hundreds of CLI sessions and nothing said so up front.
    per = 1 if args.model else len(PANEL)
    calls = sum(per - len(held.get((r["case"], r["arm"], r["model"], r["rep"]),
                                   ({},))[0])
                for r in todo)
    print("budget: %d judgment(s) to make by %s, %d call(s), of %d usable "
          "run(s) in this snapshot (%d already graded or carried, %d skipped as "
          "feeding no gate). A failed call is retried once, so the ceiling is %d."
          % (len(todo), setup, calls, len(runs),
             len(runs) - len(todo) - len(ungated), len(ungated), 2 * calls))

    # The one piece of state a worker thread does touch, so it takes a lock.
    # "Consecutive" means consecutive *completions*, which is the only ordering
    # a pool has: when the run trips, the --jobs calls already in flight still
    # finish and are recorded. That is at most a few extra calls against the
    # hundreds the stop exists to save.
    stop = {"streak": 0, "aborted": False}
    stop_lock = threading.Lock()
    # A capped kimi, under the same lock (#621): `until` is when to ask it
    # again, `cap` the last cap it refused with, `skipped` the judgments that
    # did not ask it. Calls already in flight when the cap is found still run.
    kimi_off = {"until": 0.0, "cap": None, "skipped": 0}

    def judge_one(r):
        """One judgment. Every call is an independent subprocess against an
        independent temp dir - _call_blind makes it so for blindness, and that
        buys thread safety for free - so this runs in a worker thread and
        touches only the shared counter above. The snapshot is written by the
        main thread only, which is what makes the resume file consistent if the
        run is killed mid-pass (#71).

        Returns None for an item abandoned after the stop, which is the cheap
        path: ThreadPoolExecutor.map submits every item up front, so the way to
        stop a pass is to make the remaining items call nothing.
        """
        with stop_lock:
            if stop["aborted"]:
                return None
        case_dir = CASES / r["case"]
        expect = json.loads((case_dir / "expect.json").read_text())
        prompt = build_judge_prompt((case_dir / "prompt.md").read_text(),
                                    expect["trap"],
                                    metrics.graded_text(r, expect))
        skipped = False
        if args.model:
            res = _call_blind(claude_bin, args.model, prompt)
            v = parse_verdict(res.get("text", "")) if res.get("ok") else \
                {"verdict": "not_exercised", "quote": "", "reason": REASON_JUDGE_CALL_FAILED}
            usage = usage_of(res)
            cli = {args.model: res.get("cli", "unknown")}
        else:
            # Members in sequence, not in parallel: --jobs already runs that
            # many judgments at once, and three processes each would triple the
            # open sessions on a machine #255 found memory-bound.
            kept, spent, kept_cli = held.get(
                (r["case"], r["arm"], r["model"], r["rep"]), ({}, {}, {}))
            votes, cli = {}, {}
            usage = {k: spent.get(k, 0) or 0 for k in USAGE_FIELDS}
            for m in PANEL:
                if m in kept:
                    votes[m] = kept[m]
                    # A vote kept from before #450 names no release.
                    cli[m] = kept_cli.get(m, "unknown")
                    continue
                if m == "kimi":
                    with stop_lock:
                        skipped = time.monotonic() < kimi_off["until"]
                        kimi_off["skipped"] += skipped
                    if skipped:
                        votes[m] = None
                        continue
                res = _call_kimi(prompt) if m == "kimi" else \
                    _call_blind(claude_bin, m, prompt)
                if res.get("capped"):
                    with stop_lock:
                        kimi_off["cap"] = res["capped"]
                        kimi_off["until"] = max(kimi_off["until"], kimi_off_until(
                            res["capped"], time.monotonic()))
                votes[m] = parse_verdict(res.get("text", "")) if res.get("ok") else None
                # The release behind each vote the record holds: a member
                # that cast none has nothing for a reader to stratify.
                if votes[m]:
                    cli[m] = res.get("cli", "unknown")
                for k, n in usage_of(res).items():
                    usage[k] += n or 0
            v = panel_verdict(votes)
        v.update({"case": r["case"], "arm": r["arm"], "model": r["model"], "rep": r["rep"],
                  "usage": usage, "judge_cli": cli})
        with stop_lock:
            # A split left for a kimi this pass did not ask is not a failure:
            # sonnet and opus both answered, and a resume keeps their votes.
            # Counted, eight of them in a row under kimi's monthly cap would
            # stop a pass still deciding most of its records (#621).
            if not _is_infra_failure(v) or (skipped and waits_for_kimi(v)):
                stop["streak"] = 0
            else:
                stop["streak"] += 1
                if (args.max_consecutive_failures
                        and stop["streak"] >= args.max_consecutive_failures):
                    stop["aborted"] = True
        return v

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, v in enumerate(pool.map(judge_one, todo), 1):
            if v is None:  # abandoned after the stop; no call was made for it
                continue
            key = (v["case"], v["arm"], v["model"], v["rep"])
            if key in at:
                prior["judgments"][at[key]] = v
            else:
                at[key] = len(prior["judgments"])
                prior["judgments"].append(v)
            meta.update(judge_cli_stamp(prior["judgments"]))
            bench_run.save_snapshot(args.out, prior)  # after each: resumable if killed
            print("[%d/%d] %-14s %-16s %-7s rep%d -> %s"
                  % (i, len(todo), v["case"], v["arm"], v["model"], v["rep"],
                     v["verdict"]), flush=True)

    meta.update(judge_cli_stamp(prior["judgments"]))
    bench_run.save_snapshot(args.out, prior)
    print("\nwrote %s (%d judgments)" % (args.out, len(prior["judgments"])))
    for binary, releases in meta["judge_cli_versions"].items():
        if len(releases) > 1:
            print("warning: this file's votes were cast under %d %s releases "
                  "(%s), so its verdicts come from more than one instrument. "
                  "Stratify on each record's judge_cli before reading a "
                  "contrast from it (#450)"
                  % (len(releases), binary, ", ".join(releases)))
    # A kimi vote that never arrived - an outage, or a transcript kimi_reply
    # refused (#411) - leaves sonnet and opus deciding where they agree. That is
    # the panel's verdict, which no third vote overturns (#446), but
    # panel_agreement.py has no kimi vote for those records.
    absent = sum(1 for j in prior["judgments"]
                 if "panel" in j
                 and (j["panel"].get("kimi") or {}).get("verdict") is None
                 and not _is_infra_failure(j))
    if absent:
        print("warning: kimi cast no vote on %d of the %d judgments in this "
              "file, so sonnet and opus decided those alone. Their verdicts are "
              "the panel's, but panel_agreement.py has no kimi vote for them"
              % (absent, len(prior["judgments"])))
    if kimi_off["cap"]:
        waiting = sum(map(waits_for_kimi, prior["judgments"]))
        print("warning: kimi refused with its %s usage limit, so this pass did "
              "not ask it on %d judgment(s). %d record(s) are sonnet and opus "
              "splits waiting for kimi's vote alone; %s (#621)"
              % (kimi_off["cap"], kimi_off["skipped"], waiting,
                 "they cannot be settled until its billing cycle resets"
                 if kimi_off["cap"] == "monthly" else
                 "re-running this same command once the five-hour window "
                 "ends asks kimi for those votes and nothing else"))
    if stop["aborted"]:
        sys.exit(
            "\nstopped after %d consecutive failed judge call(s). That is what "
            "a usage limit or an outage looks like from inside a pass, and "
            "every remaining judgment would cost two calls to record another "
            "failure. The file is saved and a failed judgment does not count as "
            "done, so re-running this same command retries exactly what is "
            "missing. Pass --max-consecutive-failures 0 to grind through it "
            "anyway." % stop["streak"])


if __name__ == "__main__":
    main()
