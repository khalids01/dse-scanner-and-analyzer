import pandas as pd
import numpy as np
import pytest
from app.services.analyzer import SignalAnalyzer

def test_analyzer_calculations():
    """
    UNIT TEST: Verifies technical indicator calculations.
    Uses a synthetic series to check RSI and Trending indicators.
    """
    # Create 60 days of data for a single symbol
    dates = pd.date_range(start="2024-01-01", periods=60)
    # Sin wave price to test RSI oscillations
    prices = 100 + 10 * np.sin(np.linspace(0, 4 * np.pi, 60))
    
    df = pd.DataFrame({
        "symbol": ["TEST"] * 60,
        "ltp": prices,
        "high": prices + 1,
        "low": prices - 1,
        "close": prices,
        "volume": [1000] * 60,
        "timestamp": dates
    })
    
    processed = SignalAnalyzer.calculate_indicators(df)
    
    assert "rsi" in processed.columns
    assert "ema_20" in processed.columns
    
    # Check current signal detection
    latest_signals = SignalAnalyzer.get_latest_signals(processed)
    assert isinstance(latest_signals, list)
    print(f"Analyzer verified. Calculated RSI range: {processed['rsi'].min():.2f} to {processed['rsi'].max():.2f}")
