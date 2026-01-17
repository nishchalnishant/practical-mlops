from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.agents import run_analysis
import uvicorn
import os

app = FastAPI(title="SmartInvest API", version="1.0")

class AnalyzeRequest(BaseModel):
    ticker: str
    days_forecast: int = 7

class AnalyzeResponse(BaseModel):
    ticker: str
    recommendation: str
    quant_analysis: dict
    sentiment_analysis: dict
    generated_report: str

@app.get("/")
def read_root():
    return {"message": "SmartInvest API is running"}

@app.post("/analyze") #, response_model=AnalyzeResponse) # Loose typing for now to avoid validation errors on rough LLM output
def analyze_stock(request: AnalyzeRequest):
    try:
        data = run_analysis(request.ticker)
        if "error" in data:
             raise HTTPException(status_code=500, detail=data["error"])
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
