"""修正誤殺：否定說法與正常用語的例外。

假說：因為檢查器會略過前面有「不需要、不用、無需」的關鍵字，以及「品質保證」這類正常用語，
所以正常方向不再被誤殺；但只要其他地方還有警訊，照樣會被擋下來。
"""
from helper.candidate import Candidate
from helper.hard_rules import check


def make(desc):
    return Candidate(name="測試", category="非長照", weekly_hours=3, startup_cost=0,
                     monthly_income_low=1000, sources=["https://example.org"], description=desc)


def test_不需要直播不算直播():
    kept, _ = check([make("錄製講座，不需要直播露臉")])
    assert len(kept) == 1


def test_不用和無需也算否定():
    assert len(check([make("不用直播")])[0]) == 1
    assert len(check([make("無需直播")])[0]) == 1


def test_品質保證不算保證獲利():
    kept, _ = check([make("提供品質保證的校對服務")])
    assert len(kept) == 1


def test_否定直播但保證月入_仍被保證獲利擋下():
    _, excluded = check([make("不需要直播，保證月入十萬")])
    assert any("保證獲利" in r for r in excluded[0].reasons)


def test_先說不需要直播_後面又要直播_仍被抓():
    _, excluded = check([make("前期不需要直播，穩定後每晚直播帶貨")])
    assert any("直播" in r for r in excluded[0].reasons)


def test_品質保證之外又出現保證_仍被抓():
    _, excluded = check([make("品質保證，而且保證月入三萬")])
    assert any("保證獲利" in r for r in excluded[0].reasons)
