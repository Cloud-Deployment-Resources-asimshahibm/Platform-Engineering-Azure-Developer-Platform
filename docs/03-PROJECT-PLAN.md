# Project Plan — Azure Developer Platform

| | |
|---|---|
| **Programme** | Platform Engineering — Internal Developer Platform on Azure |
| **Duration** | ~9 months to GA (6 phases), then run as a product |
| **Sponsor** | CIO / CTO; product owner: Head of Platform Engineering |
| **Scope** | Landing zone, identity, network, IaC, CI/CD, supply chain, Kubernetes runtime, GitOps, secrets, observability, security operations, ITSM, FinOps, DR |
| **Out of scope** | Application migration (separate waves), end-user computing, data platform (consumes this platform) |

## 1. Objectives and KPIs

| KPI | Baseline | Target (6 months after GA) |
|---|---|---|
| Lead time for changes (DORA) | measured in phase 0 | < 1 day for golden-path services |
| Deployment frequency (DORA) | measured | daily or better per service |
| Change failure rate (DORA) | measured | < 15 % |
| Time to restore (DORA) | measured | < 1 hour (tier 1) |
| Time to first production deploy (new service) | weeks | < 5 working days |
| New account / subscription provisioning | days–weeks | < 1 hour (vending) |
| Golden-path adoption | 0 % | ≥ 70 % of new services |
| Critical vulnerabilities fixed within SLA | measured | ≥ 95 % |
| Policy-compliant resources (CSPM) | measured | ≥ 95 % |
| Developer satisfaction (quarterly survey) | measured | ≥ 4 / 5 |
| Cost allocated to an owner (tag coverage) | measured | ≥ 98 % |

## 2. Phases and timeline

```text
Month:        1    2    3    4    5    6    7    8    9
Phase 0  Discovery     ████
Phase 1  Foundation         █████████
Phase 2  Paved road                   ████████
Phase 3  Runtime                           ████████
Phase 4  Operations                             ████████
Phase 5  Scale & pilots                               ████████
Phase 6  GA & handover                                       ███
```

| Phase | Duration | Deliverables | Runbooks | Exit criteria |
|---|---|---|---|---|
| **0 Discovery** | 4 weeks | Current-state assessment, developer journey maps, DORA baseline, target architecture, tool licensing decisions, ADRs, security & compliance requirements | — | Architecture and plan approved by the architecture review board and CISO |
| **1 Foundation** | 8 weeks | Management groups / Azure Landing Zones, guardrails, audit logging, identity federation + PIM, network hub, DNS, HCP Terraform + module registry | RB-01 – RB-04 | Landing zone passes security review; first subscription vended by code |
| **2 Paved road** | 7 weeks | GitHub Enterprise config, rulesets, Advanced Security, reusable CI with gates, Artifactory, registry, signing | RB-05 – RB-06 | Pilot repo builds, scans, signs and publishes with zero manual steps |
| **3 Runtime** | 7 weeks | Azure Kubernetes Service (AKS) nonprod + prod clusters, add-ons, Kyverno, Argo CD, Rollouts, secrets, certificates | RB-07 – RB-09 | Pilot service deployed to prod via GitOps with admission verification |
| **4 Operations** | 7 weeks | Datadog + OTel, SLOs, PagerDuty, SIEM integration, vulnerability management, ServiceNow change/CMDB | RB-10 – RB-12 | Pilot service on call with SLOs; standard change automated |
| **5 Scale & pilots** | 7 weeks | FinOps, backup/DR, onboarding of 3–5 pilot teams, portal golden paths (companion repo) | RB-13 – RB-14 | Pilots in production; DR test passed |
| **6 GA & handover** | 3 weeks | Production readiness review, support model, documentation, training, GA announcement | RB-15 | GA sign-off by sponsor, CISO, operations |

## 3. Workstreams and team

| Workstream | Lead | FTE | Key skills |
|---|---|---|---|
| Product management | Platform product manager | 1 | Developer research, roadmap, KPIs |
| Cloud foundation | Cloud architect | 3 | Azure organisation, network, identity, Terraform |
| Developer experience & CI/CD | DevEx lead | 3 | GitHub, Actions, supply chain, templates |
| Runtime | Kubernetes lead | 3 | Azure Kubernetes Service (AKS), Argo CD, Kyverno, service mesh |
| Security engineering | Security architect | 2 | DevSecOps tooling, CSPM, SIEM, IAM |
| Observability & SRE | SRE lead | 2 | Datadog, OTel, SLOs, incident management |
| FinOps | FinOps analyst | 0.5 | Cost allocation, budgets, optimisation |
| ITSM integration | ServiceNow engineer | 0.5 | Change, CMDB, DevOps Change Velocity |
| **Total** | | **~15** | |

## 4. RACI

| Activity | Platform PM | Platform eng. | Security | SRE / Ops | App teams | Arch. board | Finance |
|---|---|---|---|---|---|---|---|
| Platform roadmap | A | R | C | C | C | C | I |
| Landing zone & guardrails | I | R | A | C | I | C | I |
| CI/CD and security gates | C | R | A | I | C | I | I |
| Runtime operations | I | R | C | A | I | I | I |
| Vulnerability remediation | I | C | A (process) | C | R | I | I |
| Change approvals (normal) | I | C | C | A | R | I | I |
| Cost allocation & budgets | C | R | I | I | C | I | A |
| Exceptions / risk acceptance | I | C | A | C | R | C | I |

## 5. Budget (indicative, annual run-rate at ~500 developers)

| Item | Basis | Notes |
|---|---|---|
| Platform team | ~15 FTE | Largest cost; then ~8–10 FTE in run mode |
| GitHub Enterprise + Advanced Security + Copilot | per developer seat | Often in existing enterprise agreement |
| HCP Terraform / Vault | per resource / per client | Or Terraform OSS + Atlantis to reduce cost |
| Datadog | per host + APM + logs ingest | Largest variable tool cost; control with sampling and log pipelines |
| Wiz, CrowdStrike, Snyk, SonarQube, Artifactory | per workload / developer | Check existing enterprise contracts first |
| ServiceNow, PagerDuty, Splunk | existing enterprise licences | Integration effort only |
| Azure infrastructure | clusters, network hub, logging | Network firewall and log ingestion are the main fixed costs |

## 6. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Platform built without developer input → low adoption | High | Discovery interviews, pilot teams in every phase, product manager, adoption KPIs |
| Tool sprawl / licence overlap | Medium | Phase 0 tool rationalisation; ADRs; prefer existing enterprise contracts |
| Security gates slow teams | High | Fast gates (< 10 min CI), clear fix guidance, exception process, measure gate time |
| Landing-zone redesign later | High | Get the organisation/network design right in phase 1; ARB sign-off |
| Kubernetes skills gap | Medium | Golden paths hide complexity; enablement team; training budget |
| Shared-responsibility confusion | Medium | RACI, service catalogue with owners, runbooks |
| Cost overrun on observability | Medium | Telemetry budgets, sampling, log tiers, monthly FinOps review |

## 7. Governance

- Weekly: workstream stand-up; risk and issue log.
- Bi-weekly: sprint review with pilot teams (demo).
- Monthly: steering committee (sponsor, CISO, operations, finance) — KPIs, budget, risks, decisions.
- Architecture review board for ADRs; security design reviews at each phase exit.

## 8. Milestones

| Milestone | Month | Evidence |
|---|---|---|
| M0 Plan approved | 1 | ADRs, plan, budget |
| M1 Landing zone live | 3 | Vended subscription, guardrail tests, audit logs flowing |
| M2 Paved road live | 4.5 | Pilot repo signed artefact in registry |
| M3 First prod deploy via GitOps | 6 | Argo CD sync + Kyverno verification record |
| M4 Operational readiness | 7.5 | SLOs, on-call, change automation |
| M5 Pilots live + DR tested | 8.5 | DR test report |
| M6 GA | 9 | Readiness review sign-off |
