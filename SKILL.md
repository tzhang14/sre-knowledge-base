---
name: sre-knowledge-base
description: >
  Builds, updates, and queries a persistent SRE knowledge wiki (ai-docs) from engineering repos.
  Use whenever the user wants to document, sync, or search their infrastructure knowledge base —
  even without the words "wiki" or "ai-docs".
  Trigger phrases: "analyze my repos", "document this repo", "update ai-docs", "build a wiki",
  "update the knowledge base", "lint ai-docs", "ingest closed PRs", "ask wiki", "query ai-docs"
  Do NOT trigger for: general SRE concept questions, one-off searches, or tasks unrelated to ai-docs.
---

# SRE Knowledge Base Skill


> **Knowledge Graph** — The authoritative relational map of entities and their documentation. Managed in `ai-docs/knowledge-graph.json`. Use this instead of `references/change-map.md` for mapping changes to files.
> **README Mermaid** — After **any** create/update to `knowledge-graph.json` (ingest, incremental, or lint that touches the graph), run the skill script with your wiki path: `python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py --wiki-root <path-to-ai-docs> --update-readme` (default `--wiki-root` is `~/github/ai-docs`). This regenerates the Mermaid diagram inside `README.md` between `<!-- kg-mermaid-start -->` and `<!-- kg-mermaid-end -->`. Do not hand-edit that region.
> **Commands**: All shell and `gh` CLI commands are in `references/commands.md`. Read it before running anything.
> **Templates**: All file and frontmatter templates are in `references/templates.md`.

> **STRICTLY PROHIBITED**: `gh pr merge/close/edit`, `gh repo edit/create/delete`, writes action outside of `ai-docs/` etc are PROHIBITED with no exceptions.
> **PR reviews require explicit approval**: `gh pr review` - state intended actions, ask for permission, and wait for "confirm".
> **Read-only operations (no approval needed)**: `gh pr view/diff/list/checks`, `gh auth status`, reading files, and grepping are allowed without approval.

---

## What NOT to Do

- Don't write or modify any files outside of `ai-docs/` — only read for evidence
- Don't merge, close, edit any Pull Requests
- Don't create, edit, delete any GitHub repositories — only read data for evidence
- Don't scan or ingest `ai-docs/` or `ai-docs-chn/` — circular references
- Don't document infrastructure as active from config alone — verify via ArgoCD, CI/CD
- Don't invent names or configs not visible in sources
- Don't rewrite whole sections for a single fact change — patch only what changed
- Don't remove `⚠️ Assumption` without direct evidence
- Don't propagate pre-existing errors — flag with `⚠️ Note: possible inaccuracy`
- Don't translate file paths, repo names, service names, or identifiers
- Don't expand `repos/` or `topics/` for PRs classified **`log_only`** — record them in `log.md` only (unless the user explicitly overrides: "document all PRs in the wiki this run")

---

## Operation Router

| Operation | When to use | Go to |
|---|---|---|
| **Ingest — new repo** | Repo not yet in ai-docs | [Ingest Workflow](#ingest-workflow) |
| **Incremental update** | Repo already ingested; "update", "sync", "reflect changes" | [Incremental Update Workflow](#incremental-update-workflow) |
| **Query** | Question about repos or infrastructure | [Query Workflow](#query-workflow) |
| **Lint** | "lint ai-docs" or after 5+ ingests | [Lint](#lint) |

> **Why PRs over git diff?** Merged PRs are the authoritative record of what actually landed in production.

---

## Core Rules

**Evidence:** Point to exact file/line for every fact. Markers: `✅ Confirmed` / `⚠️ Assumption` / `❌ Dead code`.
No "probably/likely/may be" without `⚠️ Assumption`. Verify active infra via ArgoCD, kubeconfig, CI/CD apply steps — not config alone.

**Knowledge ownership:** Specific values (versions, replica counts, secret paths, thresholds) live in `repos/<repo>/` only. `topics/` cites, never copies. Update flows `repos/` → `topics/`, never reverse. See `references/templates.md` → "Canonical Location Table".

**Durable knowledge vs batch log (incremental / pr-sync only):** Do not patch `repos/` or `topics/` for PRs classified **`log_only`** (see **Step 3b** under Incremental Update). Those deltas are recorded as **one table row per PR** in `log.md` only. On a later **significant** PR or during **Lint**, consolidate into `repos/<repo>/` if the fact is still missing. This does not apply to **Ingest** (full write) or ad-hoc **update** sessions where the user asked to refresh wiki content.

**Timestamps — always full ISO 8601 UTC: `YYYY-MM-DDTHH:MM:SSZ`:**
- `generated:` — set once at file creation, never changed
- `updated:` — MAX `mergedAt` of PRs touching this file (pr-sync/update), or session-end UTC (ingest/lint)
- `log.md` headers — MAX `mergedAt` for pr-sync/update entries; session-end UTC for ingest/lint
- `sync-state.md` `last_sync` — MAX `mergedAt` across all PRs ingested in the batch

---

## Output Structure

```
ai-docs/
├── README.md            ← includes Mermaid generated from knowledge-graph.json
├── knowledge-graph.json ← V2 graph; schema: skill references/templates.md
├── index.md             ← LLM navigation catalog
├── log.md               ← activity log, newest entry at top (prepend-only)
├── sync-state.md        ← authoritative sync timestamps per repo (parent writes only)
├── gap-report.md
├── repos/<repo>/        ← knowledge-skill.md, overview.md, [topic].md, gaps.md
└── topics/<topic>/      ← knowledge-skill.md, patterns.md, reference.md, gaps.md
    (topics: infrastructure/ cicd/ alerting/ runbooks/ onboarding/ services)
```

**`sync-state.md`** — written only by the parent agent, never by subagents:
```markdown
# Sync State
| repo | last_sync | latest_pr_ingested |
|------|-----------|--------------------|
| <orgnization>/platform | 2025-04-18T14:23:00Z | #142 |
| <orgnization>/actions  | 2025-04-17T09:10:00Z | #88  |
```
No row = never synced (first ingest uses `--limit 50`).

**`log.md` entry headers** — always prepend; newest at top:
```markdown
## [2025-04-18T14:23:00Z] pr-sync | <org/repo>    ← MAX mergedAt of ingested PRs
## [2025-04-18T10:00:00Z] ingest | <repo-name>     ← session-end UTC
## [2025-04-17T09:10:00Z] update | <org/repo>      ← MAX mergedAt if known, else session-end UTC
## [2025-04-16T08:00:00Z] lint                     ← session-end UTC
```

**`pr-sync` body (compact)** — one row per PR for the repo; do **not** list every changed source path. Optional one-line `Wiki:` only if `repos/` or `topics/` were edited:
```markdown
## [2025-04-18T14:23:00Z] pr-sync | <org/repo>
| PR | Merged (UTC) | Summary |
|----|--------------|---------|
| #101 | 2025-04-17T10:00:00Z | service-x: CPU 2→4, mem 4Gi→8Gi (resources only) |
| #102 | 2025-04-18T14:23:00Z | Added IAM role Z for namespace N (new pattern — see wiki) |
Wiki: repos/foo/infrastructure.md (IAM note), topics/infrastructure/patterns.md (cite)
```
If the entire batch is `log_only`, omit the `Wiki:` line or use `Wiki: (none)`.

**Gap labels:** 🔴 Critical · 🟡 Important · 🟢 Nice to have. See `references/templates.md`.

---

## Ingest Workflow

Use for: new repo, or re-ingesting after major changes.
**If repo was previously ingested**, use [Incremental Update Workflow](#incremental-update-workflow) instead.

### Step 1 — Discover and Inventory
Run `find` from `references/commands.md` → "Step 1 — Discover and Inventory". Skip `ai-docs/`.
Classify with `references/file-classification.md`. Large repos (>500 files): prioritize `terraform/`, `.github/workflows/`, `helm/`, `runbooks/`, `docs/`.

### Step 2 — Deep Analysis
Categories: Infrastructure (Terraform, Helm, K8s, Docker) · CI/CD (GH Actions, Jenkinsfile) · Alerting (Prometheus, Grafana, PagerDuty) · Runbooks · Onboarding.
Reading order: READMEs → top-level docs → infra → CI/CD → alerting/runbooks.

### Step 3 — Write Documentation & Graph Extraction
See `references/templates.md` for all file structures, frontmatter, and the Canonical Location Table.
Paths: `ai-docs/repos/<repo>/` and `ai-docs/topics/<topic>/`.
Get UTC timestamp: `references/commands.md` → "Step 3 — Get UTC timestamp for frontmatter".

**Graph Extraction (V2)**:
Identify all core entities (clusters, services, modules) and their relationships (e.g., `service` $\xrightarrow{deployed\_on}$ `cluster`).
Populate `ai-docs/knowledge-graph.json` following the schema in `references/templates.md`. Ensure every new repo page is linked to at least one node.
Set `last_updated` in the JSON to session-end UTC (or MAX evidence time if known).

**Regenerate README Mermaid (required after graph write)**:
```bash
python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py --wiki-root <path-to-ai-docs> --update-readme
```
If `README.md` has no markers yet, add a `### Knowledge graph` section with `<!-- kg-mermaid-start -->` … `<!-- kg-mermaid-end -->` (see existing ai-docs README) before running. Note `log.md` if README changed.

### Step 4 — Write Gap Report and Index
See `references/templates.md` → "gap-report.md" and "index.md". Gap format: `> 🔴 Gap: **[title]** / [why it matters] / Suggested fix: [action]`. See `references/gap-examples.md` for examples.

### Step 5 — Write Log Entry
Get session-end UTC: `date -u +"%Y-%m-%dT%H:%M:%SZ"`. Prepend to `log.md`:
```markdown
## [<session-end ISO8601 UTC>] ingest | <repo-name>
- Repos: [list] | Files read: N | New gaps: N 🔴 N 🟡 N 🟢
- Files written: [list]
- Notes: [key findings or decisions]
```

### Step 6 — Verify
- ☐ Every claim has evidence or `⚠️ Assumption`; no dead infra documented as active
- ☐ Entity names consistent; every new file in `index.md`; all gaps in `gap-report.md`
- ☐ `knowledge-graph.json` updated; **README Mermaid** regenerated via `references/render_knowledge_graph_mermaid.py --wiki-root <ai-docs> --update-readme`
- ☐ `log.md` prepended; `updated:` and `generated:` set (ISO8601 UTC)
- ☐ No specific values in `topics/` or `knowledge-skill.md` without source citation

---

## Incremental Update Workflow

Use when: "update docs", "sync", "pull merged PRs", or repo slug provided. Spawn one subagent per repo concurrently.

> **Prerequisite**: `gh auth status`. Unavailable → tell user.
> **GHE**: prefix every `gh` command with `GH_HOST=github.com`.

### Step 1 — Read sync timestamps (parent, before spawning)

Read `ai-docs/sync-state.md` — the single authoritative source. See `references/commands.md` → "Step 1 — Read last sync timestamp from sync-state.md".
- Row exists → pass `last_sync` (ISO8601 UTC) to subagent as hard lower bound.
- Row missing → pass `last_sync: none`; subagent fetches with `--limit 50`.

### Step 2 — Spawn subagents (all in parallel)

Each prompt must be self-contained.

**Subagent prompt template:**
```
You are collecting merged PRs for the <repo-name> repository.

Repo slug: <org/repo>
GHE hostname: github.com  (prefix every gh command with GH_HOST=github.com)
Last sync: <ISO8601 UTC from sync-state.md, or "none">  (if "none", fetch with --limit 50)

IMPORTANT — single-line --json rule: always pass --json fields as one comma-separated string
on a single line. Never split with \ continuation. See references/commands.md.

Follow Sync from Closed PRs Workflow (Phases 1–3 only):

Phase 1 — Fetch merged PRs since last_sync (Sync from Closed PRs Workflow step 2 command). Skip: Dependabot/Renovate,
  docs-only PRs, chore:/docs:/test: titles. If 0 PRs after filtering: report "no new PRs".
  Deduplication: after fetching, discard any PR where mergedAt (full ISO8601) ≤ last_sync —
  the date-only GitHub filter may re-fetch PRs from the same calendar day as last_sync.

Phase 2 — Get diffs for each surviving PR (Sync from Closed PRs Workflow step 3 commands).

Phase 3 — Report back as a list to parent using this exact format:
  - PR: #N (title)
    REPO: <org/repo>
    MERGED_AT:: <ISO8601 UTC e.g. 2025-04-18T14:23:00Z>
    GIT_DIFF: See `references/commands.md` → "Step 3 — Get diff for a single PR".

```
### Step 3 — Collect results (parent)
Wait for all subagents to complete.
Sort all reported PRs by `MERGED_AT` in ascending order (oldest first).
Pass the list to Step 3b, then Step 4.

### Step 3b — Classify each PR: `wiki` | `log_only` | `mixed`

Assign **one** class per PR before editing wiki files.

| Class | When | Actions |
|-------|------|--------|
| `wiki` | New entity (service, app, Argo child, role/RBAC/ACL pattern, env), security or network semantics change, new integration, new alert/monitor *meaning*, runbook-relevant behavior, breaking migration, architecture-level rename | Run **Phase 1, Phase 2, Phase 3a, Phase 3b** below → edit `repos/` and/or `topics/`, set `updated:` on touched files; `gap-report.md` / `index.md` as needed. |
| `log_only` | Resource-only tuning (CPU/memory/requests/limits/replicas) without a new pattern, version/dependency churn without behavior change, user roster lines, comment/formatting, YAML reorder, single-field env tweak | **No** `repos/` or `topics/` edits. **No** `updated:` on wiki files for this PR. One table row in `log.md` (the **pr-sync** block in **Phase 4**). |
| `mixed` | e.g. new child service **and** a resource nudge | Document the **new** knowledge in the wiki; optional one log row for the trivial part, or one sentence in the wiki if it fits. |

**Heuristic:** default to `log_only` when the diff only changes **numbers** or **sizes** on **known** components. Default to `wiki` when a **new name** appears (service, role, group, app, topic, path) or when RBAC/IAM/data-path semantics change.

**Override:** If the user says to document the full batch in the wiki, treat all PRs as `wiki` for that run.

### Step 4 — Update ai-docs

For each PR in **ascending** `MERGED_AT` order (oldest first):

1. **If `log_only`:** skip Phase 1–2 and Phase 3a–3b; the PR is represented only in the `log.md` table (append row in the **pr-sync** block, **Phase 4**).
2. **If `wiki` or `mixed`:** run Phase 1, Phase 2, Phase 3a, Phase 3b.

#### Phase 1 — Map to ai-docs Files (Graph Traversal)
For each **wiki**/**mixed** PR, identify the changed entities.
1. Query `ai-docs/knowledge-graph.json` for the entity node.
2. Traverse edges to find all impacted downstream nodes and their linked documentation files.
3. If an entity is unmapped, fallback to `index.md` for pages with matching `repo:` frontmatter.
**Drift reverse-scan (mandatory before writing):** Use the grep command in `references/commands.md` → "Phase 1 — Drift reverse-scan (mandatory before writing)" for every specific value being changed.

#### Phase 2 — Semantic Fact Extraction
Parse the diff of structured files (YAML, HCL, JSON) to identify the **Semantic Delta**.
- Use the `compare_values` logic in `references/commands.md` → "Semantic Analysis — Fact Comparison".
- Identify the *nature* of the change (e.g., `scaling_up`, `security_tightening`, `dependency_update`).
- **Topics:** Update `topics/` **only** if this PR is `wiki`/`mixed` **and** the change is a **new pattern**, capacity boundary, or cross-repo convention — **not** for routine per-PR resource tweaks classified as `log_only`.

#### Phase 3a — Collect Evidence
Per affected file: read current ai-docs file → read changed source file → map `[current claim] → [new evidence] → [action: update / remove / mark assumption]`.

#### Phase 3b — Apply Updates
Capture: PR title/number as `(source: PR #N — title)`, PR body for context, `mergedAt` → set as `updated:` (ISO8601 UTC) on **touched wiki** files.
Edit only what changed. Update `updated:` (ISO8601 UTC) — never change `generated:`. Update `gap-report.md` and `index.md` as needed.

#### Phase 4 — Update Log (`pr-sync` entry)
Prepend **one** `## [MAX mergedAt] pr-sync | <org/repo>` block per repo batch. Include:
- A **table**: one row per **ingested** PR (including `log_only` and `wiki`), columns `PR | Merged (UTC) | Summary` (Summary = one short line, about 120 characters max).
- **`Wiki:`** one line listing wiki files touched, or `Wiki: (none)` if the whole batch was `log_only`.
- `Gaps added/resolved:` only if applicable (one line).

Insert a blank line between table, wiki, and gaps to improve readability and make the layout clear.
Do **not** list full source file paths or duplicate long PR titles. See [Output Structure](#output-structure) → `pr-sync` body and `references/commands.md` → "Log — Prepend entry (pr-sync)".

### Step 5 — update sync-state
**All** PRs processed in the batch (including `log_only`) advance the cursor. For each repo with ≥1 PR ingested, set `last_sync` = **MAX** `mergedAt` (ISO8601 UTC) over **all** those PRs. `latest_pr_ingested` = number of the PR with that max time (or highest # if tie). See `references/commands.md` → "sync-state.md — Update row".

### Step 5b — Knowledge graph + README Mermaid (when graph changes)
If this session **created or modified** `ai-docs/knowledge-graph.json` (new nodes/edges for wiki-classified changes, or manual graph maintenance):
1. Set `knowledge-graph.json` `last_updated` to **MAX** `mergedAt` of PRs that drove graph edits, or session-end UTC.
2. Run: `python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py --wiki-root <path-to-ai-docs> --update-readme`
3. Prepend a one-line note to `log.md` if README changed (optional if already covered in pr-sync entry).

If the batch was **entirely** `log_only` and **no** `knowledge-graph.json` edit was made, skip this step.

### Step 6 - Verify
- ☐ For `log_only` PRs: no stray `updated:` on untouched wiki files
- ☐ Every **wiki** claim has evidence or `⚠️ Assumption`; no dead infra documented as active
- ☐ Entity names consistent; every **new** file in `index.md`; all gaps in `gap-report.md`
- ☐ `log.md` prepended with **compact** pr-sync table; `ingest`/`lint` entries may stay verbose
- ☐ If `knowledge-graph.json` was updated: **README Mermaid** refreshed (skill `references/render_knowledge_graph_mermaid.py` with `--wiki-root` + `--update-readme`)
- ☐ No specific values in `topics/` or `knowledge-skill.md` without source citation (applies to wiki edits only)

---

## Query Workflow

> Guard: if `ai-docs/` directory does not exist at all, tell user to run Ingest first.
> Guard: if `index.md` missing, tell user to run Ingest first.

1. Read `index.md` → identify 1–3 most relevant pages → read in full
2. Synthesize answer with inline citations: `(see repos/platform/cicd.md)`
3. If synthesis produces something genuinely reusable → write new page, add to `index.md`, note in `log.md`
4. Do not create pages for one-off lookups

---

## Lint

Trigger: `"lint ai-docs"` or after 5+ ingests.

Check: contradictions · stale `✅ Confirmed` claims · orphan pages · missing pages for widely-mentioned concepts · missing cross-references · resolvable gaps · **drift** (specific values duplicated across `repos/` and `topics/`/`knowledge-skill.md` — see `references/commands.md` → "Lint").
Fix where evidence allows; add `⚠️ Note: possible inaccuracy` otherwise.

**Knowledge graph + README (lint)**:
- If `knowledge-graph.json` exists, ensure it is consistent with `index.md` / `repos/` (add or fix nodes/edges where evidence allows).
- Run `python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py --wiki-root <path-to-ai-docs> --update-readme` so `README.md` Mermaid matches the current JSON (regenerates the marked block; no-op if already identical). If the script is missing, note a gap instead of hand-editing Mermaid.

Get session-end UTC: `date -u +"%Y-%m-%dT%H:%M:%SZ"`. Prepend to `log.md`:
```markdown
## [<session-end ISO8601 UTC>] lint
- Checked: N pages | Fixed: [list] | Flagged: [list]
- Drift findings: [entity] found in [files] — [fixed/flagged]
```

---

## Final Output Summary

1. **Wiki files written/modified** — each file + one-line description (`none` if batch was all `log_only`)
2. **Log-only PRs** — count + list PR numbers; confirm each has one table row in `log.md`
3. **Evidence** — source file per major **wiki** fact
4. **Assumptions** — all new `⚠️ Assumption` items this session
5. **Gaps** — new/resolved entries with 🔴🟡🟢 label
6. **Skipped** — what couldn't be documented and why
7. **Log** — confirm `log.md` prepended (newest at top) with **compact** pr-sync; **sync-state.md** updated to MAX `mergedAt` for **all** ingested PRs
8. **README Mermaid** — if `knowledge-graph.json` was touched, confirm the skill `references/render_knowledge_graph_mermaid.py` was run with `--wiki-root` and `--update-readme`

---

## References

- `references/commands.md` — all shell and `gh` CLI commands (copy-paste ready, single-line `--json` format)
- `references/templates.md` — all file/frontmatter templates + Canonical Location Table + **Knowledge Graph Schema** (`knowledge-graph.json`)
- `references/render_knowledge_graph_mermaid.py` — **canonical**; reads `knowledge-graph.json` and updates `README.md` markers under `--wiki-root` (default `~/github/ai-docs`). Features: ELK layout, `classDef` colour-coding by type, edge collapsing (≥4 targets → `rel ×N`), richer node labels with `metadata.product/tier` subtitle via `<br/>`, `click` links to `canonical_file`, and a visible `📅 YYYY-MM-DD · N nodes · N edges` footer node drawn from `last_updated`.
- `references/file-classification.md` — file → knowledge category mapping
- `references/gap-examples.md` — worked gap description examples
- `references/change-map.md` — legacy source repo mapping (deprecated in V2, use knowledge-graph.json)
