#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
modules/financials.py — 財報處理 API Blueprint
路由：GET /api/report/<stock_id>
"""
import traceback, sys, os
from collections import defaultdict
from flask import Blueprint, jsonify

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from company_data import get_company
from .utils import fetch
from .dcf import build_dcf_data

bp = Blueprint("financials", __name__)


def _process(sid: str) -> dict:
    """財報主處理邏輯，回傳完整報告 dict"""
    info     = get_company(sid)
    SHARES   = info["shares"]
    BASE_WACC = info["wacc"]
    BASE_TGR  = info["tgr"]

    # ── 抓取原始資料 ─────────────────────────────────────────────────────
    raw_inc = fetch("TaiwanStockFinancialStatements", sid, "2022-01-01")
    raw_bal = fetch("TaiwanStockBalanceSheet",         sid, "2022-01-01")
    raw_cf  = fetch("TaiwanStockCashFlowsStatement",   sid, "2022-01-01")
    raw_rev = fetch("TaiwanStockMonthRevenue",          sid, "2025-01-01")

    # ── 整理原始資料 ─────────────────────────────────────────────────────
    by_inc = defaultdict(dict)
    for r in raw_inc:
        by_inc[r["date"]][r["type"]] = r["value"]

    by_bal = defaultdict(dict)
    for r in raw_bal:
        if not r["type"].endswith("_per"):
            by_bal[r["date"]][r["type"]] = r["value"]

    by_cf_ytd = defaultdict(dict)
    for r in raw_cf:
        by_cf_ytd[r["date"]][r["type"]] = r["value"]

    all_yrs  = sorted(set(d[:4] for d in by_inc), reverse=True)
    fy_yrs   = all_yrs[:4]
    all_d    = sorted(by_inc.keys())
    latest   = all_d[-1] if all_d else None
    latest_yr = latest[:4] if latest else None
    ytd_date  = latest if (latest_yr and latest_yr not in fy_yrs) else None

    # ── 輔助函式 ─────────────────────────────────────────────────────────
    def fy_sum(yr, key):
        return sum((by_inc[d].get(key, 0) or 0) for d in sorted(by_inc) if d[:4] == yr)

    def fy_cf(yr, key):
        return by_cf_ytd.get(f"{yr}-12-31", {}).get(key) or 0

    def bval(yr, key):
        return by_bal.get(f"{yr}-12-31", {}).get(key) or 0

    def ytd_sum(key):
        if not ytd_date:
            return None
        yr = ytd_date[:4]
        return sum((by_inc[d].get(key, 0) or 0)
                   for d in sorted(by_inc) if d[:4] == yr and d <= ytd_date)

    # ── 損益表 ───────────────────────────────────────────────────────────
    qmap      = {3: "1Q", 6: "H1", 9: "9M", 12: "FY"}
    col_labels = [f"FY{yr}" for yr in fy_yrs]
    if ytd_date:
        m = int(ytd_date[5:7]) // 3 * 3
        col_labels.append(f"{ytd_date[:4]} {qmap.get(m, 'YTD')} 累計")

    def inc_row(key, div=1e8, dec=1):
        vals = [round((fy_sum(yr, key) or 0) / div, dec) for yr in fy_yrs]
        if ytd_date:
            v = ytd_sum(key)
            vals.append(round(v / div, dec) if v is not None else None)
        return vals

    inc_rev = inc_row("Revenue")
    inc_gp  = inc_row("GrossProfit")
    inc_oi  = inc_row("OperatingIncome")
    inc_ni  = inc_row("IncomeAfterTaxes")
    inc_eps = inc_row("EPS", div=1, dec=2)

    gm_vals, om_vals, nm_vals, eps_yoy_vals = [], [], [], []
    for yr in fy_yrs:
        r  = fy_sum(yr, "Revenue")
        gp = fy_sum(yr, "GrossProfit")
        oi = fy_sum(yr, "OperatingIncome")
        ni = fy_sum(yr, "IncomeAfterTaxes")
        gm_vals.append(round(gp / r * 100, 1) if r else None)
        om_vals.append(round(oi / r * 100, 1) if r else None)
        nm_vals.append(round(ni / r * 100, 1) if r else None)

    if ytd_date:
        r  = ytd_sum("Revenue") or 0
        gp = ytd_sum("GrossProfit") or 0
        oi = ytd_sum("OperatingIncome") or 0
        ni = ytd_sum("IncomeAfterTaxes") or 0
        gm_vals.append(round(gp / r * 100, 1) if r else None)
        om_vals.append(round(oi / r * 100, 1) if r else None)
        nm_vals.append(round(ni / r * 100, 1) if r else None)

    for i in range(len(fy_yrs)):
        prev_eps = fy_sum(fy_yrs[i + 1], "EPS") if i + 1 < len(fy_yrs) else None
        cur_eps  = fy_sum(fy_yrs[i], "EPS")
        if prev_eps and prev_eps != 0:
            eps_yoy_vals.append(round((cur_eps - prev_eps) / abs(prev_eps) * 100, 1))
        else:
            eps_yoy_vals.append(None)
    eps_yoy_vals.append(None)

    income = {
        "cols":         col_labels,
        "revenue":      inc_rev, "gross_profit": inc_gp,
        "op_income":    inc_oi,  "net_income":   inc_ni, "eps": inc_eps,
        "gross_margin": gm_vals, "op_margin":    om_vals,
        "net_margin":   nm_vals,
        "eps_yoy":      eps_yoy_vals[:len(col_labels)],
    }

    # ── 資產負債表 ───────────────────────────────────────────────────────
    bal_dates = [f"{yr}-12-31" for yr in fy_yrs]
    if ytd_date:
        bal_dates.insert(0, ytd_date)
    bal_cols = [d[:7] for d in bal_dates]

    def brow(key, dec=1):
        return [round((by_bal.get(d, {}).get(key) or 0) / 1e8, dec) for d in bal_dates]

    b_dr, b_cr, b_nav = [], [], []
    for d in bal_dates:
        ta = by_bal.get(d, {}).get("TotalAssets") or 0
        tl = by_bal.get(d, {}).get("Liabilities") or 0
        ca = by_bal.get(d, {}).get("CurrentAssets") or 0
        cl = by_bal.get(d, {}).get("CurrentLiabilities") or 0
        eq = by_bal.get(d, {}).get("Equity") or 0
        b_dr.append(round(tl / ta * 100, 1) if ta else None)
        b_cr.append(round(ca / cl, 2) if cl else None)
        b_nav.append(round(eq / 1e8 / SHARES, 2) if SHARES else None)

    balance = {
        "cols":         bal_cols,
        "total_assets": brow("TotalAssets"),
        "current_assets": brow("CurrentAssets"),
        "cash":         brow("CashAndCashEquivalents"),
        "total_liab":   brow("Liabilities"),
        "lt_debt":      brow("LongtermBorrowings"),
        "equity":       brow("Equity"),
        "debt_ratio":   b_dr, "current_ratio": b_cr, "nav": b_nav,
    }

    # ── 現金流量表 ───────────────────────────────────────────────────────
    cf_col_labels = [f"FY{yr}" for yr in fy_yrs]
    if ytd_date:
        m = int(ytd_date[5:7]) // 3 * 3
        cf_col_labels.append(f"{ytd_date[:4]} {qmap.get(m, 'YTD')} YTD")

    def cf_row(key):
        vals = [round((fy_cf(yr, key) or 0) / 1e8, 1) for yr in fy_yrs]
        if ytd_date:
            v = by_cf_ytd.get(ytd_date, {}).get(key) or 0
            vals.append(round(v / 1e8, 1))
        return vals

    cf_cfo = cf_row("CashFlowsFromOperatingActivities")
    cf_cfi = cf_row("CashProvidedByInvestingActivities")
    cf_dep = cf_row("Depreciation")
    cf_fcf = [round(cf_cfo[i] + cf_cfi[i], 1) for i in range(len(cf_col_labels))]

    cashflow = {
        "cols":   cf_col_labels,
        "op_cf":  cf_cfo, "inv_cf": cf_cfi,
        "dep_ytd": cf_dep, "fcf":   cf_fcf,
    }

    # ── FCF Bridge ──────────────────────────────────────────────────────
    latest_fy  = fy_yrs[0]
    bridge_cfo = fy_cf(latest_fy, "CashFlowsFromOperatingActivities")
    bridge_cfi = fy_cf(latest_fy, "CashProvidedByInvestingActivities")
    bridge_dep = fy_cf(latest_fy, "Depreciation")
    bridge_ni  = fy_sum(latest_fy, "IncomeAfterTaxes")
    bridge_fcf = bridge_cfo + bridge_cfi

    bridge = {
        "year":        latest_fy,
        "net_income":  round(bridge_ni  / 1e8, 1),
        "depreciation": round(bridge_dep / 1e8, 1),
        "op_cf":       round(bridge_cfo / 1e8, 1),
        "inv_cf":      round(bridge_cfi / 1e8, 1),
        "fcf":         round(bridge_fcf / 1e8, 1),
        "fcf_conv":    round(bridge_fcf / bridge_ni * 100, 0) if bridge_ni else None,
    }

    # ── DCF ─────────────────────────────────────────────────────────────
    latest_fcf  = bridge_fcf / 1e8
    bridge_ni_bn = bridge_ni / 1e8
    net_cash    = bval(latest_fy, "CashAndCashEquivalents") / 1e8

    dcf_data = build_dcf_data(
        latest_fcf, bridge_ni_bn, net_cash, SHARES, BASE_WACC, BASE_TGR
    )

    # ── 月營收 & 年度圖表 ────────────────────────────────────────────────
    monthly_all = sorted(raw_rev, key=lambda x: x["date"])
    rev_chart   = [
        {"date": m["date"][:7], "rev": round(m["revenue"] / 1e8, 1)}
        for m in monthly_all[-12:]
    ]

    annual_rev_chart = []
    for yr in reversed(fy_yrs):
        r  = fy_sum(yr, "Revenue")
        gp = fy_sum(yr, "GrossProfit")
        oi = fy_sum(yr, "OperatingIncome")
        ni = fy_sum(yr, "IncomeAfterTaxes")
        annual_rev_chart.append({
            "year":         yr,
            "revenue":      round(r  / 1e8, 1),
            "eps":          round(fy_sum(yr, "EPS"), 2),
            "gross_margin": round(gp / r * 100, 1) if r else None,
            "op_margin":    round(oi / r * 100, 1) if r else None,
            "net_margin":   round(ni / r * 100, 1) if r else None,
        })

    # ── KPI ─────────────────────────────────────────────────────────────
    latest_bal_d = sorted(by_bal.keys())[-1] if by_bal else None
    latest_rev_  = by_inc.get(all_d[-1], {}).get("Revenue")   if all_d else None
    latest_gp_   = by_inc.get(all_d[-1], {}).get("GrossProfit") if all_d else None

    kpi = {
        "latest_q":    all_d[-1][:7] if all_d else "—",
        "latest_eps":  by_inc.get(all_d[-1], {}).get("EPS") if all_d else None,
        "latest_gm":   round(latest_gp_ / latest_rev_ * 100, 1)
                       if (latest_rev_ and latest_gp_) else None,
        "fy_eps":      {yr: round(fy_sum(yr, "EPS"), 2) for yr in fy_yrs},
        "latest_bal_q": latest_bal_d[:7] if latest_bal_d else "—",
        "cash":        round(bval(fy_yrs[0], "CashAndCashEquivalents") / 1e8, 1),
        "lt_debt":     round(bval(fy_yrs[0], "LongtermBorrowings") / 1e8, 1),
        "debt_ratio":  round(
            bval(fy_yrs[0], "Liabilities") / bval(fy_yrs[0], "TotalAssets") * 100, 1
        ) if bval(fy_yrs[0], "TotalAssets") else None,
        "nav":         round(bval(fy_yrs[0], "Equity") / 1e8 / SHARES, 2) if SHARES else None,
        "fy_fcf":      round(bridge_fcf / 1e8, 1),
    }

    # ── 杜邦分析 ─────────────────────────────────────────────────────────
    dupont_rows = []
    for yr in fy_yrs:
        rev = fy_sum(yr, "Revenue")
        ni  = fy_sum(yr, "IncomeAfterTaxes")
        ta  = by_bal.get(f"{yr}-12-31", {}).get("TotalAssets") or bval(yr, "TotalAssets") * 1e8
        eq  = by_bal.get(f"{yr}-12-31", {}).get("Equity")      or bval(yr, "Equity")      * 1e8
        nm  = round(ni / rev * 100, 2) if rev else None
        at  = round(rev / ta, 3)       if ta  else None
        lev = round(ta / eq, 2)        if eq  else None
        roe = round(nm * at * lev / 100, 2) if (nm and at and lev) else None
        dupont_rows.append({
            "year": yr, "net_margin": nm,
            "asset_turnover": at, "leverage": lev, "roe": roe,
        })

    return {
        "stock_id":    sid,
        "company_name": info["name"],
        "company_en":  info["en"],
        "sector":      info.get("sector", "—"),
        "founded":     info.get("founded", "—"),
        "chairman":    info.get("chairman", "—"),
        "hq":          info.get("hq", "—"),
        "market_cap":  info.get("market_cap", "—"),
        "employees":   info.get("employees", "—"),
        "business":    info.get("business", "—"),
        "shares":      SHARES,
        # 財務資料
        "kpi":         kpi,
        "income":      income,
        "balance":     balance,
        "cashflow":    cashflow,
        "bridge":      bridge,
        "dcf":         dcf_data,
        "monthly_rev": rev_chart,
        "annual_chart": annual_rev_chart,
        "fy_years":    fy_yrs,
        "dupont":      dupont_rows,
        # 公司研究資料
        "segments":    info.get("segments",    []),
        "tam":         info.get("tam",         []),
        "competitors": info.get("competitors", []),
        "risks":       info.get("risks",       []),
        "catalysts":   info.get("catalysts",   []),
        "peers":       info.get("peers",       []),
        "bull_reasons": info.get("bull_reasons", []),
        "bear_reasons": info.get("bear_reasons", []),
        "target_price": info.get("target_price", "—"),
        "rating":       info.get("rating",       "★★★☆☆"),
        "stop_loss":    info.get("stop_loss",    "—"),
        "bull_target":  info.get("bull_target",  "—"),
        "base_target":  info.get("base_target",  "—"),
        "bear_target":  info.get("bear_target",  "—"),
    }


@bp.route("/api/report/<stock_id>")
def get_report(stock_id):
    try:
        data = _process(stock_id.strip())
        return jsonify({"status": "ok", "data": data})
    except Exception as e:
        return jsonify({
            "status":  "error",
            "message": str(e),
            "trace":   traceback.format_exc(),
        }), 400
