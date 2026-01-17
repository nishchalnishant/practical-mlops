import os
from langchain_classic.agents import AgentExecutor, create_openai_functions_agent
from langchain_openai import ChatOpenAI
from langchain_classic.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.tools import tool, Tool
from pydantic import BaseModel, Field
import json
import random

# --- Model Setup ---
# LLM and agent will be initialized lazily when needed
_llm = None
_agent_executor = None

def _get_llm():
    """Lazy-load the LLM client."""
    global _llm
    if _llm is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable not set. "
                "Please set it to use the agent functionality."
            )
        _llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    return _llm

# --- Tools ---

class QuantInput(BaseModel):
    ticker: str = Field(description="The stock ticker symbol (e.g., AAPL, NVDA)")
    period: str = Field(description="The period to forecast, e.g. '7d'")

@tool("quant_analyst", args_schema=QuantInput)
def quant_analyst(ticker: str, period: str) -> str:
    """
    Quantitative Analyst Agent.
    Fetches historical data and runs a Prophet model to predict stock prices.
    
    Features automatic model management:
    - Trains new models for unseen tickers
    - Retrains stale models (>7 days old)
    - Uses cached models when fresh
    
    Returns a JSON string with current price, predicted price, and trend.
    """
    try:
        # Dynamic import to avoid path issues
        import sys
        if "backend" in os.getcwd():
            sys.path.append("..")
        from ml_pipeline.predict import predict_price_smart
        
        # Use smart prediction with automatic training
        # auto_train=True: Train missing or stale models automatically
        # max_age_days=7: Retrain if model is older than 7 days
        result = predict_price_smart(
            ticker, 
            int(period.replace('d', '')),
            auto_train=True,
            max_age_days=7
        )
        
        if not result:
            raise ValueError(f"Prediction failed for {ticker}")
        
        result["ticker"] = ticker
        
        # Add note if model was just trained
        if result.get("was_retrained"):
            result["note"] = "Model was freshly trained for this prediction"
        elif result.get("model_age_days") is not None:
            result["note"] = f"Using {result['model_age_days']}-day-old model"
            
    except Exception as e:
        # Fallback to mock if model logic fails
        print(f"ML Pipeline failed: {e}. using mock data.")
        current_price = round(random.uniform(100, 200), 2)
        predicted_variance = random.uniform(-5, 15)
        predicted_price = round(current_price + predicted_variance, 2)
        trend = "UP" if predicted_price > current_price else "DOWN"
        
        result = {
            "ticker": ticker,
            "current_price": current_price,
            "predicted_price_7d": predicted_price,
            "trend": trend,
            "confidence_interval": [round(predicted_price - 5, 2), round(predicted_price + 5, 2)],
            "note": "Mock Data (Model training failed)"
        }

    return json.dumps(result)

class ResearcherInput(BaseModel):
    ticker: str = Field(description="The stock ticker symbol to research.")

@tool("researcher", args_schema=ResearcherInput)
def researcher(ticker: str) -> str:
    """
    Researcher Agent.
    Searches for the latest news and calculates a sentiment score.
    Returns a JSON string with score (-1 to 1) and a summary of headlines.
    """
    # MOCK IMPLEMENTATION
    # In a real scenario, this would use SerperDev or similar to fetch news.
    
    sample_news = [
        f"{ticker} announces record breaking quarterly earnings.",
        f"Analysts upgrade {ticker} following product launch.",
        f"Market volatility impacts {ticker}'s sector."
    ]
    
    # Simple mock sentiment
    score = round(random.uniform(0.1, 0.9), 2)
    summary = f"Recent news for {ticker} is generally positive driven by strong earnings reports."
    
    result = {
        "score": score,
        "summary": summary,
        "headlines": sample_news
    }
    return json.dumps(result)

# --- Agent Construction ---

tools = [quant_analyst, researcher]

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are the 'SmartInvest' Multi-Agent System. "
               "You have access to a 'Quant' agent for technical analysis and a 'Researcher' agent for sentiment analysis. "
               "Your goal is to coordinate these agents to provide a comprehensive investment recommendation. "
               "When given a ticker, you must call BOTH agents. "
               "Finally, act as the 'Writer' agent to synthesize the information into a final JSON response following this schema: "
               "{{'ticker': str, 'recommendation': 'BUY'|'HOLD'|'SELL', 'quant_analysis': dict, 'sentiment_analysis': dict, 'generated_report': str}} "
               "Do NOT return markdown. Return ONLY the JSON object."),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

def _get_agent_executor():
    """Lazy-load the agent executor."""
    global _agent_executor
    if _agent_executor is None:
        llm = _get_llm()  # This will raise ValueError if API key is not set
        agent = create_openai_functions_agent(llm, tools, prompt)
        _agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    return _agent_executor


def run_analysis(ticker: str):
    """
    Main entry point for the backend API.
    """
    try:
        agent_executor = _get_agent_executor()
        response = agent_executor.invoke({"input": f"Analyze {ticker} for the next 7 days."})
        
        # The LLM might wrap the JSON in ```json ... ``` or just text. We try to parse it.
        output_str = response["output"]
        
        # Basic cleaning if the LLM is chatty
        try:
            # Try finding json block
            if "```json" in output_str:
                output_str = output_str.split("```json")[1].split("```")[0].strip()
            elif "{" in output_str:
                start = output_str.find("{")
                end = output_str.rfind("}") + 1
                output_str = output_str[start:end]
                
            data = json.loads(output_str)
            return data
        except Exception as e:
            print(f"Error parsing agent output: {e}")
            # Fallback if parsing fails
            return {
                "error": "Failed to generate structured report",
                "raw_output": response["output"]
            }
    except ValueError as e:
        # API key not set
        print(f"API Key Error: {e}")
        return _generate_mock_analysis(ticker)
    except Exception as e:
        # Any other error (quota exceeded, network issues, etc.)
        print(f"Agent execution error: {e}")
        return _generate_mock_analysis(ticker)

def _generate_mock_analysis(ticker: str):
    """
    Generate mock analysis when LLM is unavailable.
    """
    # Generate mock quant analysis
    current_price = round(random.uniform(100, 200), 2)
    predicted_variance = random.uniform(-5, 15)
    predicted_price = round(current_price + predicted_variance, 2)
    trend = "UP" if predicted_price > current_price else "DOWN"
    
    quant_analysis = {
        "ticker": ticker,
        "current_price": current_price,
        "predicted_price_7d": predicted_price,
        "trend": trend,
        "confidence_interval": [round(predicted_price - 5, 2), round(predicted_price + 5, 2)],
        "note": "Mock Data (OpenAI API unavailable)"
    }
    
    # Generate mock sentiment
    sentiment_score = round(random.uniform(0.3, 0.8), 2)
    sentiment_analysis = {
        "score": sentiment_score,
        "summary": f"Market sentiment for {ticker} appears generally positive based on recent trends.",
        "headlines": [
            f"{ticker} shows strong quarterly performance.",
            f"Analysts are optimistic about {ticker}'s future.",
            f"{ticker} maintains steady growth trajectory."
        ]
    }
    
    # Determine recommendation
    if trend == "UP" and sentiment_score > 0.6:
        recommendation = "BUY"
    elif trend == "DOWN" or sentiment_score < 0.4:
        recommendation = "SELL"
    else:
        recommendation = "HOLD"
    
    report = (
        f"Analysis for {ticker}:\n\n"
        f"Technical Analysis: Current price ${current_price}, predicted to reach ${predicted_price} "
        f"in 7 days (trend: {trend}).\n\n"
        f"Sentiment: {sentiment_analysis['summary']}\n\n"
        f"Recommendation: {recommendation}\n\n"
        f"Note: This is mock data generated because the OpenAI API is currently unavailable "
        f"(quota exceeded or API key issue). For production use, please ensure valid API credentials."
    )
    
    return {
        "ticker": ticker,
        "recommendation": recommendation,
        "quant_analysis": quant_analysis,
        "sentiment_analysis": sentiment_analysis,
        "generated_report": report
    }

if __name__ == "__main__":
    # Test locally
    print(run_analysis("NVDA"))
