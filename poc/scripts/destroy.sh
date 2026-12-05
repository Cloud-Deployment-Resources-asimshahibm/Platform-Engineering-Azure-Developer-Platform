#!/usr/bin/env bash
# Tears the POC down. Removes Argo CD apps first so cloud load balancers are deleted before the network.
set -euo pipefail
cd "$(dirname "$0")/.."
TF=poc/terraform
read -r -p "Destroy the platform POC? [y/N] " ok; [ "$ok" = "y" ] || exit 1
kubectl -n argocd delete application root --wait=true --timeout=10m 2>/dev/null || true
kubectl -n argocd delete applications --all --wait=true --timeout=10m 2>/dev/null || true
kubectl delete svc -A --field-selector spec.type=LoadBalancer --wait=true --timeout=10m 2>/dev/null || true
terraform -chdir=$TF destroy
echo "State storage is kept (delete it manually when the POC is finished)."
