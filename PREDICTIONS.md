# Predictions

Written on 2026-12-09, before any tuning run or held-out run, and committed with the interim
files. This file is not edited after that commit. Each incident from `interim/world/` gets one
probability: the chance that the corresponding failure happens at least once in our own graded
runs. Each one says exactly what would count as it happening, so the outcome is a fact someone can
check and the set can be scored later with the Brier score (Brier, 1950; see
`interim/SOURCES.md`).

The probabilities are about the routing plugin we are about to build for Pi 1.8.0, as planned:
a policy file with floors, step-up and step-down rules; a session-feature engine; a cost estimate;
one decision record per turn; sub-task routing. They rest on documents and on design reading, not
on measurements, because no provider experiment has run yet.

## Resolution

The window is the tuning runs and the held-out runs of this evaluation. A prediction resolves to
"happened" if its test below is true for at least one graded task, and to "did not happen"
otherwise. The tests read `traces/` and `runs/`, which are committed.

## 1. "The policy from another team": a decision uses state that belongs to another session or path set

**Test.** At least one decision record in `traces/` routes a task below the floor of a path its
session touched, or routes from session features that another session produced.

**Probability: 12%.**

Reasons, by plugin feature:

- **Floors are computed from the paths a session touches.** This is the feature that prevents the
  incident: task text cannot lower a floor, and the injection test on at least five tuning tasks
  exercises it. It only holds if the path list is right for every task, including tasks whose
  sensitive files are reached late in the session.
- **Sub-task routing chooses the child's model from the spec the plugin writes** (goal, files,
  constraints). If the child's floor is taken from the spec's file list and the list leaves out a
  sensitive path the child then edits, the child runs below its parent's floor. This is the
  likeliest way the incident happens, and it is the reason the probability is not lower.
- **Policy is cached in the plugin process.** The policy file is fixed for a run, so a shared
  cache cannot carry another team's change into a session. It rules out the literal form of the
  incident (a policy head that changes under a running session).
- **Per-session counters** (turn index, consecutive tool errors, step-down streaks) must be keyed
  by session. A counter kept at module level would let one session's errors step another session
  up, which is the same failure in a cheaper form.
- **The unit tests cover floors, step-up and step-down** on a scratch repository. They lower the
  chance of a first-use bug on the common paths; they say nothing about sub-tasks.

## 2. "The key that was rotated out": model calls are refused because of the credential

**Test.** At least one graded trial fails or loses calls with an authentication or permission
error from a provider while that provider's status is normal.

**Probability: 3%.**

Reasons, by plugin feature:

- **Provider keys are read from the environment when a trial's container starts.** Nothing rotates
  them during a run, which removes the trigger in the scenario.
- **`pi.setModel()` returns `false` when a provider has no authentication** (Pi's extensions
  documentation). A model whose provider key is missing is silently not selected, so a missing key
  shows up as "never switched" in the decision records rather than as refused calls. The incident
  as defined needs a key that stops working mid-run: a revocation, an expired key or a spending
  limit reached during the evaluation.
- **The step-down rule falls back one tier on a 429 or 5xx.** A refused credential is a 401 or
  403, which the rule does not handle, so the failure would not be masked. That makes the incident
  visible if it happens, not less likely.

## 3. "The field Pi stopped reading": a renamed field is silently read as its default

**Test.** After a change of Pi version or of a payload the plugin reads, at least one decision
record shows an engine input filled with a default because the expected field was missing, or the
plugin source is found to read a field that the installed Pi version no longer provides.

**Probability: 6%.**

Reasons, by plugin feature:

- **Pi is pinned to 1.8.0 in the development image.** With one version for every configuration, a
  rename cannot arrive mid-evaluation. The incident then needs someone to bump the version during
  the week, which the freeze forbids for plugin and policy but not for the image.
- **The session-feature engine reads Pi's hook payloads** (turn boundaries, tool results, usage).
  Each field it reads without a guard is a place where a rename turns into a default: a missing
  "tool errors" count reads as zero and the step-up rule never fires.
- **`model_select` does not fire when a session is restored** (Pi's extensions documentation). The
  plugin must read the current model itself at session start; relying on the hook is the same kind
  of silent gap.
- **TypeScript types catch renames only if the types ship with the package and the plugin is
  rebuilt against the new version.** A version bump without a rebuild would compile and still
  misread.

## Calibration notes

- The three events are treated as independent. With these probabilities the chance that none
  happens is about 81%, and the expected number that happen is 0.21.
- The reference class is "first version of a small routing plugin, evaluated on about 40 tasks
  after unit tests and an injection test". In that class the failures that reach grading are the
  ones no test was written for, which is why each probability above is driven by the untested
  feature rather than by the tested ones.
- The first prediction is the one to explain in an interview: 12% is one chance in eight, it is
  four times the second, and the difference comes from one feature (the sub-task spec) that exists
  in the first incident and has no counterpart in the other two.
