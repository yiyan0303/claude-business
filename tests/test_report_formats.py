"""第 04 張票：兩種報告格式與報告格式檢查。

假說：因為報告先組成固定結構，再交給格式檢查器，
所以缺段落、缺來源、比例不對都會被抓出來，而且會指出是哪裡。
"""
from helper.candidate import Candidate
from helper.hard_rules import Excluded
from helper.report import Report, Plan, render, validate


def make(name, category="非長照", sources=("https://example.org",)):
    return Candidate(name=name, category=category, weekly_hours=3, startup_cost=0,
                     monthly_income_low=1000, sources=list(sources))


def plan(sources=("https://example.org/行情",)):
    return Plan(direction="照顧者表單範本", steps=["整理三種常用表單", "做成可下載檔案"],
                estimate="保守估計每月 1,500 元", sources=list(sources))


def weekly(**kw):
    base = dict(kind="weekly",
                new=[make("甲", "長照相關"), make("乙"), make("丙")],
                plan=plan(), decisions=["這篇草稿可以發嗎？"], excluded=[])
    base.update(kw)
    return Report(**base)


# ── 段落齊全 ──
def test_短報段落齊全():
    text = render(Report(kind="short", new=[make("甲")], decisions=[], excluded=[]))
    for h in ["【副業短報】", "■ 本週新發現", "■ 等你決定"]:
        assert h in text


def test_完整週報段落齊全():
    text = render(weekly())
    for h in ["【副業週報】", "■ 本週新發現", "■ 深入企劃", "■ 等你決定"]:
        assert h in text


def test_合格的報告檢查沒有問題():
    assert validate(weekly()) == []


def test_完整週報少了深入企劃會被抓出來():
    assert any("深入企劃" in p for p in validate(weekly(plan=None)))


def test_完整週報新方向不是三個會被抓出來():
    assert any("三個" in p for p in validate(weekly(new=[make("甲", "長照相關"), make("乙")])))


# ── 來源 ──
def test_方向缺來源時指出是哪一個():
    problems = validate(weekly(new=[make("甲", "長照相關"), make("沒來源的", sources=()), make("丙")]))
    assert any("沒來源的" in p and "來源" in p for p in problems)


def test_深入企劃缺來源會被抓出來():
    assert any("深入企劃" in p and "來源" in p for p in validate(weekly(plan=plan(sources=()))))


# ── 比例 ──
def test_完整週報長照與非長照至少各一個():
    problems = validate(weekly(new=[make("甲"), make("乙"), make("丙")]))
    assert any("長照相關" in p for p in problems)


# ── 等你決定 ──
def test_沒有待決事項時寫明():
    text = render(weekly(decisions=[]))
    assert "本次沒有需要你決定的事" in text


# ── 手機易讀 ──
def test_每個新方向摘要不超過三行():
    text = render(weekly())
    block = text.split("■ 本週新發現")[1].split("■ 深入企劃")[0]
    items = [b for b in block.strip().split("\n・") if b.strip()]
    assert all(len(i.strip().splitlines()) <= 3 for i in items)


# ── 已排除：重複的只顯示數量，其他寫原因 ──
def test_已在清單或否決過的只顯示數量():
    ex = [Excluded(make("舊方向一"), ["已在方向清單中"], kind="known"),
          Excluded(make("舊方向二"), ["你之前否決過"], kind="known"),
          Excluded(make("詐騙方向"), ["疑似詐騙，已排除：保證獲利"])]
    text = render(weekly(excluded=ex))
    assert "另有 2 個已在清單中或你否決過的方向，已略過" in text
    assert "舊方向一" not in text
    assert "詐騙方向" in text and "保證獲利" in text
