"""第 03 張票：方向清單記憶。

假說：因為流程會先讀方向清單並比對名稱，
所以已否決或已存在的方向不會再被推薦；通過的新方向會以「新發現」寫回清單。
"""
import json
from datetime import date
from helper.candidate import Candidate
from helper.direction_list import load_list, save_list, filter_known, add_new, same_name


def make(name):
    return Candidate(name=name, category="非長照", weekly_hours=3, startup_cost=0,
                     monthly_income_low=1000, sources=["https://example.org"])


def row(name, status, reason=""):
    return {"方向名稱": name, "類別": "非長照", "狀態": status, "學員理由": reason,
            "每週所需時數": 3, "啟動資金": 0, "保守預估月收入": 1000,
            "資料來源": [], "實驗結果": "", "最後更新日期": "2026-12-01"}


def test_已否決的方向不會再出現():
    new, excluded = filter_known([make("網拍代購"), make("翻譯接案")],
                                 [row("網拍代購", "否決", "太花時間")])
    assert [c.name for c in new] == ["翻譯接案"]
    assert "你之前否決過" in excluded[0].reasons[0]
    assert "太花時間" in excluded[0].reasons[0]


def test_清單中已存在的方向不會被當成新方向():
    new, excluded = filter_known([make("翻譯接案")], [row("翻譯接案", "有興趣")])
    assert new == []
    assert "已在方向清單中" in excluded[0].reasons[0]


def test_名稱只有些微差異仍判斷為同一方向():
    assert same_name("翻譯 接案", "翻譯接案")
    assert same_name("ＡＩ繪圖接案", "AI繪圖接案")
    assert same_name("翻譯接案！", "翻譯接案")
    assert not same_name("翻譯接案", "校對接案")


def test_同一批候選裡重複的方向只留一個():
    new, _ = filter_known([make("翻譯接案"), make("翻譯 接案")], [])
    assert len(new) == 1


def test_新方向寫回後狀態為新發現且日期正確_其他列不變():
    old = [row("網拍代購", "否決", "太花時間")]
    result = add_new(old, [make("翻譯接案")], today=date(2026, 12, 8))
    assert result[0] == old[0]
    assert result[1]["方向名稱"] == "翻譯接案"
    assert result[1]["狀態"] == "新發現"
    assert result[1]["最後更新日期"] == "2026-12-08"


def test_清單可以存檔再讀回且不亂碼(tmp_path):
    p = tmp_path / "list.json"
    save_list(p, [row("照顧者表單範本", "新發現")])
    assert "照顧者表單範本" in p.read_text(encoding="utf-8")
    assert load_list(p)[0]["方向名稱"] == "照顧者表單範本"


def test_清單檔案不存在時視為空清單(tmp_path):
    assert load_list(tmp_path / "沒有這個檔.json") == []
