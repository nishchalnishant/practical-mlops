#!/bin/bash

# Kubernetes Deployment Script for SmartInvest
# Automates the deployment to Kubernetes cluster

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}SmartInvest Kubernetes Deployment${NC}"
echo "==========================================="

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}kubectl is not installed!${NC}"
    exit 1
fi

# Check if Minikube/Kind/Docker Desktop Kubernetes is running
if ! kubectl cluster-info &> /dev/null; then
    echo -e "${RED}Kubernetes cluster is not running!${NC}"
    echo "Start Minikube: minikube start"
    echo "Or enable Kubernetes in Docker Desktop"
    exit 1
fi

echo -e "${GREEN}✓ Kubernetes cluster is running${NC}"

# Step 1: Create namespace (optional)
echo -e "\n${YELLOW}Step 1: Creating namespace...${NC}"
kubectl create namespace smartinvest --dry-run=client -o yaml | kubectl apply -f -

# Step 2: Create Secret for OpenAI API Key
echo -e "\n${YELLOW}Step 2: Creating secrets...${NC}"
if [ -z "$OPENAI_API_KEY" ]; then
    echo -e "${RED}OPENAI_API_KEY environment variable not set!${NC}"
    read -p "Enter your OpenAI API key: " (OPENAI_API_KEY)
fi

kubectl create secret generic smartinvest-secrets \
    --from-literal=openai-api-key=$OPENAI_API_KEY \
    --namespace=smartinvest \
    --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✓ Secrets created${NC}"

# Step 3: Build Docker images
echo -e "\n${YELLOW}Step 3: Building Docker images...${NC}"

# Check if using Minikube
if command -v minikube &> /dev/null && minikube status &> /dev/null; then
    echo "Using Minikube Docker daemon..."
    eval $(minikube docker-env)
fi

docker build -t smartinvest-api:latest -f Dockerfile.api .
docker build -t smartinvest-web:latest -f Dockerfile.web .

echo -e "${GREEN}✓ Docker images built${NC}"

# Step 4: Apply Kubernetes manifests
echo -e "\n${YELLOW}Step 4: Deploying to Kubernetes...${NC}"

kubectl apply -f k8s/configmap.yaml --namespace=smartinvest
kubectl apply -f k8s/pvc-models.yaml --namespace=smartinvest
kubectl apply -f k8s/deployment-api.yaml --namespace=smartinvest
kubectl apply -f k8s/deployment-web.yaml --namespace=smartinvest

echo -e "${GREEN}✓ Deployments created${NC}"

# Step 5: Apply HPA (requires metrics-server)
echo -e "\n${YELLOW}Step 5: Setting up autoscaling...${NC}"

# Check if metrics-server is installed
if kubectl get deployment metrics-server -n kube-system &> /dev/null; then
    kubectl apply -f k8s/hpa-backend.yaml --namespace=smartinvest
    kubectl apply -f k8s/hpa-frontend.yaml --namespace=smartinvest
    echo -e "${GREEN}✓ HPA configured${NC}"
else
    echo -e "${YELLOW}⚠ Metrics-server not found. HPA will not work.${NC}"
    echo "Install with: kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml"
    echo "For Minikube: minikube addons enable metrics-server"
fi

# Step 6: Wait for deployments to be ready
echo -e "\n${YELLOW}Step 6: Waiting for deployments...${NC}"
kubectl wait --for=condition=available --timeout=300s \
    deployment/smartinvest-backend \
    deployment/smartinvest-frontend \
    --namespace=smartinvest

echo -e "${GREEN}✓ Deployments ready${NC}"

# Step 7: Show status
echo -e "\n${YELLOW}Deployment Status:${NC}"
kubectl get all --namespace=smartinvest

# Step 8: Get access information
echo -e "\n${GREEN}==========================================="
echo "Deployment Complete! 🎉"
echo "===========================================${NC}"

echo -e "\n${YELLOW}Access Information:${NC}"

# Get frontend service URL
if command -v minikube &> /dev/null && minikube status &> /dev/null; then
    FRONTEND_URL=$(minikube service frontend-service --url --namespace=smartinvest 2>/dev/null || echo "pending")
    echo "Frontend URL: $FRONTEND_URL"
    echo ""
    echo "Run: minikube service frontend-service --namespace=smartinvest"
else
    echo "Frontend Service: kubectl get svc frontend-service --namespace=smartinvest"
    echo "Port Forward: kubectl port-forward svc/frontend-service 8501:80 --namespace=smartinvest"
fi

echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo "  Watch pods: watch kubectl get pods --namespace=smartinvest"
echo "  View logs: kubectl logs -f deployment/smartinvest-backend --namespace=smartinvest"
echo "  Check HPA: kubectl get hpa --namespace=smartinvest"
echo "  Scale manually: kubectl scale deployment smartinvest-backend --replicas=5 --namespace=smartinvest"
echo "  Delete all: ./cleanup.sh"
