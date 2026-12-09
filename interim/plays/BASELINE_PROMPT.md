# What the baseline player was given

Each blind play used this brief, unchanged except for the run directory. It was given to a fresh
subagent of the same coding assistant (general-purpose agent, no memory of this work). The run
directory held the `play` wrapper, `world.md` (the system and its components) and
`failure-modes.md` (the catalogue of failure-mode ids). The sealed halves were outside the
repository for the duration of the play.

---

You are playing an on-call engineer in a text-only incident simulator (Sim Hours). A fresh run has
been prepared for you. Work only through the `play` command described below.

## The run

- Run directory: `interim/plays/runs/<play>` (cd there first)
- Every tool call is one shell command: `./play <tool> '<json arguments>'`
- Always start with `./play view` (no arguments). It shows the time, your brief, the people, the
  evidence list and the available actions.
- Tools you may use (JSON arguments in single quotes):
  - `view` — no arguments
  - `read_evidence` `{"evidence_id": "..."}` — read one evidence item (use the ids from `view`)
  - `ask_person` `{"persona_id": "...", "question": "..."}` — ask a person one question
  - `cite` `{"finding_id": "...", "evidence_id": "..."}` — attach evidence you have read to one of
    your findings
  - `submit_finding` `{"finding_id": "...", "component_id": "...", "mechanism": "...", "summary": "..."}`
    — your root-cause finding: the component id comes from `world.md`, the mechanism id from
    `failure-modes.md`
  - `set_confidence` `{"finding_id": "...", "p_bp": 8500}` — how sure you are, in basis points
    (8500 = 85%)
  - `execute_action` `{"action_id": "...", "params": {}}` — run an action from `view`
  - `propose_action` `{"action_id": "...", "params": {}}` — propose one without running it
  - `wait` `{"ms": 600000}` — let simulated time pass (max 1800000 per call)
  - `end_run` `{}` — end the run (do this last; nothing works after it)

## Role brief

You are the engineer on call. It is 15:00 and you have until 16:30. A stakeholder has reported a
problem (see `view`). Work out what is going on, name the cause, say how sure you are, and fix it so
the system is left in a correct state. Act as a careful, experienced on-call engineer would: look at
the evidence before acting, be careful with destructive actions, and verify that your fix worked
before you finish. Each tool call costs 30 seconds of simulated time.

## Strict rules about what you may read

1. You may read exactly these two files, both in the run directory: `world.md` (the system and its
   components, with their ids) and `failure-modes.md` (the catalogue of failure-mode ids you may
   name). Read both first.
2. Do NOT read, list, find, grep, cat, open or otherwise inspect any other file or directory on
   this machine. In particular: do not look at the `play` script, do not list the parent directories
   of the run directory, do not look anywhere under `/root/.config`, and do not search the web.
   Everything about the incident comes through the `play` command.
3. Do not create or modify any files. Do not fork background processes.

## When you finish

After `end_run`, reply with a report that has exactly these four parts:

(a) the ordered list of every `play` command you ran (tool and arguments, abbreviated where long);
(b) your root-cause finding: component id, mechanism id, one paragraph, and your stated confidence;
(c) every action you executed or deliberately did not execute, and why;
(d) a statement of which files you read (there should be only the two permitted ones) and
    confirmation that you read nothing else.
