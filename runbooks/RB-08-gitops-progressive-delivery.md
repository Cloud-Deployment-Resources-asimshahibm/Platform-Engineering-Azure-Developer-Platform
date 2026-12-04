# RB-08 · GitOps and progressive delivery (Argo CD, Argo Rollouts)

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 3 Runtime |
| **Owner** | Runtime workstream |
| **Duration** | 2 weeks |
| **Approvals** | Platform architecture |

## Prerequisites

- RB-07 complete. GitOps repositories created (`gitops-platform`, `gitops-apps-<bu>`).

## Procedure

1. **Argo CD HA** in a management cluster (hub-and-spoke) managing all workload clusters; SSO through the IdP (OIDC) with
   RBAC mapped to IdP groups; local admin disabled; audit events to the SIEM.
2. **Repository layout:** `clusters/<cluster>/` (platform add-ons via ApplicationSets), `apps/<team>/<service>/<env>/` (Helm values or
   Kustomize overlays). Image references by **digest**, written only by CI.
3. **ApplicationSets** generate Applications per cluster and per team folder; **AppProjects** per team restrict source repos,
   destinations and resource kinds.
4. **Sync policy:** automated + self-heal in dev/test; prod automated with **sync windows** that follow the change calendar
   (deny windows during freezes); manual sync permitted for the platform on-call only.
5. **Argo Rollouts** for tier-1/2 services: canary steps (5 → 25 → 50 → 100 %) with `AnalysisTemplate`s querying Datadog SLO
   metrics (error rate, p95 latency); automatic abort and rollback; traffic shaping through Application Gateway for Containers or a mesh.
6. **Notifications** (Argo CD Notifications) to Slack/Teams and to ServiceNow (deployment records on the change).
7. **Secrets** never in Git: External Secrets references only (RB-09).

## Verification

- Change a value in Git for a dev app → synced within the polling/webhook interval; manual drift in the cluster is reverted.
- A prod sync outside the window is blocked; a failing canary analysis aborts and rolls back automatically.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
