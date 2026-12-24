RELEASE_NAME := integration-aggregator
NAMESPACE := default
CHART_PATH := ./integration-aggregator

.PHONY: up down

up:
	helm upgrade --install $(RELEASE_NAME) $(CHART_PATH) --namespace $(NAMESPACE) --wait

down:
	helm uninstall $(RELEASE_NAME) --namespace $(NAMESPACE) --ignore-not-found
