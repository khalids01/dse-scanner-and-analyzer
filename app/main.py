import asyncio
from fastapi import FastAPI, WebSocket
from app.services.scraper import get_dse_data

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "DSE Scraper Running"}

@app.websocket("/ws/stocks")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await get_dse_data()
            # Send data as JSON (FastAPI handles Pydantic conversion)
            await websocket.send_json([stock.model_dump() for stock in data])
            await asyncio.sleep(5)  # Don't spam DSE too hard
    except Exception as e:
        print(f"WS Disconnected: {e}")
