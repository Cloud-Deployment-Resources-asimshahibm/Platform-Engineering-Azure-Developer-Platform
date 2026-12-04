# RB-03 · Network hub, DNS and egress inspection

| | |
|---|---|
| **Platform** | Azure Developer Platform |
| **Phase** | 1 Foundation |
| **Owner** | Network engineering |
| **Duration** | 2–3 weeks |
| **Approvals** | Network architecture + security |

## Prerequisites

- RB-01 complete; IP address plan approved (no overlap with on-premises).
- Egress allow-list baseline agreed with security.

## Procedure

1. **Connectivity subscription:** hub VNet per region (or Virtual WAN hubs) deployed by the ALZ connectivity module.
2. **Azure Firewall Premium** in each hub: firewall policy with application rules (FQDN allow-lists for egress), network rules,
   IDPS in *alert and deny*, TLS inspection where policy allows; DNS proxy enabled.
3. **Spoke VNets** (vended): peered to the hub with gateway transit, UDR `0.0.0.0/0 → firewall`; NSGs on every subnet; no public IPs (policy).
4. **Private DNS zones** for Private Link (`privatelink.blob.core.windows.net`, `privatelink.vaultcore.azure.net`, `privatelink.azurecr.io`, …)
   in the connectivity subscription, linked to hubs; **DINE policy** registers private-endpoint records automatically.
5. **Azure DNS Private Resolver** for hybrid name resolution (inbound + outbound endpoints, forwarding rulesets).
6. **Ingress:** Azure Front Door Premium + WAF policy (DRS + bot manager, rate limits) with Private Link origins, or Application
   Gateway WAF_v2 / Application Gateway for Containers in the spoke.
7. **DDoS Network Protection** on hub and internet-facing spokes.
8. **Hybrid:** ExpressRoute (zone-redundant gateway) with VPN backup.
9. **Logging:** VNet flow logs, Azure Firewall structured logs and NSG diagnostics to the central Log Analytics workspace → Sentinel.

## Verification

- From a test workload: allowed FQDN reachable, non-allowed FQDN blocked and logged by the firewall.
- Private endpoint names resolve to private IPs from spokes and from on-premises.
- No route to the internet from workload subnets except through the firewall (check effective routes).
- Flow logs and firewall logs visible in the SIEM.

## Rollback

Firewall rule changes are versioned (Terraform); revert the commit. Route changes are staged per spoke.

## Evidence to retain

Pull requests and approvals, pipeline / Terraform run logs, screenshots or exports of the verification step, and the change record.
Store evidence in the change record (ServiceNow) or the platform's evidence repository for audit.
