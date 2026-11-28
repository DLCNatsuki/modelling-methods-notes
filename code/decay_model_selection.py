# -*- coding: utf-8 -*-
"""衰减曲线族选择：指数 / Hill / 幂律，用 AIC 比较。

对应笔记：methods/04-curve-model-selection.md

运行：
    python code/decay_model_selection.py

输出示例：
    exponential  AIC= -12.34  R2=0.981  params=[...]
    hill         AIC= -45.67  R2=0.997  params=[...]   <-- 最优
    power        AIC= -20.11  R2=0.990  params=[...]
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit


# ---------------- 候选模型 ----------------
def exponential(d, a, b, c):
    """f(d) = a * exp(-b d) + c   —— 允许非零平台 c"""
    return a * np.exp(-b * d) + c


def hill(d, A, d0, k):
    """f(d) = A / (1 + (d/d0)^k)  —— d0 是半衰距离，k 是陡度"""
    return A / (1.0 + (d / d0) ** k)


def power(d, A, b):
    """f(d) = A * d^(-b)         —— 无特征尺度"""
    return A * d ** (-b)


MODELS = {
    "exponential": (exponential, [1.0, 0.01, 0.0], ([0, 1e-6, -1], [5, 10, 1]), 3),
    "hill":        (hill,        [1.0, 50.0, 1.0], ([0, 1e-3, 0.05], [5, 1e5, 20]), 3),
    "power":       (power,       [1.0, 0.5],        ([0, 1e-3], [5, 10]), 2),
}


def aic(y: np.ndarray, yhat: np.ndarray, k: int) -> float:
    """AIC = n ln(RSS/n) + 2k；n 小时建议改用 AICc（见下）"""
    n = len(y)
    rss = float(np.sum((y - yhat) ** 2))
    return n * np.log(rss / n) + 2 * k


def aicc(y: np.ndarray, yhat: np.ndarray, k: int) -> float:
    """小样本校正版：AICc = AIC + 2k(k+1)/(n-k-1)"""
    n = len(y)
    return aic(y, yhat, k) + 2 * k * (k + 1) / max(n - k - 1, 1)


def r2(y: np.ndarray, yhat: np.ndarray) -> float:
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return 1.0 - ss_res / ss_tot


def fit_all(d: np.ndarray, y: np.ndarray) -> list[dict]:
    """对三种模型分别拟合，返回按 AIC 升序排列的结果。"""
    out = []
    for name, (fn, p0, bounds, k) in MODELS.items():
        try:
            popt, _ = curve_fit(fn, d, y, p0=p0, bounds=bounds, maxfev=40000)
            yhat = fn(d, *popt)
            out.append({
                "model": name,
                "params": popt,
                "aic": aic(y, yhat, k),
                "aicc": aicc(y, yhat, k),
                "r2": r2(y, yhat),
            })
        except RuntimeError:
            continue
    return sorted(out, key=lambda r: r["aic"])


def solve_root(fn_name: str, params: np.ndarray, tau: float,
               lo: float = 1e-2, hi: float = 1e5) -> float:
    """求 f(d) = tau 的根（用于计算有效距离）。"""
    from scipy.optimize import brentq

    fn = MODELS[fn_name][0]
    f = lambda x: fn(x, *params) - tau
    return brentq(f, lo, hi, maxiter=200)


def demo() -> None:
    rng = np.random.default_rng(42)
    # 七个距离点（4 到 256 m），真实的 Hill 曲线 + 噪声
    d = np.array([4, 8, 16, 32, 64, 128, 256], dtype=float)
    truth = hill(d, A=1.0, d0=120.0, k=1.6)
    y = np.clip(truth + rng.normal(0, 0.02, size=d.size), 0.0, 1.0)

    print(f"{'model':12}{'AIC':>10}{'AICc':>10}{'R2':>8}   参数")
    for r in fit_all(d, y):
        params = ", ".join(f"{p:.3f}" for p in r["params"])
        print(f"{r['model']:12}{r['aic']:>10.2f}{r['aicc']:>10.2f}{r['r2']:>8.3f}   [{params}]")

    best = fit_all(d, y)[0]
    d05 = solve_root(best["model"], best["params"], tau=0.5)
    print(f"\n最优模型：{best['model']}；tau=0.5 处有效距离 d* = {d05:.1f} m")
    print("提示：n=7 时优先看 AICc；参数是否有物理意义比 R2 更重要。")


if __name__ == "__main__":
    demo()
