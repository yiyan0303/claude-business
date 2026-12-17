"""第 16 張票：經營清單。

假說：因為依表頭名稱讀寫、學員欄位受保護，
所以經營清單讀寫不走樣，AI 只會清空「你的決定」，不會改「修改意見」。
"""
from helper.ops_sheet import OPS_HEADER, OPS_USER_FIELDS, ops_from_rows, ops_to_rows, ops_merge


def item(**kw):
    base = {"項目名稱": "記帳範本", "你的決定": "", "修改意見": "", "AI 進度": "待你同意發布",
            "事業類型": "商品店", "連結": "https://claude.ai/x", "上架日期": "", "本週銷量或使用人數": 0,
            "累積收入": 0, "AI 檢討": "", "修改次數": 0, "最後更新日期": "2026-12-11"}
    base.update(kw)
    return base


def test_學員欄位放最前面_手機不用滑():
    assert OPS_HEADER[:3] == ["項目名稱", "你的決定", "修改意見"]


def test_學員負責兩個欄位():
    assert set(OPS_USER_FIELDS) == {"你的決定", "修改意見"}


def test_寫回再讀進來內容不變():
    rec = item(你的決定="要修改", 修改意見="封面太花", 本週銷量或使用人數=3, 累積收入=297)
    assert ops_from_rows({"1": OPS_HEADER, "2": ops_to_rows([rec])[0]}) == [rec]


def test_欄位調換順序也讀得懂():
    header = list(reversed(OPS_HEADER))
    rec = item(項目名稱="甲")
    rows = {"1": header, "2": [ops_to_rows([rec])[0][OPS_HEADER.index(h)] for h in header]}
    assert ops_from_rows(rows)[0]["項目名稱"] == "甲"


def test_AI更新時修改意見不變_你的決定只能被清空():
    sheet = item(你的決定="要修改", 修改意見="封面太花")
    ai = item(你的決定="同意發布", 修改意見="", **{"AI 進度": "修改中"})
    merged = ops_merge(sheet, ai)
    assert merged["你的決定"] == "要修改" and merged["修改意見"] == "封面太花"
    cleared = ops_merge(sheet, ai, clear_decision=True)
    assert cleared["你的決定"] == "" and cleared["修改意見"] == "封面太花"
    assert cleared["AI 進度"] == "修改中"


def test_空白列略過():
    assert ops_from_rows({"1": OPS_HEADER, "2": [None] * len(OPS_HEADER)}) == []
