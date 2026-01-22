import pandas as pd
import numpy as np
import talib

class TechnicalAnalyzer:
    def __init__(self):
        self.indicators = {}
    
    def calculate_all_indicators(self, df):
        """Calculate all technical indicators"""
        if df.empty:
            return df
        
        # Price data
        high = df['high']
        low = df['low']
        close = df['close']
        volume = df['tick_volume'] if 'tick_volume' in df.columns else None
        
        # Moving Averages
        df['MA_10'] = talib.SMA(close, timeperiod=10)
        df['MA_20'] = talib.SMA(close, timeperiod=20)
        df['MA_50'] = talib.SMA(close, timeperiod=50)
        df['MA_100'] = talib.SMA(close, timeperiod=100)
        df['EMA_12'] = talib.EMA(close, timeperiod=12)
        df['EMA_26'] = talib.EMA(close, timeperiod=26)
        
        # Bollinger Bands
        df['BB_upper'], df['BB_middle'], df['BB_lower'] = talib.BBANDS(
            close, timeperiod=20, nbdevup=2, nbdevdn=2, matype=0
        )
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_middle']
        df['BB_position'] = (close - df['BB_lower']) / (df['BB_upper'] - df['BB_lower'])
        
        # RSI
        df['RSI_14'] = talib.RSI(close, timeperiod=14)
        df['RSI_21'] = talib.RSI(close, timeperiod=21)
        
        # MACD
        df['MACD'], df['MACD_signal'], df['MACD_hist'] = talib.MACD(
            close, fastperiod=12, slowperiod=26, signalperiod=9
        )
        
        # Stochastic
        df['STOCH_K'], df['STOCH_D'] = talib.STOCH(
            high, low, close, fastk_period=14, slowk_period=3, 
            slowk_matype=0, slowd_period=3, slowd_matype=0
        )
        
        # Williams %R
        df['WILLR'] = talib.WILLR(high, low, close, timeperiod=14)
        
        # CCI
        df['CCI'] = talib.CCI(high, low, close, timeperiod=14)
        
        # ADX
        df['ADX'] = talib.ADX(high, low, close, timeperiod=14)
        
        # ATR
        df['ATR'] = talib.ATR(high, low, close, timeperiod=14)
        
        # Volume indicators (if volume data available)
        if volume is not None:
            df['VOLUME_MA'] = talib.SMA(volume, timeperiod=20)
            df['OBV'] = talib.OBV(close, volume)
        
        # Support and Resistance
        df = self.calculate_support_resistance(df)
        
        # Price patterns
        df = self.calculate_price_patterns(df)
        
        # Remove NaN values
        df = df.dropna()
        
        return df
    
    def calculate_support_resistance(self, df, period=20):
        """Calculate support and resistance levels"""
        df['RESISTANCE'] = df['high'].rolling(window=period).max()
        df['SUPPORT'] = df['low'].rolling(window=period).min()
        
        # Pivot Points
        df['PIVOT'] = (df['high'] + df['low'] + df['close']) / 3
        df['R1'] = 2 * df['PIVOT'] - df['low']
        df['S1'] = 2 * df['PIVOT'] - df['high']
        df['R2'] = df['PIVOT'] + (df['high'] - df['low'])
        df['S2'] = df['PIVOT'] - (df['high'] - df['low'])
        
        return df
    
    def calculate_price_patterns(self, df):
        """Calculate candlestick patterns"""
        # Common candlestick patterns
        patterns = [
            'CDL2CROWS', 'CDL3BLACKCROWS', 'CDL3INSIDE', 'CDL3LINESTRIKE',
            'CDL3OUTSIDE', 'CDL3STARSINSOUTH', 'CDL3WHITESOLDIERS',
            'CDLABANDONEDBABY', 'CDLADVANCEBLOCK', 'CDLBELTHOLD',
            'CDLBREAKAWAY', 'CDLCLOSINGMARUBOZU', 'CDLCONCEALBABYSWALL',
            'CDLCOUNTERATTACK', 'CDLDARKCLOUDCOVER', 'CDLDOJI',
            'CDLDOJISTAR', 'CDLDRAGONFLYDOJI', 'CDLENGULFING',
            'CDLEVENINGDOJISTAR', 'CDLEVENINGSTAR', 'CDLGAPSIDESIDEWHITE',
            'CDLGRAVESTONEDOJI', 'CDLHAMMER', 'CDLHANGINGMAN',
            'CDLHARAMI', 'CDLHARAMICROSS', 'CDLHIGHWAVE', 'CDLHIKKAKE',
            'CDLHIKKAKEMOD', 'CDLHOMINGPIGEON', 'CDLIDENTICAL3CROWS',
            'CDLINNECK', 'CDLINVERTEDHAMMER', 'CDLKICKING',
            'CDLKICKINGBYLENGTH', 'CDLLADDERBOTTOM', 'CDLLONGLEGGEDDOJI',
            'CDLLONGLINE', 'CDLMARUBOZU', 'CDLMATCHINGLOW', 'CDLMATHOLD',
            'CDLMORNINGDOJISTAR', 'CDLMORNINGSTAR', 'CDLONNECK',
            'CDLPIERCING', 'CDLRICKSHAWMAN', 'CDLRISEFALL3METHODS',
            'CDLSEPARATINGLINES', 'CDLSHOOTINGSTAR', 'CDLSHORTLINE',
            'CDLSPINNINGTOP', 'CDLSTALLEDPATTERN', 'CDLSTICKSANDWICH',
            'CDLTAKURI', 'CDLTASUKIGAP', 'CDLTHRUSTING', 'CDLTRISTAR',
            'CDLUNIQUE3RIVER', 'CDLUPSIDEGAP2CROWS', 'CDLXSIDEGAP3METHODS'
        ]
        
        for pattern in patterns:
            try:
                pattern_func = getattr(talib, pattern)
                df[pattern] = pattern_func(df['open'], df['high'], df['low'], df['close'])
            except Exception as e:
                print(f"Error calculating pattern {pattern}: {e}")
        
        return df
    
    def get_feature_columns(self):
        """Get list of feature columns for ML model"""
        base_features = [
            'MA_10', 'MA_20', 'MA_50', 'MA_100', 'EMA_12', 'EMA_26',
            'BB_upper', 'BB_middle', 'BB_lower', 'BB_width', 'BB_position',
            'RSI_14', 'RSI_21', 'MACD', 'MACD_signal', 'MACD_hist',
            'STOCH_K', 'STOCH_D', 'WILLR', 'CCI', 'ADX', 'ATR',
            'RESISTANCE', 'SUPPORT', 'PIVOT', 'R1', 'S1', 'R2', 'S2'
        ]
        
        if 'VOLUME_MA' in self.indicators:
            base_features.extend(['VOLUME_MA', 'OBV'])
        
        return base_features