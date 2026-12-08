# Canonical Structure Reference

> **Single source of truth for the llm-wiki repository layout.**
> Any agent working in this repo MUST read this file before changing
> structure, paths, or env contracts. Changes require explicit user sign-off
> (see `../AGENTS.md` §0 — the root agent contract). The
> `tests/test_structure.py` suite enforces the invariants defined here.

## Three-zone layout

```
llm-wiki/                          ← vault root (= $LLM_WIKI_ROOT)
│
├── scripts/                       CODE — pipeline + hooks + helpers
│   ├── reliable_memory.py            SQLite durability/default primitives
│   ├── markdown_transaction.py       recover/undo/prune Markdown transactions
│   ├── project_journal.py            checkpoints + deterministic state projection
│   ├── memory_queue.py               fenced SQLite priority queue + migration
│   ├── compile_cache.py              content-addressed compile plans + receipts
│   ├── archive_daily.py              immutable daily-log BagIt archive
│   ├── evidence_resolver.py          flat/archive evidence resolution
│   ├── claims.py                     atomic claims + quarantine
│   ├── contradiction_pipeline.py     claim contradiction policy
│   ├── generation_catalog.py         immutable generation catalog + activation
│   ├── corpus_snapshot.py            source-hash corpus snapshots + chunks
│   ├── lsp_paths.py                  pure managed Pyright/LSP path derivation
│   ├── lsp_protocol.py               strict bounded single-writer LSP transport
│   ├── lsp_process_tree.py           POSIX group / Windows Job ownership
│   ├── lsp_process.py                leased LSP lifecycle + one restart
│   ├── lsp_security.py               contained repository/config/source reads
│   ├── pyright_profile.py            pinned identity discovery and qualification
│   ├── install_pyright.py            explicit managed-package installer
│   ├── install_control.py            resumable install/update/rollback ownership
│   ├── integration_hook_config.py    bounded host hook-config projections
│   ├── pyright_session.py            Pyright readiness, sync, and semantic provider
│   ├── workspace_revision.py         bounded pre/post freshness proofs
│   ├── code_navigation.py            normalized precise-navigation facade
│   ├── code_navigation_renderer.py   deterministic compact result windows
│   ├── windows_workspace.py          Windows handle-relative filesystem boundary
│   ├── schemas/                      transaction/queue/compile/archive/claim schemas
│   ├── reranker.py                  cross-encoder reranker: bge-reranker-v2-m3, int8, on by default (2026-09-10)
│   ├── install_models.py            fetch and verify the two pinned models (the one network step for weights)
│   ├── access_tracking.py           explicit telemetry promotion + decay stats
│   ├── retrieval_telemetry.py       private bounded retrieval event cache
│   ├── reflection.py                v4.0: A-MEM page consolidation
│   ├── mcp_server.py                v4.0: MCP server (13 task-shaped tools, stdio)
│   ├── mcp_stdio.py                 stdio transport on private fds; the loop starts no thread
│   ├── mcp_http.py                  one shared MCP server over loopback HTTP (ADR 0008)
│   ├── mcp_endpoint.py              where the shared server listens; stop and restart it
│   ├── integration_adapter.py       v4.x: thin native lifecycle adapter
│   ├── event_envelope.py            v4.x: shared lifecycle event contract
│   ├── mcp_contract.py              v4.x: uniform MCP response envelope/resources
│   ├── doctor.py                    v4.x: degraded-only health + safe repair
│   ├── repair_installed_memory.py   proposed target: explicit check/apply migration
│   ├── code_graph.py                v4.0: tree-sitter code intelligence
│   ├── impact_analysis.py           v4.0: LINK layer (code→wiki impact)
│   ├── impact_symbols.py            #24 B5: code symbols a diff reaches, beside impact
│   ├── symbol_search.py             #24 B2: ranked name search over the generation
│   ├── symbol_snippet.py            CODE-02 / #24 B3: exact snippet by qualified name
│   ├── path_coverage.py             CODE-05 / #24 B1: per-path index, freshness, parse ranges
│   ├── build_tiers.py               v4.0: L0/L1/L2 progressive disclosure
│   └── queries/                     v4.0: 12 tree-sitter .scm language queries
├── tests/                         CODE — full regression suite (pytest)
├── docs/                          CODE — architecture + user guide
├── skills/                        CODE — 9 agent skills (SKILL.md)
├── rules/                         CODE — file-handling policies
├── integrations/                  CODE — agent integrations
│   ├── antigravity/hooks.json        lifecycle-hook template (ADR 0010)
│   ├── claude-code/settings.json     hook and env template
│   └── codex/hooks.json              official lifecycle-hook template
├── benchmark/                     CODE — benchmark suite + report
│
├── knowledge/                     KNOWLEDGE — content (gitignored: personal)
│   ├── daily/                       append-only session logs
│   │   ├── receipts/                v2 current; immutable v3 proposed target
│   │   └── archive/YYYY-MM/bag-…/   immutable uncompressed BagIt packages
│   ├── notes/                       durable OKF pages (flat slugs)
│   ├── projects/project-map.md      private project map (registered projects)
│   ├── projects/<project>/          one folder per registered project
│   │   ├── index.md                 generated project page (never hand-edited)
│   │   └── <repository>/            its append-only journal.md + state.md projection
│   ├── projects/general/index.md    generated page: live notes of no registered project
│   │                                (only state.md/context.md join the corpus;
│   │                                unregistered work has no folder — ADR 0002)
│   ├── raw/                         immutable sources
│   ├── inbox/                       unprocessed staging
│   └── feedback/                    correction candidates
│
├── cache/                        RUNTIME — gitignored (FTS5/vector/graph)
│   ├── evidence-graph/              immutable corpus-generation layout
│   │   ├── catalog.sqlite3            active-generation catalog
│   │   ├── telemetry.sqlite3          private cross-generation telemetry
│   │   └── generations/<generation-id>/ immutable after activation
│   │       ├── manifest.json
│   │       ├── source-manifest.json
│   │       ├── incremental-manifest.json optional reuse/invalidation record
│   │       ├── evidence.sqlite3
│   │       ├── search.sqlite3          FTS5 chunks + keys; holds the `ledger` table
│   │       ├── vectors.npy             optional
│   │       └── vectors.json            optional
│   ├── fact-keys/keys.sqlite3       nightly fact keys and ledger records, copied into the next build
│   ├── models/                      v4.0: ML model cache (reranker, embeddings)
│   ├── compile/                     validated content-addressed compile plans
│   ├── claims.sqlite3               derived claim candidate index
│   ├── code-tools/                  managed code-tool artifacts
│   │   ├── pyright/1.1.411/           reserved pinned Pyright installation root
│   │   ├── typescript-language-server/6.0.0/   with tsserver 5.9.3
│   │   ├── gopls/v0.23.0/             built from the pinned Go 1.27.1 toolchain
│   │   └── rust-analyzer/1.98.1/      with its pinned Rust toolchain
│   ├── code-hints/                  #24 C1: per-checkout hook-time symbol table
│   │   └── <checkout-hash>.sqlite3    derived from that checkout's newest generation
│   └── code_tools.json               v4.0: atomic code-tool capability manifest
├── logs/                         RUNTIME — gitignored (lint/compile/hook logs)
├── run/                          RUNTIME — gitignored operational state
│   ├── markdown-transactions.sqlite3 current DB; approved legacy tombstone target
│   ├── markdown-transactions-v3.sqlite3 approved active transaction/owner DB
│   ├── markdown-transactions-v2-retired.sqlite3 approved upgrade evidence
│   ├── transactions/<id>/           before/after images, plans, proposed abort receipt
│   ├── queue.sqlite3                 current DB; approved legacy tombstone target
│   ├── queue-v3.sqlite3              approved active queue + owner DB
│   ├── queue-v2-retired.sqlite3      approved upgrade evidence
│   ├── queue-results/                fenced results + approved decisions/dispositions
│   ├── queue-quarantine/             malformed legacy/current queue evidence
│   │   └── capture-<sha256>/         proposed resumable raw + intent + manifest
│   ├── capture-intents/              approved target: unprocessed capture intents
│   │   ├── pending/<00-ff>/<id>.json file-first/index reconciliation boundary
│   │   └── ready/<00-ff>/<id>.json   indexed intents awaiting terminal outcome
│   ├── reliability-v3-migration.json approved resumable cutover manifest
│   ├── reliability-v3-adopted.json   approved complete cutover evidence
│   ├── acknowledged-refusals.json    refused attempts the owner acknowledged (ADR 0007)
│   ├── queue/                        JSON queue of v3.3.0–v3.4.0: refused, never imported
│   ├── queue-migrated-v2             marker of earlier releases, read by nothing
│   ├── state.json                    automation + compile receipts
│   ├── lsp/<owner-nonce>/             bounded LSP process scratch
│   │   ├── owner.json                 immutable create-only owner evidence
│   │   ├── failure.json               optional immutable terminal evidence
│   │   └── lease.json                 bounded mutable live lease
│   ├── install/                       approved install/recovery ownership state
│   │   ├── manifest.json               owned paths + exact installed release
│   │   ├── transaction.json            resumable install/upgrade/rollback state
│   │   ├── install.lock                process-lifetime advisory writer lock
│   │   ├── preimages/                  verified owned-fragment/value preimages
│   │   └── scheduler/                  non-secret native scheduler definitions
│   └── state.json.lock
│
├── AGENTS.md                     ROOT — agent contract (byte-identical to CLAUDE.md)
├── CLAUDE.md                     ROOT — agent contract (byte-identical to AGENTS.md)
├── CHANGELOG.md                  ROOT — Keep-a-Changelog
├── CONTRIBUTING.md               ROOT — contribution guide
├── README.md                     ROOT — English (primary)
├── README.ru.md                  ROOT — Russian (faithful translation)
├── README.zh-CN.md               ROOT — Chinese (faithful translation)
├── LICENSE                       ROOT — MIT
├── install.ps1                   ROOT — Windows installer
├── install.sh                    ROOT — Unix installer
├── pyproject.toml                ROOT — project metadata + ruff/pytest config
├── uv.lock                       ROOT — lockfile
├── .github/                      ROOT — CI workflows, issue templates
├── .gitignore                    ROOT — ignore rules
├── .gitattributes                ROOT — line-ending normalization
├── .gitleaksignore               ROOT — false-positive allowlist
└── .pre-commit-config.yaml       ROOT — pre-commit hooks (ruff + lint + gitleaks)
```

## Env contracts (fixed)

| Variable | Default | Purpose |
|----------|---------|---------|
| `$LLM_WIKI_ROOT` | Resolved from `scripts/` location (worktree-aware via `git rev-parse --git-common-dir`) | Vault root — code + knowledge + runtime |
| `$LLM_WIKI_STATE_ROOT` | **The vault root itself** | Runtime root → `cache/`, `logs/`, `run/` at vault root. Override for multi-disk or hermetic tests. |
| `$MEMORY_LLM_PROVIDER` | Auto-detected (`opencode` → `codex` → `claude` → `openai` → `ollama`) | LLM backend for compile/flush/query. `fake` for tests. |
| `$LLM_WIKI_DLP_POLICY` | Unset | Optional absolute path to an external bounded-literal/fingerprint policy. Invalid or digest-mismatched required policy fails closed. |

### Development clone (ADR 0005)

The product is developed in a second clone of the fork, outside the vault and
registered as a project. The vault checkout only follows the fork's `main`
through the nightly fast-forward; nobody commits or edits code in it. The
variables above keep naming the vault, so a script run by hand from the clone
acts on the installed vault, while the test suite stays hermetic. The installer
runs only in the vault; a change to hooks, scheduled tasks or dependencies
reaches it when the installer is run there again.

## External integration configuration preimages

Claude and Codex configuration merges may create byte-exact sibling preimages
outside the vault zones. Claude uses
`settings.json.bak-llm-wiki-<YYYYMMDD-HHMMSS-ffffff>` beside `settings.json`; Codex
uses `hooks.json.bak-llm-wiki-<YYYYMMDD-HHMMSS-ffffff>` beside `hooks.json`. The same
prefix applies to an Antigravity `hooks.json` (ADR 0010), and to a retired Cursor
fragment while `uninstall` takes it back. A no-op merge creates no backup.

Only files with the destination's exact `.bak-llm-wiki-` prefix are owned by this
retention contract. After changed configuration is published and verified, each
integration retains at most 10 backups, no backup older than 90 days when a newer
restore point exists, and at most 100 MiB in aggregate when older files can be
removed. The newest verified or sole preimage is never deleted. These files preserve
bytes only, not owner, ACL, alternate streams, or complete filesystem metadata. They
are not runtime state and do not replace private-vault backup/restore. See
`knowledge/notes/integration-config-backup-retention-decision.md`.

## Approved audit-closure boundary

The user approved the security, recovery, install, scheduling, coordination, and
evidence contract on 2026-08-15. The only new runtime directory is `run/install/`.
It owns resumable install state, exact-release and external-path manifests, verified
preimages, and non-secret scheduler definitions. It does not contain backup passwords
or provider credentials. Restic receives credentials through its standard external
password command or protected password file.

Cognee is retired from the supported product. The optional package extra, sync script,
and setup path are removed during implementation. Existing `cache/cognee/` content is
a disposable legacy cache: no supported reader depends on it, and no installer,
repair, or migration deletes it automatically.

First-party model calls share one fail-closed DLP boundary. Optional custom literals
and fingerprint allowlists are loaded only from the absolute external path named by
`LLM_WIKI_DLP_POLICY`; the policy is not a fourth root zone. Verified local-only mode
accepts only literal-loopback Ollama and requires verifiable Ollama cloud disablement.
The implemented strict path uses the existing `MEMORY_LLM_PROVIDER=ollama` override,
the official `OLLAMA_NO_CLOUD=1` server setting, and an explicit `127.0.0.1` or `::1`
endpoint. It disables provider fallback and rejects remote model metadata, but reports
`external_runtime_unverified` because LLM Wiki does not own or inspect the running
Ollama process and therefore cannot prove that it restarted with cloud disabled.

Private-vault backup is a coherent application snapshot, not a direct copy of live
SQLite files. The existing maintenance admission fence blocks cooperating writers;
SQLite online backup, source membership/hash recapture, and a manifest-bound staged
projection create the Restic input. Unknown or ambiguous owners, source races,
integrity failures, and schema mismatches block backup. Restore validates into an
empty staging target before publication and never guesses historical ownership.
The implemented CLI in `scripts/private_vault_backup.py` requires exact Restic
`0.19.1`, an external repository-file containing only the repository location, and
pre-existing empty staging/restore directories. Credentials remain in Restic's
external environment, password file, or password command. Backup returns an exact
snapshot ID plus manifest digest; restore requires both, runs `restic check`, and
keeps a validated `vault/` + `state/` image only on success. It does not publish over
an installed vault. Restic repositories must be outside the vault and staging tree.

The image carries what Git does not (decided 2026-09-17): the knowledge, the runtime
half, untracked files, and tracked files modified since `HEAD`. Paths git holds
identically are skipped, as are `cache/`, `logs/`, `run/`, `.git/`, `.venv/` and
regenerable tool caches (`__pycache__`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`,
`node_modules`); directories left holding nothing are not part of the image. Where git
cannot answer, nothing is skipped on git's word. This is what lets `publish` — which
overwrites nothing — land in a fresh clone. See
`docs/research/2026-09-17-a-backup-image-carries-what-git-does-not.md`.

Windows Task Scheduler remains the native Windows scheduler. macOS uses a per-user
LaunchAgent and Linux uses a per-user systemd timer; cron is explicit degraded
fallback only. Blackboard tables reuse `markdown-transactions-v3.sqlite3`, capture
reuses Queue v3 intents/terminal proof, and the active operational database count
remains two. No daemon, MCP tool, runtime root, or automatic Git operation is added.
Blackboard adds only `blackboard_claim_epochs` and `blackboard_claims` to the exact
coordinator-v3 schema. They provide bounded all-or-none resource claims, renewable
logical leases, expiry/reclaim, and monotonic fencing; authoritative task, conflict,
and resolution events remain append-only Markdown. Installed databases require the
existing explicit offline re-adoption path before clients accept the changed schema
digest. See `knowledge/notes/audit-closure-security-recovery-control-plane-decision.md`
and `knowledge/notes/blackboard-fenced-resource-claims-decision.md`.

### Install ownership state

The first install-control slice is defined by
`knowledge/notes/install-ownership-control-plane-decision.md`. The approved managed
IDE-hook extension is defined by
`knowledge/notes/managed-ide-hooks-install-update-decision.md`. Version 1 records
remain readable; validated installs adopt canonical `install-manifest/v2` and
`install-transaction/v2` for resumable resource-set updates and one retained committed
update rollback. No `complete.json`, install database, daemon, MCP tool, or
force-adoption path exists.

The manifest owns recognized LLM-Wiki profile fragments, Windows user root variables,
native scheduler resources, an explicitly selected cron block, and bounded structural
fragments in the Claude Code, Codex and Antigravity user configuration files. Antigravity
has one fragment per installation: `antigravity-user-hooks` for `~/.gemini`, and
`antigravity-t3-hooks-<instance>` for each T3 Code instance (ADR 0010). A Cursor
fragment written by an install before 2026-08-26 stays removable. It records exact
source identity and digests but does not claim that a dirty local checkout is an
immutable release. Other agent configuration, Git push protection, code upgrade, full
release inventory, and restored-vault publication remain separate follow-up scopes.

Transactions move through `prepared`, `mutating`, `publishing`, and `committed`.
Failure recovery uses `reverting` and `reverted`; malformed state, ambiguous ownership,
or external drift uses `quarantined`. A durable prepared transaction and all required
owned-fragment preimages precede external mutation. Update leaves the prior manifest
active until target verification and publishes generation +1. The original projection
is retained for uninstall; the prior installed projection supports only the latest
committed-update rollback. Restoration requires the exact expected installed value and
never overwrites a concurrent user edit.

`manifest.json`, `transaction.json`, preimages, and scheduler definitions are bounded,
digest-verified, and durably published on the supported local-filesystem boundary.
Whole profiles, whole crontabs, whole user hook files, unrelated task definitions,
provider credentials, and backup passwords are never copied into `run/install/`. An active manifest,
nonterminal transaction, quarantine, or unreadable install state blocks the offline
`run/` deletion snapshot.

## Approved Reliability v3 implementation scope

The user approved the repair direction and delegated the exact architecture decisions
on 2026-08-05, explicitly approved implementation of the operational database pair
and offline adoption backend on 2026-08-12, and approved durable capture producer
activation on 2026-08-16. This scope keeps the three root zones and existing runtime
environment variables.
Remote installer bootstrap adds mandatory full-OID input `LLM_WIKI_COMMIT`; the verified
commit becomes local `main` tracking `origin/main`, so the nightly fast-forward applies. The only
new runtime directory is `run/capture-intents/`. New create-only
`capture-intent/v1` records remain there until an immutable terminal record under
existing `run/queue-results/` proves committed Markdown, validated no-durable-content,
or explicit operator discard. Queue enqueue alone never permits intent deletion.
Provider-derived `capture-decision/v1` records are published in `queue-results/`
before side effects and reused after crashes.
Legacy `cache/transient-transcripts/` files are recovery input only; new capture work
is not written to disposable cache.

For supported SessionEnd and PreCompact evidence, `integration_adapter.py` is the one
synchronous producer boundary. It must publish bounded canonical redacted intent
evidence before returning. Detached execution may wake processing only: spawn success,
a process ID, or queue insertion is not ownership transfer and never authorizes source
deletion. Events without transcript evidence make no successful capture claim and do
not fabricate no-durable-content terminal outcomes. Recovery checks terminal record,
decision record, and deterministic transaction adoption before any provider retry.
Exact replay uses stable source event identity plus complete redacted-input digest;
an identity collision with different bytes fails closed.

Compile authority is `compile-receipt/v3`. V3 receipt filenames are
`knowledge/daily/receipts/v3-<source-identity-sha256>.md`; source identity hashes
canonical logical path plus content digest. Every receipt binds a sorted batch
manifest and one validated disposition to each source. Historical v2 digest-only
receipts remain readable as evidence but cannot authorize automatic skip or archive
under the path-bound v3 contract.

`queue-task/v3` describes production serialization. `input_hash` is SHA-256 over
the exact canonical stored payload. It is recomputed before every insertion, lease,
execution, terminal, operator, migration, or deletion transition. A dedupe key aliases
only the exact same kind, handler version, and payload hash.

Capture, project/Markdown writers, queue workers, compilers, Doctor, nightly, weekly,
and LSP use `maintenance_owners` in `markdown-transactions-v3.sqlite3` as the
canonical admission registry. Queue workers project the same token and epoch into
`queue_ownership` in `queue-v3.sqlite3`; the active database count remains two.
Expiry permits takeover only with positive process-death proof; unknown liveness
blocks.
Since 2026-09-10 the nightly and weekly passes take the `nightly`/`weekly`
lease through the adopted coordinator's registry (`acquire_scheduled_owner`),
refresh it with a heartbeat, stop between steps when the fence is lost, and
record that loss instead of success; `run/maintenance.lock` left by a dead
owner is reclaimed only with the registry's proof, never by age
(`knowledge/notes/nightly-takes-the-canonical-fence-decision.md`). On a vault
without a V3 coordinator the legacy PID marker remains the only fence, and
`compile.pid` stays the compile's legacy lock: both remain compatibility
evidence and deletion blockers until a separately approved installed-vault
migration removes them. Explicit offline repair retains the exact v2 database bytes, publishes two v3
replacements, and puts immutable JSON tombstones at the legacy active paths. Partial
adoption disables v3 mutation and requires the vault to remain offline. After complete
adoption, known v2 queue and transaction clients cannot open active v3 state. Doctor
reports a protected quiescent snapshot only after complete adoption; before that it
reports an unconditional legacy-protocol blocker. The snapshot is not a durable deletion permit;
`run/` deletion remains an offline operator action.
A runtime file identity stored in one of these records (adoption artifacts, migration
source, ownership marker) is checked with `reliable_memory.same_runtime_file`. On POSIX
that compares the file id, size and modification time but not `dev:<st_dev>`, which
the kernel reassigns at mount (macOS renumbers APFS volumes at boot); a Markdown
transaction's recorded parent directory is likewise matched by inode alone on POSIX.
Windows still compares its volume serial (ADR 0009).

Operational migrations execute individual statements under explicit transactions,
verify their complete invariant on every startup, and remain restartable after any
statement. Operational databases remain rollback-journal, `synchronous=FULL`, local
filesystem only, and no WAL. The listed v3 paths remain unavailable to normal runtime
mutation until offline adoption, producer, replay, terminal, recovery, purge, and
complexity verification pass. See
`knowledge/notes/v4-reliability-contracts-decision.md` and
`knowledge/notes/reliability-v3-runtime-adoption-implementation-decision.md` and
`knowledge/notes/durable-capture-producer-activation-decision.md` and
`docs/superpowers/specs/2026-08-05-v4-reliability-repair-design.md`.

## Implemented corpus-generation checkpoint

The current checkpoint implements one complete `corpus-generation/v2` with
`evidence-graph/v2` for one
repository checkout or worktree. `repository_scope` is a closed
`repository-scope/v1` object containing the repository ID, checkout ID, canonical
checkout root, Git common directory, and captured commit. Repository identity is
shared by linked worktrees; checkout identity remains specific to the worktree.
Readers requesting repository-scoped evidence accept only an active or validated
fallback generation with the exact same scope. A scope mismatch returns no
generation rather than reading another checkout's evidence.

Every v2 generation contains `manifest.json`, canonical `source-manifest.json`,
`evidence.sqlite3`, and `search.sqlite3`. Incremental builds also contain canonical
`incremental-manifest.json`, which records source deltas, ownership, dependency and
workspace invalidation metadata, and exact reuse configuration. Optional vectors
remain an all-or-nothing pair. `source-manifest.json` binds the captured source
membership, hashes, collection policy, and collector/extractor identity. The
Evidence Graph and FTS artifacts are both built from that exact immutable
`CorpusSnapshot`; live membership and hashes are recaptured immediately before
publication.

`search.sqlite3` also carries the **ledger of things and events** (approved
2026-09-22): one table, `ledger`, whose rows are posted by the nightly fact-keys
call into `cache/fact-keys/keys.sqlite3` — kind, canonical thing, event, day,
quantity, whether the user said it and dated it, and the pointer to the source
bytes — and copied into the artifact at build time exactly as the keys are. Each
row is posted once under a digest of its fields and pointer; two rows of one thing
within 30 days are one event unless a stated quantity contradicts; a count is made
by code over every row (`scripts/ledger.py: count`, `reconcile`), never by a model
over retrieved chunks, and costs no provider call. The table is sealed by the
artifact's digest, disposable and derived like the rest of the generation; an
artifact built before the table existed carries none and a reader answers "no
ledger", not zero. A thing seen on two or more days opens the recurrence gate: its
entity page under `knowledge/notes/ledger-<kind>-<thing>.md` is created or extended
with dated pointer lines by code, never rewritten by a model. Decision:
`knowledge/notes/ledger-of-things-and-events-decision.md`; research:
`docs/research/2026-09-22-a-ledger-of-things-and-events-posted-once.md`.

Publication is complete or absent. The builder writes and fsyncs every required
artifact, validates canonical manifests, repository scope, artifact hashes, SQLite
integrity, graph evidence spans, FTS content, and the final directory seal, then
registers the candidate and compare-and-swap activates it in the catalog. A partial,
stale, raced, timed-out, or changed candidate is never published as active. The
previous active generation stays readable. The catalog selects one active
generation, can register complete orphans without activating them, and repairs a
corrupt pointer only to a revalidated prior generation in activation history or
parent lineage.

`doctor.run_generation_maintenance()` is the shared bounded, fenced refresh path.
It resolves repository/worktree scope, captures knowledge and approved workspace
code, performs workspace-level extraction, reuses exact parent records when valid,
and returns `current`, `built`, `deferred`, or `error` without mutating knowledge.
Nightly maintenance invokes this same path and treats only `current` or `built` as
success. This checkpoint does not document a native code-index kernel, multi-repo
portfolio generation, temporal/control-plane services, or an operator console as
implemented.

## Implemented Python code navigation

This section records the implemented Python/Pyright slice. The runtime path helpers are implemented,
while the authoritative corpus checkpoint remains
`corpus-generation/v2` with `evidence-graph/v2`. The whole 2026-07-21 Plan A is
superseded: its one-shot consent/SCIP/publication Tasks 6-16 were superseded by the
replacement plan below, and on 2026-09-18 its foundation — the Graph v3 selection
contracts, the sealed-workspace utilities and the `code_capture` manifest section that
nothing in production ever filled — was removed from the code
(`docs/research/2026-09-18-the-superseded-plan-a-seam-leaves-the-code.md`).

The replacement plan implements path derivation, position and URI conversion,
bounded protocol transport, process startup evidence, platform-qualified lifecycle
ownership, repository containment, safe diagnostic redaction, pinned profile
discovery and installation, capability-honest provider requests, document
synchronization, session-manager capacity, the normalized navigation facade,
deterministic rendering, MCP routing, doctor diagnostics, and qualification gates.

The implemented Python/Pyright slice keeps the existing structural Evidence Graph
and adds a Python 3.10-compatible, read-only LSP runtime owned by LLM Wiki. It serves
precise live navigation through modes of the existing 13 task-shaped MCP tools. It
adds no Serena runtime dependency, Rust rewrite, second graph, catalog, active
pointer, runtime root, persistent daemon, semantic result cache, or MCP tool.
Query-time LSP observations are not written into an active generation.

Structural answers read a repository's generation through a process-local reader
cache (`scripts/evidence_reader_cache.py`, 2026-09-10): a generation is validated
once per MCP process and reused while `catalog.sqlite3`, the generation's
`evidence.sqlite3` and the checkout's Git state keep their stat identity. It holds
no state on disk and adds no runtime root. A foreign repository's generation is
refreshed incrementally by `repository_index.py refresh` — spawned detached by the
MCP server once per repository and commit when a structural answer finds the
checkout's commit ahead of the generation's, and by the nightly `refresh-all`
step — under the ownership registry's `doctor` role scoped
`repository:<repository_id>`. It is not a daemon: the process exits when the
refresh does. Answers carry a `freshness` block naming both commits.

The runtime starts a managed language server lazily within the owning MCP process,
exposes only allowlisted read operations, reports readiness and capability
limitations, and falls back to existing structural evidence when unavailable. The
server is chosen by file suffix from the four managed profiles; a suffix no profile
claims falls back to Pyright and degrades to structural evidence. Exact small results
use a deterministic compact renderer; the Context Compiler remains responsible for
broad multi-source synthesis. Installation is a separate explicit operator action
per profile: `scripts/install_pyright.py`, or
`scripts/install_language_server.py --profile <name>`. See
`knowledge/notes/read-only-lsp-navigation-engine-decision.md` and
`docs/superpowers/specs/2026-07-22-read-only-lsp-navigation-design.md`.

The approved managed artifact paths are `cache/code-tools/pyright/1.1.411/`,
`cache/code-tools/typescript-language-server/6.0.0/`,
`cache/code-tools/gopls/v0.23.0/` and `cache/code-tools/rust-analyzer/1.98.1/`.
Live LSP process scratch is bounded under
`run/lsp/<owner-nonce>/`, which also holds the sealed digest-verified copy of a
native server that is launched from it; doctor and deletion eligibility must treat a
live owner or retained failure evidence as protected operational state.

Every startup coordinator enters an eight-entry module registry before its first
owned mutation. Successful startup hands ownership to the instance's existing
normal-exit callback and leaves the registry. A higher-level owner may atomically
adopt `StartupCleanupError`; `PyrightSession` then removes that coordinator from the
bounded registry, retains the error, installs its own normal-exit cleanup, and retries
from `start()` or `close()` under the caller deadline. Unadopted incomplete startups
stay in the module registry. Both paths use the same absolute-deadline cleanup driver.

While lifecycle ownership is live, `run/lsp/<owner-nonce>/lease.json` is a bounded
mutable live lease distinct from immutable create-only `owner.json` and
`failure.json`. It contains only canonical process/nonces, timestamps, schema, and
live-state fields. It is refreshed every 10 seconds and expires after 30 seconds.
Controlled success or terminal failure stops and joins the heartbeat before lease
removal; abrupt death leaves the lease to expire. Updates are atomic, owner-only,
and anchored to the retained owner-directory handle. A Windows replacement retries
only errors 5, 32, and 33 with stop-aware waits bounded by the caller deadline and
the previous lease's monotonic expiry. Evidence and lease publication own at most
one serialized hidden temporary name. On Windows, that name is reserved before the
create call so post-create validation failure remains recoverable; POSIX records it
immediately after atomic creation returns and before validation. Failed temp
deletion keeps the lifecycle in `CLEANUP_PENDING` with its lease and owner, blocking
evidence success, lease removal, scratch deletion, and owner close. The exact
handle-relative name is retried before another publication or terminal finalization.
A successful terminal layout never contains a hidden temp. See
`knowledge/notes/lsp-live-lease-decision.md`.

LSP process containment is platform-qualified rather than one portable sandbox. A
Windows Job Object owns the assigned server tree. On Linux and macOS, a POSIX
process group owns the assigned managed server and its descendants only while they
remain in that group. A hostile descendant can call `setsid()` and escape; containing
that case is unsupported. The POSIX runtime is therefore limited to the qualified
managed servers in trusted repositories and does not use a `/proc` or `ps` ancestry
scan to claim stronger ownership. Optional delegated cgroup v2 containment is a future Linux-only
candidate requiring a separate capability-gated design. See
`knowledge/notes/lsp-process-containment-decision.md`.

Each LSP process generation linearizes expected exits, observed process death, and
one sticky failure-intent selection under a single generation lock. The exit monitor
records normal `wait()` completion before invoking protocol callbacks. Therefore an
unexpected death observed before shutdown remains a failure, an expected shutdown
marked before death remains successful, and duplicate process/protocol callbacks
cannot enqueue multiple generation failures. A second fatal intent handled by the
recovery thread quiesces that thread's tracked role and completes terminal cleanup
without waiting for a caller action. Retained cleanup diagnostics contain at most
one sanitized current record for each fixed cleanup step and never retain raw
exception graphs; successful retries clear the resolved step.

On Windows, a generation retains CPython's direct-process handle until the process
is reaped and its protocol, stderr, and exit-monitor owners are joined. Cleanup
closes that handle before releasing the Job Object. A failed close keeps the
generation, Job, and lease in `CLEANUP_PENDING` for idempotent retry; the retained
`Popen` object continues to expose its cached return code. POSIX process-group
release ordering is unchanged. Windows Job bounds and completion use current
`ActiveProcesses`; lifetime `TotalProcesses` and racing PID-list snapshots are not
compared. PID capture is a best-effort identity aid. A snapshot error is discarded
only after direct-process reap and bounded stable active zero; unknown, over-bound,
or nonzero active state remains fail-closed.

## What lives where

### CODE zone (tracked in git)
- `scripts/` — Python pipeline and host helpers. Central hub:
  `memory_state.py` (path/lock/state), `compile_memory.py` (LLM compile +
  VERIFY-BEFORE-WRITE; its prompt lists every live note by slug and describes
  only the notes related to the batch, ADR 0006; an update of a note it was shown revises
  the note in place, ADR 0012), `flush_memory.py` (3-tier classification; a capture is
  shown what earlier checkpoints of its session wrote, ADR 0012),
  `maybe_compile.py` (PID-locked spawn), `search_memory.py` (entry point; fusion lives in `retrieval.py`),
  `llm_client.py` (5 backends + fake), `integration_adapter.py` (thin host
  lifecycle boundary), `mcp_server.py` (13 task-shaped tools), and `doctor.py`.
- `tests/` — full regression suite. Hermetic via `conftest.py` (pins
  `LLM_WIKI_ROOT` to checkout, redirects `LLM_WIKI_STATE_ROOT` to a temp
  dir, defaults `MEMORY_LLM_PROVIDER=fake`).
- `docs/` — `ARCHITECTURE.md`, `USER-GUIDE.md`, `AGENTS.md` (knowledge
  subsystem brief — subordinate to the root `../AGENTS.md` contract),
  `EXPORTING.md`, `operating-model.md`,
  `STRUCTURE.md` (this file).
- `scripts/queries/` — 12 language-specific Tree-sitter queries for function,
  class/type, call, and import extraction. Grammar packages are optional and
  loaded lazily by `code_graph.py`; `NOTICE.md` records grammar provenance and
  MIT notices.
- `scripts/schemas/` — closed JSON Schemas for transaction, project checkpoint,
  queue task, compile plan/receipt, archive manifest, and claim records.
- `skills/` — 9 SKILL.md files (knowledge-compile, knowledge-lookup,
  knowledge-review, knowledge-qa-file-back, contradict-check,
  crystallize-playbook, bridge-promote-insight, session-memory-compile,
  session-memory-review).
- `rules/` — 3 rule files (wiki-files, raw-files, output-files).
- `integrations/` — thin host wiring: claude-code (settings.json), codex
  (hooks.json) and antigravity (hooks.json, ADR 0010). MCP is the common read/action interface.
  `integrations/obsidian/` holds viewer CSS only (the claims-ledger snippet);
  nothing an agent needs depends on Obsidian (ADR 0003).
- `benchmark/` — retrieval and frozen contradiction corpora/runners, including
  `run_benchmark.py`, `run_retrieval_v2.py`, `retrieval-v2.json`,
  `retrieval-v2.schema.json`, `legacy-60-v1.json`,
  `run_contradiction_benchmark.py`, and `contradiction-v1.json`.
  `run_benchmark.py` defaults to retrieval-v2. Only plain `--legacy-only`
  selects the old gate; conflicting legacy flags fail closed.
  The frozen retrieval-v2 baseline binds to the exact versions of the five
  packages the benchmark loads (`jieba`, `numpy`, `sentence-transformers`,
  `torch`, `transformers`), not to the byte digest of the whole `uv.lock`.
  The recorded `uv_lock_sha256` stays in the report as provenance and must
  remain a well-formed digest, but it is no longer compared to the current
  lock file. See
  `knowledge/notes/baseline-environment-binding-decision.md`.

### KNOWLEDGE zone (gitignored: the repository ships no memory)
- `knowledge/daily/` — append-only `YYYY-MM-DD.md`. Private (gitignored);
  no daily log is published.
- `knowledge/daily/receipts/` — authoritative immutable Markdown compile receipts.
  Current v2 is keyed by source digest. The proposed v3 target above adds logical
  path identity and commits one source receipt with compile output; v2 then remains
  historical evidence only.
- `knowledge/notes/` — durable OKF pages, flat `<slug>.md`. All gitignored:
  the repository ships no memory (2026-09-10). The decision pages named in
  this document are the owner's private record; the contracts are stated here.
  A note the compile creates from a registered repository's work carries
  `project:` (after `type:` and `title:`), resolved from the cited daily entries
  through the current project map, never chosen by the model; updates leave the
  frontmatter as it is (`scripts/note_project.py`, ADR 0002).
- `knowledge/projects/<project>/<repository>/` — the work state of one registered
  repository: append-only `journal.md` (sealed `journal.NNNNNN-NNNNNN.md` segments
  beside it), the generated `state.md` (frontmatter `project:` and `repository:`),
  and `bootstrap.md` on first sight. Template tracked; real projects gitignored
  (`scripts/work_state.py`, ADR 0002).
  A repository is named by its main checkout: a working directory resolves
  upward to its git root, and a worktree's `.git` pointer file is followed to the
  checkout that owns it, so subfolders and worktrees share one folder. The walk
  never reaches the vault, the home directory, or an ancestor of either
  (`scripts/repository_identity.py`). `<repository>` is the main checkout's folder
  name; a second repository of the same project with that name gets the folder
  name plus its parent, then the git `owner-repo`, then the grandparent, then a
  path hash. Collisions are resolved within the project only.
  A directory whose repository the project map does not list gets no journal, no
  state and no folder; its capture into daily logs and session records, and the
  compile, are unchanged.
  A journal is named by the key its events carry, read back from its first event,
  so a folder that moves keeps its journal and sequence. A repository with no
  journal yet takes `<repository>-<8 hex of its main checkout>`, suffixed `-2`,
  `-3` … when an earlier journal under that key was deleted.
  `knowledge/projects/<project>/index.md` is the generated project page, and
  `knowledge/projects/general/index.md` the General page (`scripts/project_pages.py`,
  ADR 0002, ADR 0003). A project page lists the project's live notes (frontmatter
  `project:` naming it; superseded, archived, deprecated and rejected notes and
  anything under an `archive/` folder are left out) grouped by type — decisions,
  patterns, debugging, concepts, Q&A, then any other type — each as
  `- [[slug]] — <one-sentence summary>`, sorted by title; a Modules section with
  the notes' `tags:` and how many notes use each; and a Work state section per
  repository with its folder, main checkout, a link to its `state.md`, the branch
  of its newest checkpoint, its current task and its open blockers. The General
  page lists, the same way, every live note whose `project:` is absent or names no
  registered project (a removed project's notes land there). Both pages carry
  frontmatter `type: project-context` and `generated: true`, and are rendered
  deterministically. They are regenerated, and written only when their bytes
  change, in the same transaction as the index rebuild after a compile
  (`scripts/rebuild_memory_index.py`), in every `manage_project` transaction, and
  by the nightly step `pages`, which runs the index rebuild. A stale page is
  deleted only while it still says `generated: true`. In a compile, a page whose
  work-state lines the model-output guard would refuse is written with links
  only. The pages are private (under the `knowledge/projects/*` denial), never
  named by the tracked `knowledge/index.md`, and derived: `index.md` is an
  editorial name, so lint, the retrieval corpus and the claim tree skip them.
  `context.md` is written on request, for a registered project only, by
  `uv run python scripts/build_context.py <project> --write` into
  `knowledge/projects/<project>/`; see
  `docs/research/2026-09-18-the-project-context-page-gets-its-command-back.md`.
  A folder written before this layout (`knowledge/projects/<slug>/journal.md`) is
  read by nothing. The one-off `scripts/migrate_projects.py` moves the journals of
  real repositories under their project from owner-approved proposals
  (`knowledge/projects/project-map.proposed.md`, `note-projects.proposed.md`, removed
  on apply, each applied only once its frontmatter says `approved: true`) and
  deletes the other folders, in one undoable transaction. Any unregistered folder
  there holding a file counts as old, including one holding only a `context.md` or a
  `.blackboard/`; its Markdown and blackboard streams are deleted unless a live
  blackboard claim holds them, and anything else is kept and reported.
- Daily-log entries name the registered work they came from: a prompt or tool
  breadcrumb carries `<project>/<repository>` in its tag (`-` for unregistered
  work), and a session-end entry or capture block carries ``- Project: `<project>` ``
  and ``- Repository: `<main checkout>` `` lines (neither for unregistered work).
- `knowledge/projects/project-map.md` — the project map (ADR 0002): the projects
  the owner registered and the repositories each is made of. Private: it falls
  under the `knowledge/projects/*` denial in `.gitignore`, and nothing is added to
  the allowlist. Frontmatter `type: project-context`, then one `## <project>`
  heading per project, each followed by `- <main checkout path>` bullets. A
  project name is the owner's words as a folder-safe slug; `general` is reserved
  for notes without a project. The parser (`scripts/project_map.py`) tolerates
  hand edits in Obsidian: prose, blank lines, other headings, backticks, either
  slash, trailing slashes, and case on Windows. The `manage_project` MCP tool
  edits it with line edits through the Markdown transaction API (create, attach,
  detach, rename, remove, list); attaching a repository that belongs to another
  project moves it. Every edit keeps the work-state folders in step in the same
  transaction as the map: attaching a repository to another project moves its
  folder, renaming a project moves the project's folder, and detaching a
  repository or removing a project deletes its work-state folder. The same
  transaction regenerates the project pages. A rename also rewrites `project:`
  on every note that names the old name (a frontmatter-only edit, the rest byte
  for byte, preconditioned on each note's hash), so the renamed project's page
  lists them; a note whose frontmatter does not read back with only that value
  changed is left and reported. A removal leaves notes untouched, so they are
  listed on the General page. The transaction can be undone for two days (doctor
  `transaction-undo`); the directories it emptied stay until then, because the
  undo puts the files back into them, and the next edit after the window removes
  them. Doctor's `projects` check reports duplicate projects, a
  repository in two projects, paths that do not exist or are not a main checkout,
  and reserved or unusable names. Lookups ask `ProjectMap.project_of(<main
  checkout>)`; the session-start count of active projects is the map's.
- `knowledge/daily/archive/YYYY-MM/bag-<timestamp>-<id>/` — private immutable,
  uncompressed BagIt-style daily-log bags and
  a derived archive index. Archive means move, never delete; evidence resolves by
  logical ID, source hash, and byte span.
- `knowledge/raw/` — immutable sources. Gitignored (personal). One subtree is
  writable by the runtime: `knowledge/raw/sessions/<date>/<session>.md`, the
  session records of the 2026-08-23 retention decision. It is the only part of
  `raw/` inside the Markdown transaction's allowed roots.
- `knowledge/inbox/` — unprocessed staging. Gitignored.
- `knowledge/feedback/` — correction candidates (JSON). Gitignored.

### RUNTIME zone (always gitignored, inside vault)
- Complete corpus generation is implemented by `generation_catalog.py`,
  `corpus_snapshot.py`, `evidence_graph_builder.py`, `evidence_graph.py`,
  `search_memory.py`, `code_extractor.py`, and `repository_scope.py`. The bounded
  rollback-journal catalog provides repository-scoped active selection, CAS
  activation, validated fallback, orphan recovery, and deadlines. Corpus snapshots
  bind immutable captured bytes to source hashes; Evidence Graph v2 and FTS are
  required artifacts built from the exact same snapshot. Incremental reuse never
  changes the requirement to publish a complete generation. POSIX collection is
  descriptor-authoritative; Windows reparse and identity checks are best effort.
  This adds no daemon or automatic legacy-cache removal.
- `cache/` — `evidence-graph/` (the generations: FTS5, vectors, graph),
  `code_tools.json` (fresh code-tool detection and active semantic capabilities).
  `cache/code-tools/<profile>/<version>/` are the managed language-server artifact
  roots (`pyright/1.1.411`, `typescript-language-server/6.0.0`, `gopls/v0.23.0`,
  `rust-analyzer/1.98.1`); `scripts/install_pyright.py` and
  `scripts/install_language_server.py` are the only supported download/publish paths
  and `scripts/lsp_paths.py` derives them without directory creation.
  v4.0: `models/` (ML model cache),
  `cache/compile/` (validated compile-plan action cache), and `cache/claims.sqlite3`
  (derived claim index).
- `cache/code-hints/<checkout-hash>.sqlite3` — issue #24 C1: the classes,
  functions and methods of one foreign checkout's newest generation, with
  qualified name, first location and resolved in/out degree, exported once by
  each index build and read by the `Grep`/`Glob`/`SubagentStart` hook adapter
  (`scripts/graph_hint.py`) in one indexed query. Disposable and derived: a
  missing or foreign file answers nothing, `refresh` re-exports it, and
  `repository_index.py retire` removes the file of a checkout that has no
  generation left. It is not a generation member and not a second catalog.
  Research: `docs/research/2026-09-11-the-graph-meets-the-agent-where-it-searches.md`.
- `cache/evidence-graph/` — disposable derived graph, FTS, vector, tier, and
  telemetry generation state, built over `knowledge/` only (the checkout's own
  code and docs are not memory; repositories have their own generations).
  The implemented v2 layout is:

```text
cache/evidence-graph/catalog.sqlite3
cache/evidence-graph/telemetry.sqlite3
cache/evidence-graph/generations/<generation-id>/
├── manifest.json
├── source-manifest.json
├── incremental-manifest.json    optional; present for incremental builds
├── evidence.sqlite3
├── search.sqlite3                the FTS chunks with their keys, and the `ledger` table
├── vectors.npy
└── vectors.json
```

  `catalog.sqlite3` contains generation metadata and selects one active generation.
  Repository-scoped readers validate its `repository_scope` before using that
  generation or any prior-generation fallback.
  `telemetry.sqlite3` is private, disposable cross-generation retrieval telemetry.
  It is not authoritative and contains query hashes rather than raw query or response
  content. Ingestion enforces a transactional row ceiling. Explicit bounded promotion
  records a per-page sequence watermark in the same recoverable Markdown mutation as
  access counters, making retries idempotent. Telemetry sits beside the catalog and
  generations, never under `run/`.
  A v2 generation is immutable after activation and always contains the source
  manifest, Evidence Graph, and FTS snapshot. The incremental manifest is optional;
  it describes reuse but never permits partial publication. The vector pair is
  optional and must
  be absent, complete, or explicitly stale; partial vectors are never silently
  used. `cache/evidence-graph/` can be deleted and regenerated from authoritative
  Markdown, Git, and project journals. No generation database belongs under `run/`;
  `run/` remains operational state only.
- Activation is validate-register-then-CAS: canonical manifests, exact
  `repository_scope`, source membership, artifact hashes, SQLite integrity, graph
  evidence spans, FTS contents, and the final directory seal validate before a short
  catalog transaction changes the active pointer. The live corpus is recaptured
  before publication. A failed, deferred, or partial build cannot replace the prior
  active generation. Recovery may register complete orphan generations without
  activating them. A corrupt active generation is replaced only by a revalidated
  same-scope prior generation from activation history/parent lineage.
- The legacy FTS5 index (`cache/index.sqlite`, `cache/.paths-manifest`) and the legacy
  vector cache (`cache/vectors.npy`, `cache/vectors_meta.json`) were retired on 2026-09-23:
  the generation is the only index. A search with no active generation reads Markdown
  directly, bounded by its deadline, and every such hit says `no_active_generation`; the
  installer's sync builds the first generation (`doctor --rebuild-generation` on
  demand), and the nightly refreshes it. Those files are read by nothing and may be deleted; nothing deletes them
  automatically. LanceDB was retired on 2026-09-07: its table was never built on
  the installed vault, its path was reachable only from the deadline-less legacy
  search, and its index was keyed to a different embedder than the product's — see
  `knowledge/notes/retire-lancedb-decision.md`.

### Evidence-cache migration and rollback

There is no automatic legacy-cache deletion and no supported end-user migration CLI
yet. Generation refresh is integrated with `doctor.run_generation_maintenance()`
and nightly maintenance. Migration therefore preserves both layouts:

1. Keep authoritative `knowledge/`, Git history, and project journals unchanged.
2. Keep all four legacy cache paths while a candidate generation is built and
   validated.
3. Switch readers only through catalog CAS activation.
4. Verify returned generation/fallback fields before treating migration as complete.
5. Retain legacy caches until installed-vault evidence authorizes their removal.

For safe rollback, stop active commands and remove only the derived
`cache/evidence-graph/` tree, or reactivate a previously validated generation through
the catalog API. Do not delete `knowledge/`, project journals, Git data, or `run/`.
With legacy caches retained, readers fall back to legacy FTS/vector/Lance paths;
graph-dependent code tools use bounded live extraction and label it incomplete.
- `logs/` — `lint-YYYY-MM-DD.md`, `compile-last.log`, `session-start-last.txt`,
  `capture-failures.jsonl` (bounded trail of lost prompt/post-tool captures),
  and `logs/maintenance/` (owner-only `*.out.log` / `*.err.log` artifacts holding
  the full output of each nightly and weekly step). Both are disposable and
  bounded: the trail by size, the artifacts by age, count, and total size.
- `run/` — `state.json`, `compile.pid`, `run/markdown-transactions.sqlite3`,
  `run/transactions/`, `run/queue.sqlite3`, `run/queue-results/`, receipts, and
  locks. The proposed target adds `run/capture-intents/`, two active `*-v3.sqlite3`
  files, retained `*-v2-retired.sqlite3` upgrade evidence, legacy-path JSON
  tombstones, migration/adoption evidence, and explicit compatibility treatment for
  `maintenance.lock`. `run/lsp/<owner-nonce>/`
  holds bounded live process scratch created by the
  owning LSP lifecycle. Its `lease.json` is a bounded mutable live
  lease with a 10 seconds heartbeat and 30 seconds expiry, separate from immutable
  `owner.json` and `failure.json`. Existing `run/queue/*.json` is refused and
  named, never imported (2026-09-23). The approved audit-closure target adds `run/install/` for
  manifest-owned install, rollback, scheduler, and external-preimage state.
  `run/mcp-http/token` is the shared MCP server's bearer token (ADR 0008); the
  server writes its output to `logs/mcp-http.log` when it has no console.
- `cache/cognee/` — retired disposable legacy cache. It has no supported reader and
  is never removed automatically.

**Runtime deletion contract.** `cache/` and `logs/` are regenerated on demand.
The current `run/` contains recoverable but operationally significant transactions
and queued work. Delete it only after `doctor` reports no nonterminal, conflicted, or
quarantined transaction, no transaction inside the 2-day undo window, and no
retained queue task or result, and no live project lease, writer, queue worker, or
maintenance or LSP owner, and no retained LSP failure evidence. Deleting eligible
committed artifacts loses undo history.
Installers and repair commands never remove it silently. A refused attempt the owner
acknowledged (`doctor.py --acknowledge-refused`, recorded in
`run/acknowledged-refusals.json`, ADR 0007) stops being a health error but is still
quarantined, so it still blocks deletion.

The proposed Reliability v3 target additionally treats every unresolved capture
intent, compiler, compatibility marker, retired database, missing or mismatched
tombstone/migration/adoption evidence, and expired owner without positive death proof
as a blocker. A complete validated
tombstone/adoption set does not independently block otherwise eligible whole-`run/`
deletion. Validated capture terminal records survive ordinary purge but cease to be
independent blockers after 30 days; deleting the whole eligible runtime deliberately
forfeits their replay suppression. Proposed Doctor acquires an admission gate while
checking but reports only a quiescent snapshot; it does not authorize a later
concurrent deletion. Deletion remains an offline operator action.

## Forbidden at vault root

These directories MUST NOT exist at the vault root (three-zone violation):

| Path | Reason |
|------|--------|
| `wiki/` | Legacy pre-three-zone. Consolidated into `knowledge/notes/`. |
| `memory/` | Legacy pre-three-zone. Consolidated into `knowledge/`. |
| `outputs/` | Legacy. No outputs zone in three-zone layout. |
| `state/` | Legacy runtime name. Use `run/` inside the vault. |
| `LLM-wiki-state/` | Legacy sibling layout. Runtime now lives inside the vault. |

The `tests/test_structure.py::test_forbidden_root_dirs_absent` test catches
any of these appearing.

## Changing this structure

1. **Describe the proposed change** in plain language (what, why, impact).
2. **Get explicit user sign-off.**
3. **Update this file** (`docs/STRUCTURE.md`) to reflect the new canonical
   layout.
4. **Update `tests/test_structure.py`** to enforce the new invariants.
5. **Update `AGENTS.md` + `CLAUDE.md`** (keep byte-identical).
6. **Update all scripts/docs that reference the changed paths.**
7. **Run `uv run pytest -q` + `uv run ruff check scripts/ tests/`** — must
   be green.

Never skip steps 1-2. Architectural improvisation is the root cause of the
most expensive bugs in this project's history.
