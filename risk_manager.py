"""
Risk Management Module
Handles position sizing, stop-loss, and portfolio risk management
"""

import pandas as pd
from typing import Dict, Optional
import config


class RiskManager:
    """Manages trading risk and position sizing"""
    
    def __init__(self, initial_capital: float = 100000):
        """
        Initialize risk manager
        
        Args:
            initial_capital: Starting capital in INR
        """
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.open_positions = []
        self.trade_history = []
        self.max_drawdown = 0
        self.peak_capital = initial_capital
    
    def calculate_position_size(self, entry_price: float, 
                               stop_loss_price: float, 
                               risk_per_trade: float = None) -> int:
        """
        Calculate position size based on risk parameters
        
        Args:
            entry_price: Entry price per share
            stop_loss_price: Stop loss price
            risk_per_trade: Risk percentage per trade (default from config)
        
        Returns:
            Number of shares to trade
        """
        if risk_per_trade is None:
            risk_per_trade = config.MAX_RISK_PER_TRADE
        
        # Calculate risk per share
        risk_per_share = abs(entry_price - stop_loss_price)
        
        if risk_per_share == 0:
            return 0
        
        # Calculate position size
        risk_amount = self.current_capital * risk_per_trade
        position_size = int(risk_amount / risk_per_share)
        
        # Apply position size limits
        max_shares = int(config.MAX_POSITION_SIZE / entry_price)
        position_size = min(position_size, max_shares)
        
        # Ensure we can afford the position
        position_value = position_size * entry_price
        if position_value > self.current_capital * 0.8:  # Max 80% of capital per trade
            position_size = int((self.current_capital * 0.8) / entry_price)
        
        return max(1, position_size)  # At least 1 share
    
    def calculate_stop_loss(self, entry_price: float, side: str) -> float:
        """
        Calculate stop loss price
        
        Args:
            entry_price: Entry price
            side: "BUY" or "SELL"
        
        Returns:
            Stop loss price
        """
        if side == "BUY":
            return entry_price * (1 - config.STOP_LOSS_PERCENTAGE)
        else:  # SELL
            return entry_price * (1 + config.STOP_LOSS_PERCENTAGE)
    
    def calculate_take_profit(self, entry_price: float, side: str) -> float:
        """
        Calculate take profit price
        
        Args:
            entry_price: Entry price
            side: "BUY" or "SELL"
        
        Returns:
            Take profit price
        """
        if side == "BUY":
            return entry_price * (1 + config.TAKE_PROFIT_PERCENTAGE)
        else:  # SELL
            return entry_price * (1 - config.TAKE_PROFIT_PERCENTAGE)
    
    def can_open_position(self) -> bool:
        """
        Check if we can open a new position based on risk limits
        
        Returns:
            True if position can be opened
        """
        # Check max portfolio risk
        current_drawdown = (self.peak_capital - self.current_capital) / self.peak_capital
        if current_drawdown >= config.MAX_PORTFOLIO_RISK:
            print(f"⚠️ Max drawdown reached: {current_drawdown:.2%}")
            return False
        
        # Check if we have enough capital
        if self.current_capital < 1000:  # Minimum 1000 INR
            print(f"⚠️ Insufficient capital: ₹{self.current_capital:.2f}")
            return False
        
        # Check max open positions (limit to 5)
        if len(self.open_positions) >= 5:
            print(f"⚠️ Maximum open positions reached: {len(self.open_positions)}")
            return False
        
        return True
    
    def add_position(self, symbol: str, side: str, quantity: int, 
                    entry_price: float, stop_loss: float, take_profit: float):
        """
        Add a new open position
        
        Args:
            symbol: Trading symbol
            side: "BUY" or "SELL"
            quantity: Number of shares
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
        """
        position = {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "entry_time": pd.Timestamp.now()
        }
        
        self.open_positions.append(position)
        
        # Update capital
        position_value = quantity * entry_price
        if side == "BUY":
            self.current_capital -= position_value
        else:
            self.current_capital += position_value
        
        print(f"📊 Position opened: {side} {quantity} {symbol} @ ₹{entry_price:.2f}")
        print(f"   Stop Loss: ₹{stop_loss:.2f} | Take Profit: ₹{take_profit:.2f}")
    
    def close_position(self, symbol: str, exit_price: float, reason: str = "Manual"):
        """
        Close an open position
        
        Args:
            symbol: Trading symbol
            exit_price: Exit price
            reason: Reason for closing
        """
        for i, position in enumerate(self.open_positions):
            if position['symbol'] == symbol:
                # Calculate P&L
                if position['side'] == "BUY":
                    pnl = (exit_price - position['entry_price']) * position['quantity']
                    self.current_capital += position['quantity'] * exit_price
                else:  # SELL
                    pnl = (position['entry_price'] - exit_price) * position['quantity']
                    self.current_capital -= position['quantity'] * exit_price
                
                pnl_percent = (pnl / (position['entry_price'] * position['quantity'])) * 100
                
                # Update peak capital and drawdown
                if self.current_capital > self.peak_capital:
                    self.peak_capital = self.current_capital
                
                current_drawdown = (self.peak_capital - self.current_capital) / self.peak_capital
                self.max_drawdown = max(self.max_drawdown, current_drawdown)
                
                # Record trade
                trade = {
                    **position,
                    "exit_price": exit_price,
                    "exit_time": pd.Timestamp.now(),
                    "pnl": pnl,
                    "pnl_percent": pnl_percent,
                    "reason": reason
                }
                self.trade_history.append(trade)
                
                # Remove position
                self.open_positions.pop(i)
                
                print(f"✅ Position closed: {symbol} @ ₹{exit_price:.2f}")
                print(f"   P&L: ₹{pnl:.2f} ({pnl_percent:+.2f}%) | Reason: {reason}")
                print(f"   Current Capital: ₹{self.current_capital:.2f}")
                
                return True
        
        return False
    
    def check_stop_loss_take_profit(self, symbol: str, current_price: float) -> Optional[str]:
        """
        Check if stop loss or take profit is hit
        
        Args:
            symbol: Trading symbol
            current_price: Current market price
        
        Returns:
            "STOP_LOSS" or "TAKE_PROFIT" if triggered, None otherwise
        """
        for position in self.open_positions:
            if position['symbol'] == symbol:
                if position['side'] == "BUY":
                    if current_price <= position['stop_loss']:
                        return "STOP_LOSS"
                    elif current_price >= position['take_profit']:
                        return "TAKE_PROFIT"
                else:  # SELL
                    if current_price >= position['stop_loss']:
                        return "STOP_LOSS"
                    elif current_price <= position['take_profit']:
                        return "TAKE_PROFIT"
        
        return None
    
    def get_portfolio_summary(self) -> Dict:
        """Get portfolio summary statistics"""
        total_trades = len(self.trade_history)
        winning_trades = sum(1 for t in self.trade_history if t['pnl'] > 0)
        losing_trades = sum(1 for t in self.trade_history if t['pnl'] < 0)
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_pnl = sum(t['pnl'] for t in self.trade_history)
        total_return = ((self.current_capital - self.initial_capital) / self.initial_capital) * 100
        
        return {
            "initial_capital": self.initial_capital,
            "current_capital": self.current_capital,
            "total_pnl": total_pnl,
            "total_return": total_return,
            "max_drawdown": self.max_drawdown * 100,
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_rate": win_rate,
            "open_positions": len(self.open_positions)
        }
    
    def print_summary(self):
        """Print portfolio summary"""
        summary = self.get_portfolio_summary()
        
        print("\n" + "="*60)
        print("📊 PORTFOLIO SUMMARY")
        print("="*60)
        print(f"Initial Capital:    ₹{summary['initial_capital']:,.2f}")
        print(f"Current Capital:    ₹{summary['current_capital']:,.2f}")
        print(f"Total P&L:          ₹{summary['total_pnl']:+,.2f}")
        print(f"Total Return:       {summary['total_return']:+.2f}%")
        print(f"Max Drawdown:       {summary['max_drawdown']:.2f}%")
        print(f"-" * 60)
        print(f"Total Trades:       {summary['total_trades']}")
        print(f"Winning Trades:     {summary['winning_trades']}")
        print(f"Losing Trades:      {summary['losing_trades']}")
        print(f"Win Rate:           {summary['win_rate']:.2f}%")
        print(f"Open Positions:     {summary['open_positions']}")
        print("="*60 + "\n")
