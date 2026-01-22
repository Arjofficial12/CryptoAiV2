import MetaTrader5 as mt5
from config import RISK_CONFIG, TRADING_CONFIG

class RiskManager:
    def __init__(self, mt5_connector):
        self.mt5 = mt5_connector
    
    def calculate_position_size(self, symbol, stop_loss_pips):
        """Calculate position size based on risk management"""
        try:
            account_info = self.mt5.get_account_info()
            if account_info is None:
                return 0.01
            
            balance = account_info.balance
            risk_amount = balance * TRADING_CONFIG['risk_per_trade']
            
            symbol_info = self.mt5.get_symbol_info(symbol)
            if symbol_info is None:
                return 0.01
            
            # Calculate pip value
            pip_value = self.calculate_pip_value(symbol, symbol_info)
            
            if pip_value == 0:
                return 0.01
            
            # Calculate position size
            risk_in_pips = risk_amount / pip_value
            position_size = risk_in_pips / stop_loss_pips
            
            # Normalize position size
            position_size = max(0.01, min(position_size, 10.0))
            
            return round(position_size, 2)
            
        except Exception as e:
            print(f"Error calculating position size: {e}")
            return 0.01
    
    def calculate_pip_value(self, symbol, symbol_info):
        """Calculate pip value for a symbol"""
        try:
            if 'USD' in symbol:
                # For USD pairs and XAUUSD
                if symbol == 'XAUUSD':
                    return 0.1  # $0.1 per pip for gold
                else:
                    return 0.0001  # Standard pip value
            else:
                return 0.0001  # Default pip value
                
        except Exception as e:
            print(f"Error calculating pip value: {e}")
            return 0.0001
    
    def calculate_stop_loss_take_profit(self, symbol, signal, current_price):
        """Calculate stop loss and take profit levels"""
        try:
            if signal == "BUY":
                stop_loss = current_price * (1 - RISK_CONFIG['stop_loss_pct'])
                take_profit = current_price * (1 + RISK_CONFIG['take_profit_pct'])
            else:  # SELL
                stop_loss = current_price * (1 + RISK_CONFIG['stop_loss_pct'])
                take_profit = current_price * (1 - RISK_CONFIG['take_profit_pct'])
            
            return stop_loss, take_profit
            
        except Exception as e:
            print(f"Error calculating SL/TP: {e}")
            return current_price * 0.99, current_price * 1.01
    
    def check_max_positions(self):
        """Check if maximum positions limit is reached"""
        try:
            positions = mt5.positions_get()
            if positions is None:
                return 0
            return len(positions)
        except:
            return 0
    
    def check_drawdown(self):
        """Check account drawdown"""
        try:
            account_info = self.mt5.get_account_info()
            if account_info is None:
                return 0
            
            equity = account_info.equity
            balance = account_info.balance
            
            if balance > 0:
                drawdown = (balance - equity) / balance * 100
                return drawdown
            return 0
            
        except Exception as e:
            print(f"Error checking drawdown: {e}")
            return 0
    
    def can_trade(self, symbol):
        """Check if trading is allowed based on risk rules"""
        # Check max positions
        current_positions = self.check_max_positions()
        if current_positions >= TRADING_CONFIG['max_positions']:
            print(f"Max positions reached: {current_positions}")
            return False
        
        # Check drawdown
        drawdown = self.check_drawdown()
        if drawdown >= TRADING_CONFIG['max_drawdown'] * 100:
            print(f"Max drawdown reached: {drawdown:.2f}%")
            return False
        
        # Check spread
        symbol_info = self.mt5.get_symbol_info(symbol)
        if symbol_info:
            spread = symbol_info.spread * symbol_info.point
            if spread > 50:  # Maximum spread in points
                print(f"Spread too high: {spread}")
                return False
        
        return True


