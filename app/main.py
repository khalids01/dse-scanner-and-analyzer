import asyncio
import json
from datetime import datetime, timezone, time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.services.scraper import get_dse_data
from app.services.analyzer import SignalAnalyzer
from app.core.database import snapshots_collection

app = FastAPI()

# Global state to share data across all WebSocket connections
latest_stocks = []
latest_signals = []

def is_market_open():
    """
    Checks if the Dhaka Stock Exchange (DSE) is currently open.
    DSE Market Hours: 10:00 AM to 2:30 PM (Sun-Thu).
    """
    now = datetime.now()
    # Python weekday(): 0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri, 5=Sat, 6=Sun
    # Bangladesh Weekend: Friday (4), Saturday (5)
    if now.weekday() in [4, 5]:
        return False
        
    market_start = time(10, 0)
    market_end = time(14, 30)
    current_time = now.time()
    
    return market_start <= current_time <= market_end

async def scraper_task():
    """Background task that runs forever to fetch, persist, and analyze DSE data."""
    global latest_stocks, latest_signals
    while True:
        try:
            if is_market_open():
                print(f"[{datetime.now()}] Market is OPEN. Scraping DSE...")
                stocks = await get_dse_data()
                
                if stocks:
                    latest_stocks = stocks
                    
                    # Persist Snapshot
                    snapshot = {
                        "timestamp": datetime.now(timezone.utc),
                        "data": [s.model_dump() for s in stocks]
                    }
                    await snapshots_collection.insert_one(snapshot)
                    
                    # Analysis
                    historical_df = await SignalAnalyzer.get_historical_data(limit=100)
                    if not historical_df.empty:
                        processed_df = SignalAnalyzer.calculate_indicators(historical_df)
                        latest_signals = SignalAnalyzer.get_latest_signals(processed_df)
            else:
                print(f"[{datetime.now()}] Market is CLOSED. Sleeping...")
            
        except Exception as e:
            print(f"Scraper task error: {e}")
            
        await asyncio.sleep(60)

@app.get("/api/v1/signals")
async def get_signals():
    return {"signals": latest_signals}

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(scraper_task())

@app.websocket("/ws/stocks")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    subscribed_symbols = set() # Empty set means "all"
    
    # We use a separate task to listen for filter messages from the client
    async def listen_for_commands():
        nonlocal subscribed_symbols
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                if message.get("action") == "filter":
                    symbols = message.get("symbols", [])
                    subscribed_symbols = set(symbols)
                    print(f"Client filtered for: {subscribed_symbols}")
        except:
            pass

    asyncio.create_task(listen_for_commands())

    try:
        while True:
            # Prepare data based on filter
            stocks_to_send = [s.model_dump() for s in latest_stocks]
            signals_to_send = latest_signals

            if subscribed_symbols:
                stocks_to_send = [s for s in stocks_to_send if s["symbol"] in subscribed_symbols]
                signals_to_send = [s for s in signals_to_send if s["symbol"] in subscribed_symbols]

            payload = {
                "stocks": stocks_to_send,
                "signals": signals_to_send,
                "filter_active": bool(subscribed_symbols)
            }
            
            if stocks_to_send or signals_to_send:
                await websocket.send_json(payload)
            await asyncio.sleep(5) 
    except WebSocketDisconnect:
        print("Client disconnected")