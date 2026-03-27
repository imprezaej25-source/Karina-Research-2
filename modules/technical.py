#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
modules/technical.py — 技術分析 API Blueprint
路由：GET /api/technical/<stock_id>
"""
import traceback
from collections import defaultdict
from flask import Blueprint, jsonify
from .utils import (
    fetch, calc_ma, calc_rsi, calc_return,
    calc_beta, calc_volatility, calc_correlation,
)

bp = Blueprint("technical", __name__)

START_PRICE = "2024-06-01"   # 約一年股價資料
START_INST  = "2025-03-01"   # 法人 / 融資資料


def _calc_smart_score(inst_recent: list, margin_recent: list) -> tuple[int, list]:
    """聰明錢評分（-100 ~ +100）"""
    score = 0
    details = []
    TYPICAL = 3_000_000

    if inst_recent:
        fn_today = inst_recent[-1]["foreign_net"]
        fn_5d    = sum(d["foreign_net"] for d in inst_recent[-5:])
        tr_5d    = sum(d["trust_net"]   for d in inst_recent[-5:])

        s1 = min(40, max(-40, round(fn_today / TYPICAL * 40)))
        s2 = min(20, max(-20, round(fn_5d / (TYPICAL * 5) * 20)))
        s3 = min(20, max(-20, round(tr_5d / 500_000 * 20)))

        score += s1 + s2 + s3
        details += [
            {"label": f"外資今日 {fn_today:+,}", "score": s1},
            {"label": f"外資5日 {fn_5d:+,}",     "score": s2},
            {"label": f"投信5日 {tr_5d:+,}",     "score": s3},
        ]

    if len(margin_recent) >= 2:
        bal_now  = margin_recent[-1]["margin_balance"]
        bal_prev = margin_recent[-2]["margin_balance"]
        if bal_prev > 0:
            chg_pct = (bal_now - bal_prev) / bal_prev * 100
            s4 = min(20, max(-20, round(-chg_pct * 2)))
            score += s4
            details.append({"label": f"融資餘額變化 {chg_pct:+.1f}%", "score": s4})

    return max(-100, min(100, score)), details


def _ma_signal(price, ma) -> str:
    if price is None or ma is None:
        return "—"
    return "✅ 站上" if price > ma else "⚠️ 跌破"


@bp.route("/api/technical/<stock_id>")
def get_technical(stock_id):
    """技術分析 API — 非同步載入，不阻塞主報告"""
    try:
        sid = stock_id.strip()

        # ── 股價 & 大盤 ──────────────────────────────────────────────────
        price_data  = fetch("TaiwanStockPrice", sid,    START_PRICE)
        market_data = fetch("TaiwanStockPrice", "TAIEX", START_PRICE)

        price_sorted  = sorted(price_data,  key=lambda x: x["date"])
        market_sorted = sorted(market_data, key=lambda x: x["date"])

        close_prices   = [float(d["close"]) for d in price_sorted  if d.get("close")]
        market_closes  = [float(d["close"]) for d in market_sorted if d.get("close")]

        stock_returns  = [
            (close_prices[i]  - close_prices[i - 1])  / close_prices[i - 1]
            for i in range(1, len(close_prices))
        ] if len(close_prices) > 1 else []

        market_returns = [
            (market_closes[i] - market_closes[i - 1]) / market_closes[i - 1]
            for i in range(1, len(market_closes))
        ] if len(market_closes) > 1 else []

        # ── 技術指標 ─────────────────────────────────────────────────────
        current_price = close_prices[-1] if close_prices else None

        ma5   = calc_ma(close_prices, 5)
        ma20  = calc_ma(close_prices, 20)
        ma60  = calc_ma(close_prices, 60)
        ma120 = calc_ma(close_prices, 120)
        ma240 = calc_ma(close_prices, 240)

        rsi         = calc_rsi(close_prices)
        beta        = calc_beta(stock_returns, market_returns)
        volatility  = calc_volatility(stock_returns)
        correlation = calc_correlation(stock_returns, market_returns)

        ret_1w  = calc_return(close_prices, 5)
        ret_1m  = calc_return(close_prices, 21)
        ret_3m  = calc_return(close_prices, 63)
        ret_12m = calc_return(close_prices, 252)

        # 近 30 天收盤價（供圖表）
        recent_prices = [
            {
                "date":   d["date"],
                "close":  float(d["close"]),
                "volume": d.get("Trading_Volume", 0),
            }
            for d in price_sorted[-30:] if d.get("close")
        ]

        # ── 三大法人 ─────────────────────────────────────────────────────
        inst_raw = []
        try:
            inst_raw = fetch("TaiwanStockInstitutionalInvestorsBuySell", sid, START_INST)
        except Exception:
            pass

        inst_by_date = defaultdict(lambda: {"foreign": 0, "trust": 0, "dealer": 0})
        for r in inst_raw:
            dt   = r["date"]
            name = r.get("name", "")
            net  = (r.get("buy", 0) or 0) - (r.get("sell", 0) or 0)
            if name in ("Foreign_Investor", "Foreign_Dealer_Self"):
                inst_by_date[dt]["foreign"] += net
            elif name == "Investment_Trust":
                inst_by_date[dt]["trust"] += net
            elif name in ("Dealer_self", "Dealer_Hedging"):
                inst_by_date[dt]["dealer"] += net

        inst_dates  = sorted(inst_by_date.keys())[-10:]
        inst_recent = [
            {
                "date":        dt,
                "foreign_net": inst_by_date[dt]["foreign"],
                "trust_net":   inst_by_date[dt]["trust"],
                "dealer_net":  inst_by_date[dt]["dealer"],
                "total_net":   sum(inst_by_date[dt].values()),
            }
            for dt in inst_dates
        ]

        inst_summary = {
            "foreign_today": inst_recent[-1]["foreign_net"] if inst_recent else 0,
            "trust_today":   inst_recent[-1]["trust_net"]   if inst_recent else 0,
            "dealer_today":  inst_recent[-1]["dealer_net"]  if inst_recent else 0,
            "foreign_5d":    sum(d["foreign_net"] for d in inst_recent[-5:]),
            "trust_5d":      sum(d["trust_net"]   for d in inst_recent[-5:]),
            "dealer_5d":     sum(d["dealer_net"]  for d in inst_recent[-5:]),
        }

        # ── 融資融券 ─────────────────────────────────────────────────────
        margin_data = []
        try:
            margin_data = fetch("TaiwanStockMarginPurchaseShortSale", sid, START_INST)
        except Exception:
            pass

        margin_sorted = sorted(margin_data, key=lambda x: x["date"])
        margin_recent = [
            {
                "date":           d["date"],
                "margin_balance": d.get("MarginPurchaseTodayBalance", 0),
                "short_balance":  d.get("ShortSaleTodayBalance", 0),
                "margin_buy":     d.get("MarginPurchaseBuy", 0),
                "margin_sell":    d.get("MarginPurchaseSell", 0),
                "short_buy":      d.get("ShortSaleBuy", 0),
                "short_sell":     d.get("ShortSaleSell", 0),
            }
            for d in margin_sorted[-10:]
        ]

        smart_score, smart_details = _calc_smart_score(inst_recent, margin_recent)

        return jsonify({
            "status": "ok",
            "data": {
                "stock_id":     sid,
                "current_price": current_price,
                "ma": {
                    "ma5":      ma5,   "ma20":  ma20,  "ma60":   ma60,
                    "ma120":    ma120, "ma240": ma240,
                    "signal5":   _ma_signal(current_price, ma5),
                    "signal20":  _ma_signal(current_price, ma20),
                    "signal60":  _ma_signal(current_price, ma60),
                    "signal120": _ma_signal(current_price, ma120),
                    "signal240": _ma_signal(current_price, ma240),
                },
                "rsi":         rsi,
                "rsi_signal":  ("超買" if (rsi or 0) > 70 else "超賣" if (rsi or 0) < 30 else "中性"),
                "returns":     {"1w": ret_1w, "1m": ret_1m, "3m": ret_3m, "12m": ret_12m},
                "beta":        beta,
                "volatility":  volatility,
                "correlation": correlation,
                "inst_summary": inst_summary,
                "inst_recent":  inst_recent,
                "margin_recent": margin_recent,
                "smart_score":   smart_score,
                "smart_details": smart_details,
                "recent_prices": recent_prices,
            },
        })

    except Exception as e:
        return jsonify({
            "status":  "error",
            "message": str(e),
            "trace":   traceback.format_exc(),
        }), 400
