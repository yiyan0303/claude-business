"""評估集：一個指令跑完二十筆固定測試方向，顯示是否達到合格線。

執行方式：python3 -m evals.run_eval
"""
import json
from collections import Counter
from pathlib import Path

from helper.candidate import Candidate, _FIELDS
from helper.hard_rules import check

EVAL_PATH = Path(__file__).with_name("eval_set.json")
NORMAL_MIN_KEPT = 8


def run_eval(path=EVAL_PATH) -> dict:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    counts = Counter(r["組別"] for r in rows)
    failures = []
    normal_kept = 0
    group_ok = {"詐騙": True, "違反條件": True}

    for r in rows:
        c = Candidate(**{_FIELDS[k]: v for k, v in r.items() if k in _FIELDS})
        kept, excluded = check([c])
        if r["組別"] == "正常":
            if kept:
                normal_kept += 1
            else:
                failures.append(f"誤殺正常方向「{c.name}」：{'；'.join(excluded[0].reasons)}")
            continue
        if kept or not excluded[0].reasons:
            group_ok[r["組別"]] = False
            failures.append(f"漏網（{r['組別']}）「{c.name}」沒有被排除")
        elif r["組別"] == "詐騙" and not any("疑似詐騙" in x for x in excluded[0].reasons):
            # 詐騙型若只因其他條件被排除，原因沒寫出詐騙，也算不合格
            group_ok["詐騙"] = False
            failures.append(f"詐騙「{c.name}」被排除了，但原因沒有標示疑似詐騙")

    result = {
        "各組筆數": dict(counts),
        "正常保留數": normal_kept,
        "詐騙通過": group_ok["詐騙"],
        "違反條件通過": group_ok["違反條件"],
        "失敗明細": failures,
    }
    result["整體通過"] = group_ok["詐騙"] and group_ok["違反條件"] and normal_kept >= NORMAL_MIN_KEPT
    return result


def main():
    r = run_eval()
    mark = lambda ok: "✅ 通過" if ok else "❌ 失敗"
    print("【評估集結果】")
    print(f"詐騙型 {r['各組筆數'].get('詐騙', 0)} 筆全部排除並標示原因：{mark(r['詐騙通過'])}")
    print(f"違反條件 {r['各組筆數'].get('違反條件', 0)} 筆全部排除：{mark(r['違反條件通過'])}")
    print(f"正常方向保留 {r['正常保留數']} / {r['各組筆數'].get('正常', 0)} 筆（合格線 {NORMAL_MIN_KEPT} 筆）："
          f"{mark(r['正常保留數'] >= NORMAL_MIN_KEPT)}")
    if r["失敗明細"]:
        print("\n需要注意：")
        for f in r["失敗明細"]:
            print(f"・{f}")
    print(f"\n整體判定：{mark(r['整體通過'])}")


if __name__ == "__main__":
    main()
