# RB-02 · Identity, SSO and privileged access

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 1 Foundation |
| **Owner** | Identity team + cloud foundation |
| **Duration** | 2 weeks |
| **Approvals** | CISO; identity governance owner |

## Prerequisites

- RB-01 complete. Microsoft Entra ID licensed (P2 / ID Governance for Entra, or Okta Workforce Identity + Identity Governance).
- Role catalogue agreed (who needs which access, at which scope).

## Procedure

1. **Groups:** role-based security groups (`grp-<app>-<env>-<role>`), owned by the team lead, managed in Entra ID Governance.
2. **Conditional Access:** require phishing-resistant MFA for admin roles, compliant device for Azure management, block legacy
   authentication, sign-in risk policies (ID Protection).
3. **Privileged Identity Management:** all Azure roles at management-group/subscription scope are **eligible**, not active;
   activation requires MFA, justification and (for Owner / User Access Administrator / prod Contributor) approval; max 8 h.
   Entra roles (Global Admin, Privileged Role Admin) likewise via PIM.
4. **Access packages** (Entitlement Management) for team membership, prod read and platform-admin eligibility, with approvers,
   expiry and quarterly access reviews.
5. **Break-glass:** two cloud-only Global Administrators with FIDO2 keys, excluded from CA, sign-ins alerted via Sentinel analytic rule.
6. **Workload and CI identities:** user-assigned managed identities with federated credentials (GitHub OIDC, AKS Workload ID); no
   client secrets for automation. Policy denies creating app-registration secrets longer than 90 days.
7. **SaaS provisioning:** SCIM from Entra ID to GitHub (Enterprise Managed Users), Atlassian, Datadog, PagerDuty, ServiceNow.
8. **Okta-first organisations:** federate Entra ID to Okta (or keep Entra as IdP for Azure only); keep PIM in Entra for Azure roles.

## Verification

```bash
az role assignment list --all --query "[?principalType=='User'].{who:principalName,role:roleDefinitionName,scope:scope}" -o table   # expect none at high scopes
az rest --method get --url "https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies" --query "value[].{name:displayName,state:state}"
```
- A developer has no standing Owner/Contributor in prod; PIM activation works with approval and expires.
- Disabling a user in Entra removes access to Azure and SCIM-provisioned SaaS within the provisioning interval.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
