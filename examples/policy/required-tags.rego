# OPA policy for Terraform plan JSON (HCP Terraform OPA policy set or conftest).
package terraform.tags

import rego.v1

required := {"cost-center", "app-id", "owner", "env", "data-class"}

taggable(rc) if rc.change.after.tags
taggable(rc) if rc.change.after.tags == {}

deny contains msg if {
  some rc in input.resource_changes
  rc.change.actions[_] in {"create", "update"}
  taggable(rc)
  missing := required - object.keys(object.get(rc.change.after, "tags", {}))
  count(missing) > 0
  msg := sprintf("%s is missing required tags: %v", [rc.address, missing])
}
