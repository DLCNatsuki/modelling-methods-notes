# -*- coding: utf-8 -*-
"""把 Bootstrap 一路传到"根"：目标量是曲线交点时的置信区间。

对应笔记：methods/05-bootstrap-root-uncertainty.md

关键点：
  1. 重采样单位是"重复观测"，不是"距离点"
  2. 每一步都要重拟合、重求根，而不是对点估计做正态近似
  3. 记录"没有根"的重采样次数，不要静默丢弃

运行：
    python code/bootstrap_root_ci.py
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq, curve_fit


def hill(d, A, d0, k):
    return A / (1.0 + (d / d0) ** k)


def fit_and_root(d: np.ndarray, y: np.ndarray, tau: float) -> float | None:
    """拟合 Hill 曲线，返回 f(d)=tau 的根；无根时返回 None。"""
    try:
        popt, _ = curve_fit(hill, d, y, p0=[1.0, 50.0, 1.0],
                            bounds=([0, 1e-3, 0.05], [5, 1e5, 20]), maxfev=40000)
    except RuntimeError:
        return None
    f = lambda x: hill(x, *popt) - tau
    try:
        return brentq(f, 1e-2, 1e5, maxiter=200)
    except ValueError:          # 区间端点同号：曲线没穿过阈值
        return None


def bootstrap_root(d: np.ndarray, reps: np.ndarray, tau: float,
                   n_boot: int = 300, seed: int = 42) -> dict:
    """d: (k,) 距离；reps: (k, m) 每个距离上的 m 个重复观测。"""
    rng = np.random.default_rng(seed)
    boots, failed = [], 0

    for _ in range(n_boot):
        y = np.empty(len(d))
        for i in range(len(d)):
            col = reps[i]
            y[i] = col[rng.integers(0, col.size, col.size)].mean()
        val = fit_and_root(d, y, tau)
        if val is None:
            failed += 1
        else:
            boots.append(val)

    boots = np.array(boots)
    return {
        "estimate": fit_and_root(d, reps.mean(axis=1), tau),
        "mean": float(boots.mean()),
        "ci_low": float(np.percentile(boots, 2.5)),
        "ci_high": float(np.percentile(boots, 97.5)),
        "width": float(np.percentile(boots, 97.5) - np.percentile(boots, 2.5)),
        "n_boot": n_boot,
        "n_failed": failed,
    }


def demo() -> None:
    rng = np.random.default_rng(7)
    d = np.array([4, 8, 16, 32, 64, 128, 256], dtype=float)

    # 生成三组"系列"的数据：半衰距离不同
    for name, d0 in [("series-A", 80.0), ("series-B", 140.0), ("series-C", 200.0)]:
        reps = np.empty((len(d), 300))
        for i, di in enumerate(d):
            true = hill(di, 1.0, d0, 1.6)
            reps[i] = np.clip(true + rng.normal(0, 0.03, 300), 0.0, 1.0)

        r = bootstrap_root(d, reps, tau=0.5, n_boot=300)
        print(f"{name:10} d* = {r['estimate']:7.1f} m   "
              f"95% CI [{r['ci_low']:.1f}, {r['ci_high']:.1f}]  "
              f"宽 {r['width']:.1f} m   失败 {r['n_failed']}/{r['n_boot']}")

    print("\n注意：失败次数必须报告；若失败比例高，说明阈值设定不合理。")


if __name__ == "__main__":
    demo()
