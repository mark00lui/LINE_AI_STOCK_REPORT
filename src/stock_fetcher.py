"""
股票數據獲取模組
從 Yahoo Finance API 獲取股票數據
"""

import yfinance as yf
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


def fetch_stock_data(symbol: str, name: str = None) -> Optional[Dict]:
    """
    獲取單支股票的數據
    
    Args:
        symbol: 股票代碼（例如：2330.TW）
        name: 股票名稱（可選）
    
    Returns:
        包含股票數據的字典，如果獲取失敗則返回 None
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # 獲取最近一個交易日的數據
        hist = ticker.history(period="2d")
        
        if hist.empty:
            logger.warning(f"無法獲取 {symbol} 的歷史數據")
            return None
        
        # 獲取最新一筆數據
        latest = hist.iloc[-1]
        previous = hist.iloc[-2] if len(hist) > 1 else latest
        
        # 計算漲跌幅
        change_percent = ((latest['Close'] - previous['Close']) / previous['Close'] * 100) if len(hist) > 1 else 0.0
        
        stock_data = {
            "symbol": symbol,
            "name": name or info.get("longName", symbol),
            "close": round(float(latest['Close']), 2),
            "open": round(float(latest['Open']), 2),
            "high": round(float(latest['High']), 2),
            "low": round(float(latest['Low']), 2),
            "volume": int(latest['Volume']),
            "change_percent": round(change_percent, 2),
            "market_cap": info.get("marketCap", 0),
            "currency": info.get("currency", "TWD")
        }
        
        logger.info(f"成功獲取 {symbol} ({stock_data['name']}) 的數據")
        return stock_data
        
    except Exception as e:
        logger.error(f"獲取 {symbol} 數據時發生錯誤: {str(e)}")
        return None


def fetch_multiple_stocks(symbols: list) -> list:
    """
    批量獲取多支股票的數據
    
    Args:
        symbols: 股票代碼列表，每個元素可以是字串或包含 symbol 和 name 的字典
    
    Returns:
        股票數據列表
    """
    results = []
    
    for stock_info in symbols:
        if isinstance(stock_info, dict):
            symbol = stock_info.get("symbol")
            name = stock_info.get("name")
        else:
            symbol = stock_info
            name = None
        
        if not symbol:
            continue
        
        data = fetch_stock_data(symbol, name)
        if data:
            results.append(data)
    
    return results

