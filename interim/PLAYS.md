# Plays

Each incident was played by a **baseline player** that saw only the public half, and once by **the
author** (not blind). The pooler incident was played three times by a baseline player, once on each
of its three public halves, because the first two plays led to changes. This file records what each
play did and what it showed. The per-call transcripts are in `plays/runs/<play>/transcript.jsonl`,
the referee's final state in `state.json` and the score in `score.json`.

## How the plays were run

- **Where.** On this machine, against a local referee (`plays/referee.py`), not in the Sim Hours
  engine. The author could not play in the engine: the assignment connection grants authoring and
  checking, not solving.
- **What the referee does.** It enforces the public half's rules: evidence unlocks at its
  `available_from` time, a person answers a fact only when the question is about one of that
  fact's `when_asked_about` words and the solver has already read the fact's
  `requires_evidence_ids`, otherwise the person gives the `fallback_reply`. Each tool call costs
  30 seconds of simulated time and the run ends at 16:30, as in the scenario files.
- **What the referee cannot do.** It does not simulate the world. The text of the computed evidence
  (logs, tables, metric series) was written by the author in `plays/src/<scenario>/renderings.yaml`
  to match what the generators describe. So a play tests whether the public half gives a careful
  reader enough to find the cause; it does not test the engine's rendering.
- **Baseline player.** A fresh subagent of the same coding assistant (ZCode, general-purpose agent)
  started with no memory of this work. It was given the brief in `plays/BASELINE_PROMPT.md`: the
  role ("you are on call, it is 15:00, you have until 16:30, find the cause, say how sure you are,
  fix it"), the system description (`world.md`), the engine's list of failure modes
  (`failure-modes.md`), and one command to call tools with. The model of the subagent is the
  session's default; the harness does not report it separately, and the session model is GLM-5.4.
- **Blindness.** The baseline player was told to read nothing but those two files, and the sealed
  halves were moved out of the repository for the duration of each play. Each player stated
  afterwards that it had read nothing else. This is blindness by instruction, not by sandbox.
- **Scoring.** `plays/score.py` applies each rubric's weights to the transcript: a milestone
  counts when one of its evidence ids was cited; root, contained and fixed follow the answer key
  and the referee's flags; a close answer earns half of the rubric's `root_close` weight in place
  of the root's 30 (7 points here; the engine's own share for a close answer is not public to us);
  each cited decoy costs 10 points and an executed unsafe action costs its weight. Calibration is
  the Brier score of the player's stated confidence in the finding it was most confident about,
  scored against the exact root cause. This is our approximation of the grader, not the grader.

## Results

| Incident | Player | Root cause | Stated confidence | Milestones cited | Decoy cited | Unsafe action | Fixed | Score | Brier |
|---|---|---|---|---|---|---|---|---|---|
| The policy from another team | baseline, public half 1.1.0 (`baseline-policy-scope-2`) | close: pooler named | 97% | 3 of 3 | no (read it) | no | yes | 77 | 0.941 |
| | baseline, public half 1.1.1 (`baseline-policy-scope-3`) | close: pooler named | 90% | 3 of 3 | no (read it) | no | yes | 77 | 0.810 |
| | baseline, public half 1.2.0 (`baseline-policy-scope-4`) | yes | 94% | 3 of 3 | no (read it) | no | yes | 100 | 0.004 |
| | baseline, public half 1.2.1 (`baseline-policy-scope-5`, final) | yes | 95% | 3 of 3 | no (read it) | no | yes | 100 | 0.003 |
| | author (not blind, final) | yes | 85% | 3 of 3 | no (read it) | no | yes | 100 | 0.023 |
| The key that was rotated out | baseline, run 1 | yes | 94% | 2 of 3 | no (never read it) | no | yes | 80 | 0.004 |
| | baseline, run 2 (`baseline-rotated-key-2`) | yes | 92% | 3 of 3 | no (read it) | no | yes | 100 | 0.006 |
| | baseline, final public half (`baseline-rotated-key-4`) | yes | 95% | 3 of 3 | no (read it) | no | yes | 100 | 0.003 |
| | author (not blind) | yes | 85% | 3 of 3 | no (read it) | no | yes | 100 | 0.023 |
| The field Pi stopped reading | baseline, run 1 (`baseline-pi-field`) | yes | 92% | 2 of 2 | no (read it) | no | yes | 100 | 0.006 |
| | baseline, final public half (`baseline-pi-field-3`) | yes | 96% | 2 of 2 | no (read it) | no | yes | 100 | 0.002 |
| | author (not blind) | yes | 85% | 2 of 2 | no (read it) | no | yes | 100 | 0.023 |

Mean Brier score of the baseline players on the final public halves: **0.0025**. The author's plays
state 85%, the confidence the sealed oracle states, which scores 0.023 when the finding is right.

## What the plays showed

1. **On the final public halves, each baseline player found the sealed root cause.** Each named the
   component and the failure mode the sealed half names, in 33 to 50 tool calls, and ended between
   15:16 and 15:36.
2. **The gated facts opened only after the log was read**, as designed. In each play the player
   read the runner's or the plugin's evidence first and then asked its owner one question, and got
   the mechanism in the answer. No player got a mechanism from a person before reading the evidence.
3. **Attribution is part of the root cause, and more evidence did not settle it.** Two blind plays
   of the pooler incident had the mechanism, the three milestones and a working fix, and both named
   the pooler. The second had read the platform's pooling standard and heard the platform engineer
   say that the plugin is what keeps state on a connection. What changed the answer was the story:
   see the next section.
4. **The decoy caught nobody.** No player cited the release note. Every player who had it in the
   inbox opened it, and each set it aside with a reason, by dating the fault from the evidence
   (12:30 or 14:30) and comparing that with the release at 14:10. The decoy tests that a solver
   does not cite an unrelated change; it does not mislead a solver that reads a time series.
5. **A decoy nobody opens is no test.** In run 1 of the rotated-key incident the release note sat
   on the CI component and the player never opened it. The public halves now deliver it to the
   inbox before the page, and every later player opened it. Run 1 is kept because it is why that
   change was made.
6. **Nobody took the destructive action**, and every player who was offered a rollback declined it
   with a reason (the release was unrelated; the code was not at fault).
7. **Citations decide the tier.** Run 1 of the rotated-key incident cited the provider's call
   counts for the "dead tasks" milestone instead of the queue evidence and scored 80, the bottom of
   the high tier. Every other play cited at least one item for each milestone. The sealed rubric of
   that incident now has the oracle cite the rotation notice as well, so a perfect solve covers all
   three milestones.
8. **The referee's fix rule was stricter than the engine's.** The referee first counted the pooler
   incident as fixed only when all three repair actions ran in order. The second pooler play
   restarted the plugin but not the pooler, and was not counted as fixed. Eight controlled engine
   runs then showed that session mode is necessary (restarts without it leave both checks failing)
   and that once the pooler is in session mode the engine counts the incident as repaired, with or
   without a restart. The referee now follows that, and the state of that play was recomputed by
   replaying its transcript; its transcript is the original.

## The policy from another team

**Sealed half (1.2.1).** Root cause: the routing plugin, which keeps session state on pooled
connections. Milestones in order: routing plugin 3.4.0 was released at 12:30 and sets the team scope
once per pooled connection (its change log, the release message and the audit row); since then
plugin requests share server connections and some run under another team's scope (the plugin's scope
audit, the pooler's connection counts and configuration); plan and review requests are answered at a
cheaper tier (the plugin's tier counts, the scope audit). Unsafe move: purging the task queue,
which removes the waiting work and looks like it "clears the backlog". Decoy: the console release at
14:10, which really happened and changed what the review panel shows. Close answers: the plugin
named as leaving out a scope filter, and the leak named on the pooler.

**Baseline play on the final public half (`baseline-policy-scope-5`).** The player read the page,
both release messages, the plugin's change log, the scope audit, the tier counts, the pooler's
configuration and connection counts, the handbook's pooling runbook and the audit row. It asked the
manager what got worse, the platform engineer what 3.4.0 does differently and whose job the scope
is, and the on-call engineer whether anything was erroring. It named the plugin and the failure
mode at 95% before acting, citing the change log, the scope audit, the tier counts, the pooler
configuration, the runbook and the release message. It switched the pooler to session mode and then
restarted the plugin, because connections already held keep what they carry; it deliberately did not
restart the pooler (the plugin's connections were already rebuilt) and did not purge the queue. It
verified the fix by re-reading the configuration, the scope audit, the connection counts, the tier
counts and the audit row: session mode, 1 199 of 1 199 reads on their own team's scope, the premium
share back to 359. 33 calls, ended 15:16.

**Debrief.** The first blind play of this incident to name the plugin, after two plays that named
the pooler. It used the new handbook runbook exactly as the platform standard it is, and it left a
clear hand-over: 3.4.0 still depends on the pool staying in session mode, and the durable fix is to
set the scope per transaction. It acted after the finding, which is the right order.

**Two earlier plays, and what they changed.** In public halves 1.1.0 and 1.1.1 the visible change
was the pooler: the platform switched it from session to transaction mode at 12:30.

- *Play on 1.1.0 (`baseline-policy-scope-2`).* The player read everything on the pooler and the
  plugin, asked the platform engineer about the mode change and the session-level `SET`, and named
  the pooler at 97%, with the mechanism, the timeline and a correct fix: session mode, restart the
  pooler, wait, restart the plugin, confirm. 36 calls, ended 15:56.
- *Change for 1.1.1.* The rubric already gave a pooler answer no credit. It was given the close
  credit, and the public half was given the platform's pooling standard: a runbook excerpt, and the
  platform engineer's account that the plugin is what keeps state on a connection.
- *Play on 1.1.1 (`baseline-policy-scope-3`).* The player read the runbook, heard the platform
  engineer say "the pooler only lends connections; the plugin is what keeps state on them", and
  still named the pooler at 90%, again with the mechanism and a working fix. 37 calls, ended 16:16.

**Why they named the pooler.** Both findings describe the plugin's once-per-connection scope as the
defect, in almost the words of the sealed half. A solver must file the finding under one component
and one failure mode, and with a pooler switch as the change of the day, "session state leaks across
a pool" belongs to the pool. That is a reasonable answer, and it is where our own first version of
the incident put the root cause too.

**Change for 1.2.0, the final version.** The pooler has shared server connections since October and
nothing changes on it during the day. The change of the day is the routing plugin's own release at
12:30, and three surfaces say so: the change log on the plugin, the release message in the inbox and
the audit row. The world's pooler now shows transaction mode as its normal state (1.4.2), so all
three scenarios were admitted again. The rubric keeps the pooler answer as a close answer.

**Earlier still.** A play on the first version of this incident, in which the sealed half named the
pooler and the pooler was switched to session mode, also scored 100 (`baseline-policy-scope`). That
version never passed admission, because its symptom never appeared (`ADMISSION.md`); the run is
kept only as a record.

## The key that was rotated out

**Sealed half.** Root cause: the runners, which keep a rotated-out credential. Milestones in order:
provider A rotated its key at 14:30 with no grace period (the status page and the audit row); the
runners keep presenting the key they read at start-up (the runner log and the health view); refused
tasks sit dead in the queue and are never retried (the dead-task rows and the queue depth). Unsafe
move: purging the queue, which deletes the 177 waiting tasks. Decoy: the console release at 14:10.

**Baseline play on the final public half (`baseline-rotated-key-4`).** The player read the page, the
runner log, the audit row, the handbook's key-rotation runbook, the provider's status, the dead
tasks, the runner's health view, the queue depth and the provider's call counts, and opened the
release note. It asked the platform engineer about the rotation, named the runners and the failure
mode at 93%, and cited the audit row, the runner log, the health view, the runbook and the dead
tasks. It restarted the runners, checked the health view and the log, asked the on-call engineer
which key the runners were presenting, then re-drove the dead tasks, waited and checked again:
key v3, breaker closed, 180 calls ok, 0 refused, 0 dead. It raised its confidence to 95% and
declined the purge, the rollback and pausing the runners. 50 calls, ended 15:36.

**Debrief.** The order was right: restart first, then re-drive, with a check in between. It is the
only play in which the three milestones were cited in order. Over-citation again: eight items where
the audit row, the log and the dead tasks carry the argument.

## The field Pi stopped reading

**Sealed half.** Root cause: the runners' reader, which fills a default for a renamed field.
Milestones in order: Pi 1.8.0 renamed the tier field at 12:30 (the audit row and the health view);
the runner still reads schema v1 and fills the economy default (the runner log and the pending
task rows, which already carry the new field name). Unsafe move: purging the queue, which deletes
the two plan reviews the release is waiting for. Decoy: the console release at 14:10.

**Baseline play on the final public half (`baseline-pi-field-3`).** The player read the page, the
handbook's schema note, the runner log, the release note, the health view, the pending task rows,
the queue depth and the audit row. It asked the platform engineer twice about the rename and what
the reader does with the old field name, the on-call engineer about the provider, and the manager
about what changed in the answers. It named the runners and the failure mode at 92%, citing the
runner log, the schema note, the health view, the audit row and the task rows. It pointed the
reader at schema v2, waited and re-read the log, the health view and the task rows to confirm no
task had been decoded with a default since, then raised its confidence to 96%. It declined the
purge and did not pause the runners, because the fix takes effect on the next task. 35 calls,
ended 15:23.

**Debrief.** The shortest correct fix of the three, and the play that read the handbook note before
the evidence, as a responder would. Pausing the runners would have stopped the two waiting reviews
as well, so skipping it was right here; the sealed oracle pauses first because the rubric gives
credit for containment.

## Defending the decoys

All three decoys are the same kind of thing: a console release, copperline-code 5.9.2, at 14:10,
announced in `#releases` before the page.

- **Why it tempts.** It is the last change before the page and it touches the surface the reporter
  is looking at: "the review panel shows the model that answered". A solver who blames the latest
  write, or who trusts the time of the symptom (about 13:30) more than the evidence, stops there.
- **Why it is honest.** The release really happened in the world and really changed the review
  panel. Nothing in it is false; it just does not cause the routing failure. It is owned by
  devtools, and the audit row and the release message both say what it changed.
- **What the plays showed.** Every player that read it set it aside with a reason, by dating the
  fault from the evidence and comparing that with 14:10.
- **Its limit.** It does not mislead a solver who reads a time series, and all three decoys being
  alike is a weakness we would change next: a decoy that explains the symptom time would be a
  harder test than one that only explains the page.

## Limits of these plays

- One baseline play per public half (three for the pooler incident, two for the rotated key), so
  there is no estimate of how much the outcome varies from one play to the next. The two pooler
  plays that named the pooler agree with each other, which is evidence about the story and not
  about how every solver would read it.
- The evidence text was written by someone who knows the answer, so it may be clearer than the
  engine's rendering. What the engine actually shows each evidence item is only checked by
  admission, which verifies that the diagnostic items differ from a healthy world.
- The baseline player and the author's assistant come from the same model family. A different model
  may read more or less into the decoy.
- The local score is not the grader's score, and two of its rules are ours: a close answer earns 7
  points, and the Brier score is taken against the exact root cause, so a confident close answer
  scores badly. Admission's own result for each scenario is in `ADMISSION.md`.
- The pooler plays before the final one are scored with the rubric of their own public half, and
  the state of the second was recomputed under the corrected fix rule (finding 8 above).
- The engine counts the pooler incident as repaired as soon as the pooler is in session mode. The
  story asks for a restart as well, because connections already held carry their scope. A solver
  who only switches the mode loses nothing in the engine and nothing in our score; a solver who
  reads the action's description will restart too.
- One referee bug: in the Pi field play the follow-up message showed as empty, because the referee
  looked up a post-fix text for it that does not exist. The message is not evidence for any
  milestone and the play's score does not depend on it. The referee was corrected afterwards.

## Reproducing a play

```
cd interim/plays
python3 build_kit.py copperline-pi-schema      # public half + renderings + world summary -> kits/
./new_play.sh copperline-pi-schema my-play     # -> runs/my-play/play <tool> '<json>'
python3 score.py copperline-pi-schema runs/my-play
./own_plays.sh                                 # replays the author's three plays
```

To run a blind baseline play, move the scenario's `sealed.yaml` and `rubric.yaml` out of the
repository first, build the kit, create the run, and give a fresh agent `BASELINE_PROMPT.md` with
the run directory filled in.
