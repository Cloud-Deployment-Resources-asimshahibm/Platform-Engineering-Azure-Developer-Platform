.PHONY: bootstrap deploy verify destroy test render
bootstrap: ; ./scripts/bootstrap-state.sh
deploy:    ; ./scripts/deploy.sh
verify:    ; ./scripts/verify.sh
destroy:   ; ./scripts/destroy.sh
test:      ; cd sample-app && pip install -q -r requirements-dev.txt && pytest -q
render:
	helm template root gitops/app-of-apps
	helm template pc gitops/charts/platform-config
	helm template pol gitops/charts/policies
	kubectl kustomize gitops/apps/sample-api/overlays/poc
