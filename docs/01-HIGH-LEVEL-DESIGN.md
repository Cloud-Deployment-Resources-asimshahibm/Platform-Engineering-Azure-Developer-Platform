# High-Level Design — Azure Developer Platform

## 1. Context and goals

| Goal | Design response |
|---|---|
| Ship safely and fast | Paved CI/CD with built-in security gates, GitOps, progressive delivery |
| Self-service without tickets | Golden paths in a portal, Terraform modules, policy-as-code instead of manual review |
| Secure by default | Preventive guardrails (Azure Policy), zero standing privilege, signed supply chain |
| Operable | SLOs, unified telemetry, on-call, ITSM integration, runbooks |
| Cost-aware | Tagging, showback, budgets, autoscaling, rightsizing |
| Resilient | Multi-AZ by default, cross-region DR for tier-1 services, tested restores |

Non-functional targets: platform API/portal availability 99.9 %; tier-1 workload RTO 4 h / RPO 15 min; tier-2 RTO 24 h / RPO 4 h;
audit log retention 1 year hot + 7 years archive (adjust to regulatory needs).

## 2. Capability map (reference architecture planes)

![Architecture](../diagrams/dp-architecture.png)

| Plane | Capabilities | Primary tools |
|---|---|---|
| Developer control plane | Portal, service catalog, templates, docs, IDE, planning | Backstage, GitHub, Jira, Confluence, Copilot |
| Integration & delivery | CI, artifact management, IaC, CD, testing | GitHub Actions, JFrog Artifactory, Azure Container Registry, HCP Terraform, Argo CD, Argo Rollouts |
| Resource | Compute, data, storage, networking | Azure Kubernetes Service (AKS), Azure Database for PostgreSQL – Flexible Server, Azure Blob Storage, Front Door + WAF + App Gateway |
| Security | Identity, secrets, policy, scanning, detection | Microsoft Entra ID, HashiCorp Vault, Azure Key Vault, Kyverno, OPA, Defender for Cloud · Wiz, CrowdStrike, Microsoft Sentinel |
| Observability & operations | Telemetry, SLOs, alerting, ITSM | Datadog, OpenTelemetry, Azure Monitor (Container insights, PagerDuty, ServiceNow |

## 3. Landing zone

![Landing zone](../diagrams/dp-landing-zone.png)

- **Structure:** Management groups + Azure Landing Zones (Azure Verified Modules, ALZ policy set). Layout: Platform (Management, Connectivity, Identity), Landing zones (Corp, Online), Sandbox, Decommissioned.
- **Guardrails:** Azure Policy (ALZ initiatives, deny/deploy-if-not-exists) at management-group scope. Mandatory: deny disabling audit logging and threat detection, deny non-approved regions,
  deny public storage, require encryption, require tags (`cost-center`, `owner`, `env`, `data-class`, `app-id`).
- **Account / subscription vending:** requested in the portal, created by Terraform (subscription vending module (Azure Verified Modules)),
  baseline applied automatically: logging, threat detection, network attachment, budgets, IAM roles.
- **Audit:** Activity Log + resource diagnostic settings (deployed by policy) to a central Log Analytics workspace; Entra sign-in and audit logs.

## 4. Identity and access

- Workforce identity: Microsoft Entra ID (workforce IdP; Okta supported as an alternative via federation). MFA (phishing-resistant: FIDO2 / passkeys for admins), Conditional Access / device trust.
- Human access to cloud: Microsoft Entra ID; no long-lived IAM users or keys. Privileged access: Entra Privileged Identity Management (just-in-time roles) + Entra ID Governance access packages; break-glass accounts in a sealed process.
- Kubernetes: Entra ID integration with Azure RBAC for Kubernetes, local accounts disabled.
- Workloads: Microsoft Entra Workload ID (federated managed identities, no static keys).
- CI/CD: GitHub OIDC → federated credential on a user-assigned managed identity per repository/environment; HCP Terraform dynamic provider credentials.
- Joiner/mover/leaver driven from HR (Workday) through the IdP with SCIM to GitHub, Atlassian, Datadog, PagerDuty, ServiceNow.

## 5. Network

- Hub-and-spoke (or Virtual WAN) with Azure Firewall Premium, Private Endpoints + Private DNS zones, DDoS Network Protection.
- Ingress: Azure Front Door Premium + WAF policy (or Application Gateway WAF_v2 / Application Gateway for Containers). TLS 1.2+ everywhere, certificates automated.
- DNS: Azure DNS + Azure Private DNS zones (Private Link zones in the connectivity subscription).
- Private access to PaaS through Private Link; no public data-plane endpoints for databases, registries, secrets or storage.
- Egress: all internet egress inspected (FQDN allow-lists for build agents and clusters).
- On-premises: ExpressRoute with VPN backup.

## 6. Runtime

| Workload type | Platform | Notes |
|---|---|---|
| Containerised services (default) | Azure Kubernetes Service (AKS) | Node auto-provisioning (managed Karpenter) or AKS Automatic, Azure Linux nodes; multi-AZ; Kyverno; Argo CD; service mesh optional (Istio ambient) |
| Event / batch | Kubernetes jobs, Argo Workflows; managed queues | KEDA for event-driven scaling |
| Serverless (selected) | Azure Functions / Container Apps | Same CI gates and signing |
| Data | Azure Database for PostgreSQL – Flexible Server, Azure Blob Storage | CMK encryption, private endpoints, PITR, cross-region replicas for tier 1 |

Cluster topology: one cluster per environment tier and region (`nonprod`, `prod`), namespaces per team with quotas,
NetworkPolicy default-deny and team-scoped Argo CD projects. Dedicated clusters only for hard isolation (PCI scope, regulated data).

## 7. Environments and promotion

`dev` (auto-deploy on merge) → `test` (integration, DAST) → `staging` (prod-like, performance) → `prod` (change-controlled,
canary). The same image digest is promoted; configuration differs only in environment overlays.

## 8. Tenancy

A tenant (product team) gets: Git org team and repositories, subscriptions per environment (vended), namespaces and quotas,
Argo CD project, Vault / secret paths, Datadog team and monitors, PagerDuty service, ServiceNow assignment group and CMDB
service, budget and cost tags. All tenancy is declared as code and created by the onboarding golden path.

## 9. Observability

OpenTelemetry everywhere; Datadog as the primary backend; Azure Monitor (Container insights, managed Prometheus, Application Insights), Azure Managed Grafana for cloud-native signals; Splunk for security
and long-term log analytics. Standard dashboards and SLO templates per golden path.

## 10. Disaster recovery

| Tier | Strategy | RTO / RPO |
|---|---|---|
| Tier 1 | Warm standby in the paired region (East US 2 (primary) / Central US (DR)); data replicated; GitOps re-creates workloads | 4 h / 15 min |
| Tier 2 | Backup and restore to the DR region | 24 h / 4 h |
| Tier 3 | Backup and restore | 72 h / 24 h |

Backups: Azure Backup (Backup vault with immutability + soft delete, cross-region restore), Azure Backup for AKS / Velero. Restores are tested quarterly (RB-14).

## 11. Key decisions (ADRs)

| ADR | Decision | Alternatives considered |
|---|---|---|
| 001 | GitHub Enterprise Cloud for code and CI | Azure DevOps, Azure DevOps Pipelines + Azure Repos (common in Microsoft-centric enterprises) |
| 002 | HCP Terraform for IaC runs and policy | Terraform OSS + Atlantis, Spacelift, Env0 |
| 003 | Azure Kubernetes Service (AKS) as the default runtime | Azure Container Apps (simpler, PaaS) |
| 004 | Argo CD for GitOps | Flux |
| 005 | Datadog for observability | Dynatrace, New Relic, Grafana stack |
| 006 | Wiz + Defender for Cloud for cloud security posture | Prisma Cloud, Orca |
| 007 | Backstage for the portal | Port, Cortex, Spotify Portal (managed Backstage) |
