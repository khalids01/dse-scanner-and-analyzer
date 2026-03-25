# MVP Phase 1: Scraper & Persistence (The Foundation)

Refactor the existing manual scraper to use the `bdshare` library, implement senior-level data cleaning using Pandas and Pydantic, and ensure all scraped data is persisted in MongoDB for historical analysis.

## Steps

### 1.1 Project Setup
- Update dependencies using `uv`: `fastapi`, `bdshare`, `motor`, `pandas`, `pandas-ta`.
- Ensure Python version is set to 3.12 for library compatibility.

### 1.2 Refactor Scraper
- Modify `app/services/scraper.py` to use `bdshare.get_current_trade_data()`.
- Wrap the synchronous `bdshare` call in `asyncio.to_thread`.

### 1.3 Data Cleaning & Models
- Update `app/schemas/stock.py` with a robust `StockData` model.
- Implement a cleaning function to handle `NaN`, non-numeric values, and type conversions.

### 1.4 Persistence Layer
- Setup MongoDB connection using `motor` in `app/core/database.py`.
- Update the background task in `app/main.py` to save market snapshots.

## Verification
- Manual test of the scraper.
- Inspection of MongoDB for stored snapshots.
