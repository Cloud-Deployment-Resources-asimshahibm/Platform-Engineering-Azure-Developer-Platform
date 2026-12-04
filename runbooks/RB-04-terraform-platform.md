# RB-04 · Terraform platform: HCP Terraform, module registry and policy

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 1 Foundation |
| **Owner** | Cloud foundation |
| **Duration** | 2 weeks |
| **Approvals** | Platform architecture |

## Prerequisites

- RB-01–RB-02 complete. HCP Terraform (or Terraform Enterprise) organisation; GitHub App installed for VCS.

## Procedure

1. **Organisation layout:** projects per business unit; workspaces per stack and environment (`<app>-<component>-<env>`);
   workspace naming and tags enforced by the workspace-vending module (`tfe` provider).
2. **Dynamic provider credentials:** configure workload identity between HCP Terraform and Azure:
   a user-assigned managed identity per workspace with a federated credential for `app.terraform.io` (subject `organization:<org>:project:<p>:workspace:<w>:run_phase:plan|apply`); set `TFC_AZURE_PROVIDER_AUTH=true` and `TFC_AZURE_RUN_CLIENT_ID`.
   Separate plan and apply identities; plan is read-only.
3. **Private module registry:** publish platform modules from `terraform-azure-<name>` repositories by semantic-version tags:
   network spoke, Azure Kubernetes Service cluster, database, object storage, queue, DNS record, IAM / identity for workloads. Each module has
   examples, tests (`terraform test`), Checkov in CI and a CHANGELOG.
4. **No-code modules** for the most common requests (bucket/container, database, queue) so the portal can provision through the HCP
   Terraform API without users writing HCL.
5. **Policy sets** (Sentinel or OPA) applied org-wide and per project: required tags, encryption with CMK, approved regions and SKUs,
   no public network access, no wildcard IAM, cost guardrails (cost estimation threshold → soft-mandatory override with approval).
6. **Run tasks:** Checkov / Wiz IaC / Snyk IaC as run tasks after plan (mandatory for prod).
7. **VCS workflow:** speculative plans on PR; apply on merge; prod workspaces require manual apply confirmation by a second person.
8. **Drift detection and health assessments** enabled on all prod workspaces; notifications to Slack/Teams and ServiceNow.
9. **State security:** state access restricted to the workspace; remote state sharing explicit; audit trail streamed to the SIEM.

## Verification

- A PR to a test stack shows plan, cost estimate, policy results and run-task results in the PR checks.
- A non-compliant change (public storage, missing tags) is blocked by policy.
- Drift introduced manually in a sandbox is reported within 24 hours.

## Rollback

Revert the Terraform commit and apply. Workspace configuration itself is managed as code (`tfe` provider) and reverted the same way.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
