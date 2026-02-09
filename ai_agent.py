"""
AI Agent Module using Local LLM (Ollama) or Gemini
Analyzes market data and makes trading decisions
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import pandas as pd
from typing import Dict, List
import json
import config


class AITradingAgent:
    """AI-powered trading agent using Ollama or Gemini LLM"""
    
    def __init__(self):
        """Initialize AI agent with Ollama (local) or Gemini LLM"""
        
        if config.USE_OLLAMA:
            # Use local Ollama model (no API limits!)
            try:
                from langchain_community.llms import Ollama
                self.llm = Ollama(
                    model=config.OLLAMA_MODEL,
                    base_url=config.OLLAMA_BASE_URL,
                    temperature=0.3
                )
                print(f"✅ AI Trading Agent initialized with Ollama ({config.OLLAMA_MODEL})")
            except ImportError:
                print("⚠️ langchain-community not installed, installing...")
                import subprocess
                subprocess.check_call(["pip", "install", "langchain-community"])
                from langchain_community.llms import Ollama
                self.llm = Ollama(
                    model=config.OLLAMA_MODEL,
                    base_url=config.OLLAMA_BASE_URL,
                    temperature=0.3
                )
                print(f"✅ AI Trading Agent initialized with Ollama ({config.OLLAMA_MODEL})")
        else:
            # Use Gemini API
            self.llm = ChatGoogleGenerativeAI(
                model=config.GEMINI_MODEL,
                google_api_key=config.GEMINI_API_KEY,
                temperature=0.3,
                convert_system_message_to_human=True
            )
            print("✅ AI Trading Agent initialized with Gemini LLM")
        
        self.decision_prompt = PromptTemplate(
            input_variables=[
                "symbol",
                "current_price",
                "patterns_detected",
                "technical_signal",
                "confidence",
                "volume",
                "market_context",
                "risk_parameters"
            ],
            template="""You are an expert AI trading assistant for the Indian stock market.

Analyze the following market data and provide a trading decision:

Stock Symbol: {symbol}
Current Price: ₹{current_price}

Candlestick Patterns Detected: {patterns_detected}
Technical Analysis Signal: {technical_signal}
Signal Confidence: {confidence}
Current Volume: {volume}

Market Context:
{market_context}

Risk Parameters:
{risk_parameters}

Based on this information, provide a trading decision with the following:
1. Action: BUY, SELL, or HOLD
2. Confidence Score: 0.0 to 1.0
3. Reasoning: Detailed explanation of your decision
4. Risk Assessment: Potential risks to consider
5. Position Size Recommendation: Conservative, Moderate, or Aggressive

Respond in the following JSON format:
{{
    "action": "BUY/SELL/HOLD",
    "confidence": 0.0-1.0,
    "reasoning": "detailed explanation",
    "risk_assessment": "risk analysis",
    "position_size": "Conservative/Moderate/Aggressive"
}}

Consider:
- Candlestick pattern reliability
- Volume confirmation
- Risk-reward ratio
- Market conditions
- Current portfolio exposure

Provide only the JSON response, no additional text."""
        )
        
        self.chain = LLMChain(llm=self.llm, prompt=self.decision_prompt)
    
    def analyze_and_decide(self, symbol: str, pattern_analysis: Dict, 
                          market_data: pd.DataFrame, risk_info: Dict) -> Dict:
        """
        Analyze market data and make trading decision
        
        Args:
            symbol: Trading symbol
            pattern_analysis: Results from candlestick pattern analysis
            market_data: Historical OHLCV data
            risk_info: Risk management information
        
        Returns:
            Trading decision dictionary
        """
        try:
            # Prepare market context
            market_context = self._prepare_market_context(market_data)
            
            # Prepare risk parameters
            risk_params = self._prepare_risk_parameters(risk_info)
            
            # Format patterns
            patterns_str = ", ".join(pattern_analysis['patterns']) if pattern_analysis['patterns'] else "None"
            
            # Get AI decision
            response = self.chain.run(
                symbol=symbol,
                current_price=f"{pattern_analysis['current_price']:.2f}",
                patterns_detected=patterns_str,
                technical_signal=pattern_analysis['signal'],
                confidence=f"{pattern_analysis['confidence']:.2f}",
                volume=pattern_analysis['volume'],
                market_context=market_context,
                risk_parameters=risk_params
            )
            
            # Parse JSON response
            decision = self._parse_llm_response(response)
            
            # Validate and adjust decision
            decision = self._validate_decision(decision, pattern_analysis)
            
            return decision
            
        except Exception as e:
            print(f"❌ Error in AI analysis: {e}")
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "reasoning": f"Error in analysis: {str(e)}",
                "risk_assessment": "Unable to assess risk due to error",
                "position_size": "Conservative"
            }
    
    def _prepare_market_context(self, df: pd.DataFrame) -> str:
        """Prepare market context from historical data"""
        if len(df) < 5:
            return "Insufficient data for market context"
        
        recent = df.tail(5)
        
        # Calculate simple statistics
        avg_volume = recent['volume'].mean()
        price_change = ((recent.iloc[-1]['close'] - recent.iloc[0]['close']) / recent.iloc[0]['close']) * 100
        volatility = recent['close'].std()
        
        # Trend analysis
        if len(df) >= 20:
            sma_20 = df['close'].rolling(window=20).mean().iloc[-1]
            trend = "Uptrend" if df.iloc[-1]['close'] > sma_20 else "Downtrend"
        else:
            trend = "Neutral"
        
        context = f"""
Recent Price Change: {price_change:+.2f}%
Average Volume (5 bars): {avg_volume:,.0f}
Price Volatility: {volatility:.2f}
Trend: {trend}
Recent High: ₹{recent['high'].max():.2f}
Recent Low: ₹{recent['low'].min():.2f}
"""
        return context.strip()
    
    def _prepare_risk_parameters(self, risk_info: Dict) -> str:
        """Format risk parameters for LLM"""
        return f"""
Stop Loss %: {config.STOP_LOSS_PERCENTAGE * 100:.1f}%
Take Profit %: {config.TAKE_PROFIT_PERCENTAGE * 100:.1f}%
Max Risk Per Trade: {config.MAX_RISK_PER_TRADE * 100:.1f}%
Max Portfolio Risk: {config.MAX_PORTFOLIO_RISK * 100:.1f}%
Can Open Position: {risk_info.get('can_trade', True)}
Open Positions: {risk_info.get('open_positions', 0)}
Current Capital: ₹{risk_info.get('current_capital', 0):,.2f}
"""
    
    def _parse_llm_response(self, response: str) -> Dict:
        """Parse LLM JSON response"""
        try:
            # Extract JSON from response
            response = response.strip()
            
            # Remove markdown code blocks if present
            if response.startswith("```"):
                response = response.split("```")[1]
                if response.startswith("json"):
                    response = response[4:]
            
            decision = json.loads(response)
            
            # Ensure all required fields exist
            required_fields = ["action", "confidence", "reasoning", "risk_assessment", "position_size"]
            for field in required_fields:
                if field not in decision:
                    decision[field] = "Not provided"
            
            return decision
            
        except json.JSONDecodeError:
            # Fallback parsing
            print(f"⚠️ Could not parse LLM response as JSON, using fallback")
            return {
                "action": "HOLD",
                "confidence": 0.5,
                "reasoning": response[:200],
                "risk_assessment": "Unable to parse",
                "position_size": "Conservative"
            }
    
    def _validate_decision(self, decision: Dict, pattern_analysis: Dict) -> Dict:
        """Validate and adjust AI decision"""
        # Ensure action is valid
        if decision['action'] not in ['BUY', 'SELL', 'HOLD']:
            decision['action'] = 'HOLD'
        
        # Ensure confidence is in valid range
        try:
            confidence = float(decision['confidence'])
            decision['confidence'] = max(0.0, min(1.0, confidence))
        except (ValueError, TypeError):
            decision['confidence'] = 0.5
        
        # Override if below minimum confidence
        if decision['confidence'] < config.MIN_CONFIDENCE_SCORE:
            decision['action'] = 'HOLD'
            decision['reasoning'] += f" [Overridden: Confidence {decision['confidence']:.2f} below minimum {config.MIN_CONFIDENCE_SCORE}]"
        
        # Cross-validate with technical signal
        if decision['action'] != 'HOLD':
            if pattern_analysis['signal'] == 'HOLD':
                decision['confidence'] *= 0.7  # Reduce confidence if signals disagree
        
        return decision
    
    def get_market_summary(self, symbol: str, analysis: Dict) -> str:
        """Generate human-readable market summary"""
        summary = f"""
╔══════════════════════════════════════════════════════════╗
║  AI TRADING ANALYSIS: {symbol:^35} ║
╚══════════════════════════════════════════════════════════╝

📊 Current Price: ₹{analysis.get('current_price', 0):.2f}

🔍 Detected Patterns:
   {', '.join(analysis.get('patterns', ['None']))}

🎯 Technical Signal: {analysis.get('signal', 'N/A')}
   Confidence: {analysis.get('confidence', 0):.1%}

🤖 AI Decision: {analysis.get('action', 'N/A')}
   AI Confidence: {analysis.get('ai_confidence', 0):.1%}

📝 Reasoning:
   {analysis.get('reasoning', 'N/A')}

⚠️ Risk Assessment:
   {analysis.get('risk_assessment', 'N/A')}

💼 Position Size: {analysis.get('position_size', 'N/A')}

{"═" * 62}
"""
        return summary
