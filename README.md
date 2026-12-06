# Cloud DevOps & Platform Engineering Series: 
===============================================
Design and Implementation of Enterprise "Developer Platform" and "Self-Service Portal" on AWS and Azure Platforms

## Part 3 of 4 — Enterprise Developer Platform on Azure:
=========================================================
Design, production runbooks and a deployment-ready POC

**An enterprise Internal Developer Platform (IDP) on Microsoft Azure, designed for production at Fortune 500 scale.**

**Series:** [1. AWS Developer Platform](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-AWS-Developer-Platform) · [2. AWS Self-Service Portal](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-AWS-Self-Service-Portal) · [3. Azure Developer Platform](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-Azure-Developer-Platform) · [4. Azure Self-Service Portal](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-Azure-Self-Service-Portal)

---

## 1. High-level overview

![Azure developer platform architecture](diagrams/dp-architecture.png)

The developer platform is the set of shared capabilities that every product team builds on: a Azure landing zone,
identity, networking, infrastructure as code, CI/CD with security gates, a software supply chain, a Kubernetes runtime,
GitOps delivery, secrets, observability, ITSM integration, FinOps and disaster recovery. It is offered **as a product**
through golden paths and a self-service portal ([companion repository](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-Azure-Self-Service-Portal)).

| Plane | What it provides | Main tools (Azure edition) |
|---|---|---|
| **Developer control plane** | Where developers work: portal, code, planning, docs | Backstage portal, GitHub Enterprise Cloud, Jira, Confluence, GitHub Copilot, VS Code / JetBrains |
| **Integration & delivery** | Build, test, scan, package, provision, deploy | GitHub Actions, HCP Terraform, JFrog Artifactory, Azure Container Registry, SonarQube, Snyk, GitHub Advanced Security, Argo CD + Argo Rollouts |
| **Resource plane** | Where workloads run | Azure Kubernetes Service (AKS) with Node auto-provisioning (managed Karpenter) or AKS Automatic, Azure Linux nodes, Azure Database for PostgreSQL – Flexible Server, Azure Blob Storage, Front Door + WAF + App Gateway |
| **Security plane** | Identity, secrets, policy, detection, response | Microsoft Entra ID, HashiCorp Vault, Azure Key Vault, Defender for Cloud · Wiz, CrowdStrike Falcon, Microsoft Sentinel, Kyverno, OPA |
| **Observability & operations** | Telemetry, SLOs, on-call, change, incidents | Datadog, OpenTelemetry, Azure Monitor (Container insights, Splunk, PagerDuty, ServiceNow ITSM/CMDB |
| **Foundation** | Accounts, network, audit, cost, backup | Management groups / Azure Landing Zones, Hub-spoke / Virtual WAN + Azure Firewall, Azure DNS + Azure Private DNS zones, central audit logging, Cost Management + Billing (FOCUS exports, Azure Backup |

The tool choices reflect what large enterprises actually run. A few adoption facts:
ServiceNow is used by about 90 % of the Fortune 500; GitHub by more than 90 % of the Fortune 100; Atlassian by 80 % of the
Fortune 500; HashiCorp by 85 % of the Fortune 500; Wiz by 65 % of the Fortune 100; CrowdStrike by 62 % of the Fortune 500;
Datadog by 48 % of the Fortune 500; PagerDuty by about two-thirds of the Fortune 100. Sources and details are in
[docs/02-ENTERPRISE-TOOLCHAIN.md](docs/02-ENTERPRISE-TOOLCHAIN.md).

---

## 2. Summary

**Problem.** Product teams in large enterprises lose weeks to tickets, hand-offs and inconsistent tooling before a single
line of code reaches production, while security, audit and cost controls are applied late and unevenly.

**Solution.** An Azure developer platform run by a platform team as an internal product. It provides:

- **Secure foundation:** Management groups / Azure Landing Zones with Azure Policy; Microsoft Entra ID SSO with MFA and just-in-time privilege; hub-and-spoke networking with central egress inspection; organisation-wide audit logs.
- **Everything as code:** Terraform modules in a private registry, run by HCP Terraform with policy checks; GitOps with Argo CD for Kubernetes.
- **Paved CI/CD:** reusable GitHub Actions workflows with GitHub OIDC (no stored cloud keys) and security gates at every stage: secrets, SAST, SCA, licences, IaC, container and DAST scanning; SBOM, signing and provenance.
- **Production runtime:** Azure Kubernetes Service (AKS) with Node auto-provisioning (managed Karpenter) or AKS Automatic, Azure Linux nodes, Microsoft Entra Workload ID, policy enforcement (Kyverno + cloud policy), progressive delivery (Argo Rollouts).
- **Operations built in:** Datadog + OpenTelemetry observability and SLOs, Microsoft Sentinel SIEM, PagerDuty on-call, ServiceNow change/incident/CMDB integration, FinOps showback and budgets, backup and cross-region DR.
- **Self-service:** golden paths exposed in a Backstage portal (companion repo).

**Security end to end.** Developers get findings in the IDE and pull request. Pipelines block on critical/high fixable
vulnerabilities, leaked secrets and policy violations. Only signed images built by the platform pipeline are admitted to
clusters. Runtime threats are detected by Defender for Cloud, CrowdStrike and Falco. All findings flow into one
vulnerability-management process with SLAs (critical 7 days, high 30 days) tracked in ServiceNow / Jira.

**Delivery.** About 9 months to general availability in six phases: discovery, foundation, paved road, runtime,
operations, scale and GA. The platform team is about 12–15 engineers, run with product management. Success is measured
by DORA metrics, time to first production deploy, golden-path adoption, vulnerability SLA compliance and developer
satisfaction.

**This repository** contains the high-level design, enterprise toolchain, project plan, DevSecOps and vulnerability-management
model, and **15 implementation runbooks** that take an enterprise from an empty organisation to a production platform.

---

## 3. Step-by-step workflows (end to end, with security at every stage)

![SDLC stages](diagrams/dp-sdlc-stages.png)

### Stage 0 — Plan and design
1. Product owner creates an epic in **Jira**; the architecture decision record (ADR) and design live in **Confluence** or the repo (`docs/adr/`).
2. **Threat model** for new services or significant changes (STRIDE template, Microsoft Threat Modeling Tool or OWASP Threat Dragon); security champion reviews; resulting controls become Jira stories.
3. Data classification recorded in the service's `catalog-info.yaml` (public / internal / confidential / restricted). It drives the required controls (encryption, private connectivity, DLP).

*Security:* threat modelling, data classification, security requirements as backlog items.

### Stage 1 — Code
1. Developer creates the repository from a golden-path template (portal) or clones an existing one; branch from `main`.
2. IDE with **GitHub Copilot** (enterprise policies: public-code filter on, content exclusions for sensitive repos), **SonarQube for IDE** and **Snyk** IDE plugins for real-time findings.
3. **pre-commit** hooks: `gitleaks`, formatters, linters, `terraform fmt`/`tflint`, `hadolint`.
4. **GitHub secret scanning with push protection** blocks known credential formats before they reach the server.

*Security:* shift-left feedback in the IDE; secrets blocked at push.

### Stage 2 — Pull request and continuous integration
1. Developer opens a PR. **Branch rulesets** require reviews (CODEOWNERS), passing status checks, signed commits and linear history; no direct pushes to `main`.
2. The repository's workflow calls the platform's **reusable workflow** (`org/platform-workflows/.github/workflows/ci.yml@vX`), so teams cannot remove gates:
   - build and unit tests, with coverage published to **SonarQube** (quality gate: no new critical issues, coverage ≥ threshold);
   - **SAST**: GitHub **CodeQL** (Advanced Security) and SonarQube rules;
   - **SCA and licences**: **Snyk Open Source** / **Dependabot** + dependency review (blocks known-vulnerable or disallowed-licence dependencies);
   - **secrets**: GitHub secret scanning + `gitleaks` on the diff;
   - **IaC**: **Checkov** / **Trivy config** on Terraform, Helm and Kubernetes manifests; **Kyverno CLI** against rendered charts;
   - **workflow security**: `actionlint`, `zizmor`; third-party actions pinned by commit SHA.
3. Findings are annotated on the PR; SARIF uploaded to GitHub code scanning; the gate result is a required check.

*Security:* SAST, SCA, licence, secrets, IaC and pipeline-security gates; mandatory peer review.

### Stage 3 — Build, package and sign
1. On merge, the build job assumes a short-lived Azure identity through **GitHub OIDC → federated credential on a user-assigned managed identity per repository/environment**.
2. Container image built from **approved, minimal base images** (distroless or Chainguard, rebuilt weekly) pulled through **JFrog Artifactory** remote repositories (dependency firewall with JFrog Xray / Curation).
3. Image scanned **before push**: **Trivy** + **Snyk Container**. Fixable CRITICAL/HIGH fail the build.
4. **Syft** SBOM (SPDX/CycloneDX); **cosign** keyless signature; **SLSA build provenance** (GitHub artifact attestations); push **by digest** to **Azure Container Registry + JFrog Artifactory**. Defender for Cloud vulnerability assessment and Wiz scan the registry continuously.

*Security:* trusted base images, dependency firewall, image scanning, SBOM, signing, provenance.

### Stage 4 — Provision infrastructure (when the change includes infrastructure)
1. Terraform change in a PR → **HCP Terraform** speculative plan posted to the PR, with a cost estimate.
2. **Policy as code**: Sentinel or OPA policies (encryption, tagging, approved regions and SKUs, no public endpoints) plus Checkov; **Azure Policy** prevent non-compliant changes at the cloud API as a backstop.
3. Approval: CODEOWNERS for the module; production workspaces require a second approver (platform or service owner).
4. Apply runs in HCP Terraform with workload-identity credentials (dynamic provider credentials), never with long-lived keys. Drift detection runs daily.

*Security:* policy-as-code before apply, preventive cloud guardrails, separation of duties, audited runs.

### Stage 5 — Deploy to non-production
1. CI updates the image digest in the environment's GitOps repository (PR auto-merged for dev).
2. **Argo CD** syncs to the dev/test cluster. **Kyverno** admission verifies the **cosign signature** (issuer = GitHub OIDC, subject = the platform build workflow), requires digests, enforces Pod Security *restricted*, resource limits and allowed registries; cloud policy for Kubernetes provides the baseline.
3. Automated tests: integration, contract (Pact), performance (k6), accessibility; **DAST** with **OWASP ZAP** (or Burp Suite Enterprise) against the deployed app; API security tests for OpenAPI specs.
4. Ephemeral preview environments for PRs where needed (namespace per PR, auto-deleted).

*Security:* admission control, runtime least privilege, DAST and API testing.

### Stage 6 — Change and release to production
1. Release is a PR promoting the **same digest** to the prod GitOps path (no rebuild).
2. The pipeline creates or updates a **ServiceNow change request** through the DevOps Change Velocity integration, attaching test results, scan summaries, SBOM and approvals:
   - **standard change** (pre-approved) for golden-path services with passing gates and a good change-success record;
   - **normal change** with CAB approval for high-risk changes.
3. Re-verification gate: signature, provenance, fresh vulnerability scan with today's database, no open critical findings, DAST passed.
4. **Argo Rollouts** canary (5 % → 25 % → 100 %) with automated analysis on Datadog SLO metrics; automatic rollback on breach. Deployments only inside the change window; freeze calendar enforced.
5. ServiceNow change closed automatically with the deployment record; CMDB updated (service ↔ deployment ↔ infrastructure).

*Security:* change governance, re-verification, progressive exposure, audit trail.

### Stage 7 — Operate and observe
1. **OpenTelemetry** SDKs and collectors send traces, metrics and logs to **Datadog** (APM, infrastructure, log management, RUM); Azure Monitor (Container insights covers cloud-native metrics.
2. SLOs per service (availability, latency) with multi-window burn-rate alerts → **PagerDuty** → on-call; incidents mirrored in **ServiceNow**; ChatOps in Slack / Microsoft Teams.
3. Runtime security: **CrowdStrike Falcon** sensor (nodes) and **Falco** (container syscalls), **Defender for Cloud** threat detection, **Wiz** runtime sensor where licensed; network policies default-deny.
4. Security telemetry (audit logs, flow logs, IdP sign-ins, EDR, WAF) → **Microsoft Sentinel**; detections mapped to MITRE ATT&CK; SOAR playbooks for containment.

*Security:* runtime detection, SIEM correlation, least-privilege network, on-call response.

### Stage 8 — Vulnerability management and compliance (continuous)
1. Findings from all scanners (CodeQL, SonarQube, Snyk, Trivy, Defender for Cloud vulnerability assessment, Wiz, CrowdStrike Spotlight) are de-duplicated and prioritised by **exploitability and exposure**: CVSS + EPSS + CISA KEV + internet exposure + data sensitivity.
2. Tickets are created automatically in **ServiceNow Vulnerability Response** (or Jira) with owner from the service catalog. SLAs: **critical 7 days, high 30 days, medium 90 days**; KEV-listed and internet-exposed findings are expedited.
3. Fixes flow through the normal pipeline (Stages 2–6); base-image updates rebuild all dependants automatically (Renovate).
4. Exceptions: time-bound risk acceptance with compensating controls, approved by the security owner, recorded in ServiceNow GRC; expiry re-opens the finding.
5. Continuous compliance: Defender for Cloud / Wiz benchmarks (CIS, NIST 800-53, PCI DSS, SOC 2, ISO 27001) and evidence exported for audits.

### Stage 9 — Incident, learn, improve
1. PagerDuty incident → incident commander → status page and ServiceNow major-incident record.
2. Blameless post-incident review within 5 working days; actions tracked in Jira; the platform adds tests, policies or alerts.
3. Monthly platform review of DORA metrics, SLOs, vulnerability SLA compliance, cost and developer-satisfaction survey results; roadmap adjusted.

Detailed controls per stage: [docs/04-DEVSECOPS-AND-VULNERABILITY-MANAGEMENT.md](docs/04-DEVSECOPS-AND-VULNERABILITY-MANAGEMENT.md).

![DevSecOps pipeline](diagrams/dp-devsecops-pipeline.png)

---

## 4. Implementation runbooks (production, enterprise level)

Run in order; each runbook has prerequisites, numbered steps with commands, verification, rollback and evidence.

| # | Runbook | Phase |
|---|---|---|
| [RB-01](runbooks/RB-01-landing-zone-foundation.md) | Landing zone foundation (Management groups / Azure Landing Zones) | 1 Foundation |
| [RB-02](runbooks/RB-02-identity-sso-privileged-access.md) | Identity, SSO and privileged access (Microsoft Entra ID) | 1 Foundation |
| [RB-03](runbooks/RB-03-network-hub-dns-egress.md) | Network hub, DNS and egress inspection | 1 Foundation |
| [RB-04](runbooks/RB-04-terraform-platform.md) | Terraform platform: HCP Terraform, module registry, policy | 1 Foundation |
| [RB-05](runbooks/RB-05-source-control-and-ci.md) | GitHub Enterprise, rulesets, Advanced Security, reusable CI | 2 Paved road |
| [RB-06](runbooks/RB-06-software-supply-chain.md) | Software supply chain: Artifactory, registry, SBOM, signing | 2 Paved road |
| [RB-07](runbooks/RB-07-kubernetes-platform.md) | Kubernetes platform (Azure Kubernetes Service (AKS)) baseline | 3 Runtime |
| [RB-08](runbooks/RB-08-gitops-progressive-delivery.md) | GitOps and progressive delivery (Argo CD, Argo Rollouts) | 3 Runtime |
| [RB-09](runbooks/RB-09-secrets-keys-certificates.md) | Secrets, keys and certificates | 3 Runtime |
| [RB-10](runbooks/RB-10-observability-slos.md) | Observability and SLOs (Datadog, OpenTelemetry) | 4 Operations |
| [RB-11](runbooks/RB-11-security-operations-vulnerability-management.md) | Security operations and vulnerability management | 4 Operations |
| [RB-12](runbooks/RB-12-itsm-change-incident.md) | ITSM integration: ServiceNow change, CMDB, PagerDuty | 4 Operations |
| [RB-13](runbooks/RB-13-finops.md) | FinOps: tagging, cost allocation, budgets, showback | 5 Scale |
| [RB-14](runbooks/RB-14-backup-dr.md) | Backup and disaster recovery | 5 Scale |
| [RB-15](runbooks/RB-15-production-readiness-go-live.md) | Production readiness review and go-live | 6 GA |

## 5. POC implementation (deployment-ready)

A working, cost-bounded proof of concept of this design lives in **[poc/](poc/README.md)** — one command builds it in a sandbox Azure subscription:

| Layer | What the POC deploys |
|---|---|
| Terraform | VNet + NSG, AKS (Cilium, Entra RBAC, workload identity, node auto-provisioning), ACR, GitHub OIDC identity, Key Vault, Log Analytics |
| GitOps (Argo CD app-of-apps) | Envoy Gateway (Gateway API), Kyverno policies, External Secrets, kube-prometheus-stack, tenant namespaces, sample-api |
| CI (GitHub Actions) | gitleaks → tests → bandit → pip-audit → hadolint → Trivy config and image (scan before push) → Syft SBOM → cosign keyless signing → GitOps PR |
| Admission | Kyverno: approved registry only, signed images only, restricted pod security, resource limits |

```bash
cd poc && make bootstrap && make deploy && make verify   # make destroy when finished
```

![POC architecture](diagrams/poc-architecture.png)

The companion portal POC runs on top of this cluster: [Azure Self-Service Portal → poc/](https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-Azure-Self-Service-Portal/tree/main/poc).

## 6. Documents

| Document | Contents |
|---|---|
| [docs/01-HIGH-LEVEL-DESIGN.md](docs/01-HIGH-LEVEL-DESIGN.md) | Capability map, reference architecture, landing zone, identity, network, runtime, data, environments, tenancy, NFRs, DR |
| [docs/02-ENTERPRISE-TOOLCHAIN.md](docs/02-ENTERPRISE-TOOLCHAIN.md) | Tool per capability with alternatives and adoption facts (sourced) |
| [docs/03-PROJECT-PLAN.md](docs/03-PROJECT-PLAN.md) | Phases, timeline, workstreams, team, RACI, budget, KPIs, risks, governance |
| [docs/04-DEVSECOPS-AND-VULNERABILITY-MANAGEMENT.md](docs/04-DEVSECOPS-AND-VULNERABILITY-MANAGEMENT.md) | Security controls per stage, gates, vulnerability SLAs, exceptions, compliance mapping |
| [diagrams/](diagrams/) | Architecture, SDLC stages, DevSecOps pipeline, landing zone, and four process swimlanes |

## 7. Repository layout

```text
README.md                     overview → summary → workflows → runbooks
docs/                         design, toolchain, plan, DevSecOps
runbooks/                     RB-01 … RB-15 implementation runbooks
examples/                     starter Terraform, workflows, policies, Kubernetes manifests
diagrams/                     PNG diagrams
docs/diagrams/                diagram generator (spec.json + icons)
```

## 8. Sources

Adoption facts: see [docs/02-ENTERPRISE-TOOLCHAIN.md](docs/02-ENTERPRISE-TOOLCHAIN.md#adoption-facts). Platform-engineering trend:
Gartner expects 80 % of large software engineering organisations to have platform teams by 2026
([cloudmagazin, Apr 2026](https://www.cloudmagazin.com/en/2026/04/20/platform-engineering-2026-how-backstage-golden-paths-and/)).

> Product names are trademarks of their owners. Tool choices are a reference design. Substitute equivalents your
> organisation already licenses (for example GitLab for GitHub, Dynatrace or New Relic for Datadog), keeping the same controls.
