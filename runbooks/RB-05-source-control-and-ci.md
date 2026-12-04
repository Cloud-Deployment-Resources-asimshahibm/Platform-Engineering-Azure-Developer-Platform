# RB-05 · GitHub Enterprise, rulesets, Advanced Security and reusable CI

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 2 Paved road |
| **Owner** | Developer experience |
| **Duration** | 3 weeks |
| **Approvals** | Security (gates), platform architecture |

## Prerequisites

- GitHub Enterprise Cloud with Enterprise Managed Users (SCIM from the IdP).
- GitHub Advanced Security licensed.

## Procedure

1. **Enterprise policies:** EMU with SSO; disallow public repositories; restrict outside collaborators; require 2FA via IdP;
   audit-log streaming to Splunk / Microsoft Sentinel; IP allow-list or private networking for sensitive orgs.
2. **Organisation rulesets** (apply to all repos, `main` and `release/*`): require PR + 1–2 approvals, CODEOWNERS review, required
   status checks (`platform-ci / gates`), signed commits, linear history, block force-push and deletion; bypass only for a break-glass team.
3. **Advanced Security at org level:** secret scanning + **push protection** (with delegated bypass requiring approval), code scanning
   default setup (CodeQL) for supported languages, Dependabot alerts + security updates, dependency review action required.
4. **Actions policy:** allow only GitHub-authored, verified-creator and an allow-list of actions; require SHA pinning; default
   `GITHUB_TOKEN` read-only; disable `pull_request_target` for forks.
5. **Runners:** GitHub-hosted larger runners with Azure private networking (VNet injection) for builds that need private resources, or self-hosted ephemeral runners on AKS with Actions Runner Controller; one job per runner, no persistent state.
6. **OIDC to Azure:** GitHub OIDC → federated credential on a user-assigned managed identity per repository/environment. Trust conditions on `sub` (`repo:<org>/<repo>:environment:<env>`) — never on the whole org.
7. **Reusable workflows** in `platform-workflows` (versioned tags): `ci.yml` (build, test, CodeQL, SonarQube, Snyk, gitleaks, Checkov,
   Trivy, hadolint, zizmor), `build-sign.yml` (image, scan, SBOM, cosign, attestations, push by digest), `deploy.yml` (GitOps bump),
   `release.yml` (re-verify + ServiceNow change). Teams call them; required workflows / rulesets enforce that they run.
8. **Environments:** `dev` (no reviewers), `staging` (team lead), `prod` (service owner + change approval, wait timer, branch restriction).
9. **Copilot policies:** enable Copilot Business/Enterprise for licensed users; block suggestions matching public code; content
   exclusions for sensitive paths; audit logs.
10. **SonarQube Server** integrated as a required quality gate; **Snyk** org per business unit with GitHub app integration.

## Verification

- Push of a test secret is blocked by push protection.
- A PR without approvals or with a failing gate cannot merge; workflow changes need CODEOWNERS from the platform team.
- A build obtains Azure credentials only through OIDC (no secrets in repository settings — check with the GitHub API).

## Rollback

Rulesets have *evaluate* mode: introduce new rules in evaluate mode for two weeks, then switch to *active*.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
