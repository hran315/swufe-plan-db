"""培养方案网页爬虫（基础版）。

西南财经大学培养方案页面结构可能复杂且经常变动，
实际使用时建议手动下载 Excel/CSV 放入 data/raw/ 目录。

本模块提供了一个 `fetch_page` 辅助函数用于获取网页内容，
但默认使用手动数据方式。
"""

from __future__ import annotations

import requests
from bs4 import BeautifulSoup


def fetch_page(url: str, encoding: str = "utf-8") -> str:
    """获取网页 HTML 文本。"""
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    resp.encoding = encoding
    return resp.text


def parse_html(html: str) -> BeautifulSoup:
    """解析 HTML。"""
    return BeautifulSoup(html, "html.parser")
