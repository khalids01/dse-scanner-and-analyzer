import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.services.scraper import get_dse_data

app = FastAPI()

# Global state to share data across all WebSocket connections
latest_stocks = []

async def scraper_task():
    """Background task that runs forever to fetch DSE data."""
    global latest_stocks
    while True:
        print("Scraping DSE...")
        latest_stocks = await get_dse_data()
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