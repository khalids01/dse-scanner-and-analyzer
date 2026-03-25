import pandas as pd
import numpy as np
from app.services.scraper import DataCleaner
from app.schemas.stock import StockData

def test_data_cleaner_logic():
    """
    UNIT TEST: Verifies SeniorDataCleaner logic with messy sample data.
    Ensures '--', commas, and NaNs are handled without crashing.
    """
    sample_data = {
        'symbol': ['GP', 'BATBC', 'EMPTY'],
        'ltp': ['1,200.50', '--', '300'],
        'high': [1210, np.nan, 305],
        'low': [1190, 0, '--'],
        'close': ['1200', '1100', '300'],
        'ycp': ['1195', '1100', '295'],
        'change': ['5.5', '-10', '5'],
        'trade': ['150', '20', '5'],
        'value': ['15.2', '2.1', '0.5'],
        'volume': ['120,000', '5000', '100']
    }
    
    df = pd.DataFrame(sample_data)
    cleaned_stocks = DataCleaner.clean_market_data(df)
    
    assert len(cleaned_stocks) == 3
    
    gp = next(s for s in cleaned_stocks if s.symbol == 'GP')
    batbc = next(s for s in cleaned_stocks if s.symbol == 'BATBC')
    
    # Check GP (commas and strings)
    assert gp.ltp == 1200.50
    assert gp.volume == 120000
    
    # Check BATBC (handled '--' and NaN)
    assert batbc.ltp == 0.0
    assert batbc.high == 0.0
    
    print("DataCleaner logic verified against messy inputs.")
