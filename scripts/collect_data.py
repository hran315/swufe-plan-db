"""收集原始培养方案数据。

默认方案：将手动下载的 Excel/CSV 放入 data/raw/ 目录。
本脚本提供一个可选的网页获取功能。
"""

from swufe_plan_db.crawler import fetch_page
from swufe_plan_db.config import RAW_DIR


# 西南财经大学培养方案页面（示例 URL）
SWUFE_PLAN_URL = "https://jwc.swufe.edu.cn/"


def main():
    print("数据收集脚本")
    print(f"原始数据目录: {RAW_DIR}")
    print()
    print("方式一（推荐）：手动下载培养方案 Excel，放入 data/raw/ 目录")
    print("方式二：使用爬虫自动获取（需要网络连接且页面结构已知）")
    print()
    print("如需使用爬虫，请修改本脚本中的 URL 和解析逻辑。")


if __name__ == "__main__":
    main()
