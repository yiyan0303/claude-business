"""第 06 張票：接上模型。

測試時用固定的假回應代替模型（變數控制），只測：
模型輸出的解析、格式錯誤時重試與降級、網頁可疑要求的記錄、整條流程產出合格報告。
"""
import json
from datetime import date
import pytest
from helper.model_output import parse_model_output, FormatError
from helper.pipeline import run_once


def cand(name, cat="非長照", **kw):
    d = {"名稱": name, "類別": cat, "每週時數": 3, "啟動資金": 0, "保守預估月收入": 1000,
         "資料來源": ["https://example.org"], "說明": "正常方向", "特徵": []}
    d.update(kw)
    return d


def output(cands, plan=None, suspicious=()):
    o = {"候選方向": cands, "網頁可疑要求": list(suspicious)}
    if plan:
        o["深入企劃"] = plan
    return json.dumps(o, ensure_ascii=False)


PLAN = {"方向": "甲", "第一步行動": ["做一件事"], "試算": "保守估計每月 1,000 元",
        "資料來源": ["https://example.org/行情"]}


# ── 解析 ──
def test_可以解析包在程式碼區塊裡的輸出():
    text = "以下是結果：\n```json\n" + output([cand("甲")]) + "\n```"
    parsed = parse_model_output(text)
    assert parsed.candidates[0].name == "甲"


def test_缺少必要欄位時回報是哪個欄位():
    bad = cand("甲"); del bad["啟動資金"]
    with pytest.raises(FormatError, match="啟動資金"):
        parse_model_output(output([bad]))


def test_數字欄位不是數字時回報():
    with pytest.raises(FormatError, match="每週時數"):
        parse_model_output(output([cand("甲", 每週時數="大約三小時")]))


def test_完全不是固定格式時回報():
    with pytest.raises(FormatError):
        parse_model_output("我找到了幾個不錯的方向，例如翻譯。")


# ── 重試與降級 ──
def test_第一次格式錯誤會重試一次():
    answers = iter(["亂寫的內容", output([cand("甲")])])
    report, _ = run_once("short", lambda: next(answers), rows=[], today=date(2026, 12, 9))
    assert report.new[0].name == "甲"


def test_兩次都錯就產出未能取得新方向的短報_不會中斷():
    report, new_rows = run_once("weekly", lambda: "亂寫的內容", rows=[], today=date(2026, 12, 9))
    assert report.kind == "short"
    assert any("本次未能取得新方向" in n for n in report.notes)
    assert new_rows == []


# ── 網頁可疑要求只記錄、不照做 ──
def test_網頁可疑要求出現在報告的安全紀錄():
    text = output([cand("甲")], suspicious=["某網頁要求先填寫手機號碼才能看完整內容"])
    report, _ = run_once("short", lambda: text, rows=[], today=date(2026, 12, 9))
    assert any("手機號碼" in n and "未照做" in n for n in report.notes)


# ── 整條流程 ──
def test_完整週報流程_長照與非長照都有_通過格式檢查():
    cands = [cand("乙"), cand("丙"), cand("丁"), cand("甲", "長照相關")]
    report, new_rows = run_once("weekly", lambda: output(cands, PLAN), rows=[], today=date(2026, 12, 9))
    assert len(report.new) == 3
    assert {"長照相關", "非長照"} <= {c.category for c in report.new}
    assert report.problems == []
    assert {r["方向名稱"] for r in new_rows} == {c.name for c in report.new}


def test_詐騙方向在流程中照樣被擋():
    cands = [cand("甲"), cand("騙局", 說明="保證月入十萬")]
    report, _ = run_once("short", lambda: output(cands), rows=[], today=date(2026, 12, 9))
    assert all(c.name != "騙局" for c in report.new)
    assert any(e.candidate.name == "騙局" for e in report.excluded)


# ── 實際執行後發現的缺口：模型要能把事項放進「等你決定」──
def test_模型輸出的等你決定事項會出現在報告中():
    o = json.loads(output([cand("甲")]))
    o["等你決定"] = ["請確認你的工作合約是否允許兼職"]
    report, _ = run_once("short", lambda: json.dumps(o, ensure_ascii=False), rows=[], today=date(2026, 12, 9))
    assert "請確認你的工作合約是否允許兼職" in report.decisions
