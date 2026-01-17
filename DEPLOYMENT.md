# SmartInvest - MLOps Deployment Guide

## 🚀 Quick Start

Get SmartInvest running on Kubernetes with autoscaling in 3 commands:

```bash
# 1. Set your OpenAI API key
export OPENAI_API_KEY="your-key-here"

# 2. Deploy to Kubernetes
./deploy.sh

# 3. Run stress test to see autoscaling
cd stress-test && ./run-tests.sh
```

---

## 📋 Prerequisites

### Required
- **Kubernetes cluster** (Minikube, Kind, or Docker Desktop)
- **kubectl** configured
- **Docker** installed
- **OpenAI API key**

### Optional (for stress testing)
- **k6** (`brew install k6`)
- **Apache Bench** (`brew install httpd`)

### Check Prerequisites
```bash
# Check Kubernetes
kubectl cluster-info

# Check Docker
docker --version

# Start Minikube (if using)
minikube start
minikube addons enable metrics-server
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Load Balancer (Frontend Service)            │
└───────────────┬─────────────────────┬───────────────────┘
                │                     │
    ┌───────────▼──────────┐  ┌───────▼──────────┐
    │ Frontend Pods (1-5)  │  │  Backend Pods    │
    │   Streamlit UI       │  │  (2-10) FastAPI  │
    │   Auto-scales @ 60%  │  │  Auto-scales @ 70%│
    └──────────────────────┘  └───────┬──────────┘
                                      │
                              ┌───────▼──────────┐
                              │ Persistent Volume│
                              │   ML Models      │
                              └──────────────────┘
```

---

## 📁 Project Structure

```
practical-mlops/
├── Dockerfile.api          # Enhanced backend image (multi-stage)
├── Dockerfile.web          # Enhanced frontend image (multi-stage)
├── docker-compose.yml      # Local testing
├── deploy.sh              # 🎯 One-command deployment
├── cleanup.sh             # Clean up resources
├── k8s/
│   ├── deployment-api.yaml    # Backend: 2-10 replicas
│   ├── deployment-web.yaml    # Frontend: 1-5 replicas
│   ├── hpa-backend.yaml      # Autoscaling config
│   ├── hpa-frontend.yaml     # Autoscaling config
│   ├── pvc-models.yaml       # Persistent storage
│   └── configmap.yaml        # Environment variables
└── stress-test/
    ├── load-test.js          # k6 test script
    ├── run-tests.sh          # 🎯 Interactive test menu
    └── payload.json          # Sample data
```

---

## 🐳 Docker Deployment

### Test Locally with Docker Compose
```bash
# Build and start
docker-compose up --build

# Access
Frontend: http://localhost:8501
Backend API: http://localhost:8000
```

### Build Individual Images
```bash
# Backend
docker build -t smartinvest-api:latest -f Dockerfile.api .

# Frontend
docker build -t smartinvest-web:latest -f Dockerfile.web .
```

---

## ☸️ Kubernetes Deployment

### Option 1: Automated Deployment (Recommended)
```bash
# Set API key
export OPENAI_API_KEY="sk-..."

# Deploy everything
./deploy.sh
```

**What it does:**
1. Creates namespace `smartinvest`
2. Creates secrets for API keys
3. Builds Docker images
4. Deploys ConfigMap, PVC, Deployments
5. Sets up HPA
6. Waits for pods to be ready
7. Shows access information

### Option 2: Manual Deployment
```bash
# 1. Create namespace
kubectl create namespace smartinvest

# 2. Create secret
kubectl create secret generic smartinvest-secrets \
    --from-literal=openai-api-key=$OPENAI_API_KEY \
    --namespace=smartinvest

# 3. Build images (use Minikube Docker if applicable)
eval $(minikube docker-env)  # If using Minikube
docker build -t smartinvest-api:latest -f Dockerfile.api .
docker build -t smartinvest-web:latest -f Dockerfile.web .

# 4. Deploy resources
kubectl apply -f k8s/ --namespace=smartinvest

# 5. Wait for pods
kubectl wait --for=condition=available --timeout=300s \
    deployment/smartinvest-backend \
    deployment/smartinvest-frontend \
    --namespace=smartinvest
```

### Access the Application

**Minikube:**
```bash
minikube service frontend-service --namespace=smartinvest
```

**Port Forward:**
```bash
kubectl port-forward svc/frontend-service 8501:80 --namespace=smartinvest
# Access at http://localhost:8501
```

**Docker Desktop / Cloud:**
```bash
kubectl get svc frontend-service --namespace=smartinvest
# Use EXTERNAL-IP if LoadBalancer
```

---

## 📊 Auto-Scaling Configuration

### Backend HPA
- **Min:** 2 pods (high availability)
- **Max:** 10 pods
- **Trigger:** CPU > 70% OR Memory > 80%
- **Scale Up:** Double pods every 15s (aggressive)
- **Scale Down:** 50% reduction every 60s (conservative, 5min stabilization)

### Frontend HPA
- **Min:** 1 pod
- **Max:** 5 pods
- **Trigger:** CPU > 60%
- **Scale Up:** Double pods every 15s
- **Scale Down:** Remove 1 pod every 60s (5min stabilization)

### Monitor Autoscaling
```bash
# Watch HPA status
watch kubectl get hpa --namespace=smartinvest

# Watch pods in real-time
watch kubectl get pods --namespace=smartinvest

# Detailed HPA info
kubectl describe hpa backend-hpa --namespace=smartinvest
```

---

## 🔥 Stress Testing

### Interactive Test Menu
```bash
cd stress-test
./run-tests.sh
```

**Menu options:**
1. k6 Load Test (Recommended - triggers autoscaling)
2. Apache Bench Test
3. Quick Smoke Test
4. Monitor Kubernetes HPA
5. Run All Tests

### k6 Load Test (Best for Autoscaling)
```bash
k6 run stress-test/load-test.js
```

**Test stages:**
- 0-2min: Ramp to 50 users
- 2-5min: Ramp to 100 users
- 5-7min: Spike to 200 users (🎯 triggers scaling)
- 7-10min: Maintain 200 users
- 10-12min: Spike to 300 users
- 12-14min: Ramp down to 0

**Expected behavior:**
- ~5-7min: Backend HPA kicks in, scales to 4-6 pods
- ~7-10min: Reaches max 8-10 pods
- ~15min: Starts scaling down
- ~20min: Back to 2 pods

### Apache Bench Test
```bash
ab -n 1000 -c 50 -p stress-test/payload.json \
   -T 'application/json' http://localhost:8000/analyze
```

### Monitor During Test
```bash
# Terminal 1: Run stress test
k6 run stress-test/load-test.js

# Terminal 2: Watch scaling
watch kubectl get hpa,pods --namespace=smartinvest

# Terminal 3: Watch logs
kubectl logs -f deployment/smartinvest-backend --namespace=smartinvest
```

---

## 📈 Resource Limits

### Backend Pod
- **CPU Request:** 250m (0.25 cores)
- **CPU Limit:** 1000m (1 core)
- **Memory Request:** 512Mi
- **Memory Limit:** 2Gi

### Frontend Pod
- **CPU Request:** 100m (0.1 cores)
- **CPU Limit:** 500m (0.5 cores)
- **Memory Request:** 256Mi
- **Memory Limit:** 1Gi

---

## 🛠️ Troubleshooting

### Pods not starting
```bash
# Check pod status
kubectl get pods --namespace=smartinvest

# View logs
kubectl logs deployment/smartinvest-backend --namespace=smartinvest

# Describe pod for events
kubectl describe pod <pod-name> --namespace=smartinvest
```

### HPA not working
```bash
# Check if metrics-server is running
kubectl get deployment metrics-server -n kube-system

# Install metrics-server (Minikube)
minikube addons enable metrics-server

# Install metrics-server (other clusters)
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

### Images not found
```bash
# For Minikube, use Minikube's Docker
eval $(minikube docker-env)
docker build -t smartinvest-api:latest -f Dockerfile.api .
docker build -t smartinvest-web:latest -f Dockerfile.web .
```

### PVC pending
```bash
# Check storage classes
kubectl get storageclass

# For Minikube, use 'standard'
# Update pvc-models.yaml storageClassName if needed
```

---

## 🧪 Verification Checklist

### After Deployment
- [ ] All pods running: `kubectl get pods --namespace=smartinvest`
- [ ] HPA active: `kubectl get hpa --namespace=smartinvest`
- [ ] Frontend accessible via browser
- [ ] Backend API responding: `curl http://localhost:8000/`

### After Stress Test
- [ ] Pods autoscaled up during load
- [ ] Pods scaled down after load decreased
- [ ] No pod crashes or restarts
- [ ] Models persisted across pod replicas
- [ ] Response times acceptable (<3s p95)

---

## 🧹 Cleanup

```bash
# Remove all resources
./cleanup.sh

# Or manually
kubectl delete namespace smartinvest
```

---

## 📚 Useful Commands

```bash
# View all resources
kubectl get all --namespace=smartinvest

# Scale manually
kubectl scale deployment smartinvest-backend --replicas=5 --namespace=smartinvest

# Update image
kubectl set image deployment/smartinvest-backend \
    backend=smartinvest-api:v2 --namespace=smartinvest

# Rollout status
kubectl rollout status deployment/smartinvest-backend --namespace=smartinvest

# Rollback
kubectl rollout undo deployment/smartinvest-backend --namespace=smartinvest

# Port forward backend API
kubectl port-forward svc/backend-service 8000:8000 --namespace=smartinvest

# Execute into pod
kubectl exec -it deployment/smartinvestbackend --namespace=smartinvest -- /bin/bash

# View resource usage
kubectl top pods --namespace=smartinvest
kubectl top nodes
```

---

## 🎓 Learning Objectives

By completing this deployment, you'll learn:

1. **Docker Multi-stage Builds** - Optimize image sizes
2. **Kubernetes Deployments** - Pod management and orchestration
3. **Horizontal Pod Autoscaling** - Resource-based autoscaling
4. **Persistent Volumes** - Stateful data in Kubernetes
5. **ConfigMaps & Secrets** - Configuration management
6. **Health Probes** - Liveness, Readiness, Startup
7. **Stress Testing** - k6 and Apache Bench
8. **MLOps Practices** - Model persistence and deployment

---

## 🚀 Next Steps

1. **Add Prometheus Monitoring**
2. **Set up CI/CD with GitHub Actions**
3. **Implement Blue-Green Deployments**
4. **Add custom metrics for HPA**
5. **Deploy to cloud (GKE, EKS, AKS)**

---

## 📞 Quick Reference

| Command | Description |
|---------|-------------|
| `./deploy.sh` | Deploy everything |
| `./cleanup.sh` | Clean up resources |
| `./stress-test/run-tests.sh` | Interactive stress testing |
| `kubectl get all -n smartinvest` | View all resources |
| `kubectl get hpa -n smartinvest` | Check autoscaling |
| `minikube service frontend-service -n smartinvest` | Access app (Minikube) |

---

**Happy MLOps Learning! 🎉**
