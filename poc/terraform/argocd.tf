resource "helm_release" "argocd" {
  name             = "argocd"
  namespace        = "argocd"
  create_namespace = true
  repository       = "https://argoproj.github.io/argo-helm"
  chart            = "argo-cd"
  version          = "10.4.0"
  values           = [file("${path.module}/argocd-values.yaml")]
  wait             = true
  timeout          = 900

  depends_on = [azurerm_role_assignment.deployer_cluster_admin]
}

resource "helm_release" "root_app" {
  name      = "root-app"
  namespace = "argocd"
  chart     = "${path.module}/charts/root-app"

  values = [yamlencode({
    repoURL  = var.gitops_repo_url
    revision = var.gitops_revision
    cloud = {
      provider    = "azure"
      tenantId    = data.azurerm_client_config.current.tenant_id
      clusterName = azurerm_kubernetes_cluster.this.name
      registry    = azurerm_container_registry.this.login_server
      keyVaultUrl = azurerm_key_vault.this.vault_uri
      esoClientId = azurerm_user_assigned_identity.external_secrets.client_id
      githubOrg   = var.github_org
    }
  })]

  depends_on = [helm_release.argocd, azurerm_federated_identity_credential.external_secrets]
}
