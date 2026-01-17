Here is a comprehensive **Product Requirements Document (PRD)** for the **"SmartInvest" Financial Analyst Agent**.

You can copy-paste this entire document directly into an AI coding assistant (like Google AntiGravity, Cursor, or GitHub Copilot Workspace) to start generating the code.

---

# 📋 Product Requirements Document (PRD): SmartInvest Agent

## 1. Project Overview

* **Project Name:** SmartInvest - Autonomous Multi-Modal Financial Analyst
* **Objective:** To build an end-to-end MLOps system where a user inputs a stock ticker, and a multi-agent system provides a comprehensive "Buy/Hold/Sell" recommendation by combining **quantitative data** (ML forecasting) with **qualitative data** (News sentiment analysis).
* **Target Audience:** Recruiters and Hiring Managers looking for skills in **GenAI Agents**, **Classical ML**, **Kubernetes**, and **CI/CD**.
* **Success Metric:** System is deployed on a public URL; The ML model retrains automatically weekly; Latency for a full report is under 30 seconds.

## 2. User Flow

1. **Input:** User visits the web app (Streamlit/React) and enters a stock ticker (e.g., `NVDA`).
2. **Processing:**
* System validates the ticker.
* **Agent A (Quant):** Fetches historical data (Yahoo Finance)  Runs LSTM/Prophet model  Predicts price for  days.
* **Agent B (Researcher):** Searches Google News for recent headlines  Uses LLM to score sentiment (0 to 1).
* **Agent C (Writer):** Aggregates the numeric forecast + sentiment score  Writes a nicely formatted executive summary.


3. **Output:** User sees a dashboard with:
* A Price Prediction Chart (Matplotlib/Plotly).
* A Sentiment Summary (Text).
* Final Recommendation: **STRONG BUY**, **HOLD**, or **SELL**.



## 3. Technical Architecture

* **Frontend:** Streamlit (Python) - simple, clean, efficient for data apps.
* **Backend API:** FastAPI - serves the agents and ML inference.
* **Orchestration (MLOps):** Apache Airflow - schedules weekly model retraining.
* **Experiment Tracking:** MLflow - tracks model accuracy (RMSE) during retraining.
* **LLM Framework:** LangChain / LangGraph - manages agent reasoning.
* **Database:** PostgreSQL (for storing user request history) + Redis (caching).
* **Infrastructure:** Docker containers running on Kubernetes (Minikube or GKE).

## 4. Agent Logic & Prompts

### Agent 1: The Quant (Python Function)

* **Task:** Predict future stock price.
* **Model:** Pre-trained LSTM or Facebook Prophet model.
* **Output:** JSON `{ "current_price": 105.00, "predicted_price_7d": 112.50, "trend": "UP" }`

### Agent 2: The Researcher (LangChain Tool)

* **Task:** Analyze market sentiment.
* **Tools:** SerperDev API (Google Search) + OpenAI/Ollama.
* **Prompt:**
> "You are a senior financial news analyst. Search for the latest news on {ticker}. Summarize the top 5 headlines and assign a sentiment score from -1 (Negative) to +1 (Positive)."



### Agent 3: The Writer (LangChain Chain)

* **Task:** Synthesis.
* **Input:** Quant Data + Researcher Summary.
* **Prompt:**
> "You are an investment manager. The technicals suggest a {trend} trend. The news sentiment is {sentiment_score}. Write a 3-sentence recommendation for the client."



## 5. API Data Schemas

**Endpoint:** `POST /analyze`

**Request:**

```json
{
  "ticker": "AAPL",
  "days_forecast": 7
}

```

**Response:**

```json
{
  "ticker": "AAPL",
  "recommendation": "BUY",
  "quant_analysis": {
    "current_price": 150.00,
    "forecast_price": 155.20,
    "confidence_interval": [153.00, 157.00]
  },
  "sentiment_analysis": {
    "score": 0.8,
    "summary": "Strong earnings report released yesterday driving positive outlook."
  },
  "generated_report": "Apple shows strong technical momentum..."
}

```

## 6. Implementation Roadmap for AI Agent

### Phase 1: The Core (Local Development)

1. Set up a Python repository with `poetry` or `pip`.
2. Create `src/model.py`: Script to train a simple Prophet model on Yahoo Finance data.
3. Create `src/agents.py`: Implement the LangChain agents (Quant, Researcher, Writer).
4. Create `app.py`: FastAPI wrapper to expose the agents via REST API.

### Phase 2: MLOps Integration

1. **MLflow Setup:** Add `mlflow.log_metric("rmse", error)` to the training script.
2. **Airflow DAG:** Create a DAG that runs `train_model()` every Sunday at midnight.
3. **Dockerize:** Create `Dockerfile.api` (FastAPI) and `Dockerfile.web` (Streamlit).

### Phase 3: Kubernetes Deployment

1. **Manifests:** Create K8s YAML files:
* `deployment-api.yaml` (Backend)
* `deployment-web.yaml` (Frontend)
* `service.yaml` (Expose ports)
* `ingress.yaml` (Public URL routing)


2. **CI/CD:** Create `.github/workflows/deploy.yaml` to build Docker images and push to registry on git push.

---

### 🤖 Prompt to "Activate" Your AI Coding Assistant

**Copy and paste the text below into your AI tool to start building:**

> "I want to build the 'SmartInvest' project described in the PRD above.
> **Step 1:** Please generate the **project folder structure** for me. It should separate the `ml_pipeline` (training code), `backend` (FastAPI + LangChain agents), `frontend` (Streamlit), and `k8s` (deployment manifests).
> **Step 2:** Generate the `requirements.txt` file including `fastapi`, `uvicorn`, `prophet`, `yfinance`, `langchain`, `openai`, `mlflow`, and `streamlit`.
> **Step 3:** Write the code for `backend/agents.py` using LangChain. Create a mock tool for the 'Quant' agent for now (just returning random numbers) so we can test the 'Writer' agent's logic first."

### 🚀 What's Next?

Once you have the code generated:

1. **Run it locally** to verify the agents talk to each other.
2. **Ask me** (Gemini) to generate the **Kubernetes YAML files** when you are ready to deploy, as those can be tricky to get right!