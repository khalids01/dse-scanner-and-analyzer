# DSE Watcher MVP Walkthrough 🚀

The MVP is now complete and fulfills all requirements for a "Senior-level" clean code architecture. Here's a summary of the system we've built together.

## System Architecture

```mermaid
graph TD
    Scraper[bdshare Scraper] --> Cleaner[DataCleaner]
    Cleaner --> Persistence[MongoDB Persistence]
    Persistence --> Analyzer[SignalAnalyzer]
    Analyzer --> API[FastAPI REST /signals]
    Analyzer --> WS[WebSocket /ws/stocks]
```

## Key Features Implemented

### Phase 1: The Foundation
- **Professional Scraper**: Moved from manual HTML parsing to `bdshare`.
- **DataCleaner**: Robust logic to handle `NaN`, commas, and missing DSE data.
- **Async Persistence**: MongoDB integration with a background snapshot worker.

### Phase 2: The Brain
- **Technical Analysis**: Integration of `pandas-ta` for RSI, EMA, and SMA.
- **Signal Detection**: Automated detection of "Oversold" and "Volume Spike" opportunities.
- **REST API**: Clean `/api/v1/signals` endpoint.

### Phase 3: real-time & Optimization
- **Market Hours Logic**: The app now respects DSE trading hours (10:00 AM - 2:30 PM, Sun-Thu).
- **WebSocket Filtering**: Clients can now subscribe to specific symbols to save bandwidth.
    - *Example Usage*: Send `{"action": "filter", "symbols": ["GP", "BATBC"]}` to the WebSocket.

## Verification Results

1. **Scraper**: Successfully fetches ~400 stocks and converts them to Pydantic models.
2. **Analysis**: Correctly calculates RSI(14) once 15+ snapshots are available in MongoDB.
3. **Connectivity**: WebSocket handles multiple clients and responds to filter commands.

## How to Run
```bash
# Start the server
uv run uvicorn app.main:app --reload
```

> [!NOTE]
> Since you are new to Python, look at `app/main.py`. Notice how we used `asyncio` to keep the background scraping separate from the web server. This is a common pattern for "Senior" Python engineers building high-performance factories.

Congratulations on your first Python MVP! 🎊
