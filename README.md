[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/EsmaCwYg)

# 🎨 E-Commerce Ad Creative Generator

An MLOps system for generating AI-powered ad creatives with full production infrastructure including monitoring, orchestration, and automated deployment.

## 📊 Current Implementation Status

### ✅ Completed
- **Phase 1: Foundation** (100%)
  - FastAPI inference service with `/health` and `/predict` endpoints
  - Pydantic models for request validation
  
- **Phase 6: Monitoring** (100%)
  - Prometheus metrics integration (`/metrics` endpoint)
  - Custom metrics: request counter, latency histogram, quality gauge
  - Grafana dashboards for visualization
  
- **Phase 4: Containerization** (100%)
  - Multi-stage Dockerfile for optimized builds
  - Docker Compose for local development
  - Full monitoring stack (Prometheus + Grafana)

### 🚧 In Progress / Planned
- Phase 2: ML Model Integration
- Phase 3: Data Pipeline (Airflow)
- Phase 5: Kubernetes Deployment
- Phase 7: CI/CD Pipeline
- Phase 8: Testing

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)

### Running with Docker Compose (Recommended)

```bash
# Start all services (inference API, Prometheus, Grafana)
docker-compose up -d

# Check service status
docker ps

# View logs
docker-compose logs -f inference
```

**Services:**
- **Flask UI**: http://localhost:5001
- **Inference API**: http://localhost:8080
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### Running Locally (Development)

```bash
# Install dependencies
pip install -r requirements.txt

# Start the service
uvicorn src.inference.app:app --reload --port 8080
```

---

## 🧪 Testing the API

### Health Check
```bash
curl http://localhost:8080/health
```

### Generate Ad Creative
```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Wireless Headphones",
    "description": "Premium noise-cancelling wireless headphones"
  }'
```

**Response:**
```json
{
  "creative": "Creative for Wireless Headphones: This product is amazing!",
  "quality": 0.5
}
```

### View Metrics
```bash
curl http://localhost:8080/metrics/
```

---

## 📊 Monitoring

### Prometheus Metrics

The service exposes the following custom metrics:

- **`api_requests_total`**: Counter tracking total API requests
- **`api_latency_seconds`**: Histogram measuring request latency
- **`model_validity_score`**: Gauge showing model quality score

**Access Prometheus:**
1. Open http://localhost:9090
2. Query examples:
   - `api_requests_total` - Total requests
   - `rate(api_requests_total[1m])` - Request rate per second
   - `histogram_quantile(0.95, rate(api_latency_seconds_bucket[5m]))` - 95th percentile latency

### Grafana Dashboard

**Access Grafana:**
1. Open http://localhost:3000
2. Login with `admin/admin`
3. Navigate to Dashboards → "Ad Creative Inference Service"

**Dashboard Panels:**
- Total API Requests
- Request Rate (per second)
- Request Latency (p50, p95, p99)
- Model Quality Score Gauge

---

## 🏗️ Architecture

```
┌─────────────────┐
│   Client App    │
└────────┬────────┘
         │
    ┌────▼─────┐
    │ Ingress  │
    └────┬─────┘
         │
┌────────▼───────────┐
│  FastAPI Service   │◄────┐
│  (Port 8080)       │     │
│  - /health         │     │
│  - /predict        │     │
│  - /metrics/       │     │
└────────┬───────────┘     │
         │                 │
         │ scrape          │
    ┌────▼─────┐           │
    │Prometheus│           │
    │(Port 9090│───────────┘
    └────┬─────┘
         │
    ┌────▼─────┐
    │ Grafana  │
    │(Port 3000│
    └──────────┘
```

---

## 📁 Project Structure

```
.
├── Dockerfile                  # Multi-stage production build
├── docker-compose.yml          # Local development stack
├── requirements.txt            # Python dependencies
├── src/
│   ├── inference/
│   │   └── app.py             # FastAPI application
│   ├── exporter/
│   │   └── metrics.py         # Prometheus metrics definitions
│   ├── ml/                    # ML models (TBD)
│   ├── data_ingest/           # Data ingestion (TBD)
│   └── utils/                 # Utilities
├── configs/
│   ├── prometheus/
│   │   └── prometheus.yml     # Prometheus configuration
│   └── grafana/
│       └── provisioning/      # Grafana dashboards & datasources
├── k8s/                       # Kubernetes manifests (TBD)
├── airflow_dags/              # Airflow DAGs (TBD)
└── tests/
    ├── unit/                  # Unit tests
    └── integration/           # Integration tests
```

---

## 🛠️ Development

### Stop Services
```bash
docker-compose down
```

### Rebuild After Changes
```bash
docker-compose up -d --build
```

### View Logs
```bash
docker-compose logs -f [service-name]
```

---

## 🔧 Configuration

### Environment Variables
- `PORT`: Service port (default: 8080)
- `PYTHONUNBUFFERED`: Enable Python output buffering

### Prometheus Scrape Configuration
Edit `configs/prometheus/prometheus.yml` to customize:
- Scrape intervals
- Target endpoints
- Alert rules

### Grafana Dashboards
Dashboards are provisioned automatically from:
- `configs/grafana/provisioning/dashboards/inference-dashboard.json`

---

## 🎯 Next Steps

1. **ML Model Integration**
   - Replace dummy predictions with real generative model
   - Integrate HuggingFace transformers or similar
   
2. **Kubernetes Deployment**
   - Create K8s deployment manifests
   - Configure HPA for auto-scaling
   
3. **CI/CD Pipeline**
   - GitHub Actions for automated testing & deployment
   
4. **Data Pipeline**
   - Airflow DAGs for training automation
   - MLflow for experiment tracking

---

## 📝 License

This is a university MLOps project.

---

## 👥 Author

Hassaan Anwar - MLOPS Fall 2025
