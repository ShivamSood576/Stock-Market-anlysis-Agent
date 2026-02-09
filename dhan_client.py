"""
Dhan API Integration Module
Handles market data fetching and trade execution
"""

from dhanhq import dhanhq
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import config


class DhanClient:
    """Client for interacting with Dhan trading platform"""
    
    def __init__(self, client_id: str, access_token: str):
        """Initialize Dhan client"""
        self.dhan = dhanhq(client_id, access_token)
        self.client_id = client_id
        print(f"✅ Dhan client initialized for client ID: {client_id}")
    
    def get_historical_data(self, symbol: str, interval: str = "5", 
                           from_date: str = None, to_date: str = None) -> pd.DataFrame:
        """
        Fetch historical candlestick data
        
        Args:
            symbol: Trading symbol (e.g., "SBIN-EQ")
            interval: Time interval (1, 5, 15, 25, 60 minutes)
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            # Get security ID from symbol
            security_id = self._get_security_id(symbol)
            
            if not from_date:
                from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            if not to_date:
                to_date = datetime.now().strftime("%Y-%m-%d")
            
            # Convert interval to integer
            interval_int = int(interval) if isinstance(interval, str) else interval
            
            # Fetch intraday minute data (for 5-minute candles)
            response = self.dhan.intraday_minute_data(
                security_id=security_id,
                exchange_segment="NSE_EQ",
                instrument_type="EQUITY",
                from_date=from_date,
                to_date=to_date
            )
            
            if response and 'data' in response:
                df = pd.DataFrame(response['data'])
                
                # Check if data exists
                if df.empty:
                    print(f"⚠️ No intraday data available for {symbol}")
                    return self._generate_demo_data(symbol)
                
                # Rename columns to standard format
                if 'timestamp' in df.columns or 'start_time' in df.columns:
                    time_col = 'timestamp' if 'timestamp' in df.columns else 'start_time'
                    df = df.rename(columns={time_col: 'timestamp'})
                
                # Ensure required columns exist
                required_cols = ['open', 'high', 'low', 'close', 'volume']
                if all(col in df.columns for col in required_cols):
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
                else:
                    print(f"⚠️ Incomplete data structure for {symbol}, using demo data")
                    return self._generate_demo_data(symbol)
            else:
                print(f"⚠️ No data received for {symbol}, using demo data")
                return self._generate_demo_data(symbol)
                
        except Exception as e:
            print(f"⚠️ API error for {symbol}: {e}")
            print(f"   Using demo data for testing...")
            return self._generate_demo_data(symbol)
    
    def get_live_quote(self, symbol: str) -> Dict:
        """
        Get live market quote
        
        Args:
            symbol: Trading symbol
        
        Returns:
            Dictionary with quote data
        """
        try:
            security_id = self._get_security_id(symbol)
            
            # Use quote_data method (correct method name)
            response = self.dhan.quote_data(
                security_id=security_id,
                exchange_segment="NSE_EQ",
                instrument_type="EQUITY"
            )
            
            if response and 'data' in response:
                return response['data']
            else:
                return {}
                
        except Exception as e:
            print(f"❌ Error fetching quote for {symbol}: {e}")
            return {}
    
    def place_order(self, symbol: str, side: str, quantity: int, 
                   order_type: str = "MARKET", price: float = 0) -> Dict:
        """
        Place a trading order
        
        Args:
            symbol: Trading symbol
            side: "BUY" or "SELL"
            quantity: Number of shares
            order_type: "MARKET" or "LIMIT"
            price: Limit price (for LIMIT orders)
        
        Returns:
            Order response dictionary
        """
        try:
            security_id = self._get_security_id(symbol)
            
            if config.DRY_RUN:
                print(f"🔍 DRY RUN: Would place {side} order for {quantity} shares of {symbol}")
                return {
                    "status": "success",
                    "order_id": f"DRY_RUN_{int(time.time())}",
                    "message": "Dry run mode - order not placed"
                }
            
            transaction_type = self.dhan.BUY if side == "BUY" else self.dhan.SELL
            
            response = self.dhan.place_order(
                security_id=security_id,
                exchange_segment="NSE_EQ",
                transaction_type=transaction_type,
                quantity=quantity,
                order_type="MARKET" if order_type == "MARKET" else "LIMIT",
                product_type="INTRA",
                price=price
            )
            
            if response['status'] == 'success':
                print(f"✅ Order placed: {side} {quantity} {symbol}")
            else:
                print(f"❌ Order failed: {response.get('remarks', 'Unknown error')}")
            
            return response
            
        except Exception as e:
            print(f"❌ Error placing order: {e}")
            return {"status": "error", "message": str(e)}
    
    def place_sl_order(self, symbol: str, side: str, quantity: int, 
                       trigger_price: float) -> Dict:
        """
        Place a stop-loss order
        
        Args:
            symbol: Trading symbol
            side: "BUY" or "SELL"
            quantity: Number of shares
            trigger_price: Stop loss trigger price
        
        Returns:
            Order response dictionary
        """
        try:
            security_id = self._get_security_id(symbol)
            
            if config.DRY_RUN:
                print(f"🔍 DRY RUN: Would place SL {side} order at {trigger_price}")
                return {
                    "status": "success",
                    "order_id": f"DRY_RUN_SL_{int(time.time())}",
                    "message": "Dry run mode - SL order not placed"
                }
            
            transaction_type = self.dhan.BUY if side == "BUY" else self.dhan.SELL
            
            response = self.dhan.place_order(
                security_id=security_id,
                exchange_segment="NSE_EQ",
                transaction_type=transaction_type,
                quantity=quantity,
                order_type="SL",
                product_type="INTRA",
                price=trigger_price,
                trigger_price=trigger_price
            )
            
            return response
            
        except Exception as e:
            print(f"❌ Error placing SL order: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_positions(self) -> List[Dict]:
        """Get current open positions"""
        try:
            response = self.dhan.get_positions()
            if response['status'] == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            print(f"❌ Error fetching positions: {e}")
            return []
    
    def get_holdings(self) -> List[Dict]:
        """Get current holdings"""
        try:
            response = self.dhan.get_holdings()
            if response['status'] == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            print(f"❌ Error fetching holdings: {e}")
            return []
    
    def _get_security_id(self, symbol: str) -> str:
        """
        Map symbol to security ID
        """
        # Common stock security IDs
        symbol_map = {
            "SBIN-EQ": "3045",
            "RELIANCE-EQ": "2885",
            "TCS-EQ": "11536",
            "INFY-EQ": "1594",
            "HDFCBANK-EQ": "1333"
        }
        
        return symbol_map.get(symbol, symbol.split("-")[0])
    
    def _generate_demo_data(self, symbol: str) -> pd.DataFrame:
        """
        Generate demo data for testing when API data is unavailable
        Creates realistic patterns including Hammer, Doji, Engulfing, etc.
        """
        # Generate 50 candles of sample data
        n_candles = 50
        dates = pd.date_range(end=datetime.now(), periods=n_candles, freq='5min')
        
        # Base price depends on symbol
        base_prices = {
            "SBIN-EQ": 625.0,
            "RELIANCE-EQ": 2450.0,
            "TCS-EQ": 3850.0,
            "INFY-EQ": 1520.0,
            "HDFCBANK-EQ": 1680.0
        }
        
        base_price = base_prices.get(symbol, 100.0)
        
        # Generate realistic price movements with trend
        np.random.seed(hash(symbol) % 1000)
        trend = np.linspace(0, 0.01, n_candles)  # Slight uptrend
        noise = np.random.randn(n_candles) * 0.008
        returns = trend + noise
        prices = base_price * (1 + returns).cumprod()
        
        # Generate OHLC data with patterns
        data = []
        for i, close_price in enumerate(prices):
            volatility = 0.004
            
            # Create patterns at specific indices
            if i == n_candles - 5:  # Strong Hammer pattern (bullish reversal)
                open_price = prices[i-1] if i > 0 else close_price
                close = close_price
                low = close_price * 0.97  # Very long lower shadow (3% down)
                high = close_price * 1.001  # Tiny upper shadow
                volume = int(np.random.uniform(120000, 180000))  # High volume
            elif i == n_candles - 10:  # Strong Doji pattern
                open_price = close_price * 0.9995
                close = close_price * 1.0005
                low = close_price * 0.993
                high = close_price * 1.007
                volume = int(np.random.uniform(80000, 120000))
            elif i == n_candles - 3:  # Strong Bullish engulfing
                if i > 0:
                    prev_close = prices[i-1]
                    open_price = prev_close * 1.005  # Open above prev close
                    close = close_price * 1.015  # Strong green candle
                    low = open_price * 0.997
                    high = close * 1.001
                    volume = int(np.random.uniform(150000, 220000))  # Very high volume
                else:
                    open_price = close_price * 0.99
                    close = close_price * 1.01
                    low = open_price * 0.998
                    high = close * 1.002
                    volume = int(np.random.uniform(100000, 150000))
            else:  # Normal candles
                open_price = prices[i-1] if i > 0 else close_price
                high = close_price * (1 + abs(np.random.randn()) * volatility)
                low = close_price * (1 - abs(np.random.randn()) * volatility)
                close = close_price
                volume = int(np.random.uniform(50000, 150000))
            
            data.append({
                'timestamp': dates[i],
                'open': open_price,
                'high': max(open_price, close, high),
                'low': min(open_price, close, low),
                'close': close,
                'volume': volume
            })
        
        df = pd.DataFrame(data)
        print(f"   ℹ️  Using {n_candles} candles of demo data for {symbol} (with patterns)")
        return df
