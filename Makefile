RELEASE_NAME := integration-aggregator
NAMESPACE := integration-aggregator
CHART_PATH := ./helm/integration-aggregator

.PHONY: up down

up:
helm upgrade --install $(RELEASE_NAME) $(CHART_PATH) --namespace $(NAMESPACE) --create-namespace --wait

down:
helm uninstall $(RELEASE_NAME) --namespace $(NAMESPACE) --ignore-not-found
