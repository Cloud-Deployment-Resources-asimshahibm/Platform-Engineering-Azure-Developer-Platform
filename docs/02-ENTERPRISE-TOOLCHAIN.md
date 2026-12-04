# Enterprise Toolchain — Azure Developer Platform

Tools chosen for each capability, with the common alternatives large enterprises use. Pick the column your organisation
already licenses; the platform design and controls stay the same.

| Capability | Reference choice | Azure-native component | Common alternatives |
|---|---|---|---|
| Workforce identity / SSO | Microsoft Entra ID | Microsoft Entra ID | Okta, Ping Identity |
| Privileged access | Entra Privileged Identity Management | — | CyberArk, BeyondTrust |
| Planning / docs | Jira, Confluence | — | Azure Boards, ServiceNow SPM, Notion |
| Source control | GitHub Enterprise Cloud | — | Azure DevOps, Bitbucket |
| CI | GitHub Actions (larger / self-hosted runners in private network) | Azure DevOps Pipelines + Azure Repos | Jenkins, GitLab CI, CircleCI |
| AI coding assistant | GitHub Copilot Business/Enterprise | GitHub Copilot (Microsoft) | Claude Code, Cursor |
| Code quality / SAST | SonarQube Server + GitHub CodeQL | — | Checkmarx, Veracode, Semgrep |
| SCA / licences | Snyk + Dependabot | Defender for Cloud vulnerability assessment (images) | Mend, Black Duck, JFrog Xray |
| Secrets in code | GitHub secret scanning (push protection) + gitleaks | — | GitGuardian |
| IaC | Terraform (HCP Terraform) | Bicep, ARM | OpenTofu + Spacelift / Env0 |
| IaC scanning | Checkov, Trivy config, Sentinel / OPA | Azure Policy | Wiz IaC, Prisma Cloud |
| Artifact management | JFrog Artifactory (+ Xray, Curation) | Azure Container Registry | Sonatype Nexus, GitHub Packages |
| Supply-chain integrity | Syft, cosign, SLSA provenance (GitHub attestations) | Notation + Key Vault | Chainguard, Sigstore policy-controller |
| Container runtime | Azure Kubernetes Service (AKS) | — | OpenShift (ROSA / ARO), Rancher |
| GitOps / CD | Argo CD + Argo Rollouts | — | Flux + Flagger, Harness, Spinnaker |
| Kubernetes policy | Kyverno | Azure Policy for AKS (Gatekeeper) | OPA Gatekeeper |
| Secrets management | HashiCorp Vault Enterprise | Azure Key Vault | CyberArk Conjur, Akeyless |
| Cloud security posture (CNAPP) | Wiz | Microsoft Defender for Cloud (CSPM + Defender for Containers/Servers/Storage/Key Vault/Databases) | Prisma Cloud, Orca, Microsoft Defender |
| Endpoint / workload protection | CrowdStrike Falcon (+ Falco OSS) | Defender for Containers / Servers | SentinelOne, Sysdig Secure |
| DAST / API security | OWASP ZAP, Burp Suite Enterprise | — | Invicti, StackHawk |
| SIEM / SOAR | Microsoft Sentinel | Microsoft Sentinel | Google SecOps, Elastic Security |
| Observability | Datadog + OpenTelemetry | Azure Monitor (Container insights | Dynatrace, New Relic, Grafana Cloud |
| Logs (security / long-term) | Splunk | Activity Log | Elastic, Sumo Logic |
| On-call / incidents | PagerDuty | — | Opsgenie, ServiceNow ITOM, incident.io |
| ITSM / CMDB / change | ServiceNow (ITSM, DevOps Change Velocity, CMDB, Vulnerability Response) | — | Jira Service Management, BMC Helix |
| ChatOps | Slack or Microsoft Teams | — | — |
| Developer portal | Backstage | Azure deployment environments / template specs | Port, Cortex, Spotify Portal |
| FinOps | Cost Management + Billing (FOCUS exports + OpenCost / Kubecost | Cost Management + Billing (FOCUS exports, budgets, anomaly alerts), AKS cost analysis add-on, Azure Advisor | Apptio Cloudability, Vantage |
| Backup / DR | Azure Backup + Velero | — | Veeam (Kasten K10), Commvault |

## Adoption facts

| Tool | Used for | Adoption fact | Source |
|---|---|---|---|
| **ServiceNow** | ITSM, change, CMDB, incident, vulnerability response | ~90% of the Fortune 500 use ServiceNow (as of May 2026) | [source](https://s205.q4cdn.com/916135447/files/doc_downloads/2026/07/Q2-2026-Fact-Sheet-final.pdf) |
| **GitHub Enterprise** | Source control, Actions CI, Advanced Security, Copilot | Used by more than 90% of the Fortune 100 | [source](https://github.com/newsroom) |
| **Atlassian Jira / Confluence** | Planning, backlog, documentation | Atlassian has 350,000+ customers including 80% of the Fortune 500 (Q2 FY26) | [source](https://www.atlassian.com/blog/announcements/shareholder-letter-q2fy26) |
| **HashiCorp Terraform / Vault (IBM)** | Infrastructure as code, secrets, PKI | HashiCorp served 85% of Fortune 500 companies at the time of the IBM acquisition | [source](https://www.itpro.com/uk/business/acquisition/ibm-hashicorp-acquisition-complete) |
| **Splunk (Cisco)** | SIEM, log analytics | 92 of the Fortune 100 were Splunk clients (2020); acquired by Cisco in March 2024 | [source](https://wikipedia.com/wiki/Splunk) |
| **CrowdStrike Falcon** | EDR / XDR, cloud workload protection | 74,000+ organisations including 62% of the Fortune 500 | [source](https://www.scawardseurope.com/finalists/crowdstrike-18a) |
| **Wiz (Google)** | CNAPP: CSPM, CWPP, vulnerability, IaC, DSPM | The cloud security platform behind 65% of the Fortune 100 | [source](https://www.wiz.io/customers) |
| **PagerDuty** | On-call, incident response | Used by approximately two-thirds of the Fortune 100 and nearly half of the Fortune 500 | [source](https://pulse2.com/pagerduty-arr-crosses-500-million-as-free-cash-flow-reaches-32-8-million-and-gaap-profitability-streak-hits-five-quarters/) |
| **Datadog** | Observability: infrastructure, APM, logs, RUM | 48% of the Fortune 500 were Datadog customers as of December 2025 | [source](https://www.builtinchicago.org/company/datadog/faq/stability-growth) |
| **Backstage (CNCF)** | Internal developer portal framework | Used by 3,400+ organisations, 89% share among IDP frameworks (Jan 2026) | [source](https://roadie.io/backstage-spotify/) |
| **Okta** | Workforce identity, SSO, lifecycle | Among Okta's Fortune 500 customers, Microsoft 365 is the most popular app and Salesforce second (Businesses at Work 2024) | [source](https://www.okta.com/sites/default/files/2024-04/Okta-2024_Businesses_at_Work.pdf) |

Figures are as published by the vendors or the cited source at the date shown; check the source before quoting them externally.
