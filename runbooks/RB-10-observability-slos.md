# RB-10 · Observability and SLOs (Datadog, OpenTelemetry)

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 4 Operations |
| **Owner** | SRE |
| **Duration** | 3 weeks |
| **Approvals** | SRE lead |

## Prerequisites

- RB-07 complete; Datadog organisation with SSO/SCIM; PagerDuty account.

## Procedure

1. **Collection:** Datadog Agent (DaemonSet + Cluster Agent) on every cluster via Helm/Argo CD; OpenTelemetry Collector gateway for
   OTLP from applications; cloud integration for Azure Monitor (Container insights metrics (Azure Monitor integration); log pipelines with
   sensitive-data scanner and exclusion filters.
2. **Unified tagging:** `env`, `service`, `version`, `team` on every signal (from Kubernetes labels); enforced by Kyverno.
3. **Golden-path instrumentation:** templates include OTel SDK auto-instrumentation, structured JSON logs with trace ids, RED metrics.
4. **Dashboards as code** (Terraform `datadog` provider): service overview, Kubernetes cluster, golden signals, cost per service.
5. **SLOs:** availability and latency SLOs per tier-1/2 service (e.g. 99.9 % / p95 < 300 ms over 28 days); monitors on
   multi-window burn rates (2 %/1 h and 5 %/6 h) → PagerDuty (urgent) and Slack/Teams (low).
6. **Alert hygiene:** every page has a runbook link and an owner; noisy monitors reviewed weekly; target < 2 pages per on-call shift.
7. **Cost control:** log indexes with retention tiers, Flex logs / archives to Azure Blob Storage; APM sampling rules; usage attribution by team.
8. **Security signals:** Datadog Cloud SIEM optional; primary SIEM remains Microsoft Sentinel.

## Verification

- A sample service shows traces, metrics and logs correlated by trace id; SLO widget populated.
- A synthetic failure triggers a burn-rate page in PagerDuty with the runbook link.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
