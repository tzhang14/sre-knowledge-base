# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Commands

### Setup & Auth
- Check GitHub CLI status: `gh auth status`
- Get current UTC timestamp (for frontmatter): `date -u +"%Y-%m-%dT%H:%M:%SZ"`

### Ingest Workflow
- Discover repo files: `find <repo_path> -not -path '*/.git/*' -not -path '*/node_modules/*' -not -path '*/vendor/*' -not -path '*/__pycache__/*' -not -path '*/ai-docs/*' -not -path '*/ai-docs-chn/*' -type f | sort`

### Incremental Update (PR Sync)
- Read last sync: `grep "<org/repo>" ~/github/ai-docs/sync-state.md`
- Fetch merged PRs: `GH_HOST=<hostname> gh pr list --repo <org/repo> --state merged --search "merged:>$LAST_SYNC_DATE" --limit 100 --json number,title,mergedAt,author,changedFiles,body --jq '.[] | {number,title,mergedAt,author: .author.login, changedFiles}'`
- Get PR diff: `GH_HOST=<hostname> gh pr diff <PR_NUMBER> --repo <org/repo>`
- Get PR details with patches: `GH_HOST=<hostname> gh pr view <PR_NUMBER> --repo <org/repo> --json number,title,body,mergedAt,author,files --jq '{number,title,mergedAt,body,files: [.files[] | {path,additions,deletions,patch}]}'`

### Maintenance
- Update Knowledge Graph & README Diagram: `python3 ~/.claude/skills/sre-knowledge-base/references/render_knowledge_graph_mermaid.py --wiki-root ~/github/ai-docs --update-readme`
- Drift scan: `grep -r "version\|chart\|tag\|image\|replicas" ai-docs/topics/ --include="*.md" -h | grep -v "see repos\|source:" | sort -u`

## Architecture & Structure

The skill manages a persistent knowledge wiki located in `ai-docs/` (typically `~/github/ai-docs`).

### Core Wiki Files
- `knowledge-graph.json`: The authoritative relational map of entities (services, clusters, etc.) and their linked documentation.
- `sync-state.md`: Tracks the `last_sync` timestamp and latest PR ingested for each repository.
- `log.md`: A prepend-only activity log of all ingest, update, and lint operations.
- `index.md`: A navigation catalog of all wiki pages.
- `gap-report.md`: Tracks missing information across the knowledge base.

### Folder Hierarchy
- `repos/<repo>/`: Repository-specific documentation (overview, infrastructure, gaps).
- `topics/<topic>/`: Cross-cutting SRE patterns (cicd, alerting, runbooks, onboarding).

### Knowledge Flow
- **Canonical Location**: Specific values (versions, replica counts) live only in `repos/<repo>/`. `topics/` should cite these files, never copy the values.
- **Update Path**: Merged PRs $\to$ Analysis $\to$ Wiki Patch $\to$ Knowledge Graph $\to$ README Mermaid.
