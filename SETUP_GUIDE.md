# 🚀 Quick Setup Guide

## What's Been Implemented

### ✅ Phase 1: Foundation (COMPLETE)
- FastAPI inference service with health and predict endpoints
- Request validation using Pydantic models
- Basic project structure

### ✅ Phase 4: Containerization (COMPLETE) 
- Multi-stage Dockerfile for optimized production images
- Docker Compose orchestration for local development
- Full monitoring stack integration

### ✅ Phase 6: Monitoring (COMPLETE)
- Prometheus metrics endpoint at `/metrics/`
- Three custom metrics:
  - `api_requests_total` - Request counter
  - `api_latency_seconds` - Latency histogram
  - `model_validity_score` - Quality gauge
- Grafana dashboard provisioning
- Automated data source configuration

---

## 🎯 Getting Started

### 1. Start All Services
```bash
# Using Makefile (recommended)
make up

# Or using docker-compose directly
docker-compose up -d
```

This starts:
- **Inference Service** on port 8080
- **Prometheus** on port 9090
- **Grafana** on port 3000

### 2. Test the API
```bash
# Health check
make test-health

# Predict endpoint
make test-predict

# View metrics
make test-metrics
```

### 3. Access Monitoring

**Prometheus:**
- URL: http://localhost:9090
- Try these queries:
  - `api_requests_total`
  - `rate(api_requests_total[1m])`
  - `histogram_quantile(0.95, rate(api_latency_seconds_bucket[5m]))`

**Grafana:**
- URL: http://localhost:3000
- Login: `admin` / `admin`
- Dashboard: "Ad Creative Inference Service" (auto-provisioned)

### 4. Generate Some Traffic
```bash
# Make several requests to see metrics in action
for i in {1..10}; do
  curl -X POST http://localhost:8080/predict \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Product $i\", \"description\": \"Test product\"}"
  sleep 1
done
```

### 5. View Real-Time Metrics
- Open Grafana dashboard
- Refresh to see:
  - Request counter increasing
  - Latency distribution
  - Quality scores
  - Request rate graph

---

## 📋 Available Commands

```bash
make help              # Show all available commands
make build             # Build Docker images
make up                # Start services
make down              # Stop services
make logs              # View all logs
make logs-inference    # View inference service logs
make restart           # Restart all services
make ps                # Show running containers
make clean             # Remove everything
```

---

## 🔍 Troubleshooting

### Port Already in Use
```bash
# Stop any existing processes
pkill -f uvicorn
make down
make up
```

### View Service Logs
```bash
make logs-inference
make logs-prometheus
make logs-grafana
```

### Rebuild from Scratch
```bash
make clean
make rebuild
```

### Check Container Status
```bash
make ps
docker ps
```

---

## 📊 Understanding the Metrics

### api_requests_total
- **Type:** Counter
- **What it tracks:** Total number of requests to `/predict`
- **Use case:** Track API usage over time

### api_latency_seconds
- **Type:** Histogram
- **What it tracks:** Distribution of request latency
- **Buckets:** 0.005s to 10s
- **Use case:** Identify performance issues, calculate percentiles

### model_validity_score
- **Type:** Gauge
- **What it tracks:** Quality score of the last prediction
- **Range:** 0.0 to 1.0
- **Use case:** Monitor model output quality

---

## 🎨 Grafana Dashboard Panels

1. **Total API Requests** - Shows cumulative request count
2. **Request Rate** - Requests per second over time
3. **Request Latency** - p50, p95, p99 percentiles
4. **Model Quality Score** - Current quality gauge (0-1)

---

## 🔄 Development Workflow

### Local Development (without Docker)
```bash
# Install dependencies
make install

# Run locally
make dev

# In another terminal, test
make test-health
make test-predict
```

### Docker Development
```bash
# Start stack
make up

# Make code changes...

# Rebuild and restart
make rebuild

# View logs
make logs-inference
```

---

## 📈 What's Next?

### Priority 1: ML Model Integration
- [ ] Replace dummy predictions with real model
- [ ] Integrate HuggingFace transformers
- [ ] Add model loading from MLflow

### Priority 2: Kubernetes Deployment
- [ ] Create K8s deployment manifests
- [ ] Configure Horizontal Pod Autoscaler
- [ ] Set up Ingress

### Priority 3: Testing
- [ ] Unit tests for endpoints
- [ ] Integration tests
- [ ] Load testing with Locust

### Priority 4: CI/CD
- [ ] GitHub Actions workflows
- [ ] Automated Docker builds
- [ ] Automated K8s deployments

---

## 💡 Tips

- Use `make help` to see all available commands
- The dashboard auto-refreshes every 5 seconds
- Prometheus retains data for 15 days by default
- Grafana dashboards are persisted in Docker volumes
- Use `make logs-inference` to debug API issues

---

## 🐛 Common Issues

**Issue:** Containers won't start
**Solution:** Check port availability, run `make down` then `make up`

**Issue:** Metrics not showing in Grafana
**Solution:** Wait 30s for Prometheus to scrape, check datasource config

**Issue:** Can't access Grafana
**Solution:** Ensure container is running: `docker ps | grep grafana`

**Issue:** API returns errors
**Solution:** Check logs: `make logs-inference`
