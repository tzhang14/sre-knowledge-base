# File Classification Reference

Use this table when inventorying repo files to assign each to a knowledge category.

## By Filename / Extension

| Pattern | Category |
|---|---|
| `*.tf`, `*.tfvars`, `*.tfstate` | Infrastructure |
| `*.yaml` / `*.yml` in `k8s/`, `helm/`, `charts/` | Infrastructure |
| `helmfile.yaml`, `helmfile.d/*.yaml` | Infrastructure |
| `Chart.yaml`, `values*.yaml` in any Helm chart directory | Infrastructure |
| `Dockerfile`, `docker-compose.yml` | Infrastructure |
| `*.yaml` matching `kind: Application` (ArgoCD) | Infrastructure |
| `*.yaml` matching `kind: AppProject` (ArgoCD) | Infrastructure |
| `*.yaml` in `.github/workflows/` | CI/CD |
| `.gitlab-ci.yml`, `Jenkinsfile` | CI/CD |
| `Makefile`, `*.sh` in `scripts/`, `deploy/` | CI/CD |
| `*alert*.yaml`, `*alert*.yml`, `*rules*.yaml` | Alerting |
| `*dashboard*.json` (Grafana) | Alerting |
| `*pagerduty*`, `*opsgenie*` | Alerting |
| `runbook*.md`, `incident*.md`, `oncall*.md` | Runbooks |
| `README.md`, `SETUP.md`, `INSTALL.md`, `CONTRIBUTING.md` | Onboarding |
| `docs/*.md`, `wiki/*.md` | Onboarding |
| `architecture*.md`, `design*.md` | Onboarding |
| `ansible/`, `playbooks/`, `*.yml` in `roles/` | Infrastructure |

## By Directory Name

| Directory | Category |
|---|---|
| `terraform/`, `infra/`, `infrastructure/` | Infrastructure |
| `helm/`, `charts/`, `k8s/`, `kubernetes/` | Infrastructure |
| `.github/`, `.gitlab/`, `ci/`, `pipeline/` | CI/CD |
| `alerts/`, `monitoring/`, `prometheus/`, `grafana/` | Alerting |
| `runbooks/`, `incidents/`, `oncall/` | Runbooks |
| `docs/`, `wiki/`, `onboarding/` | Onboarding |

## Multi-category Files

Some files contribute to more than one category. For example:
- A `README.md` with deployment instructions → Onboarding + CI/CD
- An Ansible playbook for incident remediation → Infrastructure + Runbooks

In these cases, extract knowledge into both relevant sections.

## Files to Skip

- `*.lock` files (package-lock.json, go.sum, etc.)
- `*.log` files
- Binary files (images, compiled artifacts)
- `vendor/`, `node_modules/`, `.git/`
- Auto-generated files (clearly marked)
