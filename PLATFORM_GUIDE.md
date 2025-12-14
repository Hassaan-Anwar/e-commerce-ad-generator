# MLOps Platform - Complete Setup Guide

## 🚀 Quick Start

```bash
# 1. Start all services
make up

# 2. In a new terminal, start the web UI
pip install streamlit requests
streamlit run simple_ui.py

# 3. Access services
# - Web UI (Streamlit):  http://localhost:8501
# - Inference API:       http://localhost:8080/docs
# - MLflow:              http://localhost:5000
# - Prometheus:          http://localhost:9090
# - Grafana:             http://localhost:3000 (admin/admin)
```

## 📦 Services Overview

### 1. **Streamlit Web UI** (Port 8501)
- Beautiful web interface for generating ad creatives
- No API knowledge required
- Real-time analytics and history tracking
- Sample product browser
- Interactive quality scoring

**Features:**
- 🎯 Generate creatives with manual input or random samples
- 📊 Real-time analytics dashboard
- 📜 Generation history with filtering
- 📥 Download creatives
- 💡 Quality scoring visualization

### 2. **Inference API** (Port 8080)
- FastAPI REST API for programmatic access
- Prometheus metrics at `/metrics/`
- Health check at `/health`
- Swagger docs at `/docs`

**Endpoints:**
- `POST /predict` - Generate ad creative
- `GET /products/sample` - Get random product
- `GET /products/categories` - List categories

### 3. **Airflow** (Run Locally)
- Workflow orchestration for data pipelines
- DAGs defined in `airflow_dags/`
- Run locally with Apache Airflow

**Setup Airflow:**
```bash
# Install Airflow
pip install apache-airflow==2.8.0

# Set AIRFLOW_HOME
export AIRFLOW_HOME=~/airflow

# Copy DAGs
mkdir -p ~/airflow/dags
cp airflow_dags/*.py ~/airflow/dags/

# Initialize database
airflow db init

# Create admin user
airflow users create \
  --username admin \
  --password admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com

# Start services
airflow webserver --port 8081 &
airflow scheduler &
```

**DAGs Available:**
- `data_ingestion_pipeline` - Fetch, validate, extract features, push to feature store
- `model_training_pipeline` - Load data, train, evaluate, register in MLflow

### 4. **MLflow** (Port 5000)
- Experiment tracking
- Model versioning
- Artifact storage
- Model registry

**Features:**
- Track training runs
- Compare experiments
- Register models
- Version control

### 5. **Prometheus** (Port 9090)
- Metrics collection
- Time-series database
- Scrapes inference service every 10s

**Metrics:**
- `api_requests_total` - Total requests
- `api_latency_seconds` - Request latency
- `model_validity_score` - Quality score

### 6. **Grafana** (Port 3000)
- Metrics visualization
- Pre-configured dashboard: "Ad Creative Inference Service"
- Real-time monitoring

**Dashboard Panels:**
- Total API Requests
- Request Rate (per second)
- Request Latency (p50/p95/p99)
- Model Quality Score

## 🎨 Using the Web UI

### Start the UI
```bash
# Install dependencies
pip install streamlit requests

# Run the UI
streamlit run simple_ui.py
```

### Step 1: Open Browser
Browser will auto-open to http://localhost:8501

### Step 2: Generate Creative

**Manual Entry:**
1. Select "Manual Entry"
2. Enter product title and description
3. Choose category
4. Click "✨ Generate Creative"

**Random Sample:**
1. Select "Random Sample"
2. Click "🎲 Load Random Product"
3. Review and edit if needed
4. Click "✨ Generate Creative"

### Step 3: View Results
- See generated creative text
- Check quality score (0-1)
- View generation time
- Download or copy text

### Step 4: Analytics
- Navigate to "📊 Analytics" tab
- View quality distribution
- Check category breakdown
- Track quality trends

## 🔄 Data & Model Lifecycle (Using Airflow)

### Setup Airflow First
See "Airflow (Run Locally)" section above for setup instructions.

### Data Ingestion Flow
```
CSV/DB/API → Fetch → Validate → Extract Features → Feature Store → Check Drift
```

**Trigger manually:**
```bash
# Via Airflow UI (after setup)
1. Start Airflow: airflow webserver & airflow scheduler &
2. Go to http://localhost:8081
3. Enable "data_ingestion_pipeline" DAG
4. Click "Trigger DAG"
```

### Model Training Flow
```
Feature Store → Split Data → Train → Evaluate → MLflow → Register → Deploy
```

**Trigger manually:**
```bash
# Via Airflow UI (after setup)
1. Start Airflow: airflow webserver & airflow scheduler &
2. Go to http://localhost:8081
3. Enable "model_training_pipeline" DAG
4. Click "Trigger DAG"
```

### MLflow Tracking
```bash
# View experiments
open http://localhost:5000

# Browse runs
- Navigate to "ad-creative-generation" experiment
- Compare metrics across runs
- View artifacts and parameters
```

## 📊 Monitoring Setup

### View Grafana Dashboard
1. Open http://localhost:3000
2. Login: admin/admin
3. Navigate to "Dashboards" → "Ad Creative Inference Service"
4. View real-time metrics

### Query Prometheus
```bash
# Direct queries
open http://localhost:9090

# Example queries:
# - api_requests_total
# - rate(api_requests_total[1m])
# - histogram_quantile(0.95, rate(api_latency_seconds_bucket[5m]))
```

## 🧪 Testing

### Test API Directly
```bash
# Health check
curl http://localhost:8080/health

# Generate creative
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Wireless Headphones",
    "description": "Premium noise-cancelling headphones",
    "category": "Electronics"
  }'

# View metrics
curl http://localhost:8080/metrics/
```

### Generate Test Traffic
```bash
# Generate 50 requests
for i in {1..50}; do
  curl -X POST http://localhost:8080/predict \
    -H "Content-Type: application/json" \
    -d '{"title":"Product","description":"Test","category":"Electronics"}' \
    > /dev/null 2>&1
done
```

## 🔧 Troubleshooting

### Web UI not loading
```bash
# Make sure API is running
curl http://localhost:8080/health

# Install Streamlit
pip install streamlit requests

# Run UI
streamlit run simple_ui.py
```

### Airflow setup
```bash
# Install Airflow
pip install apache-airflow==2.8.0

# Set home directory
export AIRFLOW_HOME=~/airflow

# Initialize
airflow db init

# Start services
airflow webserver --port 8081 &
airflow scheduler &
```

### MLflow not accessible
```bash
# Check container
docker logs mlflow

# Verify volume
docker volume inspect mlops_mlflow-data

# Restart
docker-compose restart mlflow
```

### Grafana dashboard empty
```bash
# Generate traffic first
make test-predict

# Wait 10-30 seconds for Prometheus scrape
# Refresh Grafana dashboard
```

## 📁 Project Structure

```
.
├── src/
│   ├── inference/       # FastAPI app
│   ├── ml/              # ML models
│   ├── data_ingest/     # Data loaders
│   ├── exporter/        # Prometheus metrics
│   └── ui/              # Streamlit app
├── airflow_dags/        # Airflow workflows
│   ├── data_ingestion_dag.py
│   └── model_training_dag.py
├── k8s/                 # Kubernetes manifests
├── configs/
│   ├── prometheus/
│   └── grafana/
├── docker-compose.yml   # All services
├── Dockerfile           # Inference service
├── Dockerfile.streamlit # UI service
└── Makefile            # Common commands
```

## 🎯 Next Steps

1. **Customize Templates**: Edit `src/ml/model.py` to add more creative templates
2. **Add ML Model**: Integrate GPT-2 or other transformer models
3. **Extend Features**: Add more product attributes (price, rating, etc.)
4. **Production Deploy**: Use Kubernetes manifests in `k8s/`
5. **CI/CD**: Set up GitHub Actions for automated testing and deployment
6. **Monitoring**: Add alerting rules in Prometheus/Grafana

## 📚 Additional Resources

- **FastAPI Docs**: http://localhost:8080/docs
- **Airflow Docs**: https://airflow.apache.org/docs/
- **MLflow Docs**: https://mlflow.org/docs/latest/index.html
- **Streamlit Docs**: https://docs.streamlit.io/

## 🛑 Shutdown

```bash
# Stop all services
make down

# Clean up (removes volumes)
make clean
```
