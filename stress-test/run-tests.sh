#!/bin/bash

# Stress Testing Scripts for SmartInvest
# This script provides easy-to-use commands for load testing

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
API_URL="${API_URL:-http://localhost:8000}"
K8S_API_URL="${K8S_API_URL:-http://localhost:80}"

echo -e "${GREEN}SmartInvest Stress Testing${NC}"
echo "=========================================="

# Function to run k6 load test
run_k6_test() {
    echo -e "${YELLOW}Running k6 load test...${NC}"
    
    if ! command -v k6 &> /dev/null; then
        echo -e "${RED}k6 is not installed!${NC}"
        echo "Install with: brew install k6"
        echo "Or: docker pull grafana/k6"
        exit 1
    fi
    
    echo "Target URL: $API_URL"
    API_URL=$API_URL k6 run stress-test/load-test.js
}

# Function to run Apache Bench test
run_ab_test() {
    echo -e "${YELLOW}Running Apache Bench test...${NC}"
    
    if ! command -v ab &> /dev/null; then
        echo -e "${RED}Apache Bench (ab) is not installed!${NC}"
        echo "Install with: brew install httpd"
        exit 1
    fi
    
    local REQUESTS=${1:-1000}
    local CONCURRENCY=${2:-50}
    
    echo "Requests: $REQUESTS, Concurrency: $CONCURRENCY"
    echo "Target URL: $API_URL"
    
    ab -n $REQUESTS -c $CONCURRENCY -p stress-test/payload.json \
       -T 'application/json' "${API_URL}/analyze"
}

# Function to run quick smoke test
run_smoke_test() {
    echo -e "${YELLOW}Running smoke test...${NC}"
    
    echo "Testing API endpoint..."
    curl -X POST "${API_URL}/analyze" \
        -H "Content-Type: application/json" \
        -d '{"ticker": "AAPL", "days_forecast": 7}' \
        -w "\nStatus: %{http_code}\nTime: %{time_total}s\n"
}

# Function to monitor Kubernetes HPA
monitor_hpa() {
    echo -e "${YELLOW}Monitoring Kubernetes HPA...${NC}"
    
    if ! command -v kubectl &> /dev/null; then
        echo -e "${RED}kubectl is not installed!${NC}"
        exit 1
    fi
    
    echo "Watching HPA status (Ctrl+C to stop)..."
    watch -n 2 'kubectl get hpa && echo && kubectl get pods -l app=smartinvest-backend'
}

# Function to show menu
show_menu() {
    echo ""
    echo "Select a test:"
    echo "1) k6 Load Test (Recommended for autoscaling)"
    echo "2) Apache Bench Test"
    echo "3) Quick Smoke Test"
    echo "4) Monitor Kubernetes HPA"
    echo "5) Run All Tests"
    echo "6) Exit"
    echo ""
}

# Main menu
while true; do
    show_menu
    read -p "Enter choice [1-6]: " choice
    
    case $choice in
        1)
            run_k6_test
            ;;
        2)
            read -p "Number of requests (default 1000): " requests
            read -p "Concurrency (default 50): " concurrency
            run_ab_test ${requests:-1000} ${concurrency:-50}
            ;;
        3)
            run_smoke_test
            ;;
        4)
            monitor_hpa
            ;;
        5)
            run_smoke_test
            sleep 2
            run_ab_test 500 25
            sleep 5
            run_k6_test
            ;;
        6)
            echo "Exiting..."
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid option!${NC}"
            ;;
    esac
done
