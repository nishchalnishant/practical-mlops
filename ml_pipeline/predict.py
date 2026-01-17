from prophet.serialize import model_from_json
import pandas as pd
import os
import json
from ml_pipeline.model_registry import get_model_info, is_model_stale, model_exists
from ml_pipeline.train import train_model

def predict_price(ticker, days=7):
    """
    Loads a saved Prophet model for the given ticker and forecasts future prices.
    
    DEPRECATED: Use predict_price_smart() instead for automatic model management.
    
    Args:
        ticker: Stock ticker symbol
        days: Number of days to forecast
        
    Returns:
        dict: Prediction results or None if model doesn't exist
    """
    ticker = ticker.upper()
    model_info = get_model_info(ticker)
    
    if model_info is None:
        print(f"⚠ No model found for {ticker}")
        return None
    
    model_path = model_info.get('model_path')
    
    if not os.path.exists(model_path):
        print(f"⚠ Model file not found: {model_path}")
        return None
    
    try:
        with open(model_path, 'r') as fin:
            model = model_from_json(fin.read())
            
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # Get the latest prediction (last row) + details for the last `days`
        result_df = forecast.tail(days)
        
        latest = result_df.iloc[-1]
        first = result_df.iloc[0]
        
        return {
            "current_price": round(first['yhat'], 2),
            "predicted_price_7d": round(latest['yhat'], 2),
            "trend": "UP" if latest['yhat'] > first['yhat'] else "DOWN",
            "confidence_interval": [round(latest['yhat_lower'], 2), round(latest['yhat_upper'], 2)]
        }
    except Exception as e:
        print(f"Error loading/predicting with model for {ticker}: {e}")
        return None

def predict_price_smart(ticker, days=7, auto_train=True, max_age_days=7):
    """
    Smart prediction with automatic model training and freshness checks.
    
    This is the recommended prediction function that handles:
    - Automatic model training for new tickers
    - Staleness detection and automatic retraining
    - Model existence verification
    
    Args:
        ticker: Stock ticker symbol
        days: Number of days to forecast
        auto_train: If True, automatically train missing/stale models
        max_age_days: Maximum model age in days before retraining
        
    Returns:
        dict: Prediction results including:
            - current_price: Current/latest price
            - predicted_price_7d: Predicted price for specified days
            - trend: UP or DOWN
            - confidence_interval: [lower, upper] bounds
            - model_age_days: Age of model used (optional)
            - was_retrained: Whether model was just retrained (optional)
    """
    ticker = ticker.upper()
    was_retrained = False
    
    # Check if model exists
    model_info = get_model_info(ticker)
    
    if model_info is None:
        # Model doesn't exist
        if auto_train:
            print(f"\n📝 No model found for {ticker}. Training new model...")
            metadata = train_model(ticker)
            if metadata is None:
                print(f"❌ Failed to train model for {ticker}")
                return None
            was_retrained = True
            model_info = get_model_info(ticker)
        else:
            print(f"⚠ No model found for {ticker} and auto_train=False")
            return None
    
    # Check if model is stale
    if is_model_stale(ticker, max_age_days):
        if auto_train:
            print(f"\n🔄 Model for {ticker} is stale. Retraining...")
            metadata = train_model(ticker)
            if metadata is None:
                print(f"⚠ Retraining failed for {ticker}, using existing model")
            else:
                was_retrained = True
                model_info = get_model_info(ticker)
        else:
            from ml_pipeline.model_registry import get_model_age_days
            age = get_model_age_days(ticker)
            print(f"⚠ Model for {ticker} is {age} days old (using anyway)")
    
    # Verify model file exists
    model_path = model_info.get('model_path')
    if not os.path.exists(model_path):
        print(f"❌ Model file not found: {model_path}")
        if auto_train:
            print(f"🔄 Retraining model for {ticker}...")
            metadata = train_model(ticker)
            if metadata is None:
                return None
            was_retrained = True
            model_info = get_model_info(ticker)
            model_path = model_info.get('model_path')
        else:
            return None
    
    # Load and predict
    try:
        print(f"📊 Loading model for {ticker}...")
        with open(model_path, 'r') as fin:
            model = model_from_json(fin.read())
            
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # Get predictions
        result_df = forecast.tail(days)
        latest = result_df.iloc[-1]
        first = result_df.iloc[0]
        
        # Calculate age in days
        from ml_pipeline.model_registry import get_model_age_days
        model_age = get_model_age_days(ticker)
        
        result = {
            "current_price": round(first['yhat'], 2),
            "predicted_price_7d": round(latest['yhat'], 2),
            "trend": "UP" if latest['yhat'] > first['yhat'] else "DOWN",
            "confidence_interval": [round(latest['yhat_lower'], 2), round(latest['yhat_upper'], 2)],
        }
        
        # Add metadata
        if model_age is not None:
            result["model_age_days"] = model_age
        if was_retrained:
            result["was_retrained"] = True
            
        print(f"✓ Prediction complete for {ticker}")
        return result
        
    except Exception as e:
        print(f"❌ Error predicting for {ticker}: {e}")
        return None

if __name__ == "__main__":
    # Test smart prediction
    print("Testing smart prediction system")
    print("=" * 60)
    
    # Test 1: Predict for NVDA (should use existing or train new)
    print("\nTest 1: Predict NVDA")
    result = predict_price_smart("NVDA", auto_train=True, max_age_days=7)
    if result:
        print(json.dumps(result, indent=2))
    
    # Test 2: Predict for a new ticker
    print("\nTest 2: Predict AAPL (new ticker)")
    result = predict_price_smart("AAPL", auto_train=True, max_age_days=7)
    if result:
        print(json.dumps(result, indent=2))
