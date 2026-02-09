"""
Main Trading Bot
Orchestrates the AI trading agent with candlestick analysis and risk management
"""

import time
import pandas as pd
from datetime import datetime
from typing import List, Dict
import config
from dhan_client import DhanClient
from candlestick_patterns import CandlestickPatternAnalyzer
from risk_manager import RiskManager
from ai_agent import AITradingAgent


class TradingBot:
    """Main trading bot that orchestrates all components"""
    
    def __init__(self, symbols: List[str] = None, initial_capital: float = 100000):
        """
        Initialize trading bot
        
        Args:
            symbols: List of trading symbols
            initial_capital: Starting capital in INR
        """
        print("\n" + "="*60)
        print("🚀 INITIALIZING AI TRADING BOT")
        print("="*60)
        
        self.symbols = symbols or config.TRADING_SYMBOLS
        self.dhan_client = DhanClient(config.DHAN_CLIENT_ID, config.DHAN_ACCESS_TOKEN)
        self.pattern_analyzer = CandlestickPatternAnalyzer()
        self.risk_manager = RiskManager(initial_capital)
        self.ai_agent = AITradingAgent()
        
        print(f"📈 Trading Symbols: {', '.join(self.symbols)}")
        print(f"💰 Initial Capital: ₹{initial_capital:,.2f}")
        print(f"🔍 Dry Run Mode: {config.DRY_RUN}")
        print("="*60 + "\n")
    
    def analyze_symbol(self, symbol: str) -> Dict:
        """
        Analyze a single symbol and generate trading signals
        
        Args:
            symbol: Trading symbol to analyze
        
        Returns:
            Analysis results dictionary
        """
        print(f"\n{'─'*60}")
        print(f"🔍 Analyzing {symbol}...")
        print(f"{'─'*60}")
        
        # Fetch historical data
        df = self.dhan_client.get_historical_data(symbol, interval="5")
        
        if df.empty or len(df) < 3:
            print(f"⚠️ Insufficient data for {symbol}")
            return None
        
        # Analyze candlestick patterns
        pattern_analysis = self.pattern_analyzer.analyze(df)
        
        print(f"📊 Patterns detected: {', '.join(pattern_analysis['patterns']) if pattern_analysis['patterns'] else 'None'}")
        print(f"🎯 Technical signal: {pattern_analysis['signal']} (Confidence: {pattern_analysis['confidence']:.2%})")
        
        # Get risk information
        risk_info = {
            'can_trade': self.risk_manager.can_open_position(),
            'open_positions': len(self.risk_manager.open_positions),
            'current_capital': self.risk_manager.current_capital
        }
        
        # Get AI decision
        ai_decision = self.ai_agent.analyze_and_decide(
            symbol=symbol,
            pattern_analysis=pattern_analysis,
            market_data=df,
            risk_info=risk_info
        )
        
        # Combine analysis
        analysis = {
            **pattern_analysis,
            'action': ai_decision['action'],
            'ai_confidence': ai_decision['confidence'],
            'reasoning': ai_decision['reasoning'],
            'risk_assessment': ai_decision['risk_assessment'],
            'position_size': ai_decision['position_size'],
            'symbol': symbol
        }
        
        # Print AI summary
        print(self.ai_agent.get_market_summary(symbol, analysis))
        
        return analysis
    
    def execute_trade(self, analysis: Dict) -> bool:
        """
        Execute trade based on analysis
        
        Args:
            analysis: Analysis results
        
        Returns:
            True if trade was executed
        """
        symbol = analysis['symbol']
        action = analysis['action']
        current_price = analysis['current_price']
        
        if action == "HOLD":
            print(f"⏸️ No trade executed for {symbol}")
            return False
        
        # Check if we can open position
        if not self.risk_manager.can_open_position():
            print(f"⚠️ Cannot open position due to risk limits")
            return False
        
        # Calculate position size and risk parameters
        stop_loss = self.risk_manager.calculate_stop_loss(current_price, action)
        take_profit = self.risk_manager.calculate_take_profit(current_price, action)
        quantity = self.risk_manager.calculate_position_size(current_price, stop_loss)
        
        if quantity == 0:
            print(f"⚠️ Position size calculated as 0, skipping trade")
            return False
        
        print(f"\n{'─'*60}")
        print(f"💼 EXECUTING TRADE")
        print(f"{'─'*60}")
        print(f"Symbol: {symbol}")
        print(f"Action: {action}")
        print(f"Quantity: {quantity}")
        print(f"Entry Price: ₹{current_price:.2f}")
        print(f"Stop Loss: ₹{stop_loss:.2f}")
        print(f"Take Profit: ₹{take_profit:.2f}")
        print(f"Position Value: ₹{quantity * current_price:,.2f}")
        print(f"{'─'*60}")
        
        # Place order
        order_response = self.dhan_client.place_order(
            symbol=symbol,
            side=action,
            quantity=quantity,
            order_type="MARKET"
        )
        
        if order_response.get('status') == 'success':
            # Add position to risk manager
            self.risk_manager.add_position(
                symbol=symbol,
                side=action,
                quantity=quantity,
                entry_price=current_price,
                stop_loss=stop_loss,
                take_profit=take_profit
            )
            
            # Place stop loss order
            sl_side = "SELL" if action == "BUY" else "BUY"
            self.dhan_client.place_sl_order(
                symbol=symbol,
                side=sl_side,
                quantity=quantity,
                trigger_price=stop_loss
            )
            
            return True
        else:
            print(f"❌ Order failed: {order_response.get('message', 'Unknown error')}")
            return False
    
    def monitor_positions(self):
        """Monitor open positions for stop loss and take profit"""
        for position in self.risk_manager.open_positions:
            symbol = position['symbol']
            
            # Get current price
            quote = self.dhan_client.get_live_quote(symbol)
            if not quote:
                continue
            
            current_price = quote.get('last_price', 0)
            if current_price == 0:
                continue
            
            # Check stop loss / take profit
            trigger = self.risk_manager.check_stop_loss_take_profit(symbol, current_price)
            
            if trigger:
                print(f"\n⚡ {trigger} triggered for {symbol} at ₹{current_price:.2f}")
                
                # Close position
                side = "SELL" if position['side'] == "BUY" else "BUY"
                self.dhan_client.place_order(
                    symbol=symbol,
                    side=side,
                    quantity=position['quantity'],
                    order_type="MARKET"
                )
                
                self.risk_manager.close_position(symbol, current_price, trigger)
    
    def run_single_scan(self):
        """Run a single scan of all symbols"""
        print(f"\n{'='*60}")
        print(f"📡 SCANNING MARKET - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        for symbol in self.symbols:
            try:
                # Analyze symbol
                analysis = self.analyze_symbol(symbol)
                
                if analysis and analysis['action'] != "HOLD":
                    # Execute trade if signal is strong enough
                    if analysis['ai_confidence'] >= config.MIN_CONFIDENCE_SCORE:
                        self.execute_trade(analysis)
                    else:
                        print(f"⚠️ Signal confidence {analysis['ai_confidence']:.2%} below minimum {config.MIN_CONFIDENCE_SCORE:.0%}")
                
                # Monitor existing positions
                self.monitor_positions()
                
                # Small delay between symbols
                time.sleep(2)
                
            except Exception as e:
                print(f"❌ Error analyzing {symbol}: {e}")
                continue
        
        # Print portfolio summary
        self.risk_manager.print_summary()
    
    def run_continuous(self, scan_interval: int = 300):
        """
        Run trading bot continuously
        
        Args:
            scan_interval: Seconds between scans (default 5 minutes)
        """
        print(f"\n🤖 Starting continuous trading bot...")
        print(f"⏰ Scan interval: {scan_interval} seconds\n")
        
        try:
            while True:
                self.run_single_scan()
                
                print(f"\n⏳ Waiting {scan_interval} seconds until next scan...")
                print(f"{'='*60}\n")
                
                time.sleep(scan_interval)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Trading bot stopped by user")
            self.risk_manager.print_summary()
        except Exception as e:
            print(f"\n\n❌ Fatal error: {e}")
            self.risk_manager.print_summary()


def analyze_custom_stock():
    """Analyze any custom stock symbol"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║         📊 CUSTOM STOCK ANALYSIS - DHAN API              ║
    ║                                                          ║
    ║        Complete Analytics with AI & Candlesticks         ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    print("\n📝 Enter Stock Symbol (e.g., RELIANCE-EQ, SBIN-EQ, TCS-EQ)")
    print("   Format: SYMBOL-EQ for NSE Equity stocks")
    symbol = input("\n🔍 Stock Symbol: ").strip().upper()
    
    if not symbol:
        print("❌ Invalid symbol")
        return
    
    # Add -EQ suffix if not present
    if not symbol.endswith("-EQ"):
        symbol = f"{symbol}-EQ"
    
    # Initialize bot with custom symbol
    bot = TradingBot(symbols=[symbol], initial_capital=100000)
    
    print("\n" + "="*60)
    print(f"📡 ANALYZING {symbol}")
    print("="*60)
    
    # Analyze the symbol
    analysis = bot.analyze_symbol(symbol)
    
    if analysis:
        print("\n" + "="*60)
        print("📈 COMPLETE ANALYSIS REPORT")
        print("="*60)
        print(f"\n🎯 Symbol: {symbol}")
        print(f"💰 Current Price: ₹{analysis['current_price']:.2f}")
        print(f"\n📊 Candlestick Patterns Detected:")
        if analysis['patterns']:
            for pattern in analysis['patterns']:
                print(f"   ✅ {pattern}")
        else:
            print("   ⚠️ No patterns detected")
        
        print(f"\n🎯 Technical Signal: {analysis['signal']}")
        print(f"   Confidence: {analysis['confidence']:.1%}")
        
        print(f"\n🤖 AI Decision: {analysis['action']}")
        print(f"   AI Confidence: {analysis['ai_confidence']:.1%}")
        
        print(f"\n📝 AI Reasoning:")
        print(f"   {analysis['reasoning']}")
        
        print(f"\n⚠️ Risk Assessment:")
        print(f"   {analysis['risk_assessment']}")
        
        print(f"\n💼 Recommended Position Size: {analysis['position_size']}")
        
        # Calculate trade parameters
        if analysis['action'] in ['BUY', 'SELL']:
            stop_loss = bot.risk_manager.calculate_stop_loss(
                analysis['current_price'], 
                analysis['action']
            )
            take_profit = bot.risk_manager.calculate_take_profit(
                analysis['current_price'],
                analysis['action']
            )
            position_size = bot.risk_manager.calculate_position_size(
                analysis['current_price'],
                stop_loss
            )
            
            print(f"\n💵 Trade Parameters:")
            print(f"   Entry Price: ₹{analysis['current_price']:.2f}")
            print(f"   Stop Loss: ₹{stop_loss:.2f}")
            print(f"   Take Profit: ₹{take_profit:.2f}")
            print(f"   Position Size: {position_size} shares")
            print(f"   Position Value: ₹{position_size * analysis['current_price']:,.2f}")
            
            # Ask if user wants to execute
            if analysis['ai_confidence'] >= config.MIN_CONFIDENCE_SCORE:
                print(f"\n✅ Signal meets confidence threshold ({config.MIN_CONFIDENCE_SCORE:.0%})")
                execute = input(f"\n🚀 Execute {analysis['action']} trade? (yes/no): ").strip().lower()
                if execute == 'yes':
                    bot.execute_trade(analysis)
                else:
                    print("⚠️ Trade cancelled by user")
            else:
                print(f"\n⚠️ Signal confidence ({analysis['ai_confidence']:.1%}) below minimum ({config.MIN_CONFIDENCE_SCORE:.0%})")
        
        print("\n" + "="*60)
    else:
        print(f"\n❌ Could not analyze {symbol}")
    
    # Show portfolio summary
    bot.risk_manager.print_summary()


def main():
    """Main entry point"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║          AI TRADING AGENT FOR INDIAN STOCK MARKET        ║
    ║                                                          ║
    ║              Powered by Ollama AI & LangChain            ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Choose mode
    print("\n📋 Select Mode:")
    print("1. Single Scan (analyze all default symbols)")
    print("2. Continuous Trading (scan every 5 minutes)")
    print("3. Custom Stock Analysis (enter any stock)")
    print("4. Demo Mode (detailed output)")
    
    choice = input("\nEnter choice (1/2/3/4): ").strip()
    
    if choice == "1":
        bot = TradingBot(symbols=config.TRADING_SYMBOLS, initial_capital=100000)
        bot.run_single_scan()
    elif choice == "2":
        bot = TradingBot(symbols=config.TRADING_SYMBOLS, initial_capital=100000)
        bot.run_continuous(scan_interval=300)  # 5 minutes
    elif choice == "3":
        analyze_custom_stock()
    elif choice == "4":
        bot = TradingBot(symbols=config.TRADING_SYMBOLS, initial_capital=100000)
        print("\n🎬 Running demo mode...")
        bot.run_single_scan()
    else:
        print("❌ Invalid choice")
        return
    
    print("\n✅ Trading bot completed")


if __name__ == "__main__":
    main()
