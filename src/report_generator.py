"""
報告生成模組
生成每日股票報告並保存為 JSON 文件
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging
from .stock_fetcher import fetch_multiple_stocks

logger = logging.getLogger(__name__)


def load_stock_config(config_path: str = "config/stocks.json") -> List[Dict]:
    """
    從配置文件讀取股票清單
    
    Args:
        config_path: 配置文件路徑
    
    Returns:
        股票清單列表
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return config.get("stocks", [])
    except FileNotFoundError:
        logger.error(f"配置文件 {config_path} 不存在")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"配置文件格式錯誤: {str(e)}")
        return []


def generate_daily_report(date: Optional[str] = None, config_path: str = "config/stocks.json") -> Dict:
    """
    生成每日股票報告
    
    Args:
        date: 報告日期（格式：YYYY-MM-DD），如果為 None 則使用今天
        config_path: 股票配置文件路徑
    
    Returns:
        包含報告數據的字典
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    logger.info(f"開始生成 {date} 的股票報告")
    
    # 讀取股票配置
    stocks_config = load_stock_config(config_path)
    if not stocks_config:
        logger.warning("股票配置為空，無法生成報告")
        return {"date": date, "stocks": []}
    
    # 獲取股票數據
    stocks_data = fetch_multiple_stocks(stocks_config)
    
    report = {
        "date": date,
        "stocks": stocks_data,
        "generated_at": datetime.now().isoformat()
    }
    
    logger.info(f"成功生成報告，包含 {len(stocks_data)} 支股票")
    return report


def save_report(report: Dict, reports_dir: str = "data/reports") -> str:
    """
    將報告保存為 JSON 文件
    
    Args:
        report: 報告數據字典
        reports_dir: 報告存儲目錄
    
    Returns:
        保存的文件路徑
    """
    # 確保目錄存在
    os.makedirs(reports_dir, exist_ok=True)
    
    # 使用日期作為文件名
    date = report.get("date", datetime.now().strftime("%Y-%m-%d"))
    filename = f"{date}.json"
    filepath = os.path.join(reports_dir, filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"報告已保存至 {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"保存報告時發生錯誤: {str(e)}")
        raise


def load_report(date: str, reports_dir: str = "data/reports") -> Optional[Dict]:
    """
    讀取指定日期的報告
    
    Args:
        date: 報告日期（格式：YYYY-MM-DD）
        reports_dir: 報告存儲目錄
    
    Returns:
        報告數據字典，如果文件不存在則返回 None
    """
    filename = f"{date}.json"
    filepath = os.path.join(reports_dir, filename)
    
    try:
        if not os.path.exists(filepath):
            logger.warning(f"報告文件 {filepath} 不存在")
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            report = json.load(f)
        
        logger.info(f"成功讀取報告 {filepath}")
        return report
    except json.JSONDecodeError as e:
        logger.error(f"讀取報告時發生 JSON 解析錯誤: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"讀取報告時發生錯誤: {str(e)}")
        return None


def get_previous_report_date(current_date: str) -> Optional[str]:
    """
    獲取前一個交易日的日期
    
    Args:
        current_date: 當前日期（格式：YYYY-MM-DD）
    
    Returns:
        前一個交易日的日期，如果無法計算則返回 None
    """
    try:
        from datetime import datetime, timedelta
        
        current = datetime.strptime(current_date, "%Y-%m-%d")
        previous = current - timedelta(days=1)
        
        # 簡單處理：如果是週一，則前一個交易日是上週五
        while previous.weekday() >= 5:  # 5=Saturday, 6=Sunday
            previous -= timedelta(days=1)
        
        return previous.strftime("%Y-%m-%d")
    except Exception as e:
        logger.error(f"計算前一個交易日時發生錯誤: {str(e)}")
        return None

