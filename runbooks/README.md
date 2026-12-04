# Runbooks — implementation for production

Run in order. Each runbook: prerequisites → procedure → verification → rollback → evidence.

| # | Runbook |
|---|---|
| [RB-01](RB-01-landing-zone-foundation.md) | Landing zone foundation |
| [RB-02](RB-02-identity-sso-privileged-access.md) | Identity, SSO and privileged access |
| [RB-03](RB-03-network-hub-dns-egress.md) | Network hub, DNS and egress inspection |
| [RB-04](RB-04-terraform-platform.md) | Terraform platform: HCP Terraform, module registry and policy |
| [RB-05](RB-05-source-control-and-ci.md) | GitHub Enterprise, rulesets, Advanced Security and reusable CI |
| [RB-06](RB-06-software-supply-chain.md) | Software supply chain: Artifactory, registry, SBOM, signing, provenance |
| [RB-07](RB-07-kubernetes-platform.md) | Kubernetes platform baseline (Azure Kubernetes Service (AKS)) |
| [RB-08](RB-08-gitops-progressive-delivery.md) | GitOps and progressive delivery (Argo CD, Argo Rollouts) |
| [RB-09](RB-09-secrets-keys-certificates.md) | Secrets, keys and certificates |
| [RB-10](RB-10-observability-slos.md) | Observability and SLOs (Datadog, OpenTelemetry) |
| [RB-11](RB-11-security-operations-vulnerability-management.md) | Security operations and vulnerability management |
| [RB-12](RB-12-itsm-change-incident.md) | ITSM integration: ServiceNow change, CMDB, incident and PagerDuty |
| [RB-13](RB-13-finops.md) | FinOps: tagging, cost allocation, budgets and showback |
| [RB-14](RB-14-backup-dr.md) | Backup and disaster recovery |
| [RB-15](RB-15-production-readiness-go-live.md) | Production readiness review and go-live |
