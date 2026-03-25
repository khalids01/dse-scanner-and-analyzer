from typing import Optional
from pydantic import BaseModel, Field


class StockData(BaseModel):
    symbol: str
    ltp: float = Field(0.0, description="Last Traded Price")
    high: float = Field(0.0, description="High Price")
    low: float = Field(0.0, description="Low Price")
    close: float = Field(0.0, description="Closing Price")
    ycp: float = Field(0.0, description="Yesterday's Closing Price")
    change: float = Field(0.0, description="Price Change")
    trade: int = Field(0, description="Number of Trades")
    value: float = Field(0.0, description="Total Value (Millions)")
    volume: int = Field(0, description="Total Volume")