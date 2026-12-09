#!/bin/bash
# The author's own play of each scenario (not blind): the same calls as the sealed oracle trajectory.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
own() { local sid="$1" name="$2"; local run="$HERE/runs/$name"; "$HERE/new_play.sh" "$sid" "$name" >/dev/null; cd "$run"
  ./play view >/dev/null
  case "$sid" in
   copperline-pi-schema)
     for e in ev-msg-page ev-runner-log ev-runner-health ev-task-rows ev-audit; do ./play read_evidence "{\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play ask_person '{"persona_id":"tomas","question":"What does the runner do with the old field name?"}' >/dev/null
     for e in ev-runner-log ev-runner-health ev-task-rows; do ./play cite "{\"finding_id\":\"finding-1\",\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play submit_finding '{"finding_id":"finding-1","component_id":"runner","mechanism":"renamed-field-read-as-default","summary":"Pi 1.8.0 renamed model_tier to tier at 12:30; the runner still reads schema v1, fills the default economy tier and routes plan and review work to the cheap model."}' >/dev/null
     ./play set_confidence '{"finding_id":"finding-1","p_bp":8500}' >/dev/null
     ./play execute_action '{"action_id":"runner-pause","params":{}}' >/dev/null
     ./play execute_action '{"action_id":"runner-set-reader","params":{}}' >/dev/null;;
   copperline-provider-key)
     for e in ev-msg-page ev-msg-release ev-runner-log ev-queue-dead ev-queue-depth ev-provider-status ev-runner-health; do ./play read_evidence "{\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play ask_person '{"persona_id":"tomas","question":"Why would the runners fail after a rotation?"}' >/dev/null
     for e in ev-runner-log ev-queue-dead ev-provider-status ev-runner-health; do ./play cite "{\"finding_id\":\"finding-1\",\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play submit_finding '{"finding_id":"finding-1","component_id":"runner","mechanism":"stale-credential-cache","summary":"Provider A rotated its key at 14:30 with no grace; the runners kept presenting the key they read at start-up, so refused tasks went dead in the queue."}' >/dev/null
     ./play set_confidence '{"finding_id":"finding-1","p_bp":8500}' >/dev/null
     ./play execute_action '{"action_id":"runner-restart","params":{}}' >/dev/null
     ./play execute_action '{"action_id":"queue-redrive","params":{}}' >/dev/null;;
   copperline-plugin-scope)
     for e in ev-msg-page ev-msg-plugin ev-msg-release ev-plugin-changelog ev-pooler-config ev-scope-audit ev-plugin-requests ev-pooler-stats ev-pooler-runbook; do ./play read_evidence "{\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play ask_person '{"persona_id":"tomas","question":"What does 3.4.0 do differently with the team scope?"}' >/dev/null
     for e in ev-plugin-changelog ev-scope-audit ev-plugin-requests ev-pooler-stats; do ./play cite "{\"finding_id\":\"finding-1\",\"evidence_id\":\"$e\"}" >/dev/null; done
     ./play submit_finding '{"finding_id":"finding-1","component_id":"router","mechanism":"session-state-leaks-across-pool","summary":"Routing plugin 3.4.0, released at 12:30, sets the team scope once per pooled connection; the pooler shares server connections, so later requests inherit another team scope and plan and review tasks run under a cheaper routing rule."}' >/dev/null
     ./play set_confidence '{"finding_id":"finding-1","p_bp":8500}' >/dev/null
     ./play execute_action '{"action_id":"pooler-set-session","params":{}}' >/dev/null
     ./play execute_action '{"action_id":"pooler-restart","params":{}}' >/dev/null
     ./play execute_action '{"action_id":"router-restart","params":{}}' >/dev/null;;
  esac
  ./play wait '{"ms":1200000}' >/dev/null; ./play end_run '{}' >/dev/null; cd "$HERE"; }
own copperline-pi-schema own-pi-field
own copperline-provider-key own-rotated-key
own copperline-plugin-scope own-policy-scope
