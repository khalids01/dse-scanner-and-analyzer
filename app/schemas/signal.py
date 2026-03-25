from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class StockSignal(BaseModel):
    symbol: str
    ltp: float
    rsi: Optional[float] = None
    ema_20: Optional[float] = None
    reason: str
    timestamp: datetime

class SignalResponse(BaseModel):
    signals: List[StockSignal]
