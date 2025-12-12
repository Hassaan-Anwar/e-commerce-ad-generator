# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the Ad Creative Generator service.

## Prerequisites

- Kubernetes cluster (v1.24+)
- kubectl configured
- Docker image built and pushed to registry
- (Optional) Nginx Ingress Controller
- (Optional) Cert-manager for SSL
- (Optional) Metrics Server for HPA

## Quick Start

### 1. Build and Push Docker Image

```bash
# Build the image
docker build -t your-registry/ad-creative-inference:latest .

# Push to registry
docker push your-registry/ad-creative-inference:latest
```

### 2. Update Image in Kustomization

Edit `kustomization.yaml` and update the image registry:

```yaml
images:
  - name: ad-creative-inference
    newName: your-registry/ad-creative-inference
    newTag: latest
```

### 3. Deploy to Kubernetes

```bash
# Apply all manifests
kubectl apply -k k8s/

# Or apply individually
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/ingress.yaml
```

### 4. Verify Deployment

```bash
# Check namespace
kubectl get ns mlops

# Check all resources
kubectl get all -n mlops

# Check pods
kubectl get pods -n mlops

# Check services
kubectl get svc -n mlops

# Check HPA
kubectl get hpa -n mlops

# Check ingress
kubectl get ingress -n mlops
```

### 5. View Logs

```bash
# View pod logs
kubectl logs -n mlops -l app=ad-creative-inference --tail=100 -f

# Describe pod
kubectl describe pod -n mlops -l app=ad-creative-inference
```

## Resource Files

### namespace.yaml
Creates the `mlops` namespace for isolating resources.

### configmap.yaml
Configuration settings:
- `LOG_LEVEL`: Logging level (INFO, DEBUG, WARNING, ERROR)
- `ENVIRONMENT`: Environment name (production, staging, development)
- `MODEL_TYPE`: Model type to use (template, ml)
- `METRICS_ENABLED`: Enable Prometheus metrics
- `API_WORKERS`: Number of worker processes

### deployment.yaml
Main application deployment with:
- **Replicas**: 3 pods for high availability
- **Rolling Updates**: Zero-downtime deployments
- **Resource Limits**: 
  - Requests: 512Mi RAM, 500m CPU
  - Limits: 2Gi RAM, 2 CPU
- **Health Checks**: Liveness, readiness, and startup probes
- **Security**: Non-root user, minimal capabilities
- **Anti-affinity**: Spreads pods across nodes

### service.yaml
Two services:
1. **ClusterIP** (`ad-creative-inference`): Internal access
   - Port 8080: HTTP API
   - Port 9090: Metrics
2. **LoadBalancer** (`ad-creative-inference-lb`): External access
   - Port 80 → 8080

### hpa.yaml
Horizontal Pod Autoscaler:
- **Min Replicas**: 2
- **Max Replicas**: 10
- **Metrics**:
  - CPU: 70% utilization
  - Memory: 80% utilization
  - Custom: 100 requests/sec
- **Scale Down**: Conservative (300s stabilization)
- **Scale Up**: Aggressive (0s stabilization)

### ingress.yaml
Nginx Ingress with:
- SSL/TLS termination
- Rate limiting (100 req/s)
- CORS enabled
- Path-based routing
- Health check support

### kustomization.yaml
Kustomize configuration for managing deployments across environments.

## Accessing the Service

### Internal (from within cluster)

```bash
# Using ClusterIP service
curl http://ad-creative-inference.mlops.svc.cluster.local:8080/health
```

### External (LoadBalancer)

```bash
# Get LoadBalancer IP
export LB_IP=$(kubectl get svc ad-creative-inference-lb -n mlops -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

# Test health endpoint
curl http://$LB_IP/health

# Test prediction
curl -X POST http://$LB_IP/predict \
  -H "Content-Type: application/json" \
  -d '{"title":"Product","description":"Test","category":"Electronics"}'
```

### Via Ingress (with domain)

```bash
# Update /etc/hosts or DNS
# Then access via domain
curl https://ad-creative.yourdomain.com/health
```

## Scaling

### Manual Scaling

```bash
# Scale to 5 replicas
kubectl scale deployment ad-creative-inference -n mlops --replicas=5

# Check status
kubectl get deployment ad-creative-inference -n mlops
```

### Auto Scaling (HPA)

HPA automatically scales based on:
- CPU usage > 70%
- Memory usage > 80%
- Request rate > 100/sec

```bash
# Watch HPA in action
kubectl get hpa -n mlops -w
```

## Monitoring

### Prometheus Metrics

```bash
# Port forward to access metrics
kubectl port-forward -n mlops svc/ad-creative-inference 8080:8080

# Access metrics
curl http://localhost:8080/metrics/
```

### Pod Metrics

```bash
# View resource usage
kubectl top pods -n mlops

# View node usage
kubectl top nodes
```

## Troubleshooting

### Pods not starting

```bash
# Check pod status
kubectl get pods -n mlops

# Describe pod for events
kubectl describe pod <pod-name> -n mlops

# Check logs
kubectl logs <pod-name> -n mlops
```

### Image pull errors

```bash
# Check image pull secrets
kubectl get secrets -n mlops

# Create image pull secret if needed
kubectl create secret docker-registry regcred \
  --docker-server=your-registry \
  --docker-username=your-username \
  --docker-password=your-password \
  -n mlops
```

### HPA not scaling

```bash
# Check metrics server is running
kubectl get deployment metrics-server -n kube-system

# Check HPA status
kubectl describe hpa ad-creative-inference-hpa -n mlops
```

### Ingress not working

```bash
# Check ingress controller
kubectl get pods -n ingress-nginx

# Check ingress resource
kubectl describe ingress ad-creative-inference-ingress -n mlops

# View ingress logs
kubectl logs -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx
```

## Updates and Rollouts

### Update Image

```bash
# Update deployment image
kubectl set image deployment/ad-creative-inference \
  inference=your-registry/ad-creative-inference:v2 \
  -n mlops

# Watch rollout status
kubectl rollout status deployment/ad-creative-inference -n mlops
```

### Rollback

```bash
# View rollout history
kubectl rollout history deployment/ad-creative-inference -n mlops

# Rollback to previous version
kubectl rollout undo deployment/ad-creative-inference -n mlops

# Rollback to specific revision
kubectl rollout undo deployment/ad-creative-inference -n mlops --to-revision=2
```

## Cleanup

```bash
# Delete all resources
kubectl delete -k k8s/

# Or delete namespace (removes everything)
kubectl delete namespace mlops
```

## Production Considerations

1. **Image Registry**: Use private registry with authentication
2. **Resource Limits**: Tune based on actual usage
3. **SSL Certificates**: Use cert-manager with Let's Encrypt
4. **Monitoring**: Integrate with Prometheus/Grafana
5. **Logging**: Use ELK or Loki stack
6. **Backup**: Regular etcd backups
7. **Network Policies**: Restrict pod-to-pod communication
8. **Pod Disruption Budget**: Prevent too many pods from going down
9. **Secrets Management**: Use Vault or sealed-secrets
10. **Multi-region**: Deploy across availability zones
