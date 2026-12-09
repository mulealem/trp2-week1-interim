# Sources

Every behaviour in `interim/world/` is tied to a source. Sources are cited by alias so the world can
describe real products without naming their owners everywhere. Each alias is one document we read
on 2026-12-09; the facts we take from it are quoted or paraphrased close to the wording. Where a
behaviour is not documented anywhere, the text says so and labels it an assumption.

Three kinds of statement appear below and are kept apart on purpose:

- **Documented**: stated by a source under "Sources by alias".
- **Assumed**: our design choice for the plugin or for Copperline, not backed by a document.
- **Observed**: something we saw happen, either in our own runs or in the Sim Hours engine while
  admitting these scenarios (the engine's reports are quoted in `ADMISSION.md`).

## Sources by alias

| Alias | Source | What we take from it |
|---|---|---|
| `PI-EXT` | Pi coding agent, extensions documentation: `packages/coding-agent/docs/extensions.md` in the Pi repository (<https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md>) | `pi.setModel(model)` changes the model and "returns `false` if authentication is not configured for the model's provider"; the change is recorded in session history. The `model_select` hook fires on `/model`, `Ctrl+P` and `pi.setModel()`, and "restoring a session does not fire it". Hooks a plugin can use include `turn_start`, `turn_end`, `tool_result`, `before_provider_request`, `after_provider_response`, `cache_warming_decision`. Packages are installed with `pi install` (npm or git); the manifest is a `package.json` with a `"pi": {"extensions": [...]}` field. |
| `PI-PKG` | npm package `@earendil-works/pi-coding-agent` | Version 1.8.0, the version `platform/Dockerfile.dev` pins. The package page itself refused our fetch (HTTP 403), so the version is taken from our own lockfile, not from the registry page. |
| `CACHE-A` | Provider A, prompt caching: <https://platform.claude.com/docs/en/build-with-claude/prompt-caching> | Cache writes cost "1.25 times the base input tokens price" for 5 minutes and 2 times for 1 hour; cache reads cost 0.1 times, except Opus 5.5 and Sonnet 5.5 at 0.05 times. The cache "is refreshed for no additional cost each time the cached content is used". The invalidation hierarchy is tools, then system, then messages: a change at one level breaks that level and everything after it. Prompts under 512 tokens are not cached on the 5.5 models. Usage reports `cache_creation_input_tokens`, `cache_read_input_tokens` and `input_tokens`. |
| `CACHE-B` | Provider B, prompt caching: <https://developers.openai.com/api/docs/guides/prompt-caching> | Cached input is discounted "up to 95%". On GPT-5.6 and later a cache write costs "1.25× the standard, uncached input-token rate" for a 30-minute lifetime (2.5× for 12 hours); earlier models have "no additional cache-write charge". A prefix must be at least 1,024 tokens. A read refreshes coverage to at least 30 minutes. Best practice is to "keep the prefix stable", and compaction or summarising "can change the prefix and reset cache reuse". Usage reports `cached_tokens` and `cache_write_tokens`. |
| `PRICE-B` | Provider B, pricing: <https://developers.openai.com/api/docs/pricing> | gpt-5.4-nano: input $0.20, output $1.25, cached input $0.02 per million tokens; no cache-write charge on this model. |
| `KEYS-A` | Provider A, API keys: <https://platform.claude.com/docs/en/api-keys> | "Before a key expires, create a replacement, update your applications to use it, and revoke the old key" once the replacement is verified to work. |
| `KEYS-B` | Provider B, production best practices: <https://developers.openai.com/api/docs/guides/production-best-practices> | Rotate by creating the replacement first, updating the applications, then revoking the old key. |
| `PG-FEATURES` | PgBouncer, features: <https://www.pgbouncer.org/features.html> | In session pooling "a server connection will be assigned to [a client] for the whole duration it stays connected" and on disconnect "the server connection will be put back into pool"; it "supports all PostgreSQL features". In transaction pooling "a server connection is assigned to a client only during a transaction", which breaks session-level features such as `SET`/`RESET`. |
| `PG-CONFIG` | PgBouncer, configuration: <https://www.pgbouncer.org/config.html> | `server_reset_query` is the "query sent to server on connection release, before making it available to other clients"; the default is `DISCARD ALL`, and it "will be run only in pools that are in session-pooling mode" unless `server_reset_query_always` is set. `default_pool_size` defaults to 20 and `max_client_conn` to 100. |
| `PG-SET` | PostgreSQL, `SET`: <https://www.postgresql.org/docs/current/sql-set.html> | "`SET` only affects the value used by the current session"; once the surrounding transaction commits, "the effects will persist until the end of the session". "The effects of `SET LOCAL` last only till the end of the current transaction". |
| `AVRO` | Apache Avro 1.11.1 specification, schema resolution: <https://avro.apache.org/docs/1.11.1/specification/#schema-resolution> | Fields "are matched by name". "If the writer's record contains a field with a name not present in the reader's record, the writer's value for that field is ignored." If the reader's field has a default and the writer lacks a field of that name, "the reader should use the default value from its field". A rename needs an alias on the reader's side. |
| `BRIER` | Brier, G. W. (1950), "Verification of forecasts expressed in terms of probability", *Monthly Weather Review* 78(1), 1–3, DOI 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2 (metadata checked through Crossref) | The probability score used later to grade `PREDICTIONS.md`: the mean squared difference between a stated probability and the outcome (1 if the incident happened, 0 otherwise). Lower is better; 0.25 is the score of always saying 50%. |
| `SWAN-POOLER` | Sim Hours glossary, "Pooler / tenant scope" (read through the engine's own search on 2026-12-09) | How the engine models the mechanism: a service "may reach Postgres through a connection pooler"; transaction mode shares server connections per transaction, session mode "gives each client its own"; "a scope leak is a request that runs under another tenant's". |
| `SWAN-ORACLE` | Sim Hours glossary, "Oracle run / no-op run" | What admission checks: the sealed oracle "solves it 5× (tier `high`, root cause `match`) with the symptom observed", and a solver who only waits "shows no symptom and no drift". |

## Mechanism 1: a pooled connection carries another request's scope

**Scenario:** "The policy from another team" (`copperline-plugin-scope`). **Where it fails:** the
routing plugin's policy reads, through the pooler in front of the policy database.

- **Documented.** A session-level `SET` "only affects the value used by the current session" and
  persists "until the end of the session" (`PG-SET`). In transaction pooling "a server connection
  is assigned to a client only during a transaction", which breaks session-level features, and the
  compatibility table marks `SET`/`RESET` as never safe in that mode (`PG-FEATURES`); the reset
  query that would clean a connection is "not used" under transaction pooling (`PG-CONFIG`). In
  session pooling each client connection is lent a server connection until it disconnects and
  "supports all PostgreSQL features" (`PG-FEATURES`).
- **Assumed (Copperline's design).** The pooler in front of the policy database has shared server
  connections since October: it runs in transaction mode. Routing plugin 3.4.0, released at 12:30,
  sets the team scope once per pooled connection with a session-level `SET`, instead of on every
  policy read, to save a round trip. From then on a request can run under whichever team last set
  its scope on that server connection, and read that team's routing rule. The lasting fix, to set
  the scope with `SET LOCAL` inside each transaction as the platform's runbook requires, is outside
  what the on-call can do during the incident, and a rollback to 3.3.2 takes about two hours to
  reach every user. So the on-call switches the pooler to session mode and reopens the connections.
- **In the world.** The platform handbook (`handbook` in `world.yaml`, `kb-pooling`) carries
  Runbook 12, which states the rule and cites the PgBouncer pages; the scenario reads it as
  evidence. A responder who reads the handbook finds the standard the plugin broke.
- **Why it is plausible rather than certain.** Keeping session state on a connection that a
  transaction pool shares is the failure the PgBouncer documentation warns about in as many words,
  and "one round trip saved per request" is the kind of change a performance release makes. We
  have not run Copperline; nothing here is an observation from our own systems.
- **Observed in the engine.** The first version of this scenario had the modes the other way round
  (transaction until 12:30, then session) and the engine never saw a leak at the page: every run of
  that version reported the leak check passing there. The per-run reports showed the check passing at the page
  and failing at the end of the oracle run, right after the oracle had put the pooler back in
  transaction mode. That is how we learned which mode the engine treats as unsafe, and the
  scenario was rewritten to match the documentation above. Eight later controlled runs on a copy
  of the world showed what the engine accepts as a repair: session mode is necessary (restarting
  the pooler and the plugin without it leaves both checks failing), and once the pooler is in
  session mode the leak check passes at once, with or without a restart. The story asks for the
  restarts, because connections already held carry their scope; the engine does not.

## Mechanism 2: a rotated-out credential is still presented

**Scenario:** "The key that was rotated out" (`copperline-provider-key`). **Where it fails:** the
Pi task runners' calls to provider A.

- **Documented.** Both providers say to rotate in this order: create the replacement, move the
  applications to it, then revoke the old key (`KEYS-A`, `KEYS-B`). Pi configures authentication
  per provider, and `pi.setModel` returns `false` when it is missing for a model's provider
  (`PI-EXT`), so credentials are a per-provider setting a runner holds, not something a request
  carries.
- **Assumed (Copperline's design).** A runner process reads the provider key when it starts and
  keeps it for the life of the process. Rotating with no grace period therefore refuses every call
  from a process that started before the rotation, until the process restarts. A task that is
  refused three times stays dead in the queue until someone re-drives it.
- **In the world.** The handbook (`kb-key-rotation`) carries Runbook 9, the order both providers
  publish, and says a restart is what moves a service to a new key; the scenario reads it as
  evidence.
- **Why it is plausible rather than certain.** Reading a credential once at start-up is the
  common way a service uses an environment variable. We have not rotated a key during one of our
  own runs.
- **Observed in the engine.** With the rotation two and a half hours before the page the engine
  reported `oracle_did_not_repair`: the symptom was there, but the repair did not finish inside the
  oracle's wait. By our arithmetic the queue would hold about 900 dead tasks by 15:00 (6 a minute
  for 150 minutes), which the runners need about 23 minutes to work through at 40 a minute. The
  scenario now rotates the key 30 minutes before the page, so the re-drive finishes inside the
  wait, and the engine then passed the scenario.

## Mechanism 3: a renamed field is read as its default

**Scenario:** "The field Pi stopped reading" (`copperline-pi-schema`). **Where it fails:** the
runners' decoding of the plan tasks the routing plugin writes.

- **Documented.** Under a reader/writer schema rule, fields are matched by name; a writer's
  renamed field is ignored by an older reader, and the reader "should use the default value from
  its field" for the field it no longer finds (`AVRO`). Pi lets a package hook every turn and
  tool result and install with one command (`PI-EXT`), so a new Pi release can change what a task
  carries without anyone editing the runners.
- **Assumed (Copperline's design).** Tasks carry a tier field. Schema v2 renames it and names an
  economy default. The runner's reader is still on v1: it does not find the old name, fills the
  default, and logs the fill without failing. Half of the plan tasks are meant to be premium, so
  half of them silently run at the economy tier.
- **In the world.** The handbook (`kb-task-schema`) carries the schema note: v2 renames the field,
  the reader fills its own default, and every reader must be on v2 before a writer sends v2 tasks.
- **Why it is plausible rather than certain.** It is the standard failure of schema evolution
  with defaults. Whether Pi's own payloads change this way between releases is something we have
  not observed; the plugin we build pins one Pi version for exactly this reason.

## Prices and cache terms used in the world

Per million tokens, from `CACHE-A` and `PRICE-B`.

| Model | Input | Cache write (5 min on A, 30 min on B) | Cache write (1 hour on A, 12 hours on B) | Cache read |
|---|---|---|---|---|
| Provider A, opus-5.5 | 4.00 | 5.00 (1.25×) | 8.00 (2×) | 0.20 (0.05×) |
| Provider A, sonnet-5.5 | 2.00 | 2.50 (1.25×) | 4.00 (2×) | 0.10 (0.05×) |
| Provider A, haiku-5.5 (up to 100k context) | 0.10 | 0.125 (1.25×) | 0.20 (2×) | 0.01 (0.10×) |
| Provider B, gpt-5.4-nano | 0.20 | none | none | 0.02 (0.10×) |

Not read on 2026-12-09: the input price of provider B's standard model (gpt-5.6). The pricing page
lists only its variants; the world gives its cache terms and leaves its price out.

## Our own observations

None of the three mechanisms has been observed in our own plugin yet: at the time of writing the
plugin exists only as a plan, and no provider experiments have run. The engine observations above
are the only measurements behind these scenarios. `PREDICTIONS.md` is therefore built from
the documents, and its probabilities say how likely each incident is in our own runs once the
plugin exists; they will be scored with `BRIER` when the runs are done.
