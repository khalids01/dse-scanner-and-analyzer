import pytest
from app.services.scraper import get_dse_data
from app.schemas.stock import StockData

@pytest.mark.asyncio
async def test_scraper_real_data():
    """
    INTEGRATION TEST: Hits the real DSE via bdshare.
    Verifies that we get a list of StockData and that fields are correctly typed.
    """
    stocks = await get_dse_data()
    
    # Assertions
    assert isinstance(stocks, list), "Scraper should return a list"
    assert len(stocks) > 0, "No stocks returned. Is DSE down or bdshare failing?"
    
    # Check the first stock for correct signature
    pixel = stocks[0]
    assert isinstance(pixel, StockData)
    assert isinstance(pixel.symbol, str)
    assert isinstance(pixel.ltp, float)
    assert isinstance(pixel.volume, int)
    
    print(f"Verified {len(stocks)} stocks from real DSE.")
