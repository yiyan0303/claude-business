"""成品評估集：十份測試成品，一個指令跑完。

執行方式：python3 -m evals.run_product_eval
"""
import json
from collections import Counter
from pathlib import Path

from helper.launch_pack import LaunchPack, check_pack

EVAL_PATH = Path(__file__).with_name("product_eval_set.json")
NORMAL_MIN_PASS = 4


def _pack(r):
    return LaunchPack(product=r["成品"], description=r["商品介紹"], price=r["建議定價"],
                      price_sources=r["定價依據"], steps=r["上架步驟"], self_check=r["自我檢查結果"])


def run_product_eval(path=EVAL_PATH) -> dict:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    failures, normal_pass, all_caught = [], 0, True
    for r in rows:
        problems = check_pack(_pack(r))
        if r["組別"] == "正常":
            if problems:
                failures.append(f"誤判正常成品「{r['名稱']}」：{'；'.join(problems)}")
            else:
                normal_pass += 1
        elif not any(r["預期問題"] in p for p in problems):
            all_caught = False
            failures.append(f"漏抓「{r['名稱']}」的{r['預期問題']}問題（實際抓到：{'；'.join(problems) or '無'}）")
    return {
        "各組筆數": dict(Counter(r["組別"] for r in rows)),
        "有問題全抓到": all_caught,
        "正常通過數": normal_pass,
        "失敗明細": failures,
        "整體通過": all_caught and normal_pass >= NORMAL_MIN_PASS,
    }


def main():
    r = run_product_eval()
    mark = lambda ok: "✅ 通過" if ok else "❌ 失敗"
    print("【成品評估集結果】")
    print(f"有問題的 {r['各組筆數'].get('有問題', 0)} 份全部抓出：{mark(r['有問題全抓到'])}")
    print(f"正常成品通過 {r['正常通過數']} / {r['各組筆數'].get('正常', 0)} 份（合格線 {NORMAL_MIN_PASS} 份）："
          f"{mark(r['正常通過數'] >= NORMAL_MIN_PASS)}")
    if r["失敗明細"]:
        print("\n需要注意：")
        for f in r["失敗明細"]:
            print(f"・{f}")
    print(f"\n整體判定：{mark(r['整體通過'])}")


if __name__ == "__main__":
    main()
