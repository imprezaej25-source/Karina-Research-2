#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
modules/dcf.py — DCF 估值模型
"""


def calc_dcf(wacc: float, tgr: float, fcfs: list, net_cash: float, shares: float):
    """
    現金流折現估值（DCF）
    回傳每股內在價值（NT$），若 wacc <= tgr 則回傳 None
    """
    if wacc <= tgr:
        return None
    pv = sum(f / (1 + wacc) ** (i + 1) for i, f in enumerate(fcfs))
    tv = fcfs[-1] * (1 + tgr) / (wacc - tgr)
    ev = pv + tv / (1 + wacc) ** len(fcfs)
    return round((ev + net_cash) / shares, 0)


def build_dcf_data(latest_fcf: float, bridge_ni_bn: float,
                   net_cash: float, shares: float,
                   base_wacc: float, base_tgr: float) -> dict:
    """
    建立完整 DCF 資料結構（含敏感性矩陣）
    """
    # FCF 預測邏輯
    if latest_fcf < 0 or latest_fcf < bridge_ni_bn * 0.1:
        # 負 FCF 或極低轉換率：用淨利 × 遞增 FCF 轉換率
        fcf_conv_path = [0.20, 0.35, 0.50, 0.60, 0.70]
        fcfs_proj = [
            round(bridge_ni_bn * (1.15 ** i) * fcf_conv_path[i], 1)
            for i in range(5)
        ]
    else:
        _base = round(latest_fcf * 1.05, 0)
        fcfs_proj = [round(_base * (1.12 ** i), 0) for i in range(5)]

    WACC_R = [base_wacc - 0.02, base_wacc - 0.01, base_wacc,
              base_wacc + 0.01, base_wacc + 0.02]
    TGR_R  = [base_tgr  - 0.01, base_tgr  - 0.005, base_tgr,
              base_tgr  + 0.005, base_tgr  + 0.01]

    base_val    = calc_dcf(base_wacc, base_tgr, fcfs_proj, net_cash, shares)
    sens_matrix = [
        [calc_dcf(w, t, fcfs_proj, net_cash, shares) for t in TGR_R]
        for w in WACC_R
    ]

    return {
        "base_val":    base_val,
        "base_wacc":   round(base_wacc * 100, 1),
        "base_tgr":    round(base_tgr  * 100, 1),
        "wacc_labels": [f"{w * 100:.1f}%" for w in WACC_R],
        "tgr_labels":  [f"{t * 100:.1f}%" for t in TGR_R],
        "matrix":      sens_matrix,
        "net_cash":    round(net_cash, 1),
        "fcfs_proj":   fcfs_proj,
        "base_fcf":    round(latest_fcf, 1),
    }
