## b000

Yes. `govern()` is pure, so only the supervisor's `read_state` and `persist_state` change.

The cost is that a supervisor restart, or a lease handover to another instance, resets the state:

- **Controller:** the integral term resets.
- **Feed fallback:** the stale-cycle count resets, which delays the fall back to the default cap.
- **Overrides:** an armed override is lost if it lives in that state. The spec doesn't list the state fields, so I'm inferring the last two.
- **Replay:** the cycle record doesn't store state, so offline replay can't reproduce the caps across a reset.

For the pilot I'd write the incoming state into the cycle record and seed from the last record at startup. That needs no new store, and the pilot then behaves like the fleet will.

## b001

Yes. `govern()` is pure and only the supervisor reads and writes state (§5), so swapping `read_state` and `persist_state` for an in-memory map doesn't touch the core.

The cost is that any supervisor restart or lease handoff wipes the state. The spec doesn't list the state fields, but it implies the integral term, the previous cap, the stale-cycle count, and the armed override.

- **Override:** this is the real loss. An armed override would silently vanish on restart, and the four-hour override alert would lose its start time.
- **Integral term and stale count:** these just reset. The integral settles in a few cycles, and a stale feed would take up to three extra cycles to hit the fallback cap.
- **Replay:** the cycle record (§9) doesn't list state. The shadow replay must reproduce caps exactly (§14), so a mid-week restart would make it diverge in a way the record can't explain.

I'd do it only if the cycle record also stores the state going into each cycle, and overrides stay persisted or are disallowed during the pilot. The pilot gate then still tests the controller you'll ship, apart from restart behavior, which it won't exercise.

## b002

Yes. `govern()` is pure (`SPEC.md` §5), so only the supervisor's `read_state` and `persist_state` calls in §4 would change. Nothing in the controller depends on where the state is stored.

The cost is that a supervisor restart wipes the state. That has four consequences:

- **Armed overrides vanish.** Operations pin a cap, the supervisor restarts, and the tenant silently returns to normal control. This is the worst loss.
- **There is no cold-start rule.** The controller scales the previous cap, and the spec doesn't say what to use when none exists. You'd have to define one, such as reading the applied cap back from the workers.
- **The integral term and stale count reset.** The integral resets to zero, and `feed_stale` needs three consecutive stale cycles to fall back to the default cap, so a restart restarts that count too.
- **Replay breaks.** The cycle record in §9 doesn't list the state. A restart mid-week makes the §14 gate (replay must reproduce every shadow cap exactly) fail, unless you add the state, or at least a reset marker, to each cycle record.

This also assumes the supervisor is a long-lived process. §10 says "every run" and "exits immediately", which could mean one process per cycle, and that would make in-memory state useless.

For the pilot, I'd keep state in memory but persist overrides and write the state into the cycle record. That gives you a cold-start source and keeps replay exact.

## b003

Only if the supervisor is a long-lived process. Section 10 talks about each "run" and a lease against overlapping runs, which reads like one process per cycle. If that's how it works, memory is wiped every five minutes and this can't work.

`govern()` is pure, so the change only touches `read_state` and `persist_state` in the supervisor. The spec doesn't list the state fields, so these are inferred. A restart would lose:

- **Integral term:** harmless. It's clamped to ±0.25 and re-converges.
- **Previous cap:** the next cap is computed from it.
- **Stale-cycle count:** the fallback to the default cap and the gateway alert are delayed.
- **Armed override:** it vanishes silently if it lives in state. The four-hour alert depends on it too.

The shadow-to-pilot gate also needs replay to reproduce every cap. The cycle record (§9) stores inputs but not state, so replay breaks after any restart.

I'd add the state to the cycle record and rebuild it from the last record on startup. The record is already written every cycle, so this needs no new table or state store.

## b004

Yes. `govern()` is pure and the supervisor owns all reads and writes (SPEC.md §5), so you would only swap `read_state` and `persist_state` for an in-process dict. The cost is what a supervisor restart or lease handoff loses.

- **Reproducibility.** The cycle record (§9) stores inputs, outputs and the pace error, but not the incoming state. The shadow gate (§14) needs the replay to reproduce every cap exactly. After an unrecorded reset, the replay's integral term would differ from the live one, so the gate would fail.
- **Control quality.** A restart loses the clamped integral term. The spec also implies it loses the previous cap, which the next output is scaled from, and the stale-cycle count, which drives the three-cycle fallback. Caps could jump, and a stale feed could take longer to reach the fallback.
- **Override.** If the override's remaining cycles live in controller state, a restart silently drops an operations override. The spec doesn't say where it lives.

Two weeks of pilot will include deploys and restarts, so this will happen.

If you do it, make the cycle record also store the state going into `govern()`. On a cold start, seed the previous cap from the last applied cap in the cycle record, zero the integral, and record the reset as an event. Only then does the replay stay exact.

## b005

Yes. `govern()` takes state as an argument and the supervisor does all reads and writes (§4–5), so only `read_state` and `persist_state` would change.

What decides it is what a supervisor restart costs, because memory doesn't survive one. The spec never lists the state fields. From §6 and §7 they appear to be the integral term, the previous cap, the stale-cycle count and probably the armed override. After a restart:

- **Override:** it would vanish silently, and the cap operations pinned would go back to controller output. This is the one real hazard, so keep overrides persisted, for example in the config store.
- **Previous cap:** the controller scales it, so seed it on startup from the last cycle record's applied cap.
- **Integral and stale count:** both reset to zero. That's harmless for a pilot. The integral resettles within a few cycles, and the stale-feed fallback just takes longer to trigger.

There are two other costs:

- **Replay:** the harness won't reproduce a day that contained a restart, because the cycle record stores inputs but not state (§9). Add the state, or at least the integral, to the record, or log restarts.
- **Pilot evidence:** the pilot wouldn't exercise the persistence path the fleet will use, so the pilot-to-fleet gate tells you less about it.

## b006

Yes. `govern()` is pure and the supervisor owns all reads and writes (§4, §5), so this is a supervisor-only change.

The catch is that any supervisor restart or lease failover during the pilot wipes the state. That state includes the integral term, the stale-cycle count, and any armed override. The cycle record (§9) doesn't store state, so the harness can't replay a mid-day reset. That conflicts with the reproducibility goal and muddies the two-week pilot gate.

It works if you freeze deploys for the pilot and still persist overrides, since losing one silently drops an operator's pin.

## b007

Yes. `govern()` is pure and takes state as an argument (§5), so only `read_state` and `persist_state` in the supervisor change. The core and its tests stay as they are.

The cost is that every supervisor restart or lease failover resets the state. The spec doesn't list the state fields, but from the text they include the integral term, the previous cap, and the consecutive-stale count. After a restart the integral starts at zero, the cap must be re-seeded from the currently applied cap, and the three-cycle stale fallback count starts over. For five pilot tenants that is tolerable.

Two things need a decision:

- **Override:** if the manual override is part of controller state, keep it out of memory. A restart would silently drop an operations pin, and the four-hour override alert would never fire.
- **Replay:** cycle records (§9) hold inputs but not state, so after a restart the offline replay won't reproduce the live caps. Add a restart marker, or the state itself, to the record.

## b008

Yes, it works mechanically. `govern()` is pure and the supervisor owns all state I/O (SPEC.md §5), so the supervisor can hold state in a dict. But a supervisor restart would silently reset state, which costs you three things during the pilot:

- **Overrides.** An armed override and its age are lost, so the tenant silently returns to normal control. That also resets the "armed more than four hours" alert. This is the worst loss, because tenant operations armed it deliberately.
- **Controller memory.** The integral term, the previous cap and the stale-cycle count all reset. The previous cap is the base for the next raw output, and the three-stale-cycles fallback restarts from zero.
- **Reproducibility.** The cycle record (§9) stores inputs, not state, so the shadow-to-pilot replay gate (§14) can't reproduce caps across a restart. A reset is an unrecorded input, which breaks the goal of replaying every decision offline.

If you don't want a state store, add a `state` column to the cycle record you already write each cycle. On startup, rehydrate from each tenant's latest record. That keeps the pilot free of a new dependency and keeps replay exact.

If you stay purely in-memory, freeze deploys for the two pilot weeks. Also log a restart marker in the cycle record, and don't rely on overrides.

## b009

Yes. `govern()` takes state as an argument and has no storage inside it (§5), so the change is confined to `read_state` and `persist_state` in the supervisor.

The cost is that every supervisor restart resets the state. The spec never lists the state fields, so I inferred these from §§6–7:

- **Integral term:** resets to zero and takes several cycles to resettle. This is minor.
- **Previous cap:** the raw output is the previous cap scaled, so after a restart there is nothing to scale.
- **Stale count:** the three-cycle fallback and its alert restart from zero.
- **Armed override:** if it lives in state, it is silently dropped, along with its remaining cycles and arm time. That also breaks the four-hour alert.

A restart also weakens replay. The cycle record (§9) stores inputs but not state, so the harness can't reproduce a day that spans a restart. That is a problem for the pilot gate, which depends on a clean replay.

I'd do it only if the pilot supervisor rarely restarts, and I'd keep overrides durable. I'd also add the state to the cycle record, so replay still works. That costs one extra column and no new store.

## b010

Yes. `govern()` is pure and only the supervisor touches storage, so the change stays inside the supervisor (§4–5). A restart then resets the integral term and the consecutive-stale count, which delays the `feed_stale` fallback to the default cap. It may also reset override state, depending on where that lives. The cycle record (§9) stores inputs but not state, so shadow-style replay will diverge from what the pilot actually did after any restart.

## b011

Yes. `govern()` is pure and the supervisor owns `read_state` and `persist_state`, so swapping in an in-memory map touches only the supervisor (SPEC.md §4, §5). The cost is what a supervisor restart loses mid-day. The spec never lists the contents of the state, so this is inferred from what it implies:

- **Integral term, previous cap and stale count reset.** The spec doesn't define the controller's behavior after a restart, such as what "previous cap" the first cycle scales from. A stale-feed fallback could also be delayed.
- **Replay breaks.** The cycle record (§9) doesn't list the state. After a restart, the harness can't reproduce the caps, which conflicts with the reproducibility goal and the shadow replay gate (§14).
- **An armed override could vanish silently** if it lives in controller state.

I'd go in-memory, but add the state to the cycle record and rehydrate from the latest record at startup. That table is already persisted, so you avoid a separate state store, and restarts stay replayable during the two-week pilot gate. Without that, a restart during the pilot makes its results unrepresentative.

## b012

Yes, with one condition: armed overrides must stay persisted. `govern()` is pure and the supervisor owns `read_state` and `persist_state` (§4, §5), so an in-memory store doesn't touch the core. The spec doesn't list what the state holds, so what follows is inferred.

The cost is that every supervisor restart or lease failover (§10) resets the state:

1. **Overrides (decides it).** If an armed override lives in controller state, a restart silently returns the tenant to normal control while operations believe it is pinned. The four-hour override alert also loses its clock.
2. **Replay.** The cycle record (§9) stores inputs but not state, so a mid-pilot restart makes the harness diverge from the real caps. This breaks the reproducibility goal in §2. To fix it, add the state, or a reset marker, to the cycle record.
3. **Integral term and stale count.** Both reset to zero. The integral term takes several cycles to resettle (open question 3). A restart during a stale feed delays the three-cycle fallback and its alert.
4. **Previous cap.** You can re-seed it from the last cycle record on startup.

## b013

Yes. `govern()` is pure (SPEC.md §5), so only the supervisor's `read_state` and `persist_state` calls change, and they could become a per-tenant dictionary.

The cost is that any supervisor restart or deploy during the pilot resets every tenant's state. The spec doesn't list the state fields, but it implies these:

- **Integral term and previous cap:** the integral term resets to zero and the cap has no starting point. The next cycle is a cold start, and it can distort the pilot's pace-error and floor-warning results.
- **Stale-feed counter:** the count toward the three-cycle fallback restarts.
- **Armed override:** if it lives in the state, an override that operations pinned silently stops applying. This is the worst loss.
- **Replay:** the cycle record (§9) stores inputs, caps and guardrails, but not state. Cycles after a restart then can't be reproduced offline, which breaks the §2 goal and the shadow-replay gate.

I'd keep the in-memory state, but persist overrides and add the state to the cycle record. Then restarts are visible and replayable.

## b014

Technically yes, because `govern()` is pure and only the supervisor reads and writes state (§4, §5). I'd still persist it. The pilot would otherwise test something the fleet won't run, and any supervisor restart during the two-week pilot would change what the governor does.

The spec doesn't list the state fields. From §6 and §7, a restart would lose these:
- **Stale-cycle count:** the three-cycle fallback starts counting again.
- **Integral term and previous cap:** the integral resets to zero, and the cap has nothing to scale from unless you reseed it.
- **Armed override:** if it lives in controller state, a restart silently releases the pin and breaks the four-hour alert. This is the worst loss.

Two more problems:
- **Replay:** §9 records the inputs but doesn't say it records state. A replay can't reproduce a restart's reset, which breaks the shadow gate's exact-reproduction requirement.
- **Per-run invocation:** the "heartbeat at the start of every run" and lease wording in §10 suggest each cycle may be a separate process. If so, in-memory state doesn't survive between cycles at all. Confirm which it is.

For the pilot, you can avoid a new store. Write the state into the cycle record you already write each cycle, and read the latest row at the start of the next one.

## b015

Yes. `govern()` is pure and takes state as an argument (§5), so the supervisor can hold state in a map instead of calling `read_state` and `persist_state`. The core doesn't change.

The cost is that every supervisor restart, or lease handoff to another instance, resets the state. The pilot runs two weeks, so that will happen. The spec doesn't list what the state holds, so the following is inferred from the controller and guardrail sections:

1. **Reproducibility is the one that matters.** The goals (§2) require every decision to be replayable from recorded inputs, and the shadow gate requires exact cap reproduction. The cycle record (§9) lists the inputs but not the state, so a mid-day restart makes the replay diverge from the caps production applied. Adding the state to each cycle record fixes this.
2. **An armed override vanishes silently on restart** if it lives in controller state. The four-hour alert would also lose its start time. The spec doesn't say where overrides are stored, so this may not apply.
3. **The integral term, previous cap and stale count reset.** The cap is the previous cap scaled, so you would have to seed it from the worker pool's current cap on startup. A reset integral only slows correction for a few cycles. A reset stale count delays the fallback to the default cap by up to three cycles.

## b016

Yes. `govern()` is pure, so only the supervisor's `read_state` and `persist_state` (SPEC.md §4–5) would change.

The cost is restarts. They reset the integral term and the stale-cycle count, so the controller re-converges over several cycles and `feed_stale` fallback is delayed. The spec doesn't say where an armed override lives. If it's in state, a restart silently drops it.

Your shadow-to-pilot gate also needs the replay to reproduce every cap. That only works if the cycle record (§9) captures the state, not just the inputs. If you add state there, restart recovery is a read of the latest record.

## b017

Yes. `govern()` takes state as an argument, so only `read_state` and `persist_state` in the supervisor would change. The catch is that every supervisor restart, or a lease handoff to a different replica, resets state. The spec doesn't list the state fields, but it implies three:

- **Armed override** (value, cycles remaining, time armed): losing it silently releases a pinned tenant and drops the four-hour alert. This is the one to keep durable.
- **Integral term and consecutive stale count**: a reset is survivable. It delays the stale fallback and slows convergence, which open question 3 already flags.
- **Replay**: the cycle record stores inputs but not state. A mid-day reset would make the replays in sections 13 and 14 diverge, so you couldn't meet the "reproduce exactly" gate or the goal of offline reproducibility.

My pick is to hold the integral term and stale count in memory, keep overrides durable, and add the state to the cycle record. Run a single supervisor process for the pilot. If you can't commit to a single process, persist the state.

## b018

Yes. `govern()` takes state as an argument and does no I/O (section 5), so only `read_state` and `persist_state` in the supervisor change.

The cost is that any supervisor restart or deploy wipes the state. The spec implies that state holds:
- the integral term, which resets to zero;
- the previous cap, which the next cap is scaled from;
- the consecutive stale count, which drives the three-cycle fallback.

An armed override is lost too, if it lives in state. The spec doesn't say where it lives.

The cycle record (section 9) stores inputs and outputs but not state. Replay from recorded inputs would therefore diverge at every restart, and the reproducibility goal fails for the pilot. A restart during the two-week gate also muddies the result, since the fleet will run with persistence.

I'd do it only if the supervisor runs as a single instance and you log restarts. Otherwise, add the state to the cycle record and read the last record on startup. The table already exists, so that is the cheapest persistence.

## b019

Yes. `govern()` is pure and the supervisor owns `read_state` and `persist_state` (§4–5), so swapping them for an in-memory map changes only the supervisor.

The cost is that any supervisor restart, deploy or lease handoff wipes the state. The spec doesn't list the state fields, so this is my reading of the text. Gone would be the integral term, the last cap (the next cap is scaled from it, and `feed_stale` freezes it), the stale-cycle count, and probably the override countdown. A silently dropped override is the worst of these, because operations pinned that cap on purpose.

The cycle record (§9) stores inputs but not state, so the harness can't reproduce caps across a restart. That undermines the replay requirement in §13 and §14, and a pilot result would include resets you can't see.

If you go in-memory, add the state to the cycle record. Replays can then start from it, and on restart the supervisor can reseed from the last record.
