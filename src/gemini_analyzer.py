"""
Gemini API 差異分析模組
使用 Google Gemini API 分析兩日報告的差異
"""

import os
import json
import google.generativeai as genai
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


def initialize_gemini(api_key: Optional[str] = None) -> None:
    """
    初始化 Gemini API
    
    Args:
        api_key: Gemini API Key，如果為 None 則從環境變數讀取
    """
    if api_key is None:
        api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        raise ValueError("GEMINI_API_KEY 未設定，請檢查環境變數或傳入 api_key 參數")
    
    genai.configure(api_key=api_key)
    logger.info("Gemini API 初始化成功")


def analyze_differences(
    today_report: Dict,
    previous_report: Optional[Dict] = None,
    api_key: Optional[str] = None
) -> str:
    """
    使用 Gemini API 分析兩日報告的差異
    
    Args:
        today_report: 今日報告
        previous_report: 前一日報告，如果為 None 則只分析今日報告
        api_key: Gemini API Key（可選）
    
    Returns:
        差異分析結果（文字格式）
    """
    try:
        if api_key:
            initialize_gemini(api_key)
        else:
            initialize_gemini()
        
        model = genai.GenerativeModel('gemini-pro')
        
        # 構建提示詞
        if previous_report is None:
            # 首次執行，只有今日報告
            prompt = f"""請分析以下股票報告，總結重點資訊：

今日報告（{today_report.get('date', 'N/A')}）：
{json.dumps(today_report, ensure_ascii=False, indent=2)}

請用繁體中文總結：
1. 各股票的關鍵數據（價格、漲跌幅、成交量）
2. 整體市場表現
3. 值得關注的重點

請保持簡潔明瞭，適合在 LINE 訊息中閱讀。"""
        else:
            # 比較兩日報告
            prompt = f"""請比較以下兩日的股票報告，分析差異和變化：

前一日報告（{previous_report.get('date', 'N/A')}）：
{json.dumps(previous_report, ensure_ascii=False, indent=2)}

今日報告（{today_report.get('date', 'N/A')}）：
{json.dumps(today_report, ensure_ascii=False, indent=2)}

請用繁體中文分析：
1. 各股票的價格變化（漲跌幅、成交量變化）
2. 異常波動的股票（如有）
3. 整體趨勢變化
4. 值得關注的重點和建議

請保持簡潔明瞭，適合在 LINE 訊息中閱讀。重點突出差異化的部分。"""
        
        # 調用 Gemini API
        logger.info("正在調用 Gemini API 進行分析...")
        response = model.generate_content(prompt)
        
        analysis = response.text
        logger.info("Gemini API 分析完成")
        
        return analysis
        
    except Exception as e:
        error_msg = f"Gemini API 分析時發生錯誤: {str(e)}"
        logger.error(error_msg)
        # 返回一個基本的錯誤訊息
        if previous_report is None:
            return f"⚠️ 首次執行報告生成成功，但 AI 分析時發生錯誤。\n\n今日報告日期：{today_report.get('date', 'N/A')}\n包含 {len(today_report.get('stocks', []))} 支股票。"
        else:
            return f"⚠️ 報告比較時發生錯誤，無法生成差異分析。\n\n請檢查 API 設定或稍後再試。"
