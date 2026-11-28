# 建模方法笔记 · Modelling Methods Notes

[![CI](https://github.com/DLCNatsuki/modelling-methods-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/DLCNatsuki/modelling-methods-notes/actions/workflows/ci.yml)
[English](README.en.md)

十二个在做定量分析时反复用到的小方法，写成「什么时候用 → 怎么做 → 陷阱 → 示例」。
没有宏大叙事，都是能在半小时内落地的东西。

> 适用场景：样本不多、指标多个、结论要落到一个阈值或距离上。

## 方法索引

| # | 方法 | 解决什么问题 | 适用条件 |
|---|---|---|---|
| [00](methods/00-index.md) | 决策索引：遇到什么情况查哪一条 | 不想通读 12 篇时 | 任何时候 |
| [01](methods/01-structural-missing-as-feature.md) | 结构性缺失当作特征 | 缺失值不是随机丢失，而是"不存在" | 缺失与类别/目标相关 |
| [02](methods/02-small-sample-nonparametric.md) | 小样本非参数检验 + 效应量 + 多重校正 | 组不平衡、方差不齐、n 很小 | n < 200，3 组以上 |
| [03](methods/03-loo-vs-split.md) | 留一交叉验证代替单次划分 | 划分一次的结果方差太大 | n < 200 |
| [04](methods/04-curve-model-selection.md) | 曲线族 + AIC 选优 | 要知道"随 x 衰减到多少" | 单调衰减、点少（5–10 个） |
| [05](methods/05-bootstrap-root-uncertainty.md) | Bootstrap 传播到"根"的不确定性 | 目标量是曲线的交点/根 | 有重复测量、可重采样 |
| [06](methods/06-entropy-weighting.md) | 熵权法客观赋权 | 多指标合成，不想拍权重 | 指标同向、量纲不同 |
| [07](methods/07-multiplicative-index.md) | 乘法指数 + 单位判据 | 串联系统、要给出"有效/无效"分界 | 各因子近似独立 |
| [08](methods/08-elasticity-not-partial-effect.md) | 用弹性代替偏效应 | 因子共线或形式相同，系数不可比 | 有可微的连续因子 |
| [09](methods/09-survival-analysis.md) | 生存分析处理"没发生" | 事件可能不发生（右删失） | 有观测时长 + 是否发生 |
| [10](methods/10-group-level-bias.md) | 记录单位 ≠ 解释单位时的偏差声明 | 数据是群体级，结论要落到个体 | 只有群体级观测 |
| [11](methods/11-sensitivity-shortcut.md) | 敏感性分析的"捷径"要披露 | 只能扰动拟合结果，不能扰动数据 | 缺原始重复数据 |
| [12](methods/12-reproducible-pipeline.md) | 可复现流水线 + 数字自动核对 | 几百个数字要能追溯 | 任何项目 |

## 快速开始

```bash
pip install -r requirements.txt
python code/decay_model_selection.py      # 曲线选优演示
python code/bootstrap_root_ci.py          # 求根 + 置信区间
python code/entropy_weights.py            # 熵权
python code/loo_small_sample.py           # LOO vs 单次划分
python code/number_audit.py --help        # 数字核对
```

脚本全部使用**合成数据**，可独立运行，不依赖任何外部数据集。

## 一句话总结

> 小样本时，**不要把不确定性藏起来**：
> 用效应量代替 p 值叙事，用 LOO 代替单次划分，用 Bootstrap 把不确定性传到最终指标，
> 用弹性代替系数比较，用显式声明处理"记录单位不等于解释单位"。
> 最后，让每个数字都能追溯到一行代码。

## 目录

```
methods/   12 篇方法笔记（何时用 / 怎么做 / 陷阱 / 示例）
code/      5 个可直接运行的示例脚本
```

## License

文档 CC BY 4.0；代码 MIT。
