# POC — Azure Developer Platform (deployment-ready)

A small, real, end-to-end implementation of the platform described in this repository, sized for a proof of concept:
**Terraform** builds the Azure foundation and cluster, **Argo CD** installs the platform from Git, **Kyverno** enforces guardrails,
**External Secrets** brings secrets from Azure Key Vault, **Envoy Gateway** (Gateway API) exposes services, and a **sample service**
ships through a DevSecOps pipeline that scans, signs and deploys it by GitOps pull request.

![POC architecture](../diagrams/poc-architecture.png)

## 1. What gets deployed

| Layer | Component | Version |
|---|---|---|
| Network | VNet + subnet with NSG | Terraform |
| Cluster | AKS 1.35 (Azure CNI Overlay + Cilium, Entra ID + Azure RBAC, Workload ID, node auto-provisioning) | Terraform |
| Registry | Azure Container Registry (AcrPull for kubelet, AcrPush for CI) | Terraform |
| CI identity | GitHub OIDC → managed identity with federated credentials (environment `poc` only) | Terraform |
| Secrets | Azure Key Vault + External Secrets Operator via Microsoft Entra Workload ID | Terraform + Argo CD |
| GitOps | Argo CD (app-of-apps; cloud facts passed from Terraform) | chart 10.4.0 |
| Ingress | Envoy Gateway (Gateway API), cloud load balancer | v1.9.4 |
| Policy | Kyverno: PSS restricted, requests/limits, platform registry + digest, **cosign signature verification** | chart 3.9.2 |
| Secrets operator | External Secrets Operator + `ClusterSecretStore cloud-secrets` | chart 2.11.0 |
| Monitoring | kube-prometheus-stack (Prometheus, Grafana) | chart 88.3.0 |
| Tenancy | `gitops/tenants/<team>/` — namespace, quota, limits, default-deny, RBAC (written by the portal's onboarding golden path) | Argo CD |
| Sample service | FastAPI app, hardened Deployment, PDB, NetworkPolicy, HTTPRoute | GitHub Actions + Argo CD |

## 2. Cost

| Item | Approx. cost |
|---|---|
| AKS Standard tier control plane | $0.10 / hour |
| 2 × Standard_D4ds_v5 system nodes (+ NAP nodes on demand) | ~$0.40 / hour |
| Standard Load Balancer + public IP | ~$0.03 / hour |
| ACR Standard, Key Vault, Log Analytics (30 days), Defender for Containers | a few dollars / day |
| **Total** | **≈ $0.55–0.70 per hour (≈ $13–17 per day)** |

Destroy the POC when you are not using it (`make destroy`).

## 3. Prerequisites

- A **sandbox subscription** where you can create role assignments (Owner or User Access Administrator + Contributor).
- Azure CLI + `kubelogin` (`az login`, `az aks install-cli`), Terraform ≥ 1.10, kubectl, Helm 3, Git, GitHub CLI (`gh`).
- A fork or this repository with GitHub Actions enabled, and a GitHub **Environment named `poc`** (Settings → Environments).
- Your egress IP for API access (`curl -s https://ifconfig.me`).

## 4. Deploy (≈ 25 minutes)

```bash
cd poc
cp terraform/terraform.tfvars.example terraform/terraform.tfvars   # set your IP, subscription id and admin group
make bootstrap      # remote state (storage account, Entra auth)
make deploy         # terraform plan → apply → kubeconfig → prints GitHub variables
```

1. **Terraform** creates the network, cluster, registry, identities, secret store access, Argo CD and the root application.
2. **Argo CD** syncs `poc/gitops/app-of-apps` in waves: Envoy Gateway, Kyverno, External Secrets → platform config and policies →
   monitoring → tenants → sample service. Watch with `kubectl -n argocd get applications -w`.
3. Set the printed **GitHub repository variables** (`POC_AZURE_CLIENT_ID`, `POC_AZURE_TENANT_ID`, `POC_AZURE_SUBSCRIPTION_ID`, `POC_REGISTRY`).
4. Run the **`poc-sample-app`** workflow (Actions → Run workflow). It runs the gates, builds, scans before push, generates an SBOM,
   signs with cosign (keyless) and opens a **GitOps PR** with the new image digest.
5. **Merge the PR.** Argo CD deploys the signed image; Kyverno verifies the signature at admission.

## 5. Verify

```bash
make verify
```

Checks: cluster reachable · every Argo CD application Synced/Healthy · Gateway programmed · Kyverno policies ready · secret store valid ·
**an unsigned public image is rejected** in a tenant namespace · sample service reachable through the gateway.

## 6. Demo script (10 minutes)

1. **Guardrails:** `kubectl -n demo-team run x --image=nginx:1.29` → denied (registry, digest, signature, PSS).
2. **Golden path:** change the sample app's response in `sample-app/app/main.py`, open a PR → gates run; merge → signed image → GitOps PR → merge → new version live.
3. **Secrets without secrets in Git:**
   ```bash
   az keyvault secret set --vault-name "$(terraform -chdir=terraform output -raw key_vault_name)" -n demo-message --value "hello from Key Vault"
   kubectl -n demo-team apply -f - <<'EOF'
   apiVersion: external-secrets.io/v1
   kind: ExternalSecret
   metadata: { name: demo-message }
   spec:
     secretStoreRef: { kind: ClusterSecretStore, name: cloud-secrets }
     target: { name: demo-message }
     data:
       - secretKey: text
         remoteRef: { key: demo-message }
   EOF
   kubectl -n demo-team get secret demo-message -o jsonpath='{.data.text}' | base64 -d
   ```
4. **Self-healing GitOps:** `kubectl -n sample-api scale deploy sample-api --replicas=0` → Argo CD restores 2 replicas.
5. **Observability:** `kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80` → Kubernetes dashboards
   (admin password: `kubectl -n monitoring get secret monitoring-grafana -o jsonpath='{.data.admin-password}' | base64 -d`).
6. **Argo CD UI:** `kubectl -n argocd port-forward svc/argocd-server 8080:443`
   (password: `kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d`).

## 7. Security controls implemented in the POC

| Stage | Control |
|---|---|
| Code / PR | gitleaks, bandit (SAST), pip-audit (SCA), hadolint, Trivy config (IaC/manifests), unit tests |
| Build | Trivy image scan **before push** (fixable CRITICAL/HIGH fail), Syft SBOM, cosign keyless signature + SBOM attestation |
| Identity | GitHub OIDC (no cloud keys in GitHub), environment-scoped trust, Microsoft Entra Workload ID for pods, no static credentials |
| Cluster | Entra ID + Azure RBAC, local accounts disabled, Defender for Containers, Azure Policy add-on, API restricted to your CIDR |
| Admission | Kyverno: PSS restricted, requests/limits, registry + digest pinning, signature verification |
| Runtime | default-deny NetworkPolicies, read-only root FS, non-root, dropped capabilities, PDBs |
| Terraform | `fmt`, `validate`, Checkov on every PR (`poc-terraform` workflow; skips documented in `.checkov.yaml`) |

## 8. Tear down

```bash
make destroy     # deletes Argo CD apps (and their load balancers) first, then terraform destroy
```

## 9. POC vs production

| Area | POC | Production (see runbooks) |
|---|---|---|
| Subscriptions | single subscription | Azure Landing Zones, subscription per env (RB-01) |
| Network | one VNet, public LB | hub-spoke / vWAN, Azure Firewall, private endpoints (RB-03) |
| AKS API | public with authorized IP ranges | private cluster / API VNet integration |
| Terraform | local apply, blob state | HCP Terraform with policy sets and OIDC apply (RB-04) |
| Argo CD | non-HA, admin user | HA, Entra SSO, RBAC per team (RB-08) |
| Registry / Key Vault | public endpoints, Standard | Premium ACR + private endpoints, purge protection (RB-06, RB-09) |
| Observability | kube-prometheus-stack + Container insights | Datadog + OpenTelemetry, SLOs, PagerDuty (RB-10) |
| Security | Kyverno, signed images, Defender for Containers | + Defender CSPM, Sentinel, Wiz, CrowdStrike (RB-11) |
| Releases | GitOps PR merge | ServiceNow change + Argo Rollouts canary (RB-12) |

## 10. Layout

```text
poc/
├── terraform/            Azure foundation, cluster, registry, identities, Argo CD bootstrap
│   └── charts/root-app/  root Application carrying cloud facts into GitOps
├── gitops/
│   ├── app-of-apps/      one Argo CD Application per platform component
│   ├── charts/           platform-config (Gateway, secret store) · policies (Kyverno)
│   ├── tenants/          one folder per onboarded team (golden path output)
│   └── apps/sample-api/  kustomize base + POC overlay (digest written by CI)
├── sample-app/           FastAPI service, tests, hardened Dockerfile
├── scripts/              bootstrap-state · deploy · verify · destroy
└── Makefile
.github/workflows/        poc-sample-app.yml (DevSecOps pipeline) · poc-terraform.yml (IaC checks)
```

**Validation status:** `terraform validate` passes (azurerm 5.13). GitOps charts render,
Kubernetes manifests pass kubeconform, Kyverno policies are unit-tested with the Kyverno CLI, sample-app tests pass.
The POC has **not** been applied to a live subscription from this repository's authoring environment; run it in a sandbox first.
