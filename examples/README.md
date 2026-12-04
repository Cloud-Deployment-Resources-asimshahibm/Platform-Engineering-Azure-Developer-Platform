# Examples — starter configuration (Azure)

| File | Purpose | Runbook |
|---|---|---|
| `terraform/github-oidc/main.tf` | Trust GitHub Actions (OIDC) for one repository + environment — no stored cloud keys | RB-05 |
| `github/ci-caller.yml` | A service repository's CI calling the platform's reusable workflows | RB-05 |
| `github/build-sign.yml` | Reusable workflow: build, scan before push, SBOM, cosign, SLSA provenance, push by digest | RB-06 |
| `kyverno/verify-images.yaml` | Admit only images signed by the platform build workflow, by digest | RB-07 |
| `policy/required-tags.rego` | OPA policy for Terraform plans: required tags | RB-04 |
| `argocd/applicationset-team-apps.yaml` | ApplicationSet generating apps per team folder | RB-08 |

Placeholders: `<org>`, `<repo>`, `<env>`, account / subscription ids. Pin every action by commit SHA in real use.
