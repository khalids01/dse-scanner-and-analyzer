import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.services.scraper import get_dse_data
from app.services.analyzer import SignalAnalyzer
from app.core.database import snapshots_collection

app = FastAPI()

# Global state to share data across all WebSocket connections
latest_stocks = []
latest_signals = []

async def scraper_task():
    """Background task that runs forever to fetch, persist, and analyze DSE data."""
    global latest_stocks, latest_signals
    while True:
        try:
            print(f"[{datetime.now()}] Scraping DSE...")
            stocks = await get_dse_data()
            
            if stocks:
                latest_stocks = stocks
                
                # Prepare the snapshot document
                snapshot = {
                    "timestamp": datetime.now(timezone.utc),
                    "data": [s.model_dump() for s in stocks]
                }
                
                # Persist to MongoDB
                await snapshots_collection.insert_one(snapshot)
                print(f"[{datetime.now()}] Persisted {len(stocks)} stocks to MongoDB.")
                
                # --- NEW: Phase 2 Analysis ---
                print(f"[{datetime.now()}] Analyzing signals...")
                historical_df = await SignalAnalyzer.get_historical_data(limit=100)
                if not historical_df.empty:
                    processed_df = SignalAnalyzer.calculate_indicators(historical_df)
                    latest_signals = SignalAnalyzer.get_latest_signals(processed_df)
                    print(f"[{datetime.now()}] Found {len(latest_signals)} buy/sell signals.")
            
        except Exception as e:
            print(f"Scraper task error: {e}")
            
        await asyncio.sleep(60)  # Update every 1 minute

@app.get("/api/v1/signals")
async def get_signals():
    """Returns the latest buy/sell signals found by the analyzer."""
    return {"signals": latest_signals}

@app.on_event("startup")
async def startup_event():
    # Start the background scraper when the app starts
    asyncio.create_task(scraper_task())

@app.websocket("/ws/stocks")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Send the global state to the connected client
            if latest_stocks:
                await websocket.send_json([s.model_dump() for s in latest_stocks])
            await asyncio.sleep(5) # Poll the global variable, not the website
    except WebSocketDisconnect:
        print("Client disconnected")