# SRE Knowledge Base — File Templates

All timestamps use full ISO 8601 UTC format: `YYYY-MM-DDTHH:MM:SSZ`.

---

## Canonical Location Table (per fact type)

| Fact type | Canonical file | Topic file action |
|---|---|---|
| Chart / app version | `repos/<repo>/infrastructure.md` | Reference only |
| Cluster names & ARNs | `repos/platform/infrastructure.md` | Reference; comparison table OK with source note |
| Secret paths / keys | `repos/<repo>/infrastructure.md` | Reference only |
| Replica counts / resources | `repos/<repo>/infrastructure.md` | Reference only |
| Environment list | `repos/helm-values/overview.md` | Reference only |
| CI/CD workflow inputs | `repos/actions/cicd.md` | Reference only |
| Alerting thresholds | `repos/platform/alerting.md` | Reference only |
| Cross-repo patterns | `topics/<topic>/patterns.md` | **Owner** (no repo-layer equivalent) |
| Operational procedures | `topics/<topic>/reference.md` | **Owner** |

**Rules:**
1. Specific values live in `repos/` only — write it once; topic layer describes *what it means*, not *what it is*.
2. `topics/` cites, not copies — use `(see repos/<repo>/infrastructure.md)` instead of repeating values.
3. Update flows `repos/` → `topics/`, never reverse.
4. `knowledge-skill.md` never holds specific values.

---

## Per-Repo File Structure

```
ai-docs/repos/<repo-name>/
├── knowledge-skill.md
├── overview.md
├── infrastructure.md  ← if applicable
├── cicd.md            ← if applicable
├── alerting.md        ← if applicable
├── runbooks.md        ← if applicable
├── onboarding.md      ← if applicable
└── gaps.md
```

### knowledge-skill.md (repo)
```markdown
---
name: <repo-name>
description: >
  Knowledge base for <repo-name>. Triggers on: [key systems/services].
  Use when asked about [main topics this repo covers].
---
# <Repo Name>
## Purpose
## Key Components
## How to Use / Operate
## Common Patterns
## Known Gotchas
## Related Topics
```

### Frontmatter for all other repo .md files
```yaml
---
title: "File Title"
category: "repo"
repo: "<repo-name>"
type: "overview" | "cicd" | "infrastructure" | "alerting" | "runbooks" | "onboarding" | "gaps"
generated: "YYYY-MM-DDTHH:MM:SSZ"   # set once — never change
updated: "YYYY-MM-DDTHH:MM:SSZ"     # MAX mergedAt of PRs touching this file; session-end UTC for ingest
status: "current"
---
```

---

## Per-Topic File Structure

```
ai-docs/topics/<topic>/   (infrastructure/ cicd/ alerting/ runbooks/ onboarding/)
├── knowledge-skill.md
├── patterns.md
├── reference.md
└── gaps.md
```

### knowledge-skill.md (topic)
```markdown
---
name: sre-<topic>
description: >
  SRE knowledge base for <topic>. Covers: [key systems/tools from all repos].
  Use when asked about [main questions this topic answers].
---
# SRE <Topic> Knowledge Base
## Overview
## Patterns & Conventions
## Key Reference
## Source Repos
## Gaps & Recommendations
```

---

## gap-report.md

```markdown
---
title: "SRE Knowledge Gap Report"
category: "meta"
type: "gap-report"
generated: "YYYY-MM-DDTHH:MM:SSZ"   # set once — never change
updated: "YYYY-MM-DDTHH:MM:SSZ"     # update whenever gaps are added or resolved
repos: "<comma-separated list>"
---
# SRE Knowledge Gap Report
Generated: <ISO8601 UTC> | Repos: <list>

## Summary

## Critical Gaps (🔴)

## Recommended Additions (🟡)

## Nice to Have (🟢)

## Per-Repo Gap Details

## Per-Topic Gap Details
```

Gap entry format: `> 🔴 Gap: **[title]** / [why it matters] / Suggested fix: [action]`

Gap labels:
- 🔴 Critical — missing runbook for known failure mode; undocumented production system
- 🟡 Important — incomplete setup guide; missing architecture diagram; alert with no runbook
- 🟢 Nice to have — no examples; no inline comments; no troubleshooting tips

---

## index.md

```markdown
# ai-docs Index

## Repos
| Page | Summary |
|---|---|
| [repos/platform/overview.md](...) | Terraform + Terragrunt for EKS |

## Topics
| Page | Summary |
|---|---|
| [topics/infrastructure/patterns.md](...) | Cross-repo Terraform and EKS patterns |

## Gaps
| Page | Summary |
|---|---|
| [gap-report.md](...) | N 🔴 critical, N 🟡 important, N 🟢 nice-to-have |
```

---

## sync-state.md

```markdown
# Sync State

| repo | last_sync | latest_pr_ingested |
|------|-----------|--------------------|
| <orgnization>/platform | 2025-04-18T14:23:00Z | #142 |
| <orgnization>/actions  | 2025-04-17T09:10:00Z | #88  |
```

- `last_sync` = MAX `mergedAt` (ISO8601 UTC) of all PRs ingested in the most recent batch
- Written **only by the parent agent** — never by subagents
- No row = repo never synced (first ingest uses `--limit 50`)

---

## README.md

```markdown
# ai-docs — SRE Knowledge Base

One-paragraph description of what this wiki covers and how it is maintained.

- [Index](index.md) — full page catalog
- [Gap Report](gap-report.md) — known documentation gaps
- [repos/](repos/) — per-repository documentation
- [topics/](topics/) — cross-repo topic documentation
```

---

## Knowledge Graph Schema (`knowledge-graph.json`)
The graph tracks entities and their relationships to prevent documentation drift.

```json
{
  "version": "2.0",
  "last_updated": "YYYY-MM-DDTHH:MM:SSZ",
  "nodes": [
    {
      "id": "entity-unique-id",
      "name": "Human readable name",
      "type": "cluster" | "service" | "module" | "secret" | "network",
      "canonical_file": "repos/platform/infrastructure.md",
      "metadata": {
        "env": "prod",
        "owner": "platform-team"
      }
    }
  ],
  "edges": [
    {
      "from": "entity-id-1",
      "to": "entity-id-2",
      "relationship": "deployed_on" | "depends_on" | "managed_by" | "routes_to",
      "description": "Short explanation of the link"
    }
  ]
}
```
**Graph Rules:**
1. Every `repos/<repo>/` page must have at least one corresponding node in the graph.
2. `topics/` pages are mapped to nodes via `edges`.
3. When a node is updated, all connected edges must be traversed to identify a a "blast radius" of affected docs.
