---
name: sre-knowledge-base
description: >
  Symmetric Memory Mesh for SRE. Maintains a dual-layer knowledge base: 
  a high-density structural brain (memory-mesh.json) for AI and a narrative wiki (ai-docs/) for humans.
  Use for: documenting infrastructure, syncing repo changes, querying SRE knowledge, 
  capturing incident post-mortems, and managing the SRE knowledge lifecycle.
  Trigger phrases: "analyze my repos", "document this repo", "update ai-docs", "recall memory",
  "capture insight", "migrate wiki", "query ai-docs", "lint ai-docs".
---

# SRE Memory Mesh Skill

This skill implements a **Symmetric Memory System**. It treats knowledge as a graph of facts and a journal of experiences, ensuring that AI can retrieve technical details in O(1) time while humans can read them as narratives.

> **The Brain**: `ai-docs/memory-mesh.json` (Atomic facts, relationships, insight pointers).
> **The View**: `ai-docs/repos/` & `ai-docs/topics/` (Authoritative narrative docs).
> **The Journal**: `ai-docs/events/` (SRE experience logs: Symptom $\rightarrow$ Cause $\rightarrow$ Fix).

---

## 🔄 The Symmetric Cycle (Mandatory for all tasks)
Every operation must follow this loop to ensure the memory stays alive and accurate:

1. **Recall (Wakeup)**: Before acting, query `memory-mesh.json` $\rightarrow$ retrieve related entities, properties, and historical `events/` $\rightarrow$ inject as "Memory Snapshot" into context.
2. **Execute**: Perform the requested SRE task using the recalled context.
3. **Reflect**: After completion, ask: "What new fact or experience was uncovered?"
4. **Capture**: 
   - **Fact**: Update `memory-mesh.json` (properties/relations).
   - **Experience**: Create/update record in `ai-docs/events/`.
   - **Narrative**: Patch relevant `.md` files in `repos/` or `topics/`.

---

## Operation Router

| Operation | When to use | Workflow |
|---|---|---|
| **Recall** | Before any task | [Recall Workflow](#recall-workflow) |
| **Ingest** | New repo / Full refresh | [Ingest Workflow](#ingest-workflow) |
| **Incremental Update** | Sync merged PRs | [Incremental Update Workflow](#incremental-update-workflow) |
| **Capture** | Post-task reflection | [Capture Workflow](#capture-workflow) |
| **Migration** | Old Wiki $\rightarrow$ New Mesh | [Migration Workflow](#migration-workflow) |
| **Query** | Question about infra/experience | [Query Workflow](#query-workflow) |
| **Lint & Maintenance** | "lint ai-docs", size limits hit | [Lint & Maintenance](#lint-maintenance) |

---

## 🚀 Workflows

### Recall Workflow
**Goal**: Load the SRE "Mental Model" for the target entity.
1. **Identify Entity**: Determine the core service/cluster/module in the request.
2. **Mesh Query**: Use `references/commands.md` $\rightarrow$ "Recall" to fetch properties and relations.
3. **Journal Wakeup**: Fetch all `events/` linked to the entity in `memory-mesh.json`.
4. **Context Injection**: Present the findings as a "Recalled Memory" block before proceeding to the task.

### Ingest Workflow
**Goal**: Create the initial Brain and View for a repo.
1. **Discover**: Inventory files $\rightarrow$ Classify.
2. **Analyze**: Extract architecture and patterns.
3. **Write View**: Create `repos/<repo>/` structure (per `templates.md`).
4. **Build Brain**: Extract entities/relations $\rightarrow$ Populate `memory-mesh.json`.
5. **Verify**: Run Mermaid generator $\rightarrow$ Check consistency.

### Incremental Update Workflow (PR Sync)
**Goal**: Reflect landed changes in both Brain and View.
1. **Fetch PRs**: Sync from merged PRs (see `commands.md`).
2. **Classify**: `wiki` (architectural) vs `log_only` (tuning).
3. **Symmetric Update**:
   - **Brain**: Update `memory-mesh.json` properties.
   - **View**: Patch `.md` files.
   - **Journal**: If the PR describes a "fix" for a failure, create an `events/` entry.
4. **Sync State**: Update `sync-state.md`.

### Capture Workflow (Post-Task Reflection)
**Goal**: Convert a successful operation into a durable memory.
1. **Reflect**: Identify a "newly discovered truth" or "fixed pitfall".
2. **Write Event**: Create `ai-docs/events/YYYY-MM-DD-title.md` (follow `templates.md`).
3. **Mesh Link**: Add an `insight` entry in `memory-mesh.json` pointing to the event file.
4. **Wiki Patch**: If the insight changes a documented pattern, update `repos/` or `topics/`.

### Migration Workflow (Old $\rightarrow$ New)
**Goal**: Convert legacy Wiki files into the Memory Mesh format.
1. **Scan Index**: Parse `index.md` to identify all known entities.
2. **Skeletal Mesh**: Create initial nodes/edges in `memory-mesh.json` based on file paths.
3. **Deep Extraction**: Read each file $\rightarrow$ extract specific values $\rightarrow$ populate `props` in Mesh.
4. **Experience Mining**: Search for "Troubleshooting" or "Gotchas" sections $\rightarrow$ move them to `events/`.
5. **Validation**: Ensure `canonical_file` pointers in Mesh match actual files.

### Query Workflow
**Goal**: Answer a question by synthesizing Brain + View.
1. **Recall**: Wake up the entity mesh.
2. **Search View**: Read relevant `.md` pages + linked `events/`.
3. **Synthesize**: Provide the answer with citations (e.g., `(see memory-mesh.json:Service-A, events/oom.md)`).

### Lint & Maintenance
**Goal**: Prevent drift and "Mega-files".
1. **Symmetry Check**: Ensure `memory-mesh.json` and `.md` files don't contradict.
2. **Size Check**: Run `stat -f%z` on all `.md` files.
3. **Logical Split**: If size $>$ 50KB:
   - Split file by logical boundary (e.g., by service).
   - Move content to new sub-files.
   - Update `index.md` and `memory-mesh.json` (canonical_file pointers).
4. **Graph Refresh**: Regenerate README Mermaid.

---

## Core Rules & Constraints
- **Canonicality**: Specific values (versions, ports) live in the Mesh $\rightarrow$ mirrored in `repos/` $\rightarrow$ cited in `topics/`.
- **No-Guessing**: Every fact in the Mesh must have a `canonical_file` or `ref` to a real source.
- **Symmetry**: An update to the Brain without a corresponding update to the View (or vice-versa) is a "Documentation Drift" error.
- **Sizing**: Never allow a file to grow beyond the defined limit. Split logically, never blindly.

---

## References
- `references/templates.md` — Mesh Schema, Event Template, Splitting Guidelines.
- `references/commands.md` — Recall, Capture, Migration, and Split commands.
- `references/render_knowledge_graph_mermaid.py` — Visualizes the Brain.
