"""
LINE API 發送模組
將訊息發送到指定的 LINE 群組
"""

import os
import requests
from typing import Optional
import logging

logger = logging.getLogger(__name__)

LINE_API_URL = "https://api.line.me/v2/bot/message/push"


def send_line_message(
    message: str,
    group_id: Optional[str] = None,
    access_token: Optional[str] = None
) -> bool:
    """
    發送訊息到 LINE 群組
    
    Args:
        message: 要發送的訊息內容
        group_id: LINE 群組 ID，如果為 None 則從環境變數讀取
        access_token: LINE Channel Access Token，如果為 None 則從環境變數讀取
    
    Returns:
        發送成功返回 True，失敗返回 False
    """
    if group_id is None:
        group_id = os.getenv("LINE_GROUP_ID")
    
    if access_token is None:
        access_token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    
    if not group_id:
        logger.error("LINE_GROUP_ID 未設定")
        return False
    
    if not access_token:
        logger.error("LINE_CHANNEL_ACCESS_TOKEN 未設定")
        return False
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # LINE 訊息長度限制為 5000 字元
    if len(message) > 5000:
        logger.warning(f"訊息長度超過 5000 字元，將截斷至 5000 字元")
        message = message[:5000]
    
    payload = {
        "to": group_id,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }
    
    try:
        response = requests.post(LINE_API_URL, json=payload, headers=headers)
        response.raise_for_status()
        
        logger.info("LINE 訊息發送成功")
        return True
        
    except requests.exceptions.RequestException as e:
        logger.error(f"發送 LINE 訊息時發生錯誤: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"回應內容: {e.response.text}")
        return False


def format_stock_report_message(analysis: str, report_date: str) -> str:
    """
    格式化股票報告訊息
    
    Args:
        analysis: Gemini 分析結果
        report_date: 報告日期
    
    Returns:
        格式化後的訊息
    """
    header = f"📊 股票報告 - {report_date}\n"
    header += "=" * 30 + "\n\n"
    
    message = header + analysis
    
    return message

