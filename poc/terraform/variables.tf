variable "subscription_id" {
  description = "Subscription for the POC (use a dedicated sandbox subscription)."
  type        = string
}

variable "location" {
  type    = string
  default = "eastus2"
}

variable "name" {
  type    = string
  default = "plat-poc"
}

variable "kubernetes_version" {
  description = "AKS Kubernetes version (patch upgrades are automatic)."
  type        = string
  default     = "1.35"
}

variable "vnet_cidr" {
  type    = string
  default = "10.42.0.0/16"
}

variable "system_vm_size" {
  type    = string
  default = "Standard_D4ds_v5"
}

variable "api_authorized_ip_ranges" {
  description = "CIDRs allowed to reach the AKS API server (your office / VPN egress). Never 0.0.0.0/0."
  type        = list(string)

  validation {
    condition     = length(var.api_authorized_ip_ranges) > 0 && !contains(var.api_authorized_ip_ranges, "0.0.0.0/0")
    error_message = "Set api_authorized_ip_ranges to your own egress CIDR(s); 0.0.0.0/0 is not allowed."
  }
}

variable "cluster_admin_group_object_ids" {
  description = "Entra group object ids granted 'Azure Kubernetes Service RBAC Cluster Admin'."
  type        = list(string)
  default     = []
}

variable "github_org" {
  type    = string
  default = "Cloud-Deployment-Resources-asimshahibm"
}

variable "github_repos" {
  description = "Repositories whose workflows (GitHub Environment 'poc') may push images."
  type        = list(string)
  default     = ["Platform-Engineering-Azure-Developer-Platform", "Platform-Engineering-Azure-Self-Service-Portal"]
}

variable "gitops_repo_url" {
  type    = string
  default = "https://github.com/Cloud-Deployment-Resources-asimshahibm/Platform-Engineering-Azure-Developer-Platform.git"
}

variable "gitops_revision" {
  type    = string
  default = "main"
}
