#!/usr/bin/env bash
# Post-deployment checks for the platform POC.
set -uo pipefail
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; else echo "FAIL  $1"; fail=1; fi; }
check "cluster reachable"                 "kubectl get --raw /readyz"
check "Argo CD apps all Synced/Healthy"   "! kubectl -n argocd get applications -o jsonpath='{range .items[*]}{.status.sync.status}/{.status.health.status}{\"\\n\"}{end}' | grep -v Synced/Healthy"
check "Envoy Gateway programmed"          "kubectl -n gateway get gateway platform -o jsonpath='{.status.conditions[?(@.type==\"Programmed\")].status}' | grep -q True"
check "Kyverno policies ready"            "kubectl get clusterpolicy -o jsonpath='{.items[*].status.conditions[0].status}' | grep -qv False"
check "secret store valid"                "kubectl get clustersecretstore cloud-secrets -o jsonpath='{.status.conditions[0].status}' | grep -q True"
check "unsigned image rejected"           "! kubectl -n demo-team run unsigned --image=nginx:1.29 --restart=Never --dry-run=server"
ADDR=$(kubectl -n gateway get gateway platform -o jsonpath='{.status.addresses[0].value}' 2>/dev/null)
if [ -n "$ADDR" ]; then check "sample-api reachable via gateway" "curl -sf http://$ADDR/sample-api/healthz"; echo "Gateway: http://$ADDR"; fi
exit $fail
