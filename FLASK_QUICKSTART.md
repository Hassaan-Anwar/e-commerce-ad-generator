# Quick Start Guide - Flask UI

## 🚀 Running Locally with Docker Compose

### Start All Services
```bash
# Build images
make build

# Start all services (includes Flask UI)
make up
```

### Access Services
- **Flask UI:** http://localhost:5001 (NEW!)
- **API Docs:** http://localhost:8080/docs
- **Prometheus:** http://localhost:9090
- **Grafana:** http://localhost:3000 (admin/admin)
- **MLflow:** http://localhost:5000
- **Airflow:** http://localhost:8081 (admin/admin)

### Stop Services
```bash
make down
```

---

## ☸️ Deploying to Kubernetes

### 1. Create Namespace
```bash
kubectl apply -f k8s/namespace.yaml
```

### 2. Deploy Inference Service with Autoscaling
```bash
# Deploy the FastAPI inference service
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
```

### 3. Deploy Flask UI with Autoscaling
```bash
# Deploy the Flask web UI
kubectl apply -f k8s/flask-ui-deployment.yaml
```

### 4. Verify Deployment
```bash
# Check pods
kubectl get pods -n mlops

# Expected output:
# NAME                                     READY   STATUS    RESTARTS
# ad-creative-inference-xxxxxxxxx-xxxxx    1/1     Running   0
# ad-creative-inference-xxxxxxxxx-xxxxx    1/1     Running   0
# flask-ui-xxxxxxxxx-xxxxx                 1/1     Running   0
# flask-ui-xxxxxxxxx-xxxxx                 1/1     Running   0

# Check services
kubectl get svc -n mlops

# Check HPA (autoscaling)
kubectl get hpa -n mlops

# Expected output:
# NAME                         REFERENCE                   TARGETS   MINPODS   MAXPODS
# ad-creative-inference-hpa    Deployment/ad-creative...   50%/70%   2         10
# flask-ui-hpa                 Deployment/flask-ui         30%/70%   2         5
```

### 5. Access the Application

#### Option A: Port Forward (for testing)
```bash
# Forward Flask UI
kubectl port-forward -n mlops service/flask-ui 5001:5000

# Access at: http://localhost:5001
```

#### Option B: LoadBalancer (production)
```bash
# Get external IP
kubectl get svc -n mlops flask-ui-lb

# Wait for EXTERNAL-IP to be assigned
# Access at: http://<EXTERNAL-IP>
```

---

## 🧪 Testing Autoscaling

### Test HPA Scaling
```bash
# Generate load on inference service
kubectl run -n mlops -i --tty load-generator --rm \
  --image=busybox --restart=Never -- /bin/sh

# Inside the pod, run:
while true; do 
  wget -q -O- http://ad-creative-inference:8080/health
done

# In another terminal, watch HPA scale
kubectl get hpa -n mlops --watch
```

### Monitor Pods Scaling
```bash
# Watch pods being created/terminated
kubectl get pods -n mlops --watch
```

---

## 📊 Monitoring

### View Metrics
```bash
# Port forward Prometheus
kubectl port-forward -n mlops service/prometheus 9090:9090

# Open http://localhost:9090

# Example queries:
# - api_requests_total
# - api_request_duration_seconds
# - api_quality_score
```

### View Dashboards
```bash
# Port forward Grafana
kubectl port-forward -n mlops service/grafana 3000:3000

# Open http://localhost:3000 (admin/admin)
```

---

## 🔍 Troubleshooting

### Check Logs
```bash
# Inference service logs
kubectl logs -n mlops -l app=ad-creative-inference --tail=100 -f

# Flask UI logs
kubectl logs -n mlops -l app=flask-ui --tail=100 -f
```

### Check Events
```bash
kubectl get events -n mlops --sort-by='.lastTimestamp'
```

### Describe Resources
```bash
# Check deployment details
kubectl describe deployment -n mlops ad-creative-inference
kubectl describe deployment -n mlops flask-ui

# Check HPA details
kubectl describe hpa -n mlops ad-creative-inference-hpa
kubectl describe hpa -n mlops flask-ui-hpa
```

### Common Issues

#### Pods not starting
```bash
# Check pod status
kubectl get pods -n mlops

# Describe failing pod
kubectl describe pod -n mlops <pod-name>

# Check logs
kubectl logs -n mlops <pod-name>
```

#### HPA not scaling
```bash
# Check if metrics-server is installed
kubectl get deployment metrics-server -n kube-system

# If not installed:
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

#### Services not accessible
```bash
# Check service endpoints
kubectl get endpoints -n mlops

# Test internal connectivity
kubectl run -n mlops test-pod --image=busybox --rm -it -- /bin/sh
# Inside pod:
wget -O- http://ad-creative-inference:8080/health
wget -O- http://flask-ui:5000/api/health
```

---

## 🎯 Quick Test

### Test the Full Stack
```bash
# 1. Health check
curl http://localhost:8080/health

# 2. Get sample product
curl http://localhost:8080/products/sample

# 3. Generate creative
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Wireless Bluetooth Headphones",
    "description": "Premium noise-cancelling headphones with 30-hour battery",
    "brand": "TechAudio",
    "category": "Electronics",
    "use_ml_model": false
  }'

# 4. Open Flask UI
open http://localhost:5001
```

---

## 📝 Summary

✅ **Kubernetes Deployment Verified:**
- FastAPI inference service with REST API
- Horizontal Pod Autoscaling (2-10 replicas)
- CPU, memory, and custom metrics-based scaling
- LoadBalancer services for external access

✅ **Flask UI Deployed:**
- Production-ready Flask application
- Replaces Streamlit
- Horizontal Pod Autoscaling (2-5 replicas)
- Professional Bootstrap UI
- Integrated with inference API

✅ **All Services Running:**
- Inference API (FastAPI)
- Flask Web UI
- Prometheus (metrics)
- Grafana (dashboards)
- MLflow (experiment tracking)
- Airflow (pipeline orchestration)
