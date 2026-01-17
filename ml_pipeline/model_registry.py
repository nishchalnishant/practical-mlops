"""
Model Registry for SmartInvest ML Pipeline
Tracks model metadata, training dates, and freshness
"""
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from pathlib import Path

# Registry file path
REGISTRY_FILE = "ml_pipeline/models_registry.json"
MODELS_DIR = "ml_pipeline/models"

def _load_registry() -> Dict[str, Any]:
    """Load the model registry from disk"""
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, 'r') as f:
            return json.load(f)
    return {}

def _save_registry(registry: Dict[str, Any]):
    """Save the model registry to disk"""
    # Ensure directory exists
    os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)
    with open(REGISTRY_FILE, 'w') as f:
        json.dump(registry, f, indent=2)

def register_model(ticker: str, metadata: Dict[str, Any]):
    """
    Register or update a model in the registry
    
    Args:
        ticker: Stock ticker symbol
        metadata: Model metadata including:
            - model_path: Path to model file
            - trained_at: Training timestamp (ISO format)
            - data_start: Start date of training data
            - data_end: End date of training data
            - days_history: Number of days used for training
            - version: Model version (optional)
    """
    registry = _load_registry()
    
    # Add/update model entry
    registry[ticker.upper()] = {
        "model_path": metadata.get("model_path", f"{MODELS_DIR}/{ticker.upper()}_model.json"),
        "trained_at": metadata.get("trained_at", datetime.now().isoformat()),
        "data_start": metadata.get("data_start"),
        "data_end": metadata.get("data_end"),
        "days_history": metadata.get("days_history", 365),
        "version": metadata.get("version", "1.0"),
        "last_updated": datetime.now().isoformat()
    }
    
    _save_registry(registry)
    print(f"✓ Registered model for {ticker.upper()} in registry")

def get_model_info(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Get model metadata for a ticker
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Model metadata dict or None if not found
    """
    registry = _load_registry()
    return registry.get(ticker.upper())

def is_model_stale(ticker: str, max_age_days: int = 7) -> bool:
    """
    Check if a model needs retraining based on age
    
    Args:
        ticker: Stock ticker symbol
        max_age_days: Maximum age in days before model is considered stale
        
    Returns:
        True if model is stale or doesn't exist, False otherwise
    """
    model_info = get_model_info(ticker)
    
    if model_info is None:
        return True  # No model = stale
    
    if "trained_at" not in model_info:
        return True  # No training date = stale
    
    try:
        trained_at = datetime.fromisoformat(model_info["trained_at"])
        age = datetime.now() - trained_at
        
        is_stale = age.days > max_age_days
        
        if is_stale:
            print(f"⚠ Model for {ticker.upper()} is {age.days} days old (max: {max_age_days})")
        
        return is_stale
    except Exception as e:
        print(f"Error checking model age for {ticker}: {e}")
        return True  # On error, assume stale

def model_exists(ticker: str) -> bool:
    """
    Check if a model file exists for the ticker
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        True if model file exists, False otherwise
    """
    model_info = get_model_info(ticker)
    
    if model_info is None:
        return False
    
    model_path = model_info.get("model_path")
    return model_path and os.path.exists(model_path)

def list_all_models() -> Dict[str, Dict[str, Any]]:
    """
    List all registered models
    
    Returns:
        Dictionary of all models with their metadata
    """
    return _load_registry()

def get_model_age_days(ticker: str) -> Optional[int]:
    """
    Get the age of a model in days
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Age in days or None if model doesn't exist
    """
    model_info = get_model_info(ticker)
    
    if model_info is None or "trained_at" not in model_info:
        return None
    
    try:
        trained_at = datetime.fromisoformat(model_info["trained_at"])
        age = datetime.now() - trained_at
        return age.days
    except:
        return None

if __name__ == "__main__":
    # Test the registry
    print("Model Registry Test")
    print("=" * 50)
    
    # Register a test model
    register_model("NVDA", {
        "data_start": "2025-01-18",
        "data_end": "2026-01-18",
        "days_history": 365
    })
    
    # Get model info
    info = get_model_info("NVDA")
    print(f"\nModel Info for NVDA:")
    print(json.dumps(info, indent=2))
    
    # Check staleness
    print(f"\nIs NVDA model stale (7 days)? {is_model_stale('NVDA', 7)}")
    
    # List all models
    print(f"\nAll registered models:")
    print(json.dumps(list_all_models(), indent=2))
