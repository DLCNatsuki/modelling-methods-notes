# -*- coding: utf-8 -*-
"""小样本下 LOO 与单次划分的稳定性对比。

对应笔记：methods/03-loo-vs-split.md

演示结论：
  单次 70/30 划分的准确率随种子波动可达数个百���点；
  LOO 的估计几乎无偏，且给出"错几个"这样可检验的结果。

运行：
    python code/loo_small_sample.py
"""

from __future__ import annotations

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneOut, train_test_split
from sklearn.datasets import make_classification


def build_data(seed: int = 42):
    """三个不平衡的类别，共 108 个样本、8 个特征（模拟赛题结构）。"""
    X, y = make_classification(
        n_samples=108, n_features=8, n_informative=5, n_redundant=1,
        n_classes=3, n_clusters_per_class=1,
        weights=[0.41, 0.37, 0.22], class_sep=1.1, random_state=seed,
    )
    return X, y


def single_split_accuracy(X, y, model, seeds=(0, 1, 2, 3, 4)) -> list[float]:
    out = []
    for s in seeds:
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.30,
                                              random_state=s, stratify=y)
        m = model()
        m.fit(Xtr, ytr)
        out.append(float(m.score(Xte, yte)))
    return out


def loo_accuracy(X, y, model) -> tuple[float, int, int]:
    loo = LeaveOneOut()
    correct = 0
    for tr, te in loo.split(X):
        m = model()
        m.fit(X[tr], y[tr])
        correct += int(m.predict(X[te])[0] == y[te][0])
    return correct / len(y), correct, len(y)


def main() -> None:
    X, y = build_data()

    models = {
        "RandomForest": lambda: RandomForestClassifier(
            n_estimators=300, class_weight="balanced", random_state=42),
        "LDA": lambda: LinearDiscriminantAnalysis(),
    }

    for name, factory in models.items():
        accs = single_split_accuracy(X, y, factory)
        spread = (max(accs) - min(accs)) * 100
        print(f"{name}")
        print(f"  单次划分 5 个种子: " + ", ".join(f"{a:.3f}" for a in accs)
              + f"   → 极差 {spread:.1f} 个百分点")

        acc, correct, n = loo_accuracy(X, y, factory)
        print(f"  LOO: {acc:.3f}（{correct}/{n} 正确，错 {n - correct} 个）")
        print()

    print("结论：样本 100 左右时，单次划分的极差可与模型之间的真实差异相当，")
    print("      因此必须用 LOO 或重复 K 折，且报'错几个'而不是只报百分比。")


if __name__ == "__main__":
    main()
