
import httpx
from bs4 import BeautifulSoup
from app.schemas.stock import StockData

async def get_dse_data():
    url = "https://www.dsebd.org/latest_share_price_scroll_l.php"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    async with httpx.AsyncClient(headers=headers) as client:
        try:
            response = await client.get(url, timeout=15.0)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Select the table using the classes from your screenshot
            table = soup.select_one("table.shares-table")
            if not table:
                return []

            stocks = []
            # Find all rows in the table bodies
            rows = table.find_all("tr")
            
            for row in rows:
                cols = row.find_all("td")
                # Based on your SS: 
                # Col 0: #, Col 1: TRADING CODE (with <a>), Col 2: LTP*
                if len(cols) >= 3:
                    symbol_element = cols[1].find("a")
                    if symbol_element:
                        symbol = symbol_element.text.strip()
                        # LTP (Last Traded Price) usually has commas
                        raw_price = cols[2].text.strip().replace(',', '')
                        
                        try:
                            price = float(raw_price) if raw_price and raw_price != "--" else 0.0
                            stocks.append(StockData(
                                symbol=symbol,
                                price=price,
                                change=cols[7].text.strip() # Change column
                            ))
                        except ValueError:
                            continue
            return stocks
            
        except Exception as e:
            print(f"Scraper error: {e}")
            return []