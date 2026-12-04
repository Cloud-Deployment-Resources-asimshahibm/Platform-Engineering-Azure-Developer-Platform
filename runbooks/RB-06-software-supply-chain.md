# RB-06 · Software supply chain: Artifactory, registry, SBOM, signing, provenance

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 2 Paved road |
| **Owner** | Developer experience + security engineering |
| **Duration** | 2–3 weeks |
| **Approvals** | Security engineering |

## Prerequisites

- RB-05 complete. JFrog Platform (Artifactory + Xray + Curation) licensed; registry account / subscription vended.

## Procedure

1. **Artifactory** (SaaS or self-hosted HA): remote repositories proxying npm, PyPI, Maven, NuGet, Go, Docker Hub, GHCR;
   virtual repositories per ecosystem; developers and CI resolve **only** through Artifactory (egress firewall blocks public registries).
2. **Curation and Xray policies:** block malicious packages, packages younger than N days, banned licences (GPL/AGPL for distributed
   products per legal guidance) and critical CVEs; watches on all builds; results feed the vulnerability dashboard.
3. **Container registry:** Azure Container Registry Premium (private endpoint, Defender scanning) fronted by JFrog Artifactory for packages. Immutable tags; lifecycle policy to expire untagged images; private endpoint;
   Defender for Containers vulnerability assessment; cross-region replication for tier-1 images.
4. **Golden base images:** platform-maintained distroless / Chainguard / minimal OS images rebuilt weekly and on CVE; published
   with SBOM and signature; Renovate opens PRs in consuming repos when a new base digest is available.
5. **Signing and provenance** in `build-sign.yml`:
   ```yaml
   - uses: anchore/sbom-action@<sha>            # Syft SPDX SBOM
   - uses: sigstore/cosign-installer@<sha>
   - run: cosign sign --yes "$IMAGE@$DIGEST"     # keyless (Fulcio cert bound to the workflow identity)
   - run: cosign attest --yes --type spdxjson --predicate sbom.spdx.json "$IMAGE@$DIGEST"
   - uses: actions/attest-build-provenance@<sha> # SLSA provenance
     with: { subject-name: "${{ env.IMAGE }}", subject-digest: "${{ env.DIGEST }}", push-to-registry: true }
   ```
6. **Verification policy** (enforced at admission in RB-07/RB-08): signature identity must equal
   `https://github.com/<org>/platform-workflows/.github/workflows/build-sign.yml@refs/tags/v*`, issuer
   `https://token.actions.githubusercontent.com`.
7. **SBOM inventory:** SBOMs indexed (Artifactory / Wiz / Dependency-Track) so "which services contain package X?" is answered in minutes.

## Verification

```bash
cosign verify $IMAGE@$DIGEST --certificate-identity-regexp 'https://github.com/<org>/platform-workflows/.*' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
gh attestation verify oci://$IMAGE@$DIGEST --owner <org>
```
- Attempt to download a curated-out package through Artifactory: blocked with a policy message.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
