"""
Candlestick Pattern Recognition Module
Detects various candlestick patterns for trading signals
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional


class CandlestickPatternAnalyzer:
    """Analyzes candlestick patterns from OHLC data"""
    
    def __init__(self):
        self.patterns_detected = []
    
    def analyze(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Analyze candlestick data and detect patterns
        
        Args:
            df: DataFrame with columns ['open', 'high', 'low', 'close', 'volume']
        
        Returns:
            Dictionary with detected patterns and signals
        """
        if len(df) < 3:
            return {"patterns": [], "signal": "HOLD", "confidence": 0.0}
        
        patterns = []
        
        # Detect various patterns
        if self._is_doji(df.iloc[-1]):
            patterns.append("DOJI")
        
        if self._is_hammer(df.iloc[-1]):
            patterns.append("HAMMER")
        
        if self._is_shooting_star(df.iloc[-1]):
            patterns.append("SHOOTING_STAR")
        
        if self._is_bullish_engulfing(df.iloc[-2], df.iloc[-1]):
            patterns.append("BULLISH_ENGULFING")
        
        if self._is_bearish_engulfing(df.iloc[-2], df.iloc[-1]):
            patterns.append("BEARISH_ENGULFING")
        
        if self._is_morning_star(df.iloc[-3:]):
            patterns.append("MORNING_STAR")
        
        if self._is_evening_star(df.iloc[-3:]):
            patterns.append("EVENING_STAR")
        
        # Generate trading signal
        signal, confidence = self._generate_signal(patterns, df)
        
        return {
            "patterns": patterns,
            "signal": signal,
            "confidence": confidence,
            "current_price": df.iloc[-1]['close'],
            "volume": df.iloc[-1]['volume']
        }
    
    def _is_doji(self, candle: pd.Series) -> bool:
        """Detect Doji pattern"""
        body = abs(candle['close'] - candle['open'])
        range_size = candle['high'] - candle['low']
        
        if range_size == 0:
            return False
        
        return body / range_size < 0.1
    
    def _is_hammer(self, candle: pd.Series) -> bool:
        """Detect Hammer pattern (bullish reversal)"""
        body = abs(candle['close'] - candle['open'])
        lower_shadow = min(candle['open'], candle['close']) - candle['low']
        upper_shadow = candle['high'] - max(candle['open'], candle['close'])
        
        if body == 0:
            return False
        
        return (lower_shadow > 1.5 * body and  # Relaxed from 2x
                upper_shadow < body * 0.8 and  # Relaxed from 0.5x
                candle['close'] > candle['open'])
    
    def _is_shooting_star(self, candle: pd.Series) -> bool:
        """Detect Shooting Star pattern (bearish reversal)"""
        body = abs(candle['close'] - candle['open'])
        upper_shadow = candle['high'] - max(candle['open'], candle['close'])
        lower_shadow = min(candle['open'], candle['close']) - candle['low']
        
        if body == 0:
            return False
        
        return (upper_shadow > 1.5 * body and  # Relaxed from 2x
                lower_shadow < body * 0.8 and  # Relaxed from 0.5x
                candle['close'] < candle['open'])
    
    def _is_bullish_engulfing(self, prev_candle: pd.Series, curr_candle: pd.Series) -> bool:
        """Detect Bullish Engulfing pattern"""
        prev_body = prev_candle['close'] - prev_candle['open']
        curr_body = curr_candle['close'] - curr_candle['open']
        
        return (prev_body < 0 and  # Previous candle is bearish
                curr_body > 0 and  # Current candle is bullish
                curr_candle['close'] > prev_candle['open'] and
                curr_candle['open'] < prev_candle['close'])
    
    def _is_bearish_engulfing(self, prev_candle: pd.Series, curr_candle: pd.Series) -> bool:
        """Detect Bearish Engulfing pattern"""
        prev_body = prev_candle['close'] - prev_candle['open']
        curr_body = curr_candle['close'] - curr_candle['open']
        
        return (prev_body > 0 and  # Previous candle is bullish
                curr_body < 0 and  # Current candle is bearish
                curr_candle['close'] < prev_candle['open'] and
                curr_candle['open'] > prev_candle['close'])
    
    def _is_morning_star(self, candles: pd.DataFrame) -> bool:
        """Detect Morning Star pattern (bullish reversal)"""
        if len(candles) < 3:
            return False
        
        first = candles.iloc[0]
        second = candles.iloc[1]
        third = candles.iloc[2]
        
        first_body = first['close'] - first['open']
        second_body = abs(second['close'] - second['open'])
        third_body = third['close'] - third['open']
        
        return (first_body < 0 and  # First candle is bearish
                second_body < abs(first_body) * 0.3 and  # Second is small
                third_body > 0 and  # Third is bullish
                third['close'] > first['open'] + abs(first_body) * 0.5)
    
    def _is_evening_star(self, candles: pd.DataFrame) -> bool:
        """Detect Evening Star pattern (bearish reversal)"""
        if len(candles) < 3:
            return False
        
        first = candles.iloc[0]
        second = candles.iloc[1]
        third = candles.iloc[2]
        
        first_body = first['close'] - first['open']
        second_body = abs(second['close'] - second['open'])
        third_body = third['close'] - third['open']
        
        return (first_body > 0 and  # First candle is bullish
                second_body < abs(first_body) * 0.3 and  # Second is small
                third_body < 0 and  # Third is bearish
                third['close'] < first['open'] - abs(first_body) * 0.5)
    
    def _generate_signal(self, patterns: List[str], df: pd.DataFrame) -> tuple:
        """Generate trading signal based on detected patterns"""
        bullish_patterns = ["HAMMER", "BULLISH_ENGULFING", "MORNING_STAR"]
        bearish_patterns = ["SHOOTING_STAR", "BEARISH_ENGULFING", "EVENING_STAR"]
        
        bullish_count = sum(1 for p in patterns if p in bullish_patterns)
        bearish_count = sum(1 for p in patterns if p in bearish_patterns)
        
        # Check trend using simple moving average
        if len(df) >= 20:
            sma_20 = df['close'].rolling(window=20).mean().iloc[-1]
            current_price = df.iloc[-1]['close']
            trend_bullish = current_price > sma_20
        else:
            trend_bullish = True
        
        if bullish_count > bearish_count and trend_bullish:
            confidence = min(0.9, 0.5 + (bullish_count * 0.2))
            return "BUY", confidence
        elif bearish_count > bullish_count:
            confidence = min(0.9, 0.5 + (bearish_count * 0.2))
            return "SELL", confidence
        else:
            return "HOLD", 0.3
    
    def get_pattern_description(self, pattern: str) -> str:
        """Get human-readable description of pattern"""
        descriptions = {
            "DOJI": "Indecision in market, potential reversal",
            "HAMMER": "Bullish reversal signal",
            "SHOOTING_STAR": "Bearish reversal signal",
            "BULLISH_ENGULFING": "Strong bullish signal",
            "BEARISH_ENGULFING": "Strong bearish signal",
            "MORNING_STAR": "Bullish reversal pattern",
            "EVENING_STAR": "Bearish reversal pattern"
        }
        return descriptions.get(pattern, "Unknown pattern")
