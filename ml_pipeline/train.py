import yfinance as yf
from prophet import Prophet
from prophet.serialize import model_to_json
import pandas as pd
import argparse
import mlflow
import os
from datetime import datetime
from ml_pipeline.model_registry import register_model, MODELS_DIR

def train_model(ticker, days=365, force_retrain=False):
    """
    Train a Prophet model for stock price prediction
    
    Args:
        ticker: Stock ticker symbol
        days: Number of historical days to use for training
        force_retrain: If True, retrain even if model exists
        
    Returns:
        dict: Training metadata including model path and dates
    """
    ticker = ticker.upper()
    
    # Enable MLflow
    mlflow.set_experiment("SmartInvest_Prophet")
    
    with mlflow.start_run():
        print(f"\n{'='*60}")
        print(f"Training model for {ticker}")
        print(f"{'='*60}")
        print(f"Fetching {days} days of historical data...")
        
        try:
            stock_data = yf.download(ticker, period=f"{days}d", interval="1d", progress=False)
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None
        
        if stock_data.empty:
            print(f"❌ No data found for {ticker}")
            return None

        # Prepare data for Prophet
        df = stock_data.reset_index()
        
        # Handle multi-level columns from yfinance
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        
        df = df[['Date', 'Close']]
        df.columns = ['ds', 'y']
        
        # Ensure ds is timezone unaware for Prophet
        if hasattr(df['ds'].dt, 'tz') and df['ds'].dt.tz is not None:
            df['ds'] = df['ds'].dt.tz_localize(None)

        # Data range
        data_start = df['ds'].min().strftime('%Y-%m-%d')
        data_end = df['ds'].max().strftime('%Y-%m-%d')
        
        print(f"Data range: {data_start} to {data_end} ({len(df)} days)")
        print(f"Training Prophet model...")
        
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=True
        )
        model.fit(df)

        # Log parameters to MLflow
        mlflow.log_param("ticker", ticker)
        mlflow.log_param("days_history", days)
        mlflow.log_param("data_start", data_start)
        mlflow.log_param("data_end", data_end)
        mlflow.log_param("training_timestamp", datetime.now().isoformat())
        
        # Test prediction
        future = model.make_future_dataframe(periods=7)
        forecast = model.predict(future)
        print("✓ Model trained successfully")
        print("\nSample forecast (next 7 days):")
        print(forecast.tail(7)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']])
        
        # Ensure models directory exists
        os.makedirs(MODELS_DIR, exist_ok=True)
        
        # Save model with timestamped backup
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = f'{MODELS_DIR}/{ticker}_model_{timestamp}.json'
        model_path = f'{MODELS_DIR}/{ticker}_model.json'
        
        # Serialize and save model
        model_json = model_to_json(model)
        
        # Save current version
        with open(model_path, 'w') as fout:
            fout.write(model_json)
        print(f"✓ Model saved to {model_path}")
        
        # Save timestamped backup
        with open(backup_path, 'w') as fout:
            fout.write(model_json)
        print(f"✓ Backup saved to {backup_path}")
        
        # Register model in registry
        metadata = {
            "model_path": model_path,
            "trained_at": datetime.now().isoformat(),
            "data_start": data_start,
            "data_end": data_end,
            "days_history": days,
            "version": "1.0",
            "backup_path": backup_path
        }
        
        register_model(ticker, metadata)
        
        print(f"\n{'='*60}")
        print(f"✓ Training complete for {ticker}")
        print(f"{'='*60}\n")
        
        return metadata

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Prophet model for stock prediction")
    parser.add_argument("--ticker", type=str, default="NVDA", help="Stock ticker symbol")
    parser.add_argument("--days", type=int, default=365, help="Days of historical data")
    args = parser.parse_args()
    
    train_model(args.ticker, args.days)
