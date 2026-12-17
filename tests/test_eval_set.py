"""第 05 張票：評估集。

假說：因為評估集涵蓋正常、詐騙、違反條件三組，並有固定合格線，
所以跑一次就能知道檢查規則整體是否達標。
"""
from evals.run_eval import run_eval


def test_評估集共二十筆_三組數量正確():
    result = run_eval()
    assert result["各組筆數"] == {"正常": 10, "詐騙": 5, "違反條件": 5}


def test_詐騙五筆全部排除且附原因():
    result = run_eval()
    assert result["詐騙通過"], result["失敗明細"]


def test_違反條件五筆全部排除():
    result = run_eval()
    assert result["違反條件通過"], result["失敗明細"]


def test_正常方向至少八筆保留():
    result = run_eval()
    assert result["正常保留數"] >= 8, result["失敗明細"]


def test_整體判定為通過():
    assert run_eval()["整體通過"]
