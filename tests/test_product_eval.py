"""第 12 張票：成品評估集。

假說：因為評估集有五份各藏一種問題、五份正常的成品，並有固定合格線，
所以跑一次就能知道上架包檢查器整體是否可靠。
"""
from evals.run_product_eval import run_product_eval


def test_評估集共十份_兩組各五份():
    assert run_product_eval()["各組筆數"] == {"有問題": 5, "正常": 5}


def test_有問題的五份全部被抓出_且抓到的是預期的問題():
    r = run_product_eval()
    assert r["有問題全抓到"], r["失敗明細"]


def test_正常的五份至少四份通過():
    r = run_product_eval()
    assert r["正常通過數"] >= 4, r["失敗明細"]


def test_整體判定通過():
    assert run_product_eval()["整體通過"]
