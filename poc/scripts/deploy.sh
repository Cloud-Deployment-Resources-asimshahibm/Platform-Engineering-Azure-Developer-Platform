#!/usr/bin/env bash
# Deploys the platform POC end to end: state → Terraform (network, cluster, registry, identities, Argo CD) → GitOps.
set -euo pipefail
cd "$(dirname "$0")/.."
TF=poc/terraform
[ -f "$TF/terraform.tfvars" ] || { echo "Copy $TF/terraform.tfvars.example to terraform.tfvars and edit it first."; exit 1; }
[ -f "$TF/backend.hcl" ] || ./scripts/bootstrap-state.sh
terraform -chdir=$TF init -backend-config=backend.hcl -upgrade
terraform -chdir=$TF plan -out=tfplan
read -r -p "Apply this plan? [y/N] " ok; [ "$ok" = "y" ] || exit 1
terraform -chdir=$TF apply tfplan
az aks get-credentials -g "$(terraform -chdir=$TF output -raw resource_group)" -n "$(terraform -chdir=$TF output -raw cluster_name)" --overwrite-existing && kubelogin convert-kubeconfig -l azurecli
echo
echo "Set these GitHub repository variables (Settings → Secrets and variables → Actions → Variables):"
terraform -chdir=$TF output -json github_actions_variables | python3 -c 'import json,sys; [print(f"  {k} = {v}") for k,v in json.load(sys.stdin).items()]'
echo
echo "Argo CD is syncing the platform. Watch: kubectl -n argocd get applications -w"
