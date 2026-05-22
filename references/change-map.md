# Change Map — Source Repo → ai-docs Files

> ⚠️ **Orgnization** — The repos in `references/change-map.md`（`engineering/platform`、`helm-values`、`actions` etc）are specific to orgnization. Other teams should replace them with their own repo slugs before use.

When a source repo changes, use this table to find which ai-docs files need updating.

| Source change | Update these ai-docs files |
|---|---|
| **platform** — cluster added/removed | `repos/platform/infrastructure.md`, `topics/infrastructure/architecture.md` (Chunk 1, Chunk 6), `topics/infrastructure/reference.md` |
| **platform** — Terraform module | `repos/platform/infrastructure.md` (Module Library), `repos/platform/overview.md` |
| **platform** — IAM/IRSA | `repos/platform/infrastructure.md`, `topics/infrastructure/architecture.md` (Access Control) |
| **platform** — networking/VPN | `topics/infrastructure/architecture.md` (Chunk 3) |
| **platform** — terragrunt workflow | `repos/platform/cicd.md`, `topics/cicd/patterns.md` |
| **platform** — alerting | `repos/platform/alerting.md`, `topics/alerting/patterns.md` |
| **helm-charts** — new chart | `repos/helm-charts/overview.md` (Chart Catalog), `repos/helm-charts/knowledge-skill.md` |
| **helm-charts** — services version bump | `repos/helm-charts/overview.md`, `topics/services/snap.md` (Common Patterns) |
| **helm-charts** — new template | `repos/helm-charts/overview.md` (services Chart section) |
| **helm-values** — service added | `topics/services/snap.md` or `dlh.md` (relevant domain chunk) |
| **helm-values** — service removed/disabled | same files (mark disabled) |
| **helm-values** — service config changed | `topics/services/snap.md` (service entry) |
| **helm-values** — new environment | `repos/helm-values/knowledge-skill.md` (Environments table), `repos/helm-values/overview.md` |
| **helm-values** — ApplicationSet changed | `repos/helm-values/overview.md` (AppSet Pattern), `repos/helm-values/knowledge-skill.md` (Value Merge Order) |
| **actions** — new action | `repos/actions/overview.md` (Catalog), `repos/actions/knowledge-skill.md` |
| **actions** — new reusable workflow | `repos/actions/cicd.md` |
| **actions** — inputs/outputs changed | `repos/actions/knowledge-skill.md`, `repos/actions/cicd.md` |
| **actions** — env mapping changed | `repos/actions/cicd.md` (Environment Mapping) |
| **Any** — gap resolved | `gap-report.md`, `repos/*/gaps.md` |
| **Any** — gap discovered | `gap-report.md`, `repos/*/gaps.md` |
| **Any file added/significantly changed** | `index.md` (update catalog row) |
| **Any update session** | `log.md` (append entry) |

**If the repo or change type is unmapped:** Read `ai-docs/index.md` to find pages referencing the affected system. Look for pages whose `repo:` frontmatter or body content mentions the changed component. When in doubt, prefer narrower topic files over broad overview files to minimize unintended side-effects.

> **Drift rule:** Every row in the table above lists the *minimum* set of files to update. Before writing, always run the drift reverse-scan (grep for the changed entity across all of `ai-docs/`) to catch any additional consumer files not listed here. The table is a starting point, not a complete list.

---

## Common Change Type Recipes

**New cluster:** Confirm active kubeconfig/ARN → add to `infrastructure.md`, `architecture.md` (table + Mermaid Chunk 2.1), `reference.md` → check `helm-values/environments/` for matching dir.

**Cluster decommissioned:** Remove from active tables → add `❌ Dead code` entry → remove from Mermaid → check for orphaned `helm-values/environments/` dir.

**New service:** Read full YAML + env overrides → extract chart, replicas, resources, Kafka topics, Prometheus rules, external secrets, feature flags → add to correct domain chunk in `snap.md`/`dlh.md` → note `parentService`.

**Service disabled:** Mark `**disabled** (replicaCount: 0 in <env>.yaml)` — do not remove from catalog.

**New action/workflow:** Read full `action.yml` → document all inputs (required/optional), outputs, runner label → add to `overview.md` Catalog + `knowledge-skill.md` Gotchas if needed.

**Chart version bump:** Verify in `Chart.yaml` → check template additions/removals → update version refs in `overview.md`.
