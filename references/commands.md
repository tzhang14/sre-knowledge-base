# SRE Knowledge Base — Command Reference

All `gh` and shell commands, copy-paste ready. Replace `<placeholders>` before running.

> **GHE rule**: Prefix every `gh` command with `GH_HOST=<hostname>` when the repo is on a GitHub Enterprise host (e.g. `github.com`). The `--hostname` flag does not exist in `gh`.
>
> **Single-line `--json` rule**: Always pass `--json` fields as one comma-separated string on a single line. Never split across lines with `\` — `gh` treats each continuation as a separate argument and errors with `accepts at most 1 arg(s)`.

---

## Authentication

```bash
gh auth status
```

> **Token scope check**: If `gh auth status` reports insufficient scopes (e.g. missing `repo` or `read:org`), `gh pr view --json files` will fail silently or return empty `files`. If this occurs, tell the user that token permissions are insufficient, then fall back to [Sync from Diff Workflow]. Required scopes: `repo` (for private repos) or `public_repo` (for public repos).

---

## Ingest Workflow

### Step 1 — Discover and Inventory

```bash
find <repo_path> \
  -not -path '*/.git/*' -not -path '*/node_modules/*' \
  -not -path '*/vendor/*' -not -path '*/__pycache__/*' \
  -not -path '*/ai-docs/*' -not -path '*/ai-docs-chn/*' \
  -type f | sort
```

### Step 3 — Get UTC timestamp for frontmatter

```bash
date -u +"%Y-%m-%dT%H:%M:%SZ"
```

### Step 6 — Quick log timeline

```bash
grep "^## \[" log.md
```

---

## Sync from Closed PRs Workflow

### Step 1 — Read last sync timestamp from sync-state.md

```bash
# Read the last_sync value for a specific repo
grep "<org/repo>" ~/github/ai-docs/sync-state.md
```

- If the row exists → extract the `last_sync` ISO8601 value and use as the PR date filter.
- If no row (repo not yet in sync-state.md) → first ingest; fetch with `--limit 50`, no date filter.

### Step 2 — Fetch merged PRs (single-line --json — do NOT split)

```bash
# Phase 1: truncate ISO8601 timestamp to date-only (GitHub search only accepts YYYY-MM-DD)
LAST_SYNC_DATE=$(echo "<ISO8601 from sync-state.md>" | cut -c1-10)

# Phase 2: fetch PRs merged after that date
GH_HOST=<hostname> gh pr list --repo <org/repo> --state merged --search "merged:>$LAST_SYNC_DATE" --limit 100 --json number,title,mergedAt,author,changedFiles,body --jq '.[] | {number,title,mergedAt,author: .author.login, changedFiles}'
```

> **Date truncation is required**: `sync-state.md` stores full ISO 8601 (`YYYY-MM-DDTHH:MM:SSZ`) but GitHub's `merged:>` filter only accepts `YYYY-MM-DD`. Always strip the time component before passing to `--search`. PRs merged on the same calendar day as `last_sync` may be re-fetched — after fetching, deduplicate by discarding any PR where `mergedAt` (full ISO8601) ≤ `last_sync` (full ISO8601).
>
> Note: `files` is NOT a valid field for `gh pr list`. Use `changedFiles` (count only) here. Full file paths and patches are fetched per-PR in Phase 2.

### Step 3 — Get diff for a single PR (single-line --json — do NOT split)

```bash
# Option A: unified diff
GH_HOST=<hostname> gh pr diff <PR_NUMBER> --repo <org/repo>

# Option B: per-file patch with metadata (single-line --json)
GH_HOST=<hostname> gh pr view <PR_NUMBER> --repo <org/repo> --json number,title,body,mergedAt,author,files --jq '{number,title,mergedAt,body,files: [.files[] | {path,additions,deletions,patch}]}'
```


---

## Update AI Docs

### Phase 1 — Drift reverse-scan (mandatory before writing)

```bash
grep -r "<entity-name>" ai-docs/ --include="*.md" -l
```

---

## Lint

### Drift scan — find version-like strings repeated across layers

```bash
grep -r "version\|chart\|tag\|image\|replicas" ai-docs/topics/ --include="*.md" -h | grep -v "see repos\|source:" | sort -u
```

---

## Log — Prepend entry (pr-sync)

Insert a new log entry at the **top** of `log.md` (after any file header), keeping newest first.

**pr-sync (compact):** one Markdown table row **per PR** in the batch; one `##` header with **MAX** `mergedAt` across the batch. Do not list every changed source file. Optional one-line `Wiki:` for touched `repos/` or `topics/` files.

```markdown
## [2025-04-18T14:23:00Z] pr-sync | <org/repo>
| PR | Merged (UTC) | Summary |
|----|--------------|---------|
| #100 | 2025-04-17T10:00:00Z | service-a: requests/limits nudge (resources only) |
| #101 | 2025-04-18T14:23:00Z | New RoleBinding for group G in namespace N (RBAC) |
Wiki: repos/<repo>/infrastructure.md (RBAC)
Gaps: [if any]
```

If every PR in the batch was `log_only`, use `Wiki: (none)` or omit the `Wiki:` line.

```bash
# Example: write entry then prepend (paths may differ)
cat > /tmp/new_log_entry.md << 'EOF'
## [2025-04-18T14:23:00Z] pr-sync | org/repo
| PR | Merged (UTC) | Summary |
|----|--------------|---------|
| #100 | 2025-04-17T10:00:00Z | short summary |
Wiki: (none)
EOF
cat /tmp/new_log_entry.md ~/github/ai-docs/log.md > /tmp/log_merged.md && mv /tmp/log_merged.md ~/github/ai-docs/log.md
```

> If `log.md` starts with a `# heading` line, preserve it at the very top by splitting:
> ```bash
> head -1 ~/github/ai-docs/log.md > /tmp/log_merged.md
> cat /tmp/new_log_entry.md >> /tmp/log_merged.md
> tail -n +2 ~/github/ai-docs/log.md >> /tmp/log_merged.md
> mv /tmp/log_merged.md ~/github/ai-docs/log.md
> ```

**ingest** and **lint** log entries may stay more detailed (bullets) than pr-sync; see the main `SKILL.md` Ingest and Lint sections.

---

## sync-state.md — Update row

Update (or insert) a repo's `last_sync` entry in `ai-docs/sync-state.md`.

```bash
REPO="<org/repo>"
TIMESTAMP="<ISO8601 UTC e.g. 2025-04-18T14:23:00Z>"
LATEST_PR="#<N>"
SYNC_FILE=~/github/ai-docs/sync-state.md

# Use awk for safe in-place row update or insert
awk -v repo="$REPO" -v ts="$TIMESTAMP" -v pr="$LATEST_PR" '
  BEGIN { found=0 }
  /^\| / && ($2 == repo || $2 == (repo " ")) {
    print "| " repo " | " ts " | " pr " |"
    found=1
    next
  }
  { print }
  END { if (!found) print "| " repo " | " ts " | " pr " |" }
' "$SYNC_FILE" > /tmp/sync_tmp.md && mv /tmp/sync_tmp.md "$SYNC_FILE"
```

> If `sync-state.md` does not yet exist, create it first:
> ```bash
> cat > ~/github/ai-docs/sync-state.md << 'EOF'
> # Sync State
>
> | repo | last_sync | latest_pr_ingested |
> |------|-----------|--------------------|
> EOF
> ```
>
> Alternatively, Claude may use `str_replace` to update an existing row or append a new one — this is safer than shell when the exact row content is known.

---

## Knowledge graph & README Mermaid

The script lives in the sre-knowledge-base skill, **not** in `ai-docs`. After **any** create/update to `knowledge-graph.json` (full ingest, incremental pr-sync, or lint that changes the graph):

```bash
python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py \
  --wiki-root ~/github/ai-docs \
  --update-readme
```

`--wiki-root` is the directory that contains `knowledge-graph.json` and `README.md` (default if omitted: `~/github/ai-docs`). This rewrites the Mermaid block in `README.md` between `<!-- kg-mermaid-start -->` and `<!-- kg-mermaid-end -->`. Do not edit that block by hand. If markers are missing, add a `### Knowledge graph` section with those markers (see the live `README.md` in ai-docs) before running.

---

## Semantic Analysis — Fact Comparison
Used to identify the *nature* of a change rather than just the text diff.

### Compare structured values (JSON/YAML/HCL)
```bash
# Compare two values and output the delta
# Usage: compare_values "old_val" "new_val"
compare_values() {
  local old="$1"
  local new="$2"
  if [ "$old" == "$new" ]; then
    echo "no_change"
  elif [[ "$old" =~ ^[0-9]+$ ]] && [[ "$new" =~ ^[0-9]+$ ]]; then
    if [ "$new" -gt "$old" ]; then echo "scaling_up"; else echo "scaling_down"; fi
  else
    echo "value_modified"
  fi
}
```

---
## Symmetric Memory (Recall & Capture)

### Recall — Memory Wakeup
Used at the start of a task to load the "SRE Context".

```bash
# 1. Query Mesh for the entity and its properties/relations
jq '.entities[] | select(.id == "<entity-id>")' ~/github/ai-docs/memory-mesh.json
jq '.relations[] | select(.from == "<entity-id>" or .to == "<entity-id>")' ~/github/ai-docs/memory-mesh.json

# 2. Wake up related insights and events
jq '.insights[] | select(.entity_id == "<entity-id>")' ~/github/ai-docs/memory-mesh.json | jq -r '.ref'
```

### Capture — Insight & Event Recording
Used during the "Reflect" phase after a task.

```bash
# 1. Create an Event record (Journal)
cat > ~/github/ai-docs/events/<YYYY-MM-DD-event-name>.md << 'EOF'
---
title: "<Event Title>"
date: "<ISO8601 UTC>"
entities: ["<id-1>", "<id-2>"]
category: "incident" | "change" | "discovery" | "migration"
severity: "critical" | "warning" | "info"
---
# [Event Title]
... (follow templates.md)
EOF

# 2. Update Memory Mesh with the Insight
# Use a temporary file and jq to append an insight
jq '.insights += [{ "id": "ins-$(date +%s)", "entity_id": "<id>", "fact": "<insight>", "ref": "events/<file>.md", "timestamp": "<UTC>", "severity": "info" }]' ~/github/ai-docs/memory-mesh.json > /tmp/mesh_tmp.json && mv /tmp/mesh_tmp.json ~/github/ai-docs/memory-mesh.json
```

---

## Migration — Old Wiki $\rightarrow$ Memory Mesh

### Phase 1: Seed the Mesh from Index
```bash
# Extract all unique repos/topics from index.md to create initial nodes
grep -E "repos/|topics/" ~/github/ai-docs/index.md | sed 's/.*\[\(.*\)\].*/\1/' | sort -u
```

### Phase 2: Fact Extraction (Bulk)
For each identified file in `index.md`, the agent should:
1. Read the file.
2. Extract key-value pairs (e.g., `version: 1.2` $\rightarrow$ `props: { "version": "1.2" }`).
3. Update `memory-mesh.json`.

---

## File Size Management (Rotation & Splitting)

### Step 1 — Check File Size
```bash
# Check if file exceeds limit (e.g., 50KB)
FILE_SIZE=$(stat -f%z "ai-docs/<path>")
if [ "$FILE_SIZE" -gt 51200 ]; then
  echo "LIMIT_EXCEEDED"
fi
```

### Step 2 — Logical Split
When `LIMIT_EXCEEDED` is triggered, do NOT use `split -l`. Use a **Logical Split**:
1. **Identify Boundaries**: For `repos/<repo>/infrastructure.md`, split by service or category (e.g., `network.md`, `iam.md`, `compute.md`).
2. **Distribute Content**: 
   - Create new files: `ai-docs/repos/<repo>/infrastructure/network.md`.
   - Move relevant sections from the original file to the new files.
3. **Update Mesh**: Update the `canonical_file` pointer in `memory-mesh.json` for each entity.
4. **Update Index**: Add new split files to `index.md`.

