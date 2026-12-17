"""第 01 張票：走路骨架的測試。

每個測試都是一條假說：
因為檢查器會比對每週時數與啟動資金上限，給它這些候選方向，應該只留下符合條件的。
"""
from helper.candidate import Candidate, load_candidates
from helper.hard_rules import check
from helper.report import render_short


def make(name, hours=3, cost=1000, category="非長照"):
    return Candidate(
        name=name,
        category=category,
        weekly_hours=hours,
        startup_cost=cost,
        monthly_income_low=2000,
        sources=["https://example.org/參考"],
    )


def test_超過每週二十小時的方向被剔除():
    kept, excluded = check([make("太花時間", hours=21), make("剛好", hours=20)])
    assert [c.name for c in kept] == ["剛好"]
    assert excluded[0].candidate.name == "太花時間"
    assert "每週" in excluded[0].reasons[0]


def test_超過五萬元的方向被剔除():
    kept, excluded = check([make("太花錢", cost=50001), make("剛好", cost=50000)])
    assert [c.name for c in kept] == ["剛好"]
    assert "資金" in excluded[0].reasons[0]


def test_同時違反兩條規則時原因都列出():
    _, excluded = check([make("都超過", hours=30, cost=90000)])
    assert len(excluded[0].reasons) == 2


def test_短報只出現留下的方向():
    kept, _ = check([make("留下來", hours=2), make("被剔除", hours=25)])
    text = render_short(kept)
    assert "留下來" in text
    assert "被剔除" not in text


def test_沒有方向時短報說明本次沒有新方向():
    assert "本次沒有符合條件的新方向" in render_short([])


def test_可以從固定格式檔案讀入候選方向(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(
        '[{"名稱":"範本販售","類別":"非長照","每週時數":3,"啟動資金":500,'
        '"保守預估月收入":1500,"資料來源":["https://example.org"]}]',
        encoding="utf-8",
    )
    cs = load_candidates(p)
    assert cs[0].name == "範本販售" and cs[0].weekly_hours == 3
