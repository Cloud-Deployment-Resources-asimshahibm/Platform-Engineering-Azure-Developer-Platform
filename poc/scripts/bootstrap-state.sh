#!/usr/bin/env bash
# Creates the storage account for Terraform state (Entra auth, no shared keys) and writes backend.hcl.
set -euo pipefail
LOCATION="${AZURE_LOCATION:-eastus2}"
SUB=$(az account show --query id -o tsv)
RG="rg-plat-poc-tfstate"
SA="platpoctf$(echo -n "$SUB" | sha1sum | cut -c1-8)"
az group create -n "$RG" -l "$LOCATION" -o none
az storage account show -n "$SA" -g "$RG" -o none 2>/dev/null || az storage account create -n "$SA" -g "$RG" -l "$LOCATION" \
  --sku Standard_ZRS --min-tls-version TLS1_2 --allow-blob-public-access false --allow-shared-key-access false -o none
az storage account blob-service-properties update -n "$SA" -g "$RG" --enable-versioning true -o none
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id "$ME" --assignee-principal-type User \
  --role "Storage Blob Data Contributor" --scope "$(az storage account show -n "$SA" -g "$RG" --query id -o tsv)" -o none || true
az storage container create -n tfstate --account-name "$SA" --auth-mode login -o none
cat > "$(dirname "$0")/../terraform/backend.hcl" <<EOF
resource_group_name  = "$RG"
storage_account_name = "$SA"
container_name       = "tfstate"
key                  = "platform-poc.tfstate"
use_azuread_auth     = true
EOF
echo "State storage ready: $SA (role assignment may take ~1 minute to propagate)"
