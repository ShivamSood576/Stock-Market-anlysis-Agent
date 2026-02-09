# AI Trading Agent for Indian Stock Market

An intelligent trading agent that uses AI (Gemini LLM) and technical analysis to trade in the Indian stock market via the Dhan trading platform API.

## 🌟 Features

- **Candlestick Pattern Recognition**: Detects 7+ patterns including Doji, Hammer, Engulfing, Morning/Evening Star
- **AI-Powered Decisions**: Uses Google's Gemini 2.0 Flash LLM with LangChain for intelligent trading decisions
- **Risk Management**: Implements stop-loss, take-profit, position sizing, and maximum drawdown protection
- **Dhan API Integration**: Real-time market data and automated trade execution
- **Portfolio Tracking**: Comprehensive P&L tracking and performance metrics

## 📋 Detected Candlestick Patterns

1. **Doji** - Market indecision, potential reversal
2. **Hammer** - Bullish reversal signal
3. **Shooting Star** - Bearish reversal signal
4. **Bullish Engulfing** - Strong bullish signal
5. **Bearish Engulfing** - Strong bearish signal
6. **Morning Star** - Bullish reversal pattern
7. **Evening Star** - Bearish reversal pattern

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- Dhan trading account with API access
- Google Gemini API key

### Setup

1. **Clone or download this project**

```bash
cd Agents_d
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure API keys**

Edit `config.py` with your credentials:
- Dhan Client ID and Access Token
- Gemini API Key

4. **Configure trading parameters**

Adjust settings in `config.py`:
- Trading symbols
- Risk parameters (stop-loss, position sizing)
- Dry run mode (recommended for testing)

## 🚀 Usage

### Running the Bot

```bash
python main.py
```

You'll be presented with three modes:

1. **Single Scan** - Analyze all symbols once
2. **Continuous Trading** - Scan every 5 minutes
3. **Demo Mode** - Single scan with detailed output

### Dry Run Mode

⚠️ **IMPORTANT**: The bot starts in DRY RUN mode by default.

- In dry run mode, no real trades are executed
- All analysis and signals are generated normally
- Order placement is simulated
- Perfect for testing and learning

To enable live trading, set in `config.py`:
```python
DRY_RUN = False
```

## 📊 Project Structure

```
Agents_d/
├── main.py                    # Main trading bot orchestrator
├── config.py                  # Configuration and API keys
├── dhan_client.py            # Dhan API integration
├── candlestick_patterns.py   # Pattern recognition
├── risk_manager.py           # Risk management system
├── ai_agent.py               # Gemini AI agent with LangChain
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🔧 Configuration

### Trading Parameters

```python
# config.py

# Symbols to trade (NSE format)
TRADING_SYMBOLS = ["SBIN-EQ", "RELIANCE-EQ", "TCS-EQ"]

# Risk management
MAX_RISK_PER_TRADE = 0.02      # 2% of capital per trade
MAX_PORTFOLIO_RISK = 0.06       # 6% maximum drawdown
STOP_LOSS_PERCENTAGE = 0.015    # 1.5% stop loss
TAKE_PROFIT_PERCENTAGE = 0.03   # 3% take profit

# AI confidence threshold
MIN_CONFIDENCE_SCORE = 0.7      # Minimum 70% confidence to trade
```

## 🧠 How It Works

1. **Data Collection**: Fetches historical OHLCV data from Dhan API
2. **Pattern Analysis**: Detects candlestick patterns using technical analysis
3. **AI Analysis**: Gemini LLM evaluates patterns, market context, and risk
4. **Signal Generation**: Combines technical + AI signals with confidence scores
5. **Risk Check**: Validates against position limits and drawdown rules
6. **Trade Execution**: Places orders via Dhan API with stop-loss protection
7. **Monitoring**: Continuously monitors positions for SL/TP triggers

## 📈 Example Output

```
╔══════════════════════════════════════════════════════════╗
║  AI TRADING ANALYSIS: SBIN-EQ                           ║
╚══════════════════════════════════════════════════════════╝

📊 Current Price: ₹625.50

🔍 Detected Patterns:
   BULLISH_ENGULFING, HAMMER

🎯 Technical Signal: BUY
   Confidence: 75%

🤖 AI Decision: BUY
   AI Confidence: 82%

📝 Reasoning:
   Strong bullish engulfing pattern with volume confirmation.
   Price above 20-day SMA indicates uptrend. Risk-reward ratio
   favorable at current levels.

⚠️ Risk Assessment:
   Moderate risk. Consider market volatility. Stop loss at ₹616.

💼 Position Size: Moderate
```

## ⚠️ Risk Disclaimer

**IMPORTANT**: This is an educational project for learning purposes.

- **Trading involves significant financial risk**
- **Past performance does not guarantee future results**
- **Always test thoroughly in dry run mode before live trading**
- **Never invest more than you can afford to lose**
- **The creators are not responsible for any financial losses**

## 🔐 Security Notes

- Keep your API keys secure and never commit them to version control
- Use environment variables for sensitive data in production
- Regularly rotate your API tokens
- Monitor your account for unauthorized access

## 📝 Trading Best Practices

1. **Start with dry run mode** - Test thoroughly before going live
2. **Use small position sizes** - Start with minimal capital
3. **Monitor regularly** - Check positions multiple times per day
4. **Set realistic expectations** - No system wins 100% of the time
5. **Keep learning** - Continuously improve your strategy

## 🛠️ Customization

### Adding New Candlestick Patterns

Edit `candlestick_patterns.py` and add new detection methods:

```python
def _is_new_pattern(self, candle: pd.Series) -> bool:
    # Your pattern logic here
    return True/False
```

### Modifying AI Prompts

Edit `ai_agent.py` to customize the AI's decision-making process:

```python
self.decision_prompt = PromptTemplate(...)
```

### Adding New Symbols

Update `config.py`:

```python
TRADING_SYMBOLS = ["YOUR-SYMBOL-EQ", ...]
```

## 📚 Key Technologies

- **Dhan API**: Market data and trade execution
- **Google Gemini 2.0 Flash**: AI decision making
- **LangChain**: LLM orchestration framework
- **Pandas**: Data manipulation
- **NumPy**: Numerical computations

## 🤝 Support

For issues with:
- **Dhan API**: Visit [Dhan API Documentation](https://dhanhq.co/docs/)
- **Gemini API**: Visit [Google AI Studio](https://makersuite.google.com/)
- **This project**: Create an issue with detailed description

## 📄 License

This project is for educational purposes only. Use at your own risk.

## 🎯 Roadmap

Future enhancements:
- [ ] Add more technical indicators (RSI, MACD, Bollinger Bands)
- [ ] Implement backtesting functionality
- [ ] Add web dashboard for monitoring
- [ ] Support for options trading
- [ ] Multi-timeframe analysis
- [ ] News sentiment analysis integration

## 🙏 Acknowledgments

- Dhan for providing trading API access
- Google for Gemini AI
- LangChain community for the excellent framework

---

**Happy Trading! 📈🤖**

*Remember: Trade responsibly and never risk more than you can afford to lose.*
