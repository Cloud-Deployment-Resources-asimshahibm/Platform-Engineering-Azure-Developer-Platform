# RB-09 · Secrets, keys and certificates

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 3 Runtime |
| **Owner** | Security engineering + runtime |
| **Duration** | 2 weeks |
| **Approvals** | Security |

## Prerequisites

- RB-07 complete. Vault Enterprise (HCP Vault Dedicated or self-hosted) and/or Azure Key Vault available.

## Procedure

1. **Secret store choice per use case:** Azure Key Vault (RBAC model, private endpoint) + HashiCorp Vault where cross-cloud dynamic secrets/PKI are needed.
2. **Kubernetes integration:** External Secrets Operator with `ClusterSecretStore`s authenticating via Microsoft Entra Workload ID
   (and Vault Kubernetes auth); secrets synced into namespaces by `ExternalSecret`; refresh interval ≤ 1 h; no secrets in Git or CI variables.
3. **Paths and policies:** `kv/<team>/<env>/<service>/*`; team policies created by the onboarding golden path; platform admins cannot read
   team secrets without a break-glass procedure.
4. **Dynamic credentials:** Vault database secrets engine for Azure Database for PostgreSQL – Flexible Server (short-lived users); cloud secrets engine where needed.
5. **Keys:** Key Vault Premium / Managed HSM keys (customer-managed keys, rotation policy); one key per data domain and environment; rotation annual or automatic; key policies grant use to workload identities only.
6. **Certificates:** public certificates via Key Vault + Front Door managed certificates for edge;
   internal mTLS and ingress certificates via **cert-manager** with Vault PKI (intermediate CA) or the enterprise PKI; expiry alerts at 30/14/7 days.
7. **Secret hygiene:** GitHub push protection + gitleaks; Wiz / Defender for Cloud secret findings on hosts and images; rotation runbook per secret type.

## Verification

- An `ExternalSecret` in a team namespace syncs; the same team cannot read another team's path (Vault/IAM denial logged).
- Dynamic DB credentials expire at TTL; certificate renewal works in a dry run (`cmctl renew`).

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
