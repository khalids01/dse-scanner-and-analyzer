import asyncio
import httpx
from bs4 import BeautifulSoup
from app.schemas.stock import StockData

async def get_dse_data():
    url = "https://www.dsebd.org/latest_share_price_scroll_l.php"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            stocks = []
            stocks.append(StockData(symbol="GP", price=255.5, change="+2.5"))
            return stocks
        except Exception as e:
            print(f"Error fetching DSE data: {e}")
            return []




            
