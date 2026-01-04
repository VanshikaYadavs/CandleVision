"""
Backtesting Engine for Strategy Simulation
Simulates trading strategies and calculates performance metrics
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
from enum import Enum


class OrderType(Enum):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"


@dataclass
class Order:
    """Represents a trading order"""
    timestamp: datetime
    symbol: str
    order_type: OrderType
    quantity: float
    price: float
    order_id: str
    status: OrderStatus = OrderStatus.PENDING


@dataclass
class Position:
    """Represents a trading position"""
    symbol: str
    quantity: float
    avg_price: float
    current_price: float
    unrealized_pnl: float
    realized_pnl: float


@dataclass
class Trade:
    """Represents a completed trade"""
    entry_time: datetime
    exit_time: datetime
    symbol: str
    side: str  # "long" or "short"
    entry_price: float
    exit_price: float
    quantity: float
    pnl: float
    commission: float
    duration: timedelta


class Portfolio:
    """Portfolio management for backtesting"""
    
    def __init__(self, initial_capital: float, commission_rate: float = 0.001):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.commission_rate = commission_rate
        self.positions: Dict[str, Position] = {}
        self.orders: List[Order] = []
        self.trades: List[Trade] = []
        self.equity_curve: List[Dict] = []
        
    def place_order(self, timestamp: datetime, symbol: str, order_type: OrderType, 
                   quantity: float, price: float) -> str:
        """Place a trading order"""
        order_id = f"{symbol}_{timestamp.isoformat()}_{order_type.value}"
        
        order = Order(
            timestamp=timestamp,
            symbol=symbol,
            order_type=order_type,
            quantity=quantity,
            price=price,
            order_id=order_id
        )
        
        self.orders.append(order)
        return order_id
    
    def execute_order(self, order: Order, current_price: float) -> bool:
        """Execute a pending order"""
        if order.status != OrderStatus.PENDING:
            return False
        
        total_cost = order.quantity * current_price
        commission = total_cost * self.commission_rate
        
        if order.order_type == OrderType.BUY:
            if self.cash >= total_cost + commission:
                self.cash -= (total_cost + commission)
                self._add_position(order.symbol, order.quantity, current_price)
                order.status = OrderStatus.FILLED
                return True
        else:  # SELL
            if self._has_position(order.symbol, order.quantity):
                self.cash += (total_cost - commission)
                self._reduce_position(order.symbol, order.quantity, current_price, commission)
                order.status = OrderStatus.FILLED
                return True
        
        return False
    
    def _add_position(self, symbol: str, quantity: float, price: float):
        """Add to or create a position"""
        if symbol in self.positions:
            pos = self.positions[symbol]
            total_quantity = pos.quantity + quantity
            avg_price = ((pos.quantity * pos.avg_price) + (quantity * price)) / total_quantity
            pos.quantity = total_quantity
            pos.avg_price = avg_price
        else:
            self.positions[symbol] = Position(
                symbol=symbol,
                quantity=quantity,
                avg_price=price,
                current_price=price,
                unrealized_pnl=0.0,
                realized_pnl=0.0
            )
    
    def _reduce_position(self, symbol: str, quantity: float, price: float, commission: float):
        """Reduce or close a position"""
        if symbol not in self.positions:
            return
        
        pos = self.positions[symbol]
        if pos.quantity <= quantity:
            # Close entire position
            pnl = (price - pos.avg_price) * pos.quantity - commission
            pos.realized_pnl += pnl
            del self.positions[symbol]
        else:
            # Partial close
            pnl = (price - pos.avg_price) * quantity - commission
            pos.realized_pnl += pnl
            pos.quantity -= quantity
    
    def _has_position(self, symbol: str, quantity: float) -> bool:
        """Check if we have enough position to sell"""
        if symbol not in self.positions:
            return False
        return self.positions[symbol].quantity >= quantity
    
    def update_positions(self, current_prices: Dict[str, float]):
        """Update position values with current market prices"""
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                position.current_price = current_prices[symbol]
                position.unrealized_pnl = (current_prices[symbol] - position.avg_price) * position.quantity
    
    def get_total_value(self, current_prices: Dict[str, float]) -> float:
        """Get total portfolio value"""
        self.update_positions(current_prices)
        position_value = sum(pos.quantity * pos.current_price for pos in self.positions.values())
        return self.cash + position_value
    
    def record_equity(self, timestamp: datetime, current_prices: Dict[str, float]):
        """Record equity curve data point"""
        total_value = self.get_total_value(current_prices)
        self.equity_curve.append({
            "timestamp": timestamp,
            "total_value": total_value,
            "cash": self.cash,
            "positions_value": total_value - self.cash
        })


class BacktestingEngine:
    """Main backtesting engine"""
    
    def __init__(self):
        self.portfolio = None
        self.strategy = None
        self.results = None
    
    def run_backtest(self, data: pd.DataFrame, strategy_config: Dict[str, Any], 
                    initial_capital: float = 10000.0, commission: float = 0.001) -> Dict:
        """
        Run a backtest simulation
        
        Args:
            data: OHLCV DataFrame with datetime index
            strategy_config: Strategy configuration parameters
            initial_capital: Starting capital
            commission: Commission rate per trade
            
        Returns:
            Dictionary with backtest results and metrics
        """
        # Initialize portfolio
        self.portfolio = Portfolio(initial_capital, commission)
        
        # Initialize strategy
        strategy_type = strategy_config.get("type", "simple_ma_crossover")
        self.strategy = self._create_strategy(strategy_type, strategy_config)
        
        # Ensure data is sorted by datetime
        data = data.sort_index()
        
        # Run simulation
        for i, (timestamp, row) in enumerate(data.iterrows()):
            current_prices = {data.columns[0].split('_')[0]: row['close']}  # Assuming single symbol
            
            # Update portfolio with current prices
            self.portfolio.update_positions(current_prices)
            
            # Record equity
            self.portfolio.record_equity(timestamp, current_prices)
            
            # Generate trading signals
            signals = self.strategy.generate_signals(data.iloc[:i+1], timestamp)
            
            # Execute signals
            for signal in signals:
                if signal["action"] == "buy":
                    order_id = self.portfolio.place_order(
                        timestamp, signal["symbol"], OrderType.BUY,
                        signal["quantity"], row['close']
                    )
                elif signal["action"] == "sell":
                    order_id = self.portfolio.place_order(
                        timestamp, signal["symbol"], OrderType.SELL,
                        signal["quantity"], row['close']
                    )
            
            # Execute pending orders
            for order in self.portfolio.orders:
                if order.status == OrderStatus.PENDING:
                    self.portfolio.execute_order(order, row['close'])
        
        # Calculate final results
        self.results = self._calculate_metrics()
        return self.results
    
    def _create_strategy(self, strategy_type: str, config: Dict[str, Any]):
        """Create strategy instance based on type"""
        if strategy_type == "simple_ma_crossover":
            return SimpleMovingAverageCrossover(config)
        elif strategy_type == "rsi_mean_reversion":
            return RSIMeanReversion(config)
        elif strategy_type == "pattern_based":
            return PatternBasedStrategy(config)
        else:
            return SimpleMovingAverageCrossover(config)
    
    def _calculate_metrics(self) -> Dict:
        """Calculate comprehensive backtest metrics"""
        if not self.portfolio.equity_curve:
            return {"error": "No data in equity curve"}
        
        equity_df = pd.DataFrame(self.portfolio.equity_curve)
        equity_df.set_index('timestamp', inplace=True)
        
        # Basic metrics
        initial_value = equity_df['total_value'].iloc[0]
        final_value = equity_df['total_value'].iloc[-1]
        total_return = (final_value - initial_value) / initial_value
        
        # Returns calculation
        equity_df['returns'] = equity_df['total_value'].pct_change()
        daily_returns = equity_df['returns'].dropna()
        
        # Risk metrics
        volatility = daily_returns.std() * np.sqrt(252)  # Annualized
        sharpe_ratio = (daily_returns.mean() * 252) / (daily_returns.std() * np.sqrt(252)) if daily_returns.std() > 0 else 0
        
        # Drawdown calculation
        rolling_max = equity_df['total_value'].expanding().max()
        drawdown = (equity_df['total_value'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Trade analysis
        trades_analysis = self._analyze_trades()
        
        return {
            "initial_capital": initial_value,
            "final_value": final_value,
            "total_return": total_return,
            "total_return_pct": total_return * 100,
            "volatility": volatility,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": abs(max_drawdown),
            "max_drawdown_pct": abs(max_drawdown) * 100,
            **trades_analysis,
            "equity_curve": equity_df.to_dict('records')
        }
    
    def _analyze_trades(self) -> Dict:
        """Analyze completed trades"""
        if not self.portfolio.trades:
            return {
                "num_trades": 0,
                "win_rate": 0.0,
                "profit_factor": 0.0,
                "avg_trade_duration": 0.0,
                "avg_win": 0.0,
                "avg_loss": 0.0
            }
        
        trades = self.portfolio.trades
        profitable_trades = [t for t in trades if t.pnl > 0]
        losing_trades = [t for t in trades if t.pnl <= 0]
        
        win_rate = len(profitable_trades) / len(trades) if trades else 0
        
        total_profit = sum(t.pnl for t in profitable_trades)
        total_loss = abs(sum(t.pnl for t in losing_trades))
        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
        
        avg_duration = np.mean([t.duration.total_seconds() / 3600 for t in trades])  # hours
        
        avg_win = np.mean([t.pnl for t in profitable_trades]) if profitable_trades else 0
        avg_loss = np.mean([t.pnl for t in losing_trades]) if losing_trades else 0
        
        return {
            "num_trades": len(trades),
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "avg_trade_duration": avg_duration,
            "avg_win": avg_win,
            "avg_loss": avg_loss,
            "total_profit": total_profit,
            "total_loss": total_loss
        }


class TradingStrategy:
    """Base class for trading strategies"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
    
    def generate_signals(self, data: pd.DataFrame, timestamp: datetime) -> List[Dict]:
        """Generate trading signals - to be implemented by subclasses"""
        raise NotImplementedError


class SimpleMovingAverageCrossover(TradingStrategy):
    """Simple moving average crossover strategy"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.short_window = config.get("short_window", 10)
        self.long_window = config.get("long_window", 30)
        self.position_size = config.get("position_size", 1000)  # Dollar amount
        self.last_signal = None
    
    def generate_signals(self, data: pd.DataFrame, timestamp: datetime) -> List[Dict]:
        """Generate MA crossover signals"""
        if len(data) < self.long_window:
            return []
        
        # Calculate moving averages
        short_ma = data['close'].rolling(window=self.short_window).mean()
        long_ma = data['close'].rolling(window=self.long_window).mean()
        
        if len(short_ma) < 2 or len(long_ma) < 2:
            return []
        
        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2]
        prev_long = long_ma.iloc[-2]
        
        signals = []
        symbol = "SYMBOL"  # Would be extracted from data in real implementation
        
        # Bullish crossover
        if prev_short <= prev_long and current_short > current_long and self.last_signal != "buy":
            quantity = self.position_size / data['close'].iloc[-1]
            signals.append({
                "action": "buy",
                "symbol": symbol,
                "quantity": quantity,
                "reason": "MA bullish crossover"
            })
            self.last_signal = "buy"
        
        # Bearish crossover
        elif prev_short >= prev_long and current_short < current_long and self.last_signal != "sell":
            quantity = self.position_size / data['close'].iloc[-1]
            signals.append({
                "action": "sell",
                "symbol": symbol,
                "quantity": quantity,
                "reason": "MA bearish crossover"
            })
            self.last_signal = "sell"
        
        return signals


class RSIMeanReversion(TradingStrategy):
    """RSI-based mean reversion strategy"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.rsi_period = config.get("rsi_period", 14)
        self.oversold_threshold = config.get("oversold_threshold", 30)
        self.overbought_threshold = config.get("overbought_threshold", 70)
        self.position_size = config.get("position_size", 1000)
        self.last_signal = None
    
    def generate_signals(self, data: pd.DataFrame, timestamp: datetime) -> List[Dict]:
        """Generate RSI mean reversion signals"""
        if len(data) < self.rsi_period + 1:
            return []
        
        # Calculate RSI
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        if len(rsi) < 2:
            return []
        
        current_rsi = rsi.iloc[-1]
        signals = []
        symbol = "SYMBOL"
        
        # Oversold condition (buy signal)
        if current_rsi < self.oversold_threshold and self.last_signal != "buy":
            quantity = self.position_size / data['close'].iloc[-1]
            signals.append({
                "action": "buy",
                "symbol": symbol,
                "quantity": quantity,
                "reason": f"RSI oversold: {current_rsi:.2f}"
            })
            self.last_signal = "buy"
        
        # Overbought condition (sell signal)
        elif current_rsi > self.overbought_threshold and self.last_signal != "sell":
            quantity = self.position_size / data['close'].iloc[-1]
            signals.append({
                "action": "sell",
                "symbol": symbol,
                "quantity": quantity,
                "reason": f"RSI overbought: {current_rsi:.2f}"
            })
            self.last_signal = "sell"
        
        return signals


class PatternBasedStrategy(TradingStrategy):
    """Strategy based on AI-detected patterns"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.confidence_threshold = config.get("confidence_threshold", 0.7)
        self.position_size = config.get("position_size", 1000)
        self.pattern_engine = None  # Would be injected in real implementation
    
    def generate_signals(self, data: pd.DataFrame, timestamp: datetime) -> List[Dict]:
        """Generate signals based on detected patterns"""
        # This would integrate with the AI pattern recognition engine
        # For now, return empty signals as this requires the AI models
        return []