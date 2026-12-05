resource "azurerm_container_registry" "this" {
  name                          = "acrplatpoc${local.suffix}"
  resource_group_name           = azurerm_resource_group.this.name
  location                      = var.location
  sku                           = "Standard" # Premium (private endpoint, zone redundancy) in production
  admin_enabled                 = false
  anonymous_pull_enabled        = false
  public_network_access_enabled = true
  tags                          = local.tags
}

resource "azurerm_role_assignment" "kubelet_acr_pull" {
  scope                = azurerm_container_registry.this.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
}
