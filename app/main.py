import asyncio
import logging
from datetime import datetime, timezone, time
from fastapi import FastAPI
from app.api import signals, websocket
from app.services.scraper import get_dse_data
from app.services.analyzer import SignalAnalyzer
from app.core.database import snapshots_collection

# Senior Setup: Structured Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("dse-watcher")

app = FastAPI(title="DSE Watcher API")

# Senior Setup: Use app.state for global variables instead of global keywords
app.state.latest_stocks = []
app.state.latest_signals = []

def is_market_open():
    """Checks if the DSE market is open (10:00 AM - 2:30 PM, Sun-Thu)."""
    now = datetime.now()
    if now.weekday() in [4, 5]: # Friday, Saturday
        return False
    market_start = time(10, 0)
    market_end = time(14, 30)
    return market_start <= now.time() <= market_end

async def scraper_task():
    """Background task to fetch, persist, and analyze data."""
    while True:
        try:
            if is_market_open():
                logger.info("Market is OPEN. Scraping DSE...")
                stocks = await get_dse_data()
                
                if stocks:
                    app.state.latest_stocks = stocks
                    
                    # Persist Snapshot
                    snapshot = {
                        "timestamp": datetime.now(timezone.utc),
                        "data": [s.model_dump() for s in stocks]
                    }
                    await snapshots_collection.insert_one(snapshot)
                    logger.info(f"Persisted {len(stocks)} stocks to MongoDB.")
                    
                    # Analysis
                    logger.info("Analyzing signals...")
                    historical_df = await SignalAnalyzer.get_historical_data(limit=100)
                    if not historical_df.empty:
                        processed_df = SignalAnalyzer.calculate_indicators(historical_df)
                        app.state.latest_signals = SignalAnalyzer.get_latest_signals(processed_df)
                        logger.info(f"Analysis complete. Found {len(app.state.latest_signals)} signals.")
            else:
                logger.info("Market is CLOSED. Sleeping...")
        except Exception as e:
            logger.error(f"Scraper task failed: {e}", exc_info=True)
            
        await asyncio.sleep(60)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(scraper_task())

# Register Routers
app.include_router(signals.router, prefix="/api/v1", tags=["signals"])
app.include_router(websocket.router, prefix="/ws", tags=["real-time"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc)}