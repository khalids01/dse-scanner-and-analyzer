import pandas as pd
import pandas_ta as ta
from typing import List, Dict, Any
from app.core.database import snapshots_collection
from app.schemas.stock import StockData

class SignalAnalyzer:
    """
    The 'Brain' of the system. Performs technical analysis on market snapshots.
    """
    
    @staticmethod
    async def get_historical_data(limit: int = 50) -> pd.DataFrame:
        """
        Fetches the last N snapshots from MongoDB and returns a unified DataFrame.
        """
        cursor = snapshots_collection.find().sort("timestamp", -1).limit(limit)
        snapshots = await cursor.to_list(length=limit)
        
        if not snapshots:
            return pd.DataFrame()
            
        all_rows = []
        for snap in snapshots:
            timestamp = snap["timestamp"]
            for stock in snap["data"]:
                row = stock.copy()
                row["timestamp"] = timestamp
                all_rows.append(row)
        
        return pd.DataFrame(all_rows)

    @staticmethod
    def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates RSI, EMA, and SMA for each stock symbol.
        """
        if df.empty:
            return df
            
        # Ensure data is sorted by timestamp for TA
        df = df.sort_values(["symbol", "timestamp"])
        
        # We perform calculations per symbol
        results = []
        for symbol, group in df.groupby("symbol"):
            # Ensure we have enough data points (e.g., at least 14 for RSI)
            if len(group) < 14:
                results.append(group)
                continue
                
            # Calculate Indicators
            # RSI: Relative Strength Index (Momentum)
            group["rsi"] = group.ta.rsi(length=14)
            
            # EMA: Exponential Moving Average (Trend)
            group["ema_20"] = group.ta.ema(length=20)
            
            # SMA: Simple Moving Average (Baseline)
            group["sma_50"] = group.ta.sma(length=50)
            
            # Volume Spike detection (2x average volume)
            group["avg_volume"] = group["volume"].rolling(window=20).mean()
            group["volume_spike"] = group["volume"] > (group["avg_volume"] * 2)
            
            results.append(group)
            
        return pd.concat(results)

    @staticmethod
    def get_latest_signals(processed_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Filters the processed data for the most recent signals.
        """
        if processed_df.empty:
            return []
            
        # Get the latest entry for each symbol
        latest_data = processed_df.sort_values("timestamp").groupby("symbol").tail(1)
        
        signals = []
        for _, row in latest_data.iterrows():
            # Senior Signal Logic:
            # 1. RSI < 30 (Oversold/Cheap)
            # 2. Volume Spike (Big players moving in)
            
            is_oversold = row.get("rsi", 100) < 30
            is_volume_spike = row.get("volume_spike", False)
            
            if is_oversold or is_volume_spike:
                signals.append({
                    "symbol": row["symbol"],
                    "ltp": row["ltp"],
                    "rsi": round(row["rsi"], 2) if not pd.isna(row["rsi"]) else None,
                    "ema_20": round(row["ema_20"], 2) if not pd.isna(row["ema_20"]) else None,
                    "reason": "Oversold" if is_oversold else "Volume Spike",
                    "timestamp": row["timestamp"]
                })
                
        return signals
