import time
import pandas as pd
import numpy as np
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SimpleTradingBot:
    def __init__(self):
        self.symbols = ['XAUUSD', 'BTCUSD']
        self.is_running = False
        
    def initialize(self):
        """Initialize the bot"""
        print("Initializing Simple Trading Bot...")
        
        # Check if we can import required modules
        try:
            import MetaTrader5 as mt5
            self.mt5 = mt5
            print("MetaTrader5 module loaded successfully")
        except ImportError as e:
            print(f"MetaTrader5 not available: {e}")
            return False
            
        # Connect to MT5
        try:
            if not self.mt5.initialize():
                print(f"MT5 initialize failed. Error: {self.mt5.last_error()}")
                print("Running in simulation mode...")
                return True  # Continue in simulation mode
            else:
                print("Connected to MT5 successfully")
                return True
                
        except Exception as e:
            print(f"Connection error: {e}")
            print("Running in simulation mode...")
            return True
    
    def simulate_technical_analysis(self, symbol):
        """Simulate technical analysis for demo"""
        import random
        
        signals = ['BUY', 'SELL', 'HOLD']
        signal = random.choice(signals)
        confidence = round(random.uniform(0.5, 0.95), 2)
        
        return signal, confidence
    
    def trading_cycle(self):
        """Execute one trading cycle"""
        print(f"\n=== Trading Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")
        
        for symbol in self.symbols:
            try:
                print(f"Analyzing {symbol}...")
                
                # Simulate analysis (replace with real analysis later)
                signal, confidence = self.simulate_technical_analysis(symbol)
                
                print(f"{symbol} - Signal: {signal}, Confidence: {confidence:.2%}")
                
                # Simulate trade execution
                if signal in ['BUY', 'SELL'] and confidence > 0.70:
                    print(f"SIMULATION: Would execute {signal} for {symbol}")
                    # Uncomment below when ready for real trading
                    # self.execute_real_trade(symbol, signal, confidence)
                else:
                    print(f"SIMULATION: No trade executed for {symbol}")
                    
                time.sleep(1)
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
                continue
    
    def execute_real_trade(self, symbol, signal, confidence):
        """Execute real trade (commented for safety)"""
        try:
            # UNCOMMENT THIS SECTION WHEN READY FOR REAL TRADING
            '''
            if signal == "BUY":
                order_type = self.mt5.ORDER_TYPE_BUY
                price = self.mt5.symbol_info_tick(symbol).ask
            else:
                order_type = self.mt5.ORDER_TYPE_SELL
                price = self.mt5.symbol_info_tick(symbol).bid
            
            # Risk management
            lot_size = 0.1
            stop_loss = price * 0.99 if signal == "BUY" else price * 1.01
            take_profit = price * 1.02 if signal == "BUY" else price * 0.98
            
            request = {
                "action": self.mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot_size,
                "type": order_type,
                "price": price,
                "sl": stop_loss,
                "tp": take_profit,
                "deviation": 20,
                "magic": 202400,
                "comment": f"AI_Trade_{signal}",
                "type_time": self.mt5.ORDER_TIME_GTC,
            }
            
            result = self.mt5.order_send(request)
            if result.retcode == self.mt5.TRADE_RETCODE_DONE:
                print(f"Real trade executed: {signal} {symbol} at {price}")
            else:
                print(f"Trade failed: {result.retcode}")
            '''
            pass
            
        except Exception as e:
            print(f"Error in real trade execution: {e}")
    
    def start(self):
        """Start the trading bot"""
        print("Starting Simple Trading Bot...")
        print("Running in SIMULATION MODE - No real trades will be executed")
        
        if not self.initialize():
            print("Failed to initialize trading bot")
            return
        
        self.is_running = True
        
        try:
            while self.is_running:
                self.trading_cycle()
                print("Waiting 30 seconds for next analysis...")
                time.sleep(30)  # Wait 30 seconds between cycles
                
        except KeyboardInterrupt:
            print("\nStopping bot...")
        except Exception as e:
            print(f"Error in main loop: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the trading bot"""
        self.is_running = False
        try:
            self.mt5.shutdown()
            print("Disconnected from MT5")
        except:
            pass
        print("Trading Bot stopped")

if __name__ == "__main__":
    print("AI Trading Bot for XAUUSD and BTCUSD")
    print("=====================================")
    
    bot = SimpleTradingBot()
    
    try:
        bot.start()
    except Exception as e:
        print(f"Fatal error: {e}")
        bot.stop()