# 🎨 Ad Creative Generator - Quick Start

## 🚀 Start Everything

```bash
make up
```

**Services Available:**
- 🎯 **Inference API**: http://localhost:8080
- 🔬 **MLflow**: http://localhost:5000  
- 📊 **Prometheus**: http://localhost:9090
- 📈 **Grafana**: http://localhost:3000 (admin/admin)

## 📝 Test the API

```bash
# Generate ad creative
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Wireless Headphones",
    "description": "Premium noise-cancelling headphones with 30-hour battery",
    "category": "Electronics"
  }'
```

## 📊 View Dashboards

1. **Grafana**: http://localhost:3000
   - Login: admin/admin
   - Navigate to: Dashboards → "Ad Creative Inference Service"
   - See: Request rate, latency, quality scores

2. **MLflow**: http://localhost:5000
   - Experiment tracking
   - Model versioning
   - Metrics comparison

## 🔄 Airflow Workflows

The DAGs are in `airflow_dags/`:
- **data_ingestion_dag.py**: Daily data pipeline
- **model_training_dag.py**: Weekly model training

To run Airflow locally:
```bash
# Install airflow
pip install apache-airflow==2.8.0

# Initialize DB
airflow db init

# Create admin user
airflow users create \
  --username admin \
  --password admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com

# Start webserver & scheduler
airflow webserver --port 8081 &
airflow scheduler &
```

## 🛠️ Common Commands

```bash
# View logs
make logs

# Restart services
make restart

# Stop everything
make down

# Test endpoints
make test-health
make test-predict
```

## 📖 Full Documentation

See [PLATFORM_GUIDE.md](PLATFORM_GUIDE.md) for complete documentation.
