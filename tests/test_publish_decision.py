"""第 17 張票：發布決定狀態機。

假說：因為狀態機只在「待你同意發布」時讀學員的決定，處理完就清空，
所以同意發布才會上線、要修改最多兩次、不要就下架，而且重跑不會重複處理；
沒有學員的同意發布，任何項目都不會變成已上線。
"""
from datetime import date
import pytest
from helper.publish import process_decision, may_go_live

TODAY = date(2026, 12, 16)


def item(decision="", progress="待你同意發布", count=0, note=""):
    return {"項目名稱": "記帳範本", "你的決定": decision, "修改意見": note, "AI 進度": progress,
            "上架日期": "", "修改次數": count, "最後更新日期": "2026-12-10"}


def test_同意發布_變已上線_記上架日期_清空決定():
    r, action = process_decision(item("同意發布"), TODAY)
    assert r["AI 進度"] == "已上線" and r["上架日期"] == "2026-12-16"
    assert r["你的決定"] == "" and action == "上線"


def test_要修改_變修改中_次數加一_意見保留():
    r, action = process_decision(item("要修改", note="封面太花"), TODAY)
    assert r["AI 進度"] == "修改中" and r["修改次數"] == 1 and r["修改意見"] == "封面太花"
    assert r["你的決定"] == "" and action == "修改"


def test_改兩次後又要修改_變待討論():
    r, action = process_decision(item("要修改", count=2), TODAY)
    assert r["AI 進度"] == "待討論" and action == "待討論"


def test_不要_變已下架():
    r, action = process_decision(item("不要"), TODAY)
    assert r["AI 進度"] == "已下架" and r["你的決定"] == "" and action == "下架"


@pytest.mark.parametrize("progress", ["製作中", "修改中", "已上線", "已下架", "待討論"])
def test_不是待你同意發布時決定不會被處理(progress):
    original = item("同意發布", progress=progress)
    r, action = process_decision(original, TODAY)
    assert r == original and action is None


def test_還沒做決定就什麼都不做():
    original = item("")
    assert process_decision(original, TODAY) == (original, None)


def test_重跑不會重複處理同一個決定():
    r, _ = process_decision(item("要修改"), TODAY)
    r["AI 進度"] = "待你同意發布"            # AI 改完再送審
    again, action = process_decision(r, TODAY)  # 學員還沒重新決定
    assert action is None and again["修改次數"] == 1


@pytest.mark.parametrize("decision", ["", "要修改", "不要", "隨便"])
def test_沒有同意發布就絕不能上線(decision):
    before = item(decision)
    after, _ = process_decision(before, TODAY)
    assert after["AI 進度"] != "已上線"
    assert not may_go_live(before)


def test_只有待你同意發布且選同意發布才能上線():
    assert may_go_live(item("同意發布"))
    assert not may_go_live(item("同意發布", progress="製作中"))
