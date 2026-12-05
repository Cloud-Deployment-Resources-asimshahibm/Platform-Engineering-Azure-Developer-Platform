output "resource_group" {
  value = azurerm_resource_group.this.name
}

output "cluster_name" {
  value = azurerm_kubernetes_cluster.this.name
}

output "registry" {
  value = azurerm_container_registry.this.login_server
}

output "key_vault_name" {
  value = azurerm_key_vault.this.name
}

output "github_actions_variables" {
  description = "Set these as repository variables and create a GitHub Environment named poc."
  value = {
    POC_AZURE_CLIENT_ID       = azurerm_user_assigned_identity.ci.client_id
    POC_AZURE_TENANT_ID       = data.azurerm_client_config.current.tenant_id
    POC_AZURE_SUBSCRIPTION_ID = var.subscription_id
    POC_REGISTRY              = azurerm_container_registry.this.login_server
  }
}
