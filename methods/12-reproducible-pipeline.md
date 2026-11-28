# 12 · 可复现流水线：让论文里每个数字都能追溯到一行代码

**一句话**：过夜之前把三件事做完——**固定随机种子、一键重跑、数字自动核对**。
它决定的是"别人能不能验你"，而不是"你做得快不快"。

## 三个必备组件

| 组件 | 作用 | 本次实现 |
|---|---|---|
| `run_all.py` | 一条命令跑完全部分析 | 四段分析串行，约 2 分钟 |
| `verify_outputs.py` | 检查产出文件是否齐全 | 产出文件的清单校验 |
| `number_audit.py` | 论文数字 vs CSV 自动比对 | 数十个小数逐个核，派生值逐一手算 |

## 随机种子

```python
SEED = 42
np.random.seed(SEED)
rng = np.random.default_rng(SEED)      # 建议统一用 Generator
# sklearn: random_state=SEED
```

把所有种子集中在一个模块里（`common.py`），不要散落在各脚本。

## 产出校验（防"跑了但没存"）

```python
EXPECTED = ["fig1_boxplots.png", "tab2_descriptive.csv", ...]   # 30 个
missing = [f for f in EXPECTED if not (OUT / f).exists()]
assert not missing, missing
```

## 数字自动核对（防"手抄错"）

```python
# 1) 收集所有 CSV 里的数值
csv_vals = {token for f in csvs for token in tokens(f)}

# 2) 从论文 PDF 抽取所有小数
decimals = re.findall(r"(?<![\w.])(\d+\.\d+)(?![\w.])", paper_text)

# 3) 差集 = 需要人工解释的（派生值/页码/文献页码）
unmatched = [d for d in decimals if d not in csv_vals]
```

差集不一定是错，但**每一个都必须能解释**（本次 20 个全部是派生百分比，
逐一手算复验通过：101/108=93.5%、90/139=64.7% 等）。

## 陷阱

1. **"我电脑上能跑"**。没有 `requirements.txt` 或版本锁定，等于没复现。
2. **路径写死绝对路径**。换机器就崩；用 `pathlib.Path(__file__).parent`。
3. **把中间结果手动改过**。任何手工改动都要么写进脚本，要么删掉重跑。
4. **不校验收出**。跑完没报错，但图没保存——这类错误只有清单能抓住。

## 示例（合成数据）

四个脚本串成 `run_all.py`（约 2 分钟）；`verify_outputs.py` 校验全部产出文件；
`number_audit.py` 把正文里的 44 个小数与 CSV 逐个比对，差集全部是派生百分比，
逐一手算复验通过。

## 可复用结论

> 建模项目的最后 10% 时间，应该花在**让别人能验你**上。
> 一个能一键重跑的 80 分方案，比一个跑不起来但"很精巧"的方案得分高。
