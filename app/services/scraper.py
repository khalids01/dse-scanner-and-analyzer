
import asyncio
import pandas as pd
import numpy as np
from bdshare import get_current_trade_data
from app.schemas.stock import StockData
from typing import List

class DataCleaner:
    """
    Industry-standard cleaner for DSE market data.
    Handles NaN values, non-numeric strings, and scales data for Pydantic models.
    """
    
    @staticmethod
    def clean_market_data(df: pd.DataFrame) -> List[StockData]:
        if df is None or df.empty:
            return []
            
        # 1. Standardize columns (lowercase) to avoid key errors
        df.columns = [c.lower() for c in df.columns]
        
        # 2. Handle non-numeric strings like '--' or ',' by converting to NaN first
        # We only target the numeric columns we care about
        numeric_cols = ['ltp', 'high', 'low', 'close', 'ycp', 'change', 'trade', 'value', 'volume']
        
        for col in numeric_cols:
            if col in df.columns:
                # Replace '--' with NaN and remove commas
                df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce')
        
        # 3. Fill NaNs with sensible defaults
        # Prices and metrics default to 0.0
        df = df.fillna(0.0)
        
        # 4. Conversion to Pydantic models for validation
        stocks = []
        for _, row in df.iterrows():
            try:
                # Pydantic will handle the final type casting (e.g., float to int for volume)
                stock = StockData(
                    symbol=str(row['symbol']),
                    ltp=float(row['ltp']),
                    high=float(row['high']),
                    low=float(row['low']),
                    close=float(row['close']),
                    ycp=float(row['ycp']),
                    change=float(row['change']),
                    trade=int(row['trade']),
                    value=float(row['value']),
                    volume=int(row['volume'])
                )
                stocks.append(stock)
            except Exception as e:
                # Log or skip individual rows that fail validation
                print(f"Validation error for {row.get('symbol', 'unknown')}: {e}")
                continue
                
        return stocks

async def get_dse_data() -> List[StockData]:
    """
    Fetches and cleans trade data from DSE.
    Wraps synchronous operations in asyncio.to_thread.
    """
    try:
        # Fetching data using bdshare (synchronous)
        df = await asyncio.to_thread(get_current_trade_data)
        
        # Cleaning data (synchronous, but fast for market data size)
        # For very large data, we could also move this to a thread, but for ~400 stocks it's fine.
        return DataCleaner.clean_market_data(df)

    except Exception as e:
        print(f"Scraper error: {e}")
        return []