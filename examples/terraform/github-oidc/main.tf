terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}

variable "github_org" { type = string }
variable "repo" { type = string }
variable "environment" { type = string }        # GitHub Environment name, e.g. prod
variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "acr_id" { type = string }

resource "azurerm_user_assigned_identity" "deploy" {
  name                = "id-gha-${var.repo}-${var.environment}"
  resource_group_name = var.resource_group_name
  location            = var.location
}

# Exact repo + environment, never a wildcard on the org.
resource "azurerm_federated_identity_credential" "github" {
  name                = "github-${var.environment}"
  resource_group_name = var.resource_group_name
  parent_id           = azurerm_user_assigned_identity.deploy.id
  audience            = ["api://AzureADTokenExchange"]
  issuer              = "https://token.actions.githubusercontent.com"
  subject             = "repo:${var.github_org}/${var.repo}:environment:${var.environment}"
}

# Least privilege: push images to the registry only.
resource "azurerm_role_assignment" "acr_push" {
  scope                = var.acr_id
  role_definition_name = "AcrPush"
  principal_id         = azurerm_user_assigned_identity.deploy.principal_id
}

output "client_id" { value = azurerm_user_assigned_identity.deploy.client_id }
