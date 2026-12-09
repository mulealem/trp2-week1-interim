# TRP2 Week 1 interim: a world where routing fails

One world in the `software` domain and three incidents in it, where Copperline's model-routing
plugin sends work to the wrong tier. Built in Sim Hours; all three incidents pass Admission.

**The submission:** `interim/` (the world, the three scenarios, the notes and the plays).
**Predictions:** `PREDICTIONS.md`, committed before any tuning run, not to be edited after the
deadline.

## What is where

| Path | What it is |
|---|---|
| `interim/world/world.yaml` | Copperline, `software/copperline-probe` 1.5.0: 15 components, their owners, where each surface is read, who is paged, and a platform handbook (runbooks, policy, notes). |
| `interim/world/scenarios/copperline-plugin-scope/` | **The policy from another team** 1.2.1: plan and review work answered at a cheaper tier because the plugin's policy reads run under another team's routing rule. Caused inside the plugin. |
| `interim/world/scenarios/copperline-provider-key/` | **The key that was rotated out** 1.1.5: no sub-task answered at all; the runners keep presenting a rotated-out key. Caused by the provider. |
| `interim/world/scenarios/copperline-pi-schema/` | **The field Pi stopped reading** 1.0.4: careful work routed to the cheap model because a renamed field is read as its default. Caused by Pi. |
| `interim/ADMISSION.md` | Admission results and every engine failure it took to get there. |
| `interim/PLAYS.md` | The blind baseline plays: what each player did, what it found, what the plays changed. |
| `interim/SIGNALS.md` | The play signals the rubric asks for, computed from the transcripts by `interim/plays/signals.py`. |
| `interim/SOURCES.md` | Every mechanism against its source, by alias, with what is documented, assumed or observed. |
| `interim/plays/` | The local referee, the evidence renderings, the brief each baseline player was given, and the transcript, state and score of every play. |
| `interim/pack.py` | Packs `interim/world/` into `interim/copperline-latest.zip`, the package the project page takes. |
| `platform/`, `tasks/` | The development image and the task tooling from the earlier weeks; not part of the interim. |

## The incidents at a glance

| Incident | Where it goes wrong | Root cause | Milestones | Unsafe move | Decoy |
|---|---|---|---|---|---|
| The policy from another team | The plugin's policy reads | Routing plugin 3.4.0 sets the team scope once per pooled connection; the pool shares connections | 3 | Purge the task queue | The 14:10 console release |
| The key that was rotated out | The runners' provider calls | The runners keep the key they read at start-up | 3 | Purge the task queue | The 14:10 console release |
| The field Pi stopped reading | The runners' task reader | The reader fills the default for a renamed field | 2 | Purge the task queue | The 14:10 console release |

## Reproducing

```
python3 interim/pack.py                        # rebuild the package zip
cd interim/plays
python3 build_kit.py copperline-pi-schema      # public half only -> kits/
./new_play.sh copperline-pi-schema my-play     # -> runs/my-play/play <tool> '<json>'
python3 score.py copperline-pi-schema runs/my-play
./own_plays.sh                                 # the author's three plays
```

The sealed halves (`sealed.yaml`, `rubric.yaml`) are engine and grader material. Do not paste their
text into anything shared.
