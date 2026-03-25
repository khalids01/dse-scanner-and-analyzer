import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.services.scraper import get_dse_data
from app.core.database import snapshots_collection

app = FastAPI()

# Global state to share data across all WebSocket connections
latest_stocks = []

async def scraper_task():
    """Background task that runs forever to fetch and persist DSE data."""
    global latest_stocks
    while True:
        try:
            print(f"[{datetime.now()}] Scraping DSE...")
            stocks = await get_dse_data()
            
            if stocks:
                latest_stocks = stocks
                
                # Prepare the snapshot document for MongoDB
                snapshot = {
                    "timestamp": datetime.now(timezone.utc),
                    "data": [s.model_dump() for s in stocks]
                }
                
                # Persist to MongoDB
                await snapshots_collection.insert_one(snapshot)
                print(f"[{datetime.now()}] Persisted {len(stocks)} stocks to MongoDB.")
            
        except Exception as e:
            print(f"Scraper task error: {e}")
            
        await asyncio.sleep(60)  # Update every 1 minute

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