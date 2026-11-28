# -*- coding: utf-8 -*-
"""论文数字自动核对：把正文里的小数与结果文件逐个比对。

对应笔记：methods/12-reproducible-pipeline.md

用法：
    python code/number_audit.py --paper paper.pdf --results results/
    （需要 pdftotext；Windows 下用 MiKTeX 自带的那份）

思路：
    1. 收集结果 CSV 里的所有数值（含 1/2/3 位小数写法）
    2. 从论文文本里抽取所有小数
    3. 差集 = 需要逐一解释的（派生百分比、页码、文献卷期等）
"""

from __future__ import annotations

import argparse
import csv
import re
import shutil
import subprocess
from pathlib import Path


def pdf_to_text(pdf: Path, txt: Path) -> str:
    exe = shutil.which("pdftotext")
    if exe is None:
        raise SystemExit("未找到 pdftotext，请先安装 poppler 或 MiKTeX")
    subprocess.run([exe, str(pdf), str(txt)], check=True)
    return txt.read_text(encoding="utf-8", errors="replace")


def collect_numbers(results: Path) -> set[str]:
    vals: set[str] = set()
    for f in results.rglob("*.csv"):
        with f.open(encoding="utf-8-sig", errors="replace") as fh:
            for row in csv.reader(fh):
                for tok in row:
                    tok = tok.strip()
                    if re.fullmatch(r"-?\d+(?:\.\d+)?", tok):
                        vals.add(tok)
                        v = float(tok)
                        for d in (1, 2, 3):
                            vals.add(f"{v:.{d}f}")
    return vals


def paper_decimals(text: str) -> list[tuple[str, str]]:
    """返回 (数值, 上下文) 列表；去掉页眉页码与参考文献。"""
    body = text.split("References")[0]
    body = re.sub(r"Page\s+\d+\s+of\s+\d+", "", body)
    out = []
    for m in re.finditer(r"(?<![\w.])(\d+\.\d+)(?![\w.])", body):
        out.append((m.group(1), body[max(0, m.start() - 60):m.start() + 25].replace("\n", " ")))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    ap.add_argument("--txt", type=Path, default=Path("paper_text.txt"))
    args = ap.parse_args()

    text = pdf_to_text(args.paper, args.txt)
    csv_vals = collect_numbers(args.results)
    decimals = paper_decimals(text)

    unmatched = []
    for val, ctx in decimals:
        if val in csv_vals:
            continue
        try:
            if f"{float(val):.1f}" in csv_vals or f"{float(val):.2f}" in csv_vals:
                continue
        except ValueError:
            pass
        unmatched.append((val, ctx))

    print(f"CSV 中不同数值 : {len(csv_vals)}")
    print(f"论文中小数     : {len(decimals)}")
    print(f"需要人工解释   : {len(unmatched)}\n")

    seen = set()
    for val, ctx in unmatched:
        if val in seen:
            continue
        seen.add(val)
        print(f"  {val:>8}  …{ctx.strip()[:100]}")

    print("\n差集不一定是错。"
          "派生值（如 101/108=93.5%）、页码、文献卷期都属正常，但每个都要能解释。")


if __name__ == "__main__":
    main()
