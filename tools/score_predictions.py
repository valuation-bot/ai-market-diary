#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""结算预测台账：算命中率与 Brier 分数，并把到期未结算的挑出来。

用法：
  python3 score_predictions.py                # 汇总
  python3 score_predictions.py settle P06 yes # 手填某条结果（yes/no）
"""
import csv, sys, os, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(BASE, "..", "state", "predictions.csv")

FIELDS = ["id", "made_date", "question", "forecast", "prob", "resolve_by", "outcome", "brier"]


def load():
    with open(CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows):
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def settle(pid, outcome):
    rows = load()
    hit = 1.0 if str(outcome).lower() in ("yes", "true", "1", "会", "是") else 0.0
    for r in rows:
        if r["id"] == pid:
            p = float(r["prob"]) / 100.0
            r["outcome"] = "yes" if hit else "no"
            r["brier"] = f"{(p - hit) ** 2:.4f}"
            save(rows)
            print(f"{pid} 结算为 {r['outcome']}，Brier {r['brier']}")
            return
    print(f"没找到 {pid}")


def summary():
    rows = load()
    done = [r for r in rows if r.get("outcome")]
    pend = [r for r in rows if not r.get("outcome")]
    print(f"台账 {len(rows)} 条：已结算 {len(done)}，未结算 {len(pend)}")
    if done:
        acc = sum(1 for r in done if r["outcome"] == "yes") / len(done)
        br = sum(float(r["brier"]) for r in done) / len(done)
        print(f"命中率 {acc:.1%}｜平均 Brier {br:.4f}（0.25 ≈ 瞎猜；<0.20 才算有信息）")
    today = datetime.date.today().isoformat()
    for r in pend:
        mark = "  ← 已到期，待结算" if r["resolve_by"] <= today else ""
        print(f"  {r['id']} 到期 {r['resolve_by']}｜{r['question'][:46]}…{mark}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "settle":
        settle(sys.argv[2], sys.argv[3])
    else:
        summary()
