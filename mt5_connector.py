import MetaTrader5 as mt5
import time
import pandas as pd
from config import MT5_CONFIG

class MT5Connector:
    def __init__(self):
        self.connected = False
        
    def connect(self):
        """Connect to MetaTrader 5"""
        try:
            if not mt5.initialize(
                path=MT5_CONFIG['path'],
                login=MT5_CONFIG['login'],
                password=MT5_CONFIG['password'],
                server=MT5_CONFIG['server'],
                timeout=MT5_CONFIG['timeout'],
                portable=MT5_CONFIG['portable']
            ):
                print(f"MT5 initialize failed, error: {mt5.last_error()}")
                return False
                
            self.connected = True
            print("Successfully connected to MT5")
            return True
            
        except Exception as e:
            print(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MT5"""
        mt5.shutdown()
        self.connected = False
        print("Disconnected from MT5")
    
    def get_historical_data(self, symbol, timeframe, bars=1000):
        """Get historical data from MT5"""
        try:
            if not self.connected:
                if not self.connect():
                    return None
            
            # Convert timeframe string to MT5 constant
            tf_mapping = {
                'M1': mt5.TIMEFRAME_M1,
                'M5': mt5.TIMEFRAME_M5,
                'M15': mt5.TIMEFRAME_M15,
                'M30': mt5.TIMEFRAME_M30,
                'H1': mt5.TIMEFRAME_H1,
                'H4': mt5.TIMEFRAME_H4,
                'D1': mt5.TIMEFRAME_D1
            }
            
            tf = tf_mapping.get(timeframe, mt5.TIMEFRAME_H1)
            rates = mt5.copy_rates_from_pos(symbol, tf, 0, bars)
            
            if rates is None:
                print(f"No data received for {symbol}")
                return None
            
            df = pd.DataFrame(rates)
            df['datetime'] = pd.to_datetime(df['time'], unit='s')
            df.set_index('datetime', inplace=True)
            
            return df
            
        except Exception as e:
            print(f"Error getting historical data: {e}")
            return None
    
    def get_current_data(self, symbol, timeframe='H1', bars=200):
        """Get current market data"""
        return self.get_historical_data(symbol, timeframe, bars)
    
    def get_account_info(self):
        """Get account information"""
        if not self.connected:
            self.connect()
        return mt5.account_info()
    
    def get_symbol_info(self, symbol):
        """Get symbol information"""
        if not self.connected:
            self.connect()
        return mt5.symbol_info(symbol)
    
    def check_connection(self):
        """Check if MT5 is connected"""
        try:
            if not self.connected:
                return self.connect()
            return mt5.terminal_info() is not None
        except:
            return False