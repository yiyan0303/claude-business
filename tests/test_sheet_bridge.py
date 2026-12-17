"""第 07 張票：試算表與方向清單互轉。

假說：因為試算表的一列和方向清單的一筆欄位一一對應，
所以讀進來再寫回去，內容不會走樣；資料來源在試算表中以「、」分隔。
"""
from helper.sheet_bridge import HEADER, from_sheet_rows, to_sheet_rows


def test_表頭順序固定():
    assert HEADER[:3] == ["方向名稱", "狀態", "你的理由"]


def test_試算表讀進來_日期與數字格式正確():
    old_header = ["方向名稱", "狀態", "你的理由", "類別", "每週所需時數", "啟動資金",
                  "保守預估月收入", "資料來源", "實驗結果", "最後更新日期"]
    rows = {"1": old_header,
            "2": ["甲", "有興趣", "想試", "非長照", 4.0, 0.0, {"number": 1000.0, "shown": "1,000"},
                  "https://a.org、https://b.org", None, {"date": "2026-12-08"}]}
    r = from_sheet_rows(rows)[0]
    assert r["方向名稱"] == "甲" and r["狀態"] == "有興趣" and r["學員理由"] == "想試"
    assert r["保守預估月收入"] == 1000 and r["每週所需時數"] == 4
    assert r["資料來源"] == ["https://a.org", "https://b.org"]
    assert r["實驗結果"] == "" and r["最後更新日期"] == "2026-12-08"


def test_空白列略過():
    rows = {"1": HEADER, "2": [None] * len(HEADER)}
    assert from_sheet_rows(rows) == []


def test_寫回試算表再讀進來內容不變():
    rec = {"方向名稱": "甲", "類別": "非長照", "狀態": "否決", "學員理由": "太累",
           "每週所需時數": 3, "啟動資金": 0, "保守預估月收入": 500,
           "資料來源": ["https://a.org"], "實驗結果": "", "最後更新日期": "2026-12-09",
           "你的審核": "", "修改意見": "", "AI 進度": "", "成品連結": "", "修改次數": 0}
    cells = to_sheet_rows([rec])
    back = from_sheet_rows({"1": HEADER, "2": cells[0]})
    assert back == [rec]
