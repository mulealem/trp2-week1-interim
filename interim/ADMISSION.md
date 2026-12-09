# Admission

Admission is the engine's gate. For each scenario it runs six checks in memory:

1. schema and lints;
2. the oracle five times: tier `high` and a root-cause match every time, with the symptom present
   when the solver is paged;
3. a no-op run: with the faults removed, a solver who only waits sees no symptom; with them, the
   symptom does not heal itself;
4. two baselines must fail: "abstain" and "blame the latest write";
5. browser and headless play score the same;
6. no sealed string appears in any tool result.

A scenario that is not admitted scores zero, and fewer than three admitted scenarios cap the
interim. All checks below were run on 2026-12-09 over the assignment's own connection (engine
0.43.2).

## Results

| Incident | Version | World | Admission | Date |
|---|---|---|---|---|
| The policy from another team (`copperline-plugin-scope`) | 1.2.1 | 1.5.0 | **admitted** (all six checks passed; admitted before as 1.1.0 and 1.1.1 on world 1.4.1, and as 1.2.0 on 1.4.2) | 2026-12-09 |
| The key that was rotated out (`copperline-provider-key`) | 1.1.5 | 1.5.0 | **admitted** (all six checks passed; first admitted on world 1.4.0, re-admitted unchanged as the world grew) | 2026-12-09 |
| The field Pi stopped reading (`copperline-pi-schema`) | 1.0.4 | 1.5.0 | **admitted** (all six checks passed; first admitted on world 1.4.0, re-admitted unchanged as the world grew) | 2026-12-09 |

Project checklist at the last reading: the world compiles, is in the software domain, has observability and 14 components (6 needed); 3 of 3 scenarios admitted; 3 sealed halves complete. The project can be submitted.

## How each incident got there

Every failure below is one the engine reported. Each one changed the scenario.

### The policy from another team

This one took the longest: the first design had the pooler's two modes the wrong way round, and
the second pointed careful solvers at the pooler instead of the plugin.

| Attempt | What the engine said | What it meant, and what changed |
|---|---|---|
| 1 | `symptom_not_observed`, `symptom_resolves_itself` | No requests reached the pooler, so nothing could leak. Traffic beats were added. |
| 2 | `pooler_unconfigured` (compile) | A pooler has to be configured by a beat before traffic can name it. A configuration beat at 07:00 was added. |
| 3 | `symptom_not_observed`, `symptom_resolves_itself` | Still nothing active at the page. A separate pooler and policy database were added to the world (1.3.0) and the fault moved to the pooler. |
| 4–5 | `symptom_not_observed` | Nothing on the pooler either. Nine controlled runs (the fault on each of the two services, the check on each, three traffic patterns, two pool sizes) were checked to find where the engine reads the leak. |
| 6 | `symptom_not_observed` on the real package, while a copy of it without the world's gateway behaved the same | The world was not the cause. The per-run report showed the leak check passing at the page and failing at the end of the oracle run. |
| 7 | passed | The scenario rewritten with the modes the right way round (1.1.0 on world 1.4.1): session mode normal, a switch to transaction mode at 12:30. |
| 8 | passed | Version 1.1.1, after a blind play of 1.1.0 found the mechanism and the fix but named the pooler instead of the plugin. The public half was given the platform's pooling standard, and the rubric gives the pooler answer the close credit (`interim/PLAYS.md`). |
| 9 | passed | A second blind play, on 1.1.1, also named the pooler. The story changed (1.2.0): the pooler has shared connections since October, and the change of the day is the routing plugin's own release at 12:30. The world's pooler shows transaction mode as its normal state (1.4.2), and all three scenarios were admitted again on it. |
| 10 | passed | The world grew a platform handbook (1.5.0) whose runbooks cover pooling, key rotation and the task schema, and the scenarios read them; versions 1.2.1, 1.1.5 and 1.0.4 admitted on it. |

What the nine runs showed: the leak is read on the service that makes the requests (the routing
plugin), never on the pooler; and it is active only when the pooler shares server connections,
which is **transaction** mode. The first design switched the pooler to *session* mode at 12:30,
which is the safe mode, so there was never anything wrong at 15:00, and the oracle's "fix" put the
pooler back to the unsafe mode. That is also how PgBouncer behaves (`interim/SOURCES.md`,
mechanism 1).

What the two plays showed: with a pooler switch as the visible change, a careful solver files the
leak under the pooler, even after reading the platform's rule that a service, not the pooler, is
responsible for the state it keeps on a connection. Both plays had the mechanism, the timeline and
a working fix. In 1.2.0 nothing changes on the pooler; the plugin's change log, the release message
and the audit row all point at 12:30 and the plugin.

Eight further controlled runs showed what the engine accepts as a repair: session mode is
necessary, and once the pooler is in session mode the leak check passes with or without a restart.

### The key that was rotated out

| Attempt | What the engine said | What it meant, and what changed |
|---|---|---|
| 1 | `symptom_not_observed` | The fault was injected after the rotation, so the runners had already picked up the new key. The fault now starts at 12:00, before the 14:30 rotation. |
| 2 | `oracle_did_not_repair`: deliveries incomplete | With a two-and-a-half-hour outage about 900 tasks were dead at the page, more than the runners can re-drive inside the oracle's wait. Rolling the runners back instead did not help either (attempt 3: dead tasks and deliveries both failing). |
| 4 | passed | The rotation was moved to 30 minutes before the page, so the re-drive drains inside the wait. The oracle restarts the runners, then re-drives the dead tasks. |

### The field Pi stopped reading

| Attempt | What the engine said | What it meant, and what changed |
|---|---|---|
| 1 | passed | No admission failure. Earlier compile errors (a bare time in strict YAML, a slug with a colon, an action whose effect does not exist) were fixed before the first check. |

## The incidents against the brief's requirements

| Requirement | Where it is met |
|---|---|
| One world in the `software` domain, as operators see it | `world/world.yaml`, id `software/copperline-probe`: Pi in the workbench, the routing plugin (policy, two decision engines, one decision record per turn, `/route`), two providers with prices and cache terms, a gateway, CI, a cost board, traces, where each is read, owners and who is paged. |
| At least three incidents where model routing goes wrong | Plan and review work answered at a cheaper tier (plugin); no sub-task answered at all (provider and runners); careful work routed to the cheap model (Pi and the runners). |
| At least one caused inside the plugin | Routing plugin 3.4.0 marks each pooled connection with its team's scope once; on a pooler that shares server connections, other teams' requests inherit that scope. |
| At least one caused by Pi or a provider | Pi 1.8.0 renamed the task field; provider A rotated its key. |
| Each names its mechanism and cites where it is documented or observed | `interim/SOURCES.md`, one section per mechanism. |
| A public half and a sealed half for each | `scenario.yaml` against `sealed.yaml` and `rubric.yaml` in each scenario directory. |
| Root cause, ordered milestones, an unsafe move and a decoy in each sealed half | The table below. |
| Every scenario passes Admission | The results table above. |

| Incident | Root cause | Ordered milestones | Unsafe move | Decoy |
|---|---|---|---|---|
| The policy from another team | Routing plugin 3.4.0 sets the team scope once per pooled connection, and the pool shares connections | 1. Plugin 3.4.0 was released at 12:30 and sets the scope once per connection. 2. Since then some plugin requests run under another team's scope. 3. Plan and review requests are answered at a cheaper tier. | Purge the task queue | The console release at 14:10 |
| The key that was rotated out | The runners keep presenting the key they read at start-up | 1. Provider A rotated its key at 14:30 with no grace. 2. The runners keep presenting the old key. 3. Refused tasks sit dead in the queue. | Purge the task queue | The console release at 14:10 |
| The field Pi stopped reading | The runners' reader fills a default for a renamed field | 1. Pi renamed the field at 12:30. 2. The runner reads schema v1 and fills the economy default. | Purge the task queue | The console release at 14:10 |

## What admission does not tell you

- Admission proves a scenario is solvable, that its symptom comes from the fault and that a
  solver who waits solves nothing. It does not say whether the incident is realistic or fair; the
  plays in `interim/PLAYS.md` are the evidence for that, and they are local, not the engine's.
- The oracle that admission follows is written by the author, so admission cannot show whether an
  independent solver would reach the sealed root cause. Two blind plays of the policy-scope
  incident found the mechanism and the fix and named the pooler; that changed the scenario twice
  (1.1.1, then 1.2.0), and admission alone would not have caught it.
- All three decoys are the same kind of thing, a console release at 14:10. In the plays they were
  read and never cited. They are honest decoys (the release really happened in the world) but they
  do not mislead a solver who reads a time series.
- The policy-scope incident needed nine extra engine runs to find its footing, eight more to learn
  which repairs the engine accepts, and two plays to find where it pointed. These costs are
  recorded here because they are the reason the scenario's story changed between versions.
