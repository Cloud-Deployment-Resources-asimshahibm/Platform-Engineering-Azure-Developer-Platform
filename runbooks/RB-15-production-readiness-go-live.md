# RB-15 · Production readiness review and go-live

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 6 GA |
| **Owner** | Platform product manager |
| **Duration** | 2–3 weeks |
| **Approvals** | Sponsor, CISO, head of operations |

## Prerequisites

- RB-01 – RB-14 complete; pilot teams in production.

## Production readiness checklist (platform)

| Area | Check | Evidence |
|---|---|---|
| Security | Pen test of the platform edge, portal and CI; findings closed or accepted | Pen-test report |
| Security | Guardrails tested (deny tests), break-glass tested | Test log |
| Reliability | Platform SLOs defined and monitored; on-call rota staffed (24×7 for tier-1 platform services) | PagerDuty schedule |
| Reliability | DR test passed within RTO/RPO | DR report |
| Operations | Runbooks RB-01–RB-15 reviewed; support model (L1 service desk → L2 platform → L3 vendors) documented | Support page |
| Compliance | Control mapping and evidence collection automated (CSPM exports, change records, access reviews) | Audit pack |
| Cost | Budgets and showback live; licence counts reconciled | FinOps report |
| Adoption | Golden paths documented; training completed for pilot and wave-1 teams | LMS records |
| ITSM | Services, CIs and support groups in ServiceNow; standard change models approved by CAB | CAB minutes |

## Go-live steps

1. Readiness review meeting; sign-offs recorded in ServiceNow (change for GA).
2. Announce GA (engineering all-hands, portal banner, docs); open onboarding waves (5–10 teams per wave, 2-week cadence).
3. Hypercare 4 weeks: daily triage of platform issues, office hours, feedback form; weekly metrics.
4. Transition to run: platform backlog prioritised by product manager; quarterly roadmap reviews; monthly steering committee.

## Success measures after GA

DORA metrics, time to first deploy, golden-path adoption, vulnerability SLA compliance, platform SLOs, developer satisfaction
(see [project plan KPIs](../docs/03-PROJECT-PLAN.md#1-objectives-and-kpis)).

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
