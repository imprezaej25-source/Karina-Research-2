#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
modules/utils.py — 公用工具函式
包含：FinMind API 抓取、技術指標計算
"""
from typing import Optional
import urllib.request, json, math
from collections import defaultdict


# ── FinMind API ──────────────────────────────────────────────────────────────

def fetch(dataset: str, sid: str, start: str = "2022-01-01") -> list:
    """從 FinMind API 抓取資料，回傳 list[dict]"""
    url = (
        f"https://api.finmindtrade.com/api/v4/data"
        f"?dataset={dataset}&data_id={sid}&start_date={start}"
    )
    with urllib.request.urlopen(url, timeout=25) as r:
        d = json.loads(r.read())
    if d.get("status") != 200:
        raise Exception(f"FinMind error [{dataset}/{sid}]: {d.get('msg')}")
    return d["data"]


# ── 技術指標 ─────────────────────────────────────────────────────────────────

def calc_ma(prices: list, period: int) -> Optional[float]:
    """移動平均"""
    if len(prices) < period:
        return None
    return round(sum(prices[-period:]) / period, 2)


def calc_rsi(prices: list, period: int = 14) -> Optional[float]:
    """RSI(14)"""
    if len(prices) < period + 1:
        return None
    changes = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    recent = changes[-period:]
    gains  = [c for c in recent if c > 0]
    losses = [-c for c in recent if c < 0]
    avg_gain = sum(gains)  / period if gains  else 0
    avg_loss = sum(losses) / period if losses else 0
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 2)


def calc_return(prices: list, days: int) -> Optional[float]:
    """n 日報酬率（%）"""
    if len(prices) <= days:
        return None
    old, new = prices[-days - 1], prices[-1]
    if old == 0:
        return None
    return round((new - old) / old * 100, 2)


def calc_beta(stock_returns: list, market_returns: list) -> Optional[float]:
    """Beta 係數"""
    n = min(len(stock_returns), len(market_returns))
    if n < 10:
        return None
    sr, mr = stock_returns[-n:], market_returns[-n:]
    mean_s, mean_m = sum(sr) / n, sum(mr) / n
    cov   = sum((sr[i] - mean_s) * (mr[i] - mean_m) for i in range(n)) / n
    var_m = sum((mr[i] - mean_m) ** 2 for i in range(n)) / n
    if var_m == 0:
        return None
    return round(cov / var_m, 3)


def calc_volatility(returns: list, annualize: bool = True) -> Optional[float]:
    """年化波動率（%）"""
    n = len(returns)
    if n < 5:
        return None
    mean = sum(returns) / n
    var  = sum((r - mean) ** 2 for r in returns) / n
    std  = math.sqrt(var)
    if annualize:
        std *= math.sqrt(252)
    return round(std * 100, 2)


def calc_correlation(sr: list, mr: list) -> Optional[float]:
    """與大盤相關係數"""
    n = min(len(sr), len(mr))
    if n < 10:
        return None
    sr, mr = sr[-n:], mr[-n:]
    ms, mm = sum(sr) / n, sum(mr) / n
    cov    = sum((sr[i] - ms) * (mr[i] - mm) for i in range(n)) / n
    std_s  = math.sqrt(sum((r - ms) ** 2 for r in sr) / n)
    std_m  = math.sqrt(sum((r - mm) ** 2 for r in mr) / n)
    if std_s == 0 or std_m == 0:
        return None
    return round(cov / (std_s * std_m), 3)
