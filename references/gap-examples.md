# Gap Examples Reference

This file shows how to write gap descriptions clearly and actionably.

## Format

```
> 🔴 Gap: **[Short title]**
> [One sentence explaining what's missing and why it matters.]
> Suggested fix: [Concrete recommendation]
```

## Examples by Category

### Infrastructure

```
> 🔴 Gap: **No documented rollback procedure for Terraform**
> The repo contains Terraform configs for production VPCs but has no documented
> procedure for rolling back a failed apply. If a bad change goes out, the on-call
> engineer has no guide to follow.
> Suggested fix: Add a `runbooks/terraform-rollback.md` covering state manipulation,
> `terraform state mv`, and manual recovery steps.
```

```
> 🟡 Gap: **Helm values files have no inline comments**
> The `values.production.yaml` has 200+ lines of config with no explanation of
> non-obvious fields like `replicaCount`, `resources.limits`, or `affinity` rules.
> Suggested fix: Add comments to all non-obvious fields explaining their purpose
> and safe ranges.
```

### CI/CD

```
> 🔴 Gap: **Deployment pipeline failure modes are undocumented**
> The GitHub Actions deploy workflow has 12 steps but no documentation on what
> to do when individual steps fail (e.g., what to do if the smoke test fails
> after deploy but before traffic shift).
> Suggested fix: Add failure handling notes to the pipeline YAML as comments,
> and create a `docs/cicd-troubleshooting.md`.
```

```
> 🟢 Gap: **No example of how to trigger a manual deploy**
> The CI/CD README explains the automated flow but doesn't document how to
> trigger a manual deployment for hotfixes.
> Suggested fix: Add a "Manual Deploy" section to the README with exact commands.
```

### Alerting

```
> 🔴 Gap: **Alert rules exist with no corresponding runbooks**
> Found 8 Prometheus alert rules in `alerts/api.yaml` (e.g., `HighErrorRate`,
> `PodCrashLooping`) but no runbooks explaining how to respond to them.
> Suggested fix: Create `runbooks/api-alerts.md` with one section per alert.
```

```
> 🟡 Gap: **Alert thresholds are not documented or justified**
> `HighLatencyP99` fires at 500ms but there is no documentation explaining
> why 500ms was chosen or what the SLO target is.
> Suggested fix: Add a comment in the alert rule and a section in the alerting
> docs explaining the SLO and threshold rationale.
```

### Runbooks

```
> 🔴 Gap: **No incident response runbook for database failover**
> The infrastructure includes an RDS multi-AZ setup but there is no runbook
> documenting how to trigger a manual failover or validate that failover succeeded.
> Suggested fix: Add `runbooks/database-failover.md` covering AWS console steps,
> CLI commands, and validation checks.
```

### Onboarding

```
> 🟡 Gap: **Setup guide assumes prior knowledge of internal tools**
> The `SETUP.md` tells new engineers to "configure your kubeconfig" but doesn't
> explain how to get credentials or which cluster to use.
> Suggested fix: Add a prerequisites section listing all access and credentials
> needed, with links to how to obtain them.
```

```
> 🟢 Gap: **No architecture diagram**
> The repo has no visual overview of how services relate to each other, making
> it hard for new team members to understand the system at a glance.
> Suggested fix: Add a Mermaid or draw.io architecture diagram to the README.
```
