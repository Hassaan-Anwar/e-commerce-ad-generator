.PHONY: help build up down logs test clean

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d
	@echo "Services started!"
	@echo "  - Flask UI:       http://localhost:5001"
	@echo "  - Inference API:  http://localhost:8080/docs"
	@echo "  - MLflow:         http://localhost:5000"
	@echo "  - Prometheus:     http://localhost:9090"
	@echo "  - Grafana:        http://localhost:3000 (admin/admin)"
	@echo "  - Airflow:        http://localhost:8081 (admin/admin)"

down: ## Stop all services
	docker-compose down

logs: ## View logs from all services
	docker-compose logs -f

logs-inference: ## View inference service logs
	docker-compose logs -f inference

logs-prometheus: ## View Prometheus logs
	docker-compose logs -f prometheus

logs-grafana: ## View Grafana logs
	docker-compose logs -f grafana

restart: down up ## Restart all services

rebuild: ## Rebuild and restart all services
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d

ps: ## Show running containers
	docker-compose ps

test-health: ## Test the health endpoint
	@curl -s http://localhost:8080/health | jq '.'

test-predict: ## Test the predict endpoint with sample data
	@curl -s -X POST http://localhost:8080/predict \
		-H "Content-Type: application/json" \
		-d '{"title": "Smart Watch", "description": "Advanced fitness tracking"}' | jq '.'

test-metrics: ## View Prometheus metrics
	@curl -s http://localhost:8080/metrics/ | grep -E "api_requests_total|api_latency_seconds_count|model_validity_score"

dev: ## Run service locally (for development)
	uvicorn src.inference.app:app --reload --port 8080

clean: ## Remove containers, volumes, and images
	docker-compose down -v
	docker rmi ad-creative-inference:latest || true

install: ## Install Python dependencies locally
	pip install -r requirements.txt

format: ## Format code with black
	black src/ tests/

lint: ## Lint code with flake8
	flake8 src/ tests/

test-unit: ## Run unit tests
	pytest tests/unit/ -v

test-integration: ## Run integration tests
	pytest tests/integration/ -v

test-all: test-unit test-integration ## Run all tests

docker-build: ## Build Docker image manually
	docker build -t ad-creative-inference:latest .

docker-run: ## Run Docker container manually
	docker run -d -p 8080:8080 --name ad-creative-inference ad-creative-inference:latest

# Kubernetes commands
k8s-deploy: ## Deploy to Kubernetes cluster
	kubectl apply -k k8s/

k8s-delete: ## Delete Kubernetes deployment
	kubectl delete -k k8s/

k8s-status: ## Check Kubernetes deployment status
	@echo "=== Namespace ==="
	kubectl get ns mlops
	@echo "\n=== Pods ==="
	kubectl get pods -n mlops
	@echo "\n=== Services ==="
	kubectl get svc -n mlops
	@echo "\n=== HPA ==="
	kubectl get hpa -n mlops
	@echo "\n=== Ingress ==="
	kubectl get ingress -n mlops

k8s-logs: ## View Kubernetes pod logs
	kubectl logs -n mlops -l app=ad-creative-inference --tail=100 -f

k8s-describe: ## Describe Kubernetes deployment
	kubectl describe deployment ad-creative-inference -n mlops

k8s-scale: ## Scale deployment (usage: make k8s-scale REPLICAS=5)
	kubectl scale deployment ad-creative-inference -n mlops --replicas=$(REPLICAS)

k8s-restart: ## Restart Kubernetes deployment
	kubectl rollout restart deployment ad-creative-inference -n mlops

k8s-port-forward: ## Port forward to access service locally
	kubectl port-forward -n mlops svc/ad-creative-inference 8080:8080
