"""第 09 張票：試算表擴欄與欄位分工。

假說：因為讀試算表時依表頭名稱對欄位、而不是依位置，
所以新舊版面都讀得懂；而且 AI 更新時只覆寫自己負責的欄位，學員的四欄永遠不變。
"""
from helper.sheet_bridge import HEADER, USER_FIELDS, from_sheet_rows, to_sheet_rows, merge_ai_update

OLD_HEADER = ["方向名稱", "狀態", "你的理由", "類別", "每週所需時數", "啟動資金",
              "保守預估月收入", "資料來源", "實驗結果", "最後更新日期"]


def test_新表頭包含五個新欄位():
    for col in ["你的審核", "修改意見", "AI 進度", "成品連結", "修改次數"]:
        assert col in HEADER


def test_學員負責的是四個欄位():
    assert set(USER_FIELDS) == {"狀態", "學員理由", "你的審核", "修改意見"}


def test_舊版面也讀得懂_新欄位視為空白():
    rows = {"1": OLD_HEADER,
            "2": ["甲", "有興趣", "想試", "非長照", 3, 0, 500, "https://a.org", None, {"date": "2026-12-08"}]}
    r = from_sheet_rows(rows)[0]
    assert r["狀態"] == "有興趣" and r["學員理由"] == "想試"
    assert r["你的審核"] == "" and r["AI 進度"] == "" and r["修改次數"] == 0


def test_欄位順序被調換也讀得懂():
    header = list(reversed(HEADER))
    rec = {h: None for h in HEADER}
    rec.update({"方向名稱": "甲", "狀態": "否決", "你的理由": "太累"})
    rows = {"1": header, "2": [rec[h] for h in header]}
    r = from_sheet_rows(rows)[0]
    assert r["方向名稱"] == "甲" and r["學員理由"] == "太累"


def test_新版面寫回再讀進來內容不變():
    rec = {"方向名稱": "甲", "狀態": "有興趣", "學員理由": "", "你的審核": "要修改", "修改意見": "字太小",
           "AI 進度": "修改中", "成品連結": "https://claude.ai/x", "修改次數": 1,
           "類別": "長照相關", "每週所需時數": 4, "啟動資金": 0, "保守預估月收入": 1000,
           "資料來源": ["https://a.org"], "實驗結果": "", "最後更新日期": "2026-12-09"}
    assert from_sheet_rows({"1": HEADER, "2": to_sheet_rows([rec])[0]}) == [rec]


def test_AI更新時學員的四個欄位完全不變():
    sheet = {"方向名稱": "甲", "狀態": "有興趣", "學員理由": "很想試", "你的審核": "要修改",
             "修改意見": "價格太高", "AI 進度": "待你審核", "成品連結": "", "修改次數": 0}
    ai = dict(sheet, 狀態="新發現", 學員理由="", 你的審核="", 修改意見="",
              **{"AI 進度": "修改中", "修改次數": 1})
    merged = merge_ai_update(sheet, ai)
    for f in USER_FIELDS:
        assert merged[f] == sheet[f]
    assert merged["AI 進度"] == "修改中" and merged["修改次數"] == 1
