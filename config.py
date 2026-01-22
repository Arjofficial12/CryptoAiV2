# Trading Configuration
SYMBOLS = ['XAUUSD', 'BTCUSD']
TIMEFRAME = 'H1'
RISK_PER_TRADE = 0.02  # 2%
MIN_CONFIDENCE = 0.70  # 70%

# MT5 Configuration (will be loaded from .env)
MT5_CONFIG = {
    'server': '',
    'login': 0,
    'password': '',
    'path': r'C:\Program Files\MetaTrader 5\terminal64.exe'
}