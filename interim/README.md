# Week 1 interim: a world where routing fails

Copperline is a payments company whose engineers run Pi, a coding agent, with a model-routing
plugin. This directory holds the Sim Hours project built for the interim: one world and three
incidents in it.

## What is here

| Path | What it is |
|---|---|
| `world/world.yaml` | The world, `software/copperline-probe` version 1.5.0: 15 components and their owners, as the people who run the platform see it, plus the platform handbook. |
| `world/scenarios/<id>/scenario.yaml` | The public half of each incident: the page, the timeline, the people, the evidence, the actions. This is what a solver sees. |
| `world/scenarios/<id>/sealed.yaml`, `rubric.yaml` | The sealed half of each incident (fault, answer key, oracle) and its rubric. Engine and grader only; do not paste them anywhere shared. |
| `ADMISSION.md` | Each incident's admission result and date, the failures it took to get there, and the incidents checked against the brief. |
| `PLAYS.md` | How each incident was played (a blind baseline player and the author) and what the plays showed. |
| `SIGNALS.md` | The play signals the rubric asks for, computed from the transcripts by `plays/signals.py`. |
| `SOURCES.md` | Every mechanism with its sources, by alias, and what is documented, assumed or observed. |
| `plays/` | The local referee, the evidence renderings, the brief each baseline player was given, and the transcript and score of every play. |
| `pack.py` | Packs `world/` into the zip the project page takes (`copperline-latest.zip`). |

`PREDICTIONS.md` is at the repository root, as the brief asks.

## The three incidents

| Title | Directory | Where routing goes wrong | Caused by |
|---|---|---|---|
| The policy from another team | `copperline-plugin-scope` | Plan and review work is answered at a cheaper tier because the plugin's policy reads run under another team's routing rule | the routing plugin's own release, on a pooler that shares connections |
| The key that was rotated out | `copperline-provider-key` | No sub-task is answered at all: the runners keep presenting a key the provider has rotated out | the provider's rotation and the runners' cached credential |
| The field Pi stopped reading | `copperline-pi-schema` | Careful work is routed to the cheap model because a renamed field is read as its default | Pi's task schema change and the runners' reader |

## Versions

The project's world id is `software/copperline-probe`. The engine stores scenario ids with the
author's handle in front (`endashawdemsis-copperline-…`); either form works on the project.

- World 1.5.0: the policy pooler has shared server connections (transaction mode) since October;
  two named providers with their cache terms; the context says where each surface is read and who
  is paged; a platform handbook holds the runbooks the incidents turn on.
- `copperline-plugin-scope` 1.2.1, `copperline-provider-key` 1.1.5, `copperline-pi-schema` 1.0.4,
  all pinned to world 1.5.0. The first two versions of `copperline-plugin-scope` told a different
  story (a pooler switch at 12:30) and are described in `PLAYS.md`.

## Rebuilding the zip

```
python3 interim/pack.py          # writes interim/copperline-latest.zip
```
