# -*- coding: utf-8 -*-
"""熵权法：客观赋权 + 多指标融合。

对应笔记：methods/06-entropy-weighting.md

要求：输入矩阵已统一为"正向指标"（越大越好），否则先做方向变换。
运行：
    python code/entropy_weights.py
"""

from __future__ import annotations

import numpy as np


def entropy_weights(X: np.ndarray, shift: bool = True) -> np.ndarray:
    """返回各指标的熵权。

    X: (n_samples, n_indicators)，每列一个指标，已统一为正向。
    shift: 是否平移使最小值为 0（避免 ln 0，也会改变相对比例，需在文中说明）。
    """
    X = np.asarray(X, dtype=float)
    if shift:
        X = X - X.min(axis=0) + 1e-12
    else:
        eps = 1e-12
        X = np.where(X <= 0, eps, X)

    P = X / X.sum(axis=0, keepdims=True)
    n = X.shape[0]
    e = -(P * np.log(P)).sum(axis=0) / np.log(n)     # 信息熵
    d = 1.0 - e                                       # 差异系数
    return d / d.sum()


def fused_score(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    """加权融合（行和为 1 的归一化分数）。"""
    Xn = X / X.max(axis=0)
    return Xn @ w


def demo() -> None:
    # 三个指标在三个"距离档"上的典型值（示意）
    # 关键：第三个指标随距离下降最快 → 行间分布最不均匀 → 熵权最高
    metrics = ["metric-1", "metric-2", "metric-3"]

    for group, X in {
        "group-A":   np.array([[0.83, 0.71, 0.38],
                               [0.72, 0.60, 0.12],
                               [0.63, 0.52, 0.05]]),
        "group-B":   np.array([[0.86, 0.78, 0.55],
                               [0.78, 0.70, 0.40],
                               [0.71, 0.63, 0.28]]),
        "group-C":   np.array([[0.88, 0.82, 0.66],
                               [0.82, 0.76, 0.57],
                               [0.76, 0.70, 0.48]]),
    }.items():
        w = entropy_weights(X)
        print(f"{group:10} 权重 " + "  ".join(f"{m}={wi:.2f}" for m, wi in zip(metrics, w)))

    print("\n解读：权重越均匀，说明该组里各指标区分度越接近；")
    print("      权重集中，说明某个指标在该组里承担了主要区分作用。")
    print("      注意：熵权衡量的是'行间分布的离散程度'，不是因果重要性。")


if __name__ == "__main__":
    demo()
