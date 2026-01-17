#!/bin/bash

# Cleanup script for Kubernetes deployment

set -e

RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${YELLOW}Cleaning up SmartInvest deployment...${NC}"

# Delete namespace (this deletes everything in it)
if kubectl get namespace smartinvest &> /dev/null; then
    kubectl delete namespace smartinvest
    echo -e "${GREEN}✓ Deleted namespace 'smartinvest'${NC}"
else
    echo -e "${YELLOW}Namespace 'smartinvest' does not exist${NC}"
fi

echo -e "${GREEN}Cleanup complete!${NC}"
