"""第 07 張票：回饋流程。

假說：因為回饋會依固定對應改寫方向清單的狀態，
所以「不用了」變成否決並保存理由、「值得考慮」變成有興趣；深入企劃會從有興趣或企劃中的方向挑。
"""
from datetime import date
import pytest
from helper.feedback import apply_feedback, pick_plan_direction, FeedbackError


def row(name, status="新發現", reason="", updated="2026-12-01"):
    return {"方向名稱": name, "類別": "非長照", "狀態": status, "學員理由": reason,
            "每週所需時數": 3, "啟動資金": 0, "保守預估月收入": 1000,
            "資料來源": [], "實驗結果": "", "最後更新日期": updated}


TODAY = date(2026, 12, 9)


def test_不用了變成否決並保存理由():
    rows = apply_feedback([row("甲")], [("甲", "不用了", "太花時間")], TODAY)
    assert rows[0]["狀態"] == "否決"
    assert rows[0]["學員理由"] == "太花時間"
    assert rows[0]["最後更新日期"] == "2026-12-09"


def test_值得考慮變成有興趣():
    rows = apply_feedback([row("甲")], [("甲", "值得考慮", "")], TODAY)
    assert rows[0]["狀態"] == "有興趣"


def test_名稱有些微差異也能對上():
    rows = apply_feedback([row("照顧者表單範本")], [("照顧者 表單範本", "值得考慮", "")], TODAY)
    assert rows[0]["狀態"] == "有興趣"


def test_找不到方向時清楚回報():
    with pytest.raises(FeedbackError, match="找不到"):
        apply_feedback([row("甲")], [("乙", "值得考慮", "")], TODAY)


def test_看不懂的回饋清楚回報():
    with pytest.raises(FeedbackError, match="值得考慮"):
        apply_feedback([row("甲")], [("甲", "還好", "")], TODAY)


def test_其他方向不受影響():
    rows = apply_feedback([row("甲"), row("乙")], [("甲", "不用了", "")], TODAY)
    assert rows[1] == row("乙")


def test_深入企劃優先接續企劃中_其次有興趣():
    rows = [row("甲", "有興趣"), row("乙", "企劃中"), row("丙", "新發現")]
    assert pick_plan_direction(rows)["方向名稱"] == "乙"


def test_都沒有時回傳空的_由助手挑本週最有潛力的():
    assert pick_plan_direction([row("甲", "新發現"), row("乙", "否決")]) is None


def test_同樣是有興趣時挑最久沒更新的():
    rows = [row("甲", "有興趣", updated="2026-12-05"), row("乙", "有興趣", updated="2026-11-20")]
    assert pick_plan_direction(rows)["方向名稱"] == "乙"
