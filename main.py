"""
LINE 股票報告機器人主程式
每日執行：獲取股票數據、生成報告、分析差異、發送到 LINE 群組
"""

import os
import sys
import logging
from datetime import datetime
from dotenv import load_dotenv

from src.report_generator import (
    generate_daily_report,
    save_report,
    load_report,
    get_previous_report_date
)
from src.gemini_analyzer import analyze_differences
from src.line_sender import send_line_message, format_stock_report_message

# 載入環境變數
load_dotenv()

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """主執行函數"""
    try:
        logger.info("=" * 50)
        logger.info("開始執行 LINE 股票報告機器人")
        logger.info("=" * 50)
        
        # 1. 生成當日報告
        today = datetime.now().strftime("%Y-%m-%d")
        logger.info(f"生成 {today} 的股票報告...")
        
        today_report = generate_daily_report(date=today)
        
        if not today_report.get("stocks"):
            logger.error("無法獲取股票數據，程式結束")
            return
        
        # 2. 保存當日報告
        save_report(today_report)
        logger.info("當日報告已保存")
        
        # 3. 讀取前一日報告（如果存在）
        previous_date = get_previous_report_date(today)
        previous_report = None
        
        if previous_date:
            previous_report = load_report(previous_date)
            if previous_report:
                logger.info(f"已讀取前一日報告 ({previous_date})")
            else:
                logger.info(f"前一日報告 ({previous_date}) 不存在，將進行首次分析")
        
        # 4. 使用 Gemini 分析差異
        logger.info("開始使用 Gemini API 分析...")
        analysis = analyze_differences(today_report, previous_report)
        
        if not analysis:
            logger.error("Gemini 分析失敗，無法發送訊息")
            return
        
        logger.info("Gemini 分析完成")
        
        # 5. 格式化並發送到 LINE 群組
        message = format_stock_report_message(analysis, today)
        
        logger.info("準備發送訊息到 LINE 群組...")
        success = send_line_message(message)
        
        if success:
            logger.info("=" * 50)
            logger.info("✅ 執行成功！訊息已發送到 LINE 群組")
            logger.info("=" * 50)
        else:
            logger.error("❌ 發送 LINE 訊息失敗")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"執行過程中發生未預期的錯誤: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

