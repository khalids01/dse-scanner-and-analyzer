import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

@router.websocket("/stocks")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    subscribed_symbols = set()
    
    async def listen_for_commands():
        nonlocal subscribed_symbols
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                if message.get("action") == "filter":
                    symbols = message.get("symbols", [])
                    subscribed_symbols = set(symbols)
        except:
            pass

    asyncio.create_task(listen_for_commands())

    try:
        while True:
            # Access data from the app state
            latest_stocks = websocket.app.state.latest_stocks
            latest_signals = websocket.app.state.latest_signals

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
        pass
