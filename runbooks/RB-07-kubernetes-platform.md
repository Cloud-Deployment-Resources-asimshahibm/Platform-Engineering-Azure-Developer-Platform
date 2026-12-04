# RB-07 · Kubernetes platform baseline (Azure Kubernetes Service (AKS))

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 3 Runtime |
| **Owner** | Runtime workstream |
| **Duration** | 3–4 weeks |
| **Approvals** | Platform architecture, security |

## Prerequisites

- RB-01–RB-06 complete; network spokes for platform clusters; registry live; Terraform workspaces ready.

## Procedure

1. **Cluster per environment tier and region** (`plat-nonprod-eus2`, `plat-prod-eus2`, `plat-prod-cus`) with the AVM AKS module
   (`Azure/avm-res-containerservice-managedcluster/azurerm`) or AKS Automatic:
   - private cluster or API server VNet integration; Entra ID integration with **Azure RBAC**, local accounts disabled;
   - **KMS etcd encryption** with a Key Vault key; Defender for Containers sensor; Azure Policy add-on; image cleaner;
   - Azure CNI Overlay powered by Cilium (network policy + observability); outbound through Azure Firewall (UDR);
   - automatic upgrade channel `stable` + node OS `NodeImage`, planned maintenance windows; supported version policy.
2. **Compute:** system node pool (zone-redundant, Azure Linux, ephemeral OS disk) + **node auto-provisioning** (managed Karpenter)
   NodePools for general, memory and GPU workloads; spot for nonprod.
3. **Add-ons:** Workload ID + OIDC issuer, Key Vault Secrets Store CSI or External Secrets Operator, cert-manager, ExternalDNS,
   Application Gateway for Containers (or NGINX via app-routing add-on), KEDA add-on, managed Prometheus + Container insights,
   Datadog Agent, CrowdStrike Falcon sensor, Falco, Kyverno, Argo CD (management cluster).
4. **Security:** Defender for Containers (runtime, registry and running-image vulnerability assessment); Azure Policy for AKS
   baseline + Kyverno *restricted*; default-deny NetworkPolicies; diagnostic settings (kube-audit-admin) to Log Analytics → Sentinel.

5. **Multi-tenancy:** namespaces per team and environment with ResourceQuota, LimitRange, RoleBindings to IdP groups,
   NetworkPolicy default-deny + allow-from-ingress, Argo CD AppProject restricting destinations and cluster-scoped resources.
6. **Kyverno policies** (enforce): verify image signature and attestations (identity from RB-06), require digests, allowed registries,
   PSS restricted, requests/limits, no `latest`, required labels (`app`, `team`, `cost-center`), disallow hostPath/privileged.
   Policy exceptions are PRs reviewed by security, time-boxed.
7. **Golden namespace template** applied by the onboarding golden path (portal repo).
8. **Conformance:** `kube-bench` / CIS checks from Defender for Cloud and Wiz; quarterly upgrade rehearsal in nonprod.

## Verification

```bash
kubectl get nodes -o wide; kubectl get pods -A | grep -v Running
kubectl run t --image=nginx:latest --restart=Never   # must be denied (tag + signature policy)
kubectl auth can-i create clusterroles --as <developer> -n team-a   # no
```

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
