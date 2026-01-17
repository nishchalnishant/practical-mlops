# SmartInvest - AI-Powered Financial Analysis Platform

<div align="center">

**Production-Ready MLOps System for Stock Analysis**

[![Docker](https://img.shields.io/badge/Docker-Ready-blue)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Deployable-326CE5)](https://kubernetes.io/)
[![Python](https://img.shields.io/badge/Python-3.9+-green)](https://www.python.org/)
[![MLflow](https://img.shields.io/badge/MLflow-Integrated-orange)](https://mlflow.org/)

Multi-agent AI system combining quantitative forecasting with sentiment analysis for comprehensive stock investment recommendations.

[Features](#-features) • [Quick Start](#-quick-start) • [Deployment](#-deployment-options) • [Documentation](#-documentation)

</div>

---

## 🎯 Features

### Core Capabilities
- **AI-Powered Analysis**: Multi-agent system with Quant, Researcher, and Writer agents
- **Price Prediction**: Prophet-based time-series forecasting (7/14/30 days)
- **Sentiment Analysis**: News-based market sentiment scoring
- **Auto-Scaling**: Kubernetes HPA for production workloads
- **Model Lifecycle**: Automatic training, staleness detection, and retraining
- **Multi-Market Support**: US (NASDAQ/NYSE), India NSE, India BSE

### MLOps Features
- **Automated Model Training**: On-demand training for new tickers
- **Model Registry**: Metadata tracking with freshness checks
- **Horizontal Pod Autoscaling**: 2-10 backend replicas, 1-5 frontend replicas
- **Health Probes**: Liveness, Readiness, and Startup checks
- **Persistent Storage**: Shared model storage across pods
- **Stress Testing**: k6 and Apache Bench integration

### UI Features
- **Modern Dashboard**: Dark theme with glassmorphism effects
- **Interactive Charts**: Plotly visualizations with zoom/pan/export
- **Historical Tracking**: Last 10 analyses stored
- **Export Options**: JSON and CSV downloads
- **Multi-Timeframe**: Switch between 7, 14, and 30-day forecasts

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Docker (optional)
- Kubernetes cluster (optional, for production deployment)
- OpenAI API key

### Option 1: Local Development (Fastest)

```bash
# 1. Clone repository
git clone <repo-url>
cd practical-mlops

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set API key
export OPENAI_API_KEY="your-key-here"

# 4. Start backend (Terminal 1)
python -m uvicorn backend.app:app --reload --port 8000

# 5. Start frontend (Terminal 2)
streamlit run frontend/app.py
```

Access at: **http://localhost:8501**

### Option 2: Docker Compose (Recommended for Testing)

```bash
# 1. Set API key
export OPENAI_API_KEY="your-key-here"

# 2. Build and run
docker-compose up --build
```

Access at: **http://localhost:8501**

### Option 3: Kubernetes (Production)

```bash
# 1. Set API key
export OPENAI_API_KEY="your-key-here"

# 2. Deploy (one command!)
./deploy.sh

# 3. Access (Minikube)
minikube service frontend-service --namespace=smartinvest
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed Kubernetes instructions.

---

## 📋 Deployment Options

| Method | Use Case | Complexity | Auto-Scaling |
|--------|----------|------------|--------------|
| **Local Dev** | Development & Testing | Low | ❌ |
| **Docker Compose** | Local Testing | Medium | ❌ |
| **Kubernetes** | Production | High | ✅ |

### Local Development
Best for: Development, debugging, quick testing

**Pros:** Fast iteration, easy debugging  
**Cons:** No auto-scaling, single instance

See: [Quick Start](#option-1-local-development-fastest)

### Docker Deployment
Best for: Containerized testing, CI/CD validation

**Pros:** Isolated environment, reproducible  
**Cons:** No auto-scaling, manual orchestration

```bash
docker-compose up --build
```

### Kubernetes Deployment
Best for: Production, high availability, auto-scaling

**Pros:** Auto-scaling, self-healing, production-ready  
**Cons:** More complex setup

**Auto-Scaling Configuration:**
- **Backend**: 2-10 replicas (CPU >70% or Memory >80%)
- **Frontend**: 1-5 replicas (CPU >60%)

```bash
./deploy.sh  # Automated deployment
```

See: [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Frontend (Streamlit)                    │
│  • Modern UI with glassmorphism                          │
│  • Interactive charts (Plotly)                           │
│  • Multi-market support (US, NSE, BSE)                   │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP/REST
┌───────────────────────▼─────────────────────────────────┐
│                  Backend API (FastAPI)                   │
│  ┌────────────────────────────────────────────────────┐  │
│  │           Multi-Agent Orchestration                │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐        │  │
│  │  │  Quant   │  │Research  │  │  Writer  │        │  │
│  │  │  Agent   │  │  Agent   │  │  Agent   │        │  │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘        │  │
│  └───────┼─────────────┼─────────────┼──────────────┘  │
└──────────┼─────────────┼─────────────┼─────────────────┘
           │             │             │
     ┌─────▼────┐  ┌─────▼─────┐ ┌────▼─────┐
     │ Prophet  │  │News/Sent. │ │OpenAI GPT│
     │  Model   │  │ Analysis  │ │          │
     └──────────┘  └───────────┘ └──────────┘
           │
     ┌─────▼────────────┐
     │  Model Registry  │
     │  • Metadata      │
     │  • Versioning    │
     │  • Auto-training │
     └──────────────────┘
```

---

## 📂 Project Structure

```
practical-mlops/
├── backend/                    # FastAPI application
│   ├── app.py                 # API endpoints
│   └── agents.py              # LangChain multi-agent system
├── frontend/                   # Streamlit UI
│   ├── app.py                 # Main application
│   └── style.css              # Custom styling
├── ml_pipeline/                # ML model management
│   ├── train.py               # Model training
│   ├── predict.py             # Smart prediction with auto-training
│   ├── model_registry.py      # Model metadata management
│   └── models/                # Trained models storage
├── k8s/                        # Kubernetes manifests
│   ├── deployment-api.yaml    # Backend deployment + HPA
│   ├── deployment-web.yaml    # Frontend deployment + HPA
│   ├── hpa-backend.yaml       # Backend autoscaling
│   ├── hpa-frontend.yaml      # Frontend autoscaling
│   ├── pvc-models.yaml        # Persistent volume for models
│   └── configmap.yaml         # Configuration
├── stress-test/                # Load testing
│   ├── load-test.js           # k6 test script
│   └── run-tests.sh           # Interactive test menu
├── Dockerfile.api              # Backend container (multi-stage)
├── Dockerfile.web              # Frontend container (multi-stage)
├── docker-compose.yml          # Local Docker deployment
├── deploy.sh                   # Kubernetes deployment script
├── cleanup.sh                  # Kubernetes cleanup script
├── DEPLOYMENT.md               # Detailed K8s deployment guide
├── prd.md                      # Product Requirements Document
└── requirements.txt            # Python dependencies
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Required
export OPENAI_API_KEY="your-key-here"

# Optional (with defaults)
export API_URL="http://localhost:8000"       # Backend URL
export MODEL_MAX_AGE_DAYS="7"               # Model staleness threshold
export MODEL_AUTO_TRAIN="true"              # Enable auto-training
export MODEL_HISTORY_DAYS="365"             # Training data range
```

### Model Lifecycle Management

Models are automatically managed through the model registry system:

- **New Ticker**: Auto-trains on first request (~30-45s)
- **Stale Model** (>7 days): Auto-retrains before prediction
- **Fresh Model** (<7 days): Uses cached model (<1s)

Configure staleness threshold in `k8s/configmap.yaml` or set `MODEL_MAX_AGE_DAYS`.

---

## 🧪 Testing

### Manual Testing
```bash
# Quick smoke test
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "days_forecast": 7}'
```

### Stress Testing (Kubernetes)
```bash
# Interactive menu
cd stress-test
./run-tests.sh

# Or run k6 directly
k6 run stress-test/load-test.js
```

**Expected Behavior:**
- @100 users: Backend scales to 4-6 pods
- @200 users: Reaches 8-10 pods (max)
- After load: Gradual scale-down to 2 pods (5min stabilization)

### Monitor Auto-Scaling
```bash
# Watch HPA in real-time
watch kubectl get hpa,pods --namespace=smartinvest

# Detailed HPA status
kubectl describe hpa backend-hpa --namespace=smartinvest
```

---

## 📖 Documentation

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete Kubernetes deployment guide
- **[prd.md](prd.md)** - Product Requirements Document
- **Inline Code Documentation** - Docstrings in all modules

### Key Concepts

**Multi-Agent System:**
- **Quant Agent**: Prophet forecasting, technical analysis
- **Researcher Agent**: News sentiment analysis
- **Writer Agent**: Synthesizes insights into recommendations

**Model Registry:**
- Tracks training dates, data ranges, versions
- Automatic staleness detection
- Metadata for debugging and auditing

**Horizontal Pod Autoscaling:**
- CPU/Memory-based scaling
- Aggressive scale-up (15s), conservative scale-down (5min)
- Ensures high availability and cost efficiency

---

## 🎓 Learning Objectives

This project demonstrates:

1. **Multi-Agent AI Systems** (LangChain)
2. **Time-Series Forecasting** (Prophet)
3. **Modern Web UI** (Streamlit with custom CSS)
4. **REST API Design** (FastAPI)
5. **Containerization** (Docker multi-stage builds)
6. **Kubernetes Orchestration** (Deployments, Services, HPA)
7. **Model Lifecycle Management** (Training, versioning, deployment)
8. **Stress Testing** (k6, Apache Bench)
9. **MLOps Best Practices** (Automated workflows, monitoring)

---

## 🛠️ Development

### Adding a New Stock Market
1. Update `frontend/app.py` market selector
2. Add suffix to `market_suffix_map` (e.g., `.L` for London)
3. Test with sample ticker

### Training a Model Manually
```bash
python ml_pipeline/train.py --ticker AAPL --days 365
```

### Viewing Model Registry
```bash
cat ml_pipeline/models_registry.json
```

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- [ ] PDF export functionality
- [ ] Stock comparison feature
- [ ] Real-time WebSocket updates
- [ ] Prometheus metrics integration
- [ ] CI/CD with GitHub Actions
- [ ] Blue-Green model deployment
- [ ] Additional markets (EUR, Asia-Pacific)

---

## 📝 License

This project is for educational purposes demonstrating MLOps practices.

---

## 🙏 Acknowledgments

- **Facebook Prophet** - Time-series forecasting
- **LangChain** - Multi-agent orchestration
- **Streamlit** - Rapid UI development
- **FastAPI** - High-performance REST API
- **Kubernetes** - Production orchestration

---

<div align="center">

**Built with ❤️ for learning MLOps**

[Report Bug](issues) • [Request Feature](issues) • [Documentation](DEPLOYMENT.md)

</div>
