"""
Configuration file for AI Trading Agent
"""

# Dhan API Configuration
DHAN_CLIENT_ID = "1110322842"
DHAN_ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzcwNjk5NTMwLCJpYXQiOjE3NzA2MTMxMzAsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTEwMzIyODQyIn0.qk2ypjlfTqNYElsSGgAgxqJ2G5DJzbaye9tXWM3IUsSpEyGQj7zUDGcSQY13xjFfjyc6mBA_8CbflONaFvrLLA"

# Gemini API Configuration (Backup)
GEMINI_API_KEY = "AIzaSyBTfHVoj7iYL36uHXR4ToMkvDla8wVkdVM"
GEMINI_MODEL = "models/gemini-2.0-flash"

# Ollama Configuration (Local LLM - No API limits!)
USE_OLLAMA = True  # Set to False to use Gemini instead
OLLAMA_MODEL = "llama3.2"  # Options: llama3.2, gemma3
OLLAMA_BASE_URL = "http://localhost:11434"

# Trading Parameters
TRADING_SYMBOLS = ["SBIN-EQ", "RELIANCE-EQ", "TCS-EQ", "INFY-EQ", "HDFCBANK-EQ"]  # NSE symbols
TIMEFRAME = "5min"  # 1min, 5min, 15min, 1hour, 1day

# Risk Management Parameters
MAX_RISK_PER_TRADE = 0.02  # 2% of capital per trade
MAX_PORTFOLIO_RISK = 0.06  # 6% maximum portfolio drawdown
STOP_LOSS_PERCENTAGE = 0.015  # 1.5% stop loss
TAKE_PROFIT_PERCENTAGE = 0.03  # 3% take profit
MAX_POSITION_SIZE = 100000  # Maximum position size in INR

# Trading Settings
DRY_RUN = True  # Set to False for live trading
TRADE_QUANTITY = 1  # Number of shares per trade
MIN_CONFIDENCE_SCORE = 0.55  # Minimum AI confidence to execute trade (lowered for Ollama)
