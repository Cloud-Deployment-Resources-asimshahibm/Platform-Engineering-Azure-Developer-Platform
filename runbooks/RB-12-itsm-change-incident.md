# RB-12 · ITSM integration: ServiceNow change, CMDB, incident and PagerDuty

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 4 Operations |
| **Owner** | ITSM engineer + SRE |
| **Duration** | 2–3 weeks |
| **Approvals** | Change advisory board (CAB) chair; operations |

## Prerequisites

- ServiceNow ITSM with DevOps Change Velocity; PagerDuty; service catalog (portal repo) available.

## Procedure

1. **CMDB:** application services and their CIs (Azure Kubernetes Service clusters, namespaces, databases, subscriptions) populated by
   ServiceNow Discovery / Service Graph Connectors for Azure; ownership synchronised from the Backstage catalog (`spec.owner`, `app-id`).
2. **DevOps Change Velocity:** connect GitHub (tool connection), map repositories to applications; `release.yml` calls the
   ServiceNow DevOps GitHub actions to create the change and wait for approval:
   ```yaml
   - uses: ServiceNow/servicenow-devops-change@<sha>
     with:
       devops-integration-token: ${{ secrets.SN_DEVOPS_TOKEN }}   # or OAuth; stored in the prod environment
       instance-url: ${{ vars.SN_INSTANCE_URL }}
       tool-id: ${{ vars.SN_TOOL_ID }}
       context-github: ${{ toJSON(github) }}
       job-name: release
       change-request: '{"setCloseCode":"true","attributes":{"short_description":"Release ${{ github.repository }}"}}'
   ```
3. **Change models:** standard (pre-approved) for golden-path services with passing gates and change-success rate ≥ 95 %; normal
   (CAB) for others; emergency with retrospective approval. Change policies evaluate test, scan and approval evidence automatically.
4. **Freeze calendar** in ServiceNow drives Argo CD sync windows (scheduled job writes the windows to Git).
5. **Incident:** PagerDuty services per production service (from the onboarding golden path), escalation policies, ServiceNow
   bidirectional integration (PagerDuty incidents ↔ ServiceNow incidents), status page; major-incident process.
6. **Problem and post-incident review** records linked to Jira actions.

## Verification

- A test release creates a change with evidence attached, auto-approved for a standard change, closed on successful deploy.
- A PagerDuty incident creates a ServiceNow incident with the correct CI and assignment group.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
