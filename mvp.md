Python App: The Data & Analytics Engine
Focus: High-performance data ingestion, technical analysis, and persistence.

MVP Phase 1: Scraper & Persistence (The Foundation)
Step 1.1: Setup project using uv with fastapi, bdshare, motor (async MongoDB driver), and pandas.

Step 1.2: Update scraper.py to use bdshare.get_current_trade_data().

Step 1.3: Implement a "Senior" cleaning function to convert Pandas DataFrames to Pydantic models, handling NaN and N/A values.

Step 1.4: Integrate MongoDB to store every scrape as a "market_snapshot" document for historical reference.

MVP Phase 2: The Signal Analyzer (The Brain)
Step 2.1: Integrate pandas-ta to calculate RSI and EMA/SMA on the incoming scraped data.

Step 2.2: Create a "Signal Detector" service that flags stocks hitting specific criteria (e.g., RSI < 30 or Volume Spike > 2x average).

Step 2.3: Expose a REST endpoint /signals that the TS app can poll to get a list of "profitable" opportunities.

MVP Phase 3: WebSocket & Background Worker (Real-time)
Step 3.1: Implement an asyncio loop in main.py that runs the Scraper + Analyzer every 60 seconds during DSE market hours.

Step 3.2: Setup a WebSocket server to broadcast the analyzed "Live Feed" (Price + Signals) to the TS backend.

Step 3.3: Implement a symbol filter in the WebSocket to reduce bandwidth.

Python Goal: To act as a high-speed data factory that turns raw DSE numbers into actionable "Buy/Sell" signals stored in MongoDB.
