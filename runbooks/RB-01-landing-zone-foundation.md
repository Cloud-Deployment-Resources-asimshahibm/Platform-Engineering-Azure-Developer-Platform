# RB-01 · Landing zone foundation

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 1 Foundation |
| **Owner** | Cloud foundation workstream |
| **Duration** | 2–3 weeks |
| **Approvals** | Architecture review board; CISO for guardrail baseline |

## Prerequisites

- Executive approval of the target structure (Platform (Management, Connectivity, Identity), Landing zones (Corp, Online), Sandbox, Decommissioned).
- Billing / enterprise agreement in place; approved region list; tagging standard agreed.
- Break-glass procedure approved by security.

## Target structure

```text
Tenant Root Group
└── <org>                            (intermediate root: ALZ policies assigned here)
    ├── Platform
    │   ├── Management               Log Analytics, Automation, Defender, Sentinel
    │   ├── Connectivity             hub VNets / Virtual WAN, Azure Firewall, Private DNS zones
    │   └── Identity                 domain controllers (if any), identity tooling
    ├── Landing zones
    │   ├── Corp                     private workloads (no public endpoints)
    │   └── Online                   internet-facing workloads
    ├── Sandbox                      time-boxed experiments, budget-capped
    └── Decommissioned               cancelled subscriptions (deny-all)
```

## Procedure

1. **Secure the tenant.** Two cloud-only break-glass Global Administrator accounts (FIDO2, excluded from Conditional Access,
   monitored); enable Entra ID P2 / ID Governance; enforce MFA for all admins.
2. **Bootstrap with the ALZ IaC accelerator** (Terraform, Azure Verified Modules) from a workstation or Cloud Shell:
   ```powershell
   Install-Module -Name ALZ
   Deploy-Accelerator -inputs "inputs.yaml"     # iac_type: terraform, bootstrap: github, starter: platform_landing_zone
   ```
   The accelerator creates the bootstrap identities with GitHub OIDC federation, the state storage and the GitHub repositories and
   workflows that deploy the platform landing zone (management groups, policies, management and connectivity resources).
3. **Review the ALZ policy assignments** before the first apply: keep the defaults (deny public IP on Corp, deploy diagnostic
   settings, Defender plans, deny classic resources, require TLS 1.2, deny RDP/SSH from internet) and set enforcement for the
   assignments you are not ready for to `DoNotEnforce` (audit first, then enforce).
4. **Apply** through the generated GitHub workflows (plan on PR, apply on merge with environment approval).
5. **Defender for Cloud and Sentinel** on the Management subscription workspace; Defender plans enabled by policy on all subscriptions.
6. **Subscription vending.** Use the `Azure/lz-vending/azurerm` module in a vending repository: one file per subscription request
   (management group, VNet peering to the hub, budget, role assignments, tags). Merge → subscription created and baselined.

## Verification

```bash
az account management-group list -o table
az policy assignment list --scope /providers/Microsoft.Management/managementGroups/<org> -o table
az security pricing list --query "value[].{plan:name,tier:pricingTier}" -o table
```
- Vend a test subscription; confirm it lands in the right management group with policies, diagnostic settings and Defender plans within 30 minutes.
- Attempt a denied action (for example, a public IP in a Corp subscription); Azure Policy must deny it.

## Rollback

Guardrails are rolled out to the staging scope first; revert the Terraform commit to remove a policy. Do not delete accounts or
subscriptions to roll back; move them to the suspended / decommissioned scope.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
