# SRE Knowledge Base Skill

The `sre-knowledge-base` skill builds, updates, and queries a persistent SRE knowledge wiki (`ai-docs`) derived from engineering repositories. It transforms raw code and PR history into a structured, relational knowledge base to improve infrastructure visibility and reliability.

## Overview

Instead of relying on potentially stale manual documentation, this skill treats **merged Pull Requests** as the authoritative record of change. It automatically extracts semantic facts from these PRs to maintain a live wiki.

### Core Workflows

- **Ingest**: Performs a deep analysis of a new repository to create the initial documentation structure and knowledge graph.
- **Incremental Update (PR Sync)**: Synchronizes the wiki with newly merged PRs. It distinguishes between `wiki` changes (architectural shifts, new services) and `log_only` changes (routine resource tweaks).
- **Query**: Allows users to ask complex questions about the infrastructure by synthesizing information across the wiki.
- **Lint**: Detects contradictions, stale claims, and "drift" (duplicated values) across the wiki.

## Key Components

### The Knowledge Graph
At the heart of the skill is `knowledge-graph.json`, a relational map of entities (e.g., `Service A` $\xrightarrow{deployed\_on}$ `Cluster B`). This graph is used to:
1. Identify all affected documentation when a specific entity is changed in a PR.
2. Generate a visual Mermaid diagram in the `ai-docs/README.md`.

### Wiki Structure (`ai-docs/`)
The resulting wiki is organized into:
- **`repos/`**: Deep dives into specific repositories.
- **`topics/`**: Cross-cutting SRE patterns (e.g., CI/CD strategies, alerting standards).
- **`log.md`**: A chronological audit trail of all documentation updates.
- **`sync-state.md`**: A cursor tracking the synchronization progress for every repo.

## How to Use

This is a Claude Code skill. You can trigger it using phrases such as:
- *"Analyze my repos"* or *"Document this repo"* (starts an Ingest)
- *"Update ai-docs"* or *"Sync the knowledge base"* (starts an Incremental Update)
- *"Ask wiki: [question]"* or *"Query ai-docs"* (performs a Query)
- *"Lint ai-docs"* (performs a Lint operation)

## Development

### Maintaining the Graph
Whenever the `knowledge-graph.json` is modified, the Mermaid diagram in the wiki's README must be regenerated:
```bash
python3 references/render_knowledge_graph_mermaid.py --wiki-root <path-to-ai-docs> --update-readme
```

### Reference Materials
- `references/commands.md`: All approved shell and `gh` CLI commands.
- `references/templates.md`: Standard structures for wiki pages and frontmatter.
- `references/file-classification.md`: Mapping of file types to knowledge categories.
