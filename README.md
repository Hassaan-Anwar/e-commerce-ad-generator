# 🎨 E-Commerce Ad Creative Generator
[![MLOps](https://img.shields.io/badge/MLOps-Production%20Ready-success)](https://github.com/Hassaan-Anwar)
[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED)](https://docker.com)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-326CE5)](https://kubernetes.io)
[![Azure](https://img.shields.io/badge/Azure-Deployed-0078D4)](https://azure.microsoft.com)

An end-to-end MLOps system for generating AI-powered e-commerce ad creatives with full production infrastructure including monitoring, orchestration, autoscaling, and automated deployment capabilities.

**🚀 Live Demo:** [View API Documentation (Swagger)](https://ad-generator-app.azurewebsites.net/docs)



## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Features](#-features)
- [Quick Start](#-quick-start)
- [Services & Ports](#-services--ports)
- [Usage Guide](#-usage-guide)
- [Deployment](#-deployment)
- [Monitoring & Observability](#-monitoring--observability)
- [Data Pipeline & ML Workflow](#-data-pipeline--ml-workflow)
- [Testing](#-testing)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Project Structure](#-project-structure)
- [Known Issues](#-known-issues)
- [Contributing](#-contributing)

---

## 🎯 Overview

This project implements a complete MLOps platform for generating advertising creatives for e-commerce products. It demonstrates industry best practices for:

- **Microservices Architecture**: FastAPI inference service, Flask UI, separate monitoring stack
- **Containerization**: Docker & Docker Compose for local development
- **Orchestration**: Kubernetes deployment with autoscaling capabilities
- **Monitoring**: Prometheus metrics collection and Grafana dashboards
- **ML Pipeline**: Airflow DAGs for data ingestion and model training
- **Experiment Tracking**: MLflow for model versioning and metrics
- **Production Ready**: Health checks, graceful shutdowns, resource limits, and error handling

### Key Technologies

- **Backend API**: FastAPI (Python 3.11+)
- **Web UI**: Flask with Bootstrap 5
- **ML Framework**: PyTorch/Transformers (planned)
- **Workflow Orchestration**: Apache Airflow
- **Experiment Tracking**: MLflow
- **Monitoring**: Prometheus + Grafana
- **Container Orchestration**: Docker Compose, Kubernetes
- **Infrastructure**: Minikube (local)
- **Cloud**: Microsoft Azure

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│  ┌──────────────────┐              ┌────────────────────────┐  │
│  │   Flask Web UI   │              │   Direct API Access    │  │
│  │  (Port 5001)     │              │   (Port 8080)          │  │
│  │  - Bootstrap UI  │              │   - REST API           │  │
│  │  - Session Mgmt  │              │   - Swagger Docs       │  │
│  └────────┬─────────┘              └───────────┬────────────┘  │
└───────────┼────────────────────────────────────┼────────────────┘
            │                                    │
            └────────────┬───────────────────────┘
                         │
            ┌────────────▼────────────┐
            │   FastAPI Service       │
            │   (Inference API)       │
            │   - /health             │
            │   - /predict            │
            │   - /metrics            │
            │   - /products/*         │
            └────────┬────────────────┘
                     │
        ┏━━━━━━━━━━━━┻━━━━━━━━━━━━━┓
        ┃                           ┃
    ┌───▼────┐                ┌─────▼──────┐
    │Prometheus│              │   MLflow   │
    │(Metrics) │              │(Experiments)│
    │Port 9090 │              │ Port 5000  │
    └───┬────┘                └────────────┘
        │
    ┌───▼────┐
    │ Grafana│
    │(Dashboards)
    │Port 3000│
    └────────┘

┌─────────────────────────────────────────┐
│      ORCHESTRATION & DATA PIPELINE      │
│  ┌──────────────────────────────────┐  │
│  │     Apache Airflow               │  │
│  │     Port 8081                    │  │
│  │  ┌────────────────────────────┐  │  │
│  │  │  Data Ingestion DAG        │  │  │
│  │  │  - Fetch data              │  │  │
│  │  │  - Validate                │  │  │
│  │  │  - Feature engineering     │  │  │
│  │  └────────────────────────────┘  │  │
│  │  ┌────────────────────────────┐  │  │
│  │  │  Model Training DAG        │  │  │
│  │  │  - Load data               │  │  │
│  │  │  - Train model             │  │  │
│  │  │  - Evaluate & register     │  │  │
│  │  └────────────────────────────┘  │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Kubernetes Architecture (Production)

```
┌──────────────────────────────────────────────────────────────┐
│                    KUBERNETES CLUSTER                        │
│                                                              │
│  ┌────────────────────┐         ┌──────────────────────┐   │
│  │   LoadBalancer     │         │   LoadBalancer       │   │
│  │   (Flask UI)       │         │   (Inference API)    │   │
│  │   Port 80          │         │   Port 80            │   │
│  └────────┬───────────┘         └─────────┬────────────┘   │
│           │                               │                 │
│  ┌────────▼───────────┐         ┌─────────▼────────────┐   │
│  │  Flask UI Pods     │         │  Inference Pods      │   │
│  │  Replicas: 2-5     │◄────────│  Replicas: 2-10      │   │
│  │  (HPA Enabled)     │         │  (HPA Enabled)       │   │
│  └────────────────────┘         └──────────┬───────────┘   │
│                                            │                │
│                                   ┌────────▼─────────┐      │
│                                   │  Prometheus      │      │
│                                   │  (Metrics)       │      │
│                                   └──────────────────┘      │
│                                                              │
│  HPA Metrics:                                               │
│  - CPU: 70% threshold                                       │
│  - Memory: 80% threshold                                    │
│  - Custom: 100 req/s                                        │
└──────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### ✅ Completed Features

#### Phase 1: Foundation (100%)
- ✅ FastAPI inference service with `/health` and `/predict` endpoints
- ✅ Pydantic models for request/response validation
- ✅ Comprehensive error handling and logging
- ✅ Product sample data and category management

#### Phase 2: Containerization (100%)
- ✅ Multi-stage Dockerfile for optimized production builds
- ✅ Docker Compose for local development with full stack
- ✅ Flask UI containerization with Gunicorn WSGI server
- ✅ Service orchestration and networking


#### Phase 3: Kubernetes Deployment (100%)
- ✅ Complete K8s manifests (namespace, deployment, service, HPA, ingress)
- ✅ Horizontal Pod Autoscaler with multiple metrics
- ✅ Health checks (liveness, readiness, startup probes)
- ✅ Resource limits and requests
- ✅ LoadBalancer and ClusterIP services
- ✅ Flask UI Kubernetes deployment with HPA

  
#### Phase 4: Monitoring (100%)
- ✅ Prometheus metrics integration at `/metrics` endpoint
- ✅ Custom metrics:
  - `api_requests_total` - Request counter
  - `api_latency_seconds` - Latency histogram
  - `model_validity_score` - Quality gauge
- ✅ Grafana dashboards with auto-provisioning
- ✅ Real-time
-  visualization of API performance



#### Workflow Orchestration (100%)
- ✅ Apache Airflow integration
- ✅ Data ingestion DAG
- ✅ Model training DAG
- ✅ MLflow experiment tracking integration




## 🚀 Quick Start

### Prerequisites

- **Docker** (20.10+) and **Docker Compose** (2.0+)
- **Python 3.11+** (for local development)
- **kubectl** (for Kubernetes deployment)
- **Minikube** or Kubernetes cluster (for K8s deployment)
- **Make** (optional, for convenience commands)

### Installation & Startup

#### Option 1: Using Make (Recommended)

```bash
# Clone the repository
cd e-commerce-ad-creative-generator

# Build Docker images
make build

# Start all services
make up

# View service status
make ps
```

#### Option 2: Using Docker Compose Directly

```bash
# Start all services
docker-compose up -d

# Check service status
docker ps

# View logs
docker-compose logs -f
```

#### Option 3: Local Development (Without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Start the inference API
uvicorn src.inference.app:app --reload --port 8080

# In another terminal, start Flask UI
export API_URL=http://localhost:8080
python flask_app.py
```

---

## 🌐 Services & Ports

Once started via Docker Compose, the following services will be available:

| Service | URL | Credentials | Description |
|---------|-----|-------------|-------------|
| **Flask Web UI** | http://localhost:5001 | N/A | User-friendly web interface for generating ad creatives |
| **Inference API** | http://localhost:8080 | N/A | FastAPI REST API for programmatic access |
| **API Documentation** | http://localhost:8080/docs | N/A | Interactive Swagger/OpenAPI documentation |
| **Prometheus** | http://localhost:9090 | N/A | Metrics collection and time-series database |
| **Grafana** | http://localhost:3000 | admin/admin | Visualization dashboards and monitoring |
| **MLflow** | http://localhost:5000 | N/A | Experiment tracking and model registry |
| **Airflow Webserver** | http://localhost:8081 | admin/admin | Workflow orchestration and DAG management |

### Service Details

#### Flask Web UI (Port 5001)
- Production-ready Flask application with Gunicorn
- Bootstrap 5 responsive design
- Session-based history tracking
- Sample product browser
- Real-time quality scoring visualization

#### Inference API (Port 8080)
- FastAPI high-performance REST API
- Automatic request validation with Pydantic
- Prometheus metrics endpoint
- Health check endpoint for monitoring
- Comprehensive error handling

**Available Endpoints:**
- `GET /health` - Health check status
- `POST /predict` - Generate ad creative
- `GET /metrics` - Prometheus metrics
- `GET /products/sample` - Get random product sample
- `GET /products/categories` - List available categories

#### Prometheus (Port 9090)
- Scrapes metrics from inference API every 10 seconds
- Stores time-series data
- Provides query interface for metrics analysis

#### Grafana (Port 3000)
- Auto-provisioned datasource (Prometheus)
- Pre-configured dashboard: "Ad Creative Inference Service"
- Real-time monitoring panels:
  - Total API Requests
  - Request Rate (per second)
  - Request Latency (p50, p95, p99)
  - Model Quality Score

#### MLflow (Port 5000)
- Experiment tracking
- Model versioning and registry
- Artifact storage
- Metrics comparison

#### Airflow (Port 8081)
- Workflow orchestration
- DAG management and scheduling
- Data pipeline automation
- Model training automation

---

## 📖 Usage Guide

### Using the Flask Web UI

1. **Open the UI** in your browser: (https://ad-generator-app.azurewebsites.net/docs#/)

2. **Generate Ad Creative**:
   - Enter product title and description
   - Select product category
   - Click "Generate Creative"
   - View the generated creative and quality score

3. **Use Sample Products**:
   - Click "Load Random Sample"
   - Review pre-filled data
   - Modify if needed
   - Generate creative

4. **View History**:
   - Navigate to "History" page
   - See all previously generated creatives
   - Filter by category or quality
   - Download or copy creatives

### Using the API Directly (Cloud)

#### Health Check

```bash
curl https://ad-generator-app.azurewebsites.net/health

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-14T10:30:00Z"
}
```

#### Generate Ad Creative

```bash
curl -X POST [https://ad-generator-app.azurewebsites.net/predict](https://ad-generator-app.azurewebsites.net/predict) \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Wireless Noise-Cancelling Headphones",
    "description": "Premium over-ear headphones with active noise cancellation",
    "category": "Electronics",
    "brand": "AudioPro",
    "use_ml_model": false
  }'
```

**Response:**
```json
{
  "creative": "🎧 Discover AudioPro Wireless Noise-Cancelling Headphones\n\n✨ Premium over-ear headphones with active noise cancellation, 30-hour battery life, and superior sound quality\n\n🌟 Features:\n• Crystal-clear audio quality\n• Long-lasting performance\n• Modern design\n\n💫 Perfect for music lovers and audiophiles!\n\n#Electronics #AudioPro #Quality",
  "quality": 0.85,
  "generation_time_ms": 12.5
}
```

#### Get Random Sample Product

```bash
curl http://localhost:8080/products/sample
```

#### List Available Categories

```bash
curl http://localhost:8080/products/categories
```

---

## 📦 Deployment

### Cloud Deployment (Azure Web App)

The application is currently deployed and live on **Microsoft Azure** using Azure Web App for Containers.

- **Live URL**: [https://ad-generator-app.azurewebsites.net](https://ad-generator-app.azurewebsites.net)
- **Docs URL**: [https://ad-generator-app.azurewebsites.net/docs](https://ad-generator-app.azurewebsites.net/docs)

**Deployment Strategy:**
1. **Container Build**: Docker image built locally/via cloud shell.
2. **Registry**: Images pushed to Azure Container Registry (ACR).
3. **Service**: Azure Web App configured to pull `latest` image from ACR.
4. **Configuration**: Environment variables (`WEBSITES_PORT=8080`) managed via Azure Portal.
5. **Autoscaling**: Enabled via Azure App Service Plan (CPU > 70%).

---

## ☸️ Kubernetes Deployment (Local)

While the cloud deployment uses Azure Web Apps for efficiency, full Kubernetes manifests are provided and tested locally using Minikube.

### Step 1: Build and Push Docker Image

```
# Build the image
docker build -t ad-creative-inference:latest .
```
### Step 2: Deploy to Minikube
```

# Apply all manifests
kubectl apply -k k8s/

# Verify Pods
kubectl get pods -n mlops
```
### Step 3: Access Local K8s
```
# Port Forward
kubectl port-forward -n mlops service/ad-creative-inference 8080:8080
```
#### Option A: Port Forwarding (for testing)

```
# Forward Flask UI
kubectl port-forward -n mlops service/flask-ui 5001:5000

# Forward Inference API
kubectl port-forward -n mlops service/ad-creative-inference 8080:8080
# Access at:
# - Flask UI: http://localhost:5001
# - API: http://localhost:8080
```

#### Option B: LoadBalancer (production)

```
# Get external IP for Flask UI
kubectl get svc -n mlops flask-ui-lb

# Get external IP for Inference API
kubectl get svc -n mlops ad-creative-inference-lb

# Wait for EXTERNAL-IP to be assigned
# Access at: http://<EXTERNAL-IP>
```

#### Option C: Ingress (with domain)

```
# Update your DNS to point to the Ingress controller
# Access at: https://ad-creative.yourdomain.com
```

### Kubernetes Autoscaling

The deployment includes Horizontal Pod Autoscalers (HPA) that automatically scale based on:

**Inference API:**
- Min replicas: 2
- Max replicas: 10
- Scaling triggers:
  - CPU utilization > 70%
  - Memory utilization > 80%
  - Request rate > 100 req/sec

**Flask UI:**
- Min replicas: 2
- Max replicas: 5
- Scaling triggers:
  - CPU utilization > 70%
  - Memory utilization > 80%

#### Testing Autoscaling

```bash
# Generate load on the inference service
kubectl run -n mlops -i --tty load-generator --rm \
  --image=busybox --restart=Never -- /bin/sh

# Inside the pod, run:
while true; do 
  wget -q -O- http://ad-creative-inference:8080/health
done

# In another terminal, watch HPA scale
kubectl get hpa -n mlops --watch
```

### Kubernetes Make Commands

```bash
make k8s-deploy         # Deploy to Kubernetes
make k8s-delete         # Delete deployment
make k8s-status         # Check deployment status
make k8s-logs           # View pod logs
make k8s-describe       # Describe deployment
make k8s-scale REPLICAS=5  # Manual scaling
make k8s-restart        # Restart deployment
make k8s-port-forward   # Port forward to local
```

---

## 📊 Monitoring & Observability

### Prometheus Metrics

The inference API exposes custom metrics at `/metrics` endpoint:

#### Available Metrics

1. **`api_requests_total`** (Counter)
   - Total number of requests to the API
   - Labels: `method`, `endpoint`, `status`
   - Use case: Track API usage and request patterns

2. **`api_latency_seconds`** (Histogram)
   - Distribution of request latency
   - Buckets: 0.005s to 10s
   - Use case: Identify performance bottlenecks, calculate percentiles

3. **`model_validity_score`** (Gauge)
   - Quality score of generated creatives (0.0 to 1.0)
   - Use case: Monitor model output quality over time

#### Querying Prometheus

Access Prometheus at http://localhost:9090 and try these queries:

```promql
# Total requests
api_requests_total

# Request rate per second
rate(api_requests_total[1m])

# 95th percentile latency
histogram_quantile(0.95, rate(api_latency_seconds_bucket[5m]))

# 99th percentile latency
histogram_quantile(0.99, rate(api_latency_seconds_bucket[5m]))

# Average quality score
avg_over_time(model_validity_score[5m])
```

### Grafana Dashboards

Access Grafana at http://localhost:3000 (login: admin/admin)

The pre-configured dashboard "Ad Creative Inference Service" includes:

1. **Total API Requests Panel**
   - Cumulative request count over time
   - Helps identify usage trends

2. **Request Rate Panel**
   - Requests per second
   - Real-time traffic monitoring

3. **Request Latency Panel**
   - p50 (median), p95, and p99 latencies
   - Performance monitoring at different percentiles

4. **Model Quality Score Panel**
   - Current quality gauge (0-1 scale)
   - Track model output quality

### Generating Test Traffic
#### Generate 100 requests (Run this to trigger Autoscaling!)
Replace with your Azure URL for cloud testing
export API_URL="https://ad-generator-app.azurewebsites.net" 

for i in {1..100}; do
  curl -X POST $API_URL/predict \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Product $i\", \"description\": \"Test product\", \"category\": \"Electronics\"}" \
    > /dev/null 2>&1
  sleep 0.2
done

# Then check Grafana dashboard for updated metrics
```

---

## 🔄 Data Pipeline & ML Workflow

### Apache Airflow Setup

The project includes two main DAGs for data and ML workflows:

1. **Data Ingestion DAG** (`data_ingestion_dag.py`)
   - Scheduled: Daily
   - Tasks:
     - Fetch data from source
     - Validate data quality
     - Extract features
     - Push to feature store
     - Check for data drift

2. **Model Training DAG** (`model_training_dag.py`)
   - Scheduled: Weekly
   - Tasks:
     - Load data from feature store
     - Split train/test sets
     - Train model
     - Evaluate performance
     - Register model in MLflow
     - Deploy if performance improves

### Accessing Airflow

The Airflow web UI is available at http://localhost:8081 (admin/admin)

All DAG files are located in the `airflow_dags/` directory and are automatically loaded.

### Running DAGs

1. Open Airflow UI: http://localhost:8081
2. Enable the DAG by toggling the switch
3. Click "Trigger DAG" to run manually
4. View logs and task status in the Graph or Tree view

### MLflow Experiment Tracking

Access MLflow at http://localhost:5000

Features:
- Track experiments and runs
- Compare model metrics
- Version models
- Store artifacts (model files, plots, etc.)
- Model registry for production deployment

---

## 🧪 Testing

### API Testing

#### Health Check
```bash
make test-health
# or
curl http://localhost:8080/health
```

#### Prediction Endpoint
```bash
make test-predict
# or
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Smart Watch",
    "description": "Advanced fitness tracking with heart rate monitor",
    "category": "Electronics"
  }'
```

#### Metrics Endpoint
```bash
make test-metrics
# or
curl http://localhost:8080/metrics/
```

### Running Tests Locally

```bash
# Install test dependencies
pip install -r requirements.txt

# Run unit tests
make test-unit
# or
pytest tests/unit/ -v

# Run integration tests
make test-integration
# or
pytest tests/integration/ -v

# Run all tests
make test-all
```

### Load Testing

For load testing, you can use tools like:

- **Apache Bench (ab)**:
  ```bash
  ab -n 1000 -c 10 http://localhost:8080/health
  ```

- **Locust** (install separately):
  ```bash
  pip install locust
  locust -f tests/load/locustfile.py
  ```

---

## ⚙️ Configuration

### Environment Variables

#### Inference Service
- `PORT`: 8080
- `METRICS_ENABLED`: true
- `PYTHONUNBUFFERED`: 1

#### Flask UI
- `API_URL`: http://inference:8080 (Docker Network) or https://ad-generator-app.azurewebsites.net/docs (Cloud)

#### Airflow
- `AIRFLOW__CORE__EXECUTOR`: LocalExecutor
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`: postgresql+psycopg2://airflow:airflow@airflow-postgres/airflow

### Configuration Files

- **Prometheus**: `configs/prometheus/prometheus.yml`
- **Grafana Datasources**: `configs/grafana/provisioning/datasources/`
- **Grafana Dashboards**: `configs/grafana/provisioning/dashboards/`
- **Kubernetes ConfigMap**: `k8s/configmap.yaml`
- **Docker Compose**: `docker-compose.yml`

### Customizing Prometheus Scraping

Edit `configs/prometheus/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'inference-api'
    static_configs:
      - targets: ['inference:8080']
    scrape_interval: 10s  # Adjust scrape frequency
    metrics_path: '/metrics'
```

### Customizing Grafana Dashboards

Dashboards are auto-provisioned from `configs/grafana/provisioning/dashboards/inference-dashboard.json`

To customize:
1. Edit the JSON file directly
2. Or modify via Grafana UI and export the JSON
3. Restart Grafana to apply changes

---

## 🔧 Troubleshooting

### Common Issues

#### Ports Already in Use

**Problem**: `Error: Port 8080 is already allocated`

**Solution**:
```bash
# Stop any existing processes
make down
pkill -f uvicorn

# Check what's using the port
lsof -i :8080

# Then restart
make up
```

#### Containers Not Starting

**Problem**: Containers exit immediately or fail to start

**Solution**:
```bash
# Check container logs
make logs

# Specific service logs
make logs-inference
docker-compose logs grafana

# Inspect container
docker inspect ad-creative-inference
```

#### Metrics Not Showing in Grafana

**Problem**: Grafana dashboard is empty

**Solution**:
1. Wait 30 seconds for Prometheus to scrape metrics
2. Generate some API traffic: `make test-predict`
3. Check Prometheus is scraping: http://localhost:9090/targets
4. Verify datasource in Grafana: Configuration → Data Sources

#### HPA Not Scaling in Kubernetes

**Problem**: Pods not scaling despite high load

**Solution**:
```bash
# Check if metrics-server is installed
kubectl get deployment metrics-server -n kube-system

# If not installed:
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Check HPA status
kubectl describe hpa ad-creative-inference-hpa -n mlops

# Check metrics availability
kubectl top pods -n mlops
```

#### Airflow DAGs Not Appearing

**Problem**: DAGs don't show up in Airflow UI

**Solution**:
```bash
# Check DAG files are mounted
docker exec airflow-webserver ls /opt/airflow/dags

# Check DAG parsing errors
docker exec airflow-webserver airflow dags list

# View scheduler logs
docker-compose logs airflow-scheduler
```

#### Cannot Access Services

**Problem**: Services not accessible via browser

**Solution**:
```bash
# Check all services are running
make ps

# Verify port mappings
docker ps

# Check firewall/network settings
# Ensure localhost/127.0.0.1 is not blocked
```

### Debugging Tips

1. **Check Service Health**:
   ```bash
   curl http://localhost:8080/health
   curl http://localhost:5001/api/health
   ```

2. **View All Logs**:
   ```bash
   make logs
   ```

3. **Rebuild from Scratch**:
   ```bash
   make clean
   make rebuild
   ```

4. **Check Docker Resources**:
   ```bash
   docker system df
   docker system prune
   ```

5. **Validate Docker Compose**:
   ```bash
   docker-compose config
   ```

---

## 📁 Project Structure

```
.
├── README.md                      # This comprehensive guide
├── Makefile                       # Convenience commands
├── docker-compose.yml             # Local development stack
├── Dockerfile                     # Inference service container
├── Dockerfile.flask               # Flask UI container
├── requirements.txt               # Python dependencies
├── requirements-inference.txt     # Inference-specific dependencies
├── flask_app.py                   # Flask web application
│
├── src/                           # Source code
│   ├── inference/
│   │   └── app.py                 # FastAPI application & endpoints
│   ├── ml/
│   │   └── model.py               # ML model definitions
│   ├── data_ingest/
│   │   ├── loader.py              # Data loading utilities
│   │   └── ecommerceDataset.csv   # Sample product data
│   ├── exporter/
│   │   └── metrics.py             # Prometheus metrics definitions
│   ├── ui/
│   │   └── streamlit_app.py       # Legacy Streamlit app (deprecated)
│   └── utils/                     # Utility functions
│
├── templates/                     # Flask HTML templates
│   ├── index.html                 # Main UI page
│   ├── history.html               # Generation history page
│   ├── 404.html                   # Not found error page
│   └── 500.html                   # Server error page
│
├── airflow_dags/                  # Airflow DAG definitions
│   ├── __init__.py
│   ├── data_ingestion_dag.py      # Data pipeline DAG
│   └── model_training_dag.py      # Model training DAG
│
├── k8s/                           # Kubernetes manifests
│   ├── namespace.yaml             # Namespace definition
│   ├── configmap.yaml             # Configuration
│   ├── deployment.yaml            # Inference API deployment
│   ├── service.yaml               # Service definitions
│   ├── hpa.yaml                   # Horizontal Pod Autoscaler
│   ├── flask-ui-deployment.yaml   # Flask UI deployment
│   ├── ingress.yaml               # Ingress controller
│   ├── kustomization.yaml         # Kustomize config
│   └── extras.yaml                # Additional resources
│
├── configs/                       # Configuration files
│   ├── prometheus/
│   │   └── prometheus.yml         # Prometheus configuration
│   └── grafana/
│       └── provisioning/          # Auto-provisioned configs
│           ├── datasources/
│           │   └── prometheus.yml
│           └── dashboards/
│               ├── dashboard.yml
│               └── inference-dashboard.json
│
├── tests/                         # Test suites
│   ├── unit/                      # Unit tests
│   └── integration/               # Integration tests
│
└── data/                          # Data directory (generated)
```

---

## ⚠️ Known Issues

### GitHub Actions (CI/CD)
**Status**: ⚠️ Disabled (Billing Restrictions)

**Reason**: The GitHub Actions CI/CD pipeline is currently disabled due to billing limitations on the student GitHub account associated with the repository.

**Workaround Implemented**:
- **Build**: Images are built using Azure Cloud Shell / Local Docker.
- **Deploy**: Manual push to Azure Container Registry (ACR) triggers the Azure Web App update via Continuous Deployment webhook.
- **Testing**: Tests are run locally via `pytest` before push.

### Production Kubernetes
**Status**: 🚧 Local Only

**Reason**: Full Azure Kubernetes Service (AKS) deployment was not performed to conserve cloud credits. The project uses Azure Web App for Containers for the production endpoint, which provides a more cost-effective serverless container solution while maintaining Docker compatibility. Kubernetes manifests are fully functional on Minikube.

### Development Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `make test-all`
5. Format code: `make format`
6. Lint code: `make lint`
7. Commit changes: `git commit -m 'Add amazing feature'`
8. Push to branch: `git push origin feature/amazing-feature`
9. Open a Pull Request

### Code Standards

- Follow PEP 8 style guide for Python
- Write docstrings for all functions and classes
- Add unit tests for new features
- Update documentation as needed
- Keep commits atomic and well-described

---

## 📝 License

This is a university MLOps project developed for educational purposes.

**Course**: MLOps Fall 2025  
**Institution**: FAST - NUCES

---

## 👤 Author

**Hassaan Anwar**
- GitHub: [@Hassaan-Anwar](https://github.com/Hassaan-Anwar)
- Project: E-Commerce Ad Creative Generator
- Course: MLOps Fall 2025

---

## 🙏 Acknowledgments

- FastAPI framework for the excellent API development experience
- Prometheus & Grafana for monitoring and observability
- Apache Airflow for workflow orchestration
- MLflow for experiment tracking
- Kubernetes community for comprehensive documentation
- Docker for containerization platform
- Microsoft Azure for Student Credits
---

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **Kubernetes Documentation**: https://kubernetes.io/docs/
- **Prometheus Documentation**: https://prometheus.io/docs/
- **Grafana Documentation**: https://grafana.com/docs/
- **Airflow Documentation**: https://airflow.apache.org/docs/
- **MLflow Documentation**: https://mlflow.org/docs/
- **Docker Documentation**: https://docs.docker.com/
- **Flask Documentation**: https://flask.palletsprojects.com/
- **Azure Documentation**: https://learn.microsoft.com/en-us/azure/
---

## 🎓 Learning Outcomes

This project demonstrates:

1. **Microservices Architecture**: Designing and implementing distributed systems
2. **Containerization**: Docker and Docker Compose for application packaging
3. **Orchestration**: Kubernetes for container orchestration and scaling
4. **Monitoring**: Prometheus and Grafana for observability
5. **CI/CD Principles**: Automated testing and deployment
6. **ML Operations**: End-to-end ML workflow with training and inference
7. **API Design**: RESTful API development with FastAPI
8. **Infrastructure as Code**: Kubernetes manifests and configuration management
9. **Production Best Practices**: Health checks, logging, error handling, autoscaling

---

**For questions, issues, or suggestions, please open an issue on GitHub or contact the author.**

