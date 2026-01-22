import MetaTrader5 as mt5
import time
from config import TRADING_CONFIG

class TradeExecutor:
    def __init__(self, mt5_connector, risk_manager):
        self.mt5 = mt5_connector
        self.risk_manager = risk_manager
    
    def execute_trade(self, symbol, signal, confidence):
        """Execute trade based on signal"""
        try:
            # Check risk management
            if not self.risk_manager.can_trade(symbol):
                return False
            
            # Get current price
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                print(f"Cannot get tick data for {symbol}")
                return False
            
            if signal == "BUY":
                price = tick.ask
                order_type = mt5.ORDER_TYPE_BUY
            else:  # SELL
                price = tick.bid
                order_type = mt5.ORDER_TYPE_SELL
            
            # Calculate stop loss and take profit
            stop_loss, take_profit = self.risk_manager.calculate_stop_loss_take_profit(
                symbol, signal, price
            )
            
            # Calculate position size based on stop loss distance
            sl_distance = abs(price - stop_loss)
            sl_pips = sl_distance / (mt5.symbol_info(symbol).point * 10)
            position_size = self.risk_manager.calculate_position_size(symbol, sl_pips)
            
            # Prepare trade request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": position_size,
                "type": order_type,
                "price": price,
                "sl": stop_loss,
                "tp": take_profit,
                "deviation": 20,
                "magic": 202400,
                "comment": f"AI_Trade_{signal}",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Send trade request
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"Trade execution failed: {result.retcode}")
                return False
            else:
                print(f"Trade executed successfully:")
                print(f"  Symbol: {symbol}")
                print(f"  Type: {signal}")
                print(f"  Volume: {position_size}")
                print(f"  Price: {price:.5f}")
                print(f"  SL: {stop_loss:.5f}")
                print(f"  TP: {take_profit:.5f}")
                print(f"  Confidence: {confidence:.2%}")
                return True
                
        except Exception as e:
            print(f"Error executing trade: {e}")
            return False
    
    def close_all_positions(self):
        """Close all open positions"""
        try:
            positions = mt5.positions_get()
            if positions:
                for position in positions:
                    if position.type == mt5.ORDER_TYPE_BUY:
                        order_type = mt5.ORDER_TYPE_SELL
                        price = mt5.symbol_info_tick(position.symbol).bid
                    else:
                        order_type = mt5.ORDER_TYPE_BUY
                        price = mt5.symbol_info_tick(position.symbol).ask
                    
                    request = {
                        "action": mt5.TRADE_ACTION_DEAL,
                        "symbol": position.symbol,
                        "volume": position.volume,
                        "type": order_type,
                        "position": position.ticket,
                        "price": price,
                        "deviation": 20,
                        "magic": 202400,
                        "comment": "Close_All",
                        "type_time": mt5.ORDER_TIME_GTC,
                    }
                    
                    result = mt5.order_send(request)
                    if result.retcode == mt5.TRADE_RETCODE_DONE:
                        print(f"Closed position: {position.ticket}")
                    else:
                        print(f"Failed to close position: {position.ticket}")
                        
        except Exception as e:
            print(f"Error closing positions: {e}")