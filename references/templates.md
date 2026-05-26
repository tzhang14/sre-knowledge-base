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

## Memory Mesh Schema (`memory-mesh.json`)
The Brain: A high-density structure for AI retrieval. 

```json
{
  "version": "3.0",
  "last_updated": "YYYY-MM-DDTHH:MM:SSZ",
  "entities": [
    {
      "id": "entity-id",
      "name": "Human name",
      "type": "cluster" | "service" | "module" | "secret" | "network" | "policy",
      "props": {
        "key": "value" 
      },
      "canonical_file": "repos/platform/infrastructure.md"
    }
  ],
  "relations": [
    {
      "from": "id-1",
      "to": "id-2",
      "relationship": "deployed_on" | "depends_on" | "managed_by" | "routes_to" | "triggers",
      "description": "Short explanation"
    }
  ],
  "insights": [
    {
      "id": "insight-id",
      "entity_id": "entity-id",
      "fact": "The specific technical insight or pitfall",
      "ref": "events/2026-05-23-oom.md",
      "timestamp": "YYYY-MM-DDTHH:MM:SSZ",
      "severity": "critical" | "warning" | "info"
    }
  ]
}
```
**Mesh Rules:**
1. **Symmetry**: Any change to the Mesh must be mirrored in the human-readable `repos/` or `events/` files.
2. **Atomic Facts**: `props` should contain the smallest possible units of information.
3. **Insight Linking**: Every `insight` must point to a file in `events/` or a specific section in `repos/`.

---

## Event Record Template (`events/`)
The Journal: Captures the "how" and "why" of SRE operations.

```markdown
---
title: "Event Description"
date: "YYYY-MM-DDTHH:MM:SSZ"
entities: ["entity-id-1", "entity-id-2"]
category: "incident" | "change" | "discovery" | "migration"
severity: "critical" | "warning" | "info"
---
# [Event Title]

## 🚩 Symptom
Describe what was observed (logs, alerts, user reports).

## 🔍 Investigation
The path taken to find the root cause. 
- Tried: X $\rightarrow$ Result: Y
- Checked: Z $\rightarrow$ Observation: W

## 💡 Root Cause
The definitive reason why this happened.

## ✅ Resolution
The exact steps taken to resolve the issue. 
- Command: `...`
- Change: `...`

## 🧠 Lesson Learned
What should we remember for next time? How do we prevent this?
- [ ] Update Runbook: ...
- [ ] Add Alert: ...
```

---

## File Size & Rotation Policy
To prevent "Mega-files" that exhaust AI context and human patience:

**Limit**: Max file size $\approx$ 50KB or 1000 lines.
**Trigger**: Before any write, check if the change will push the file over the limit.

**Rotation Logic**:
1. **Logical Split**: Divide content by entity, service, or sub-topic.
2. **Versioning**: 
   - For `repos/`: create sub-folders (e.g., `repos/<repo>/infrastructure/` $\rightarrow$ `network.md`, `compute.md`).
   - For `events/`: rotate by month (e.g., `events/2026-05-insights.md` $\rightarrow$ `events/2026-06-insights.md`).
3. **Index Update**: Ensure `index.md` reflects all new split files.
