"""第 18 張票：週報與預算申請格式。

假說：因為週報與預算申請都先組成固定結構再檢查，
所以缺段落、計畫沒寫理由、AI 自己執行了應該討論的重要決定、預算申請缺項，都會被抓出來。
"""
from helper.weekly import WeeklyReport, PlanItem, BudgetRequest, check_weekly, check_budget, render_weekly


def report(**kw):
    base = dict(
        achievements=["上架記帳範本第二版"],
        metrics=["商品店本週售出 2 份，收入 198 元", "工具網站本週 35 位使用者"],
        review="記帳範本的使用者多來自工具網站，導流有效。",
        next_plan=[PlanItem("做旅行預算範本", "工具網站上旅費計算工具使用最多")],
        discussion=[],
        executed=["修正工具網站的錯字"],
    )
    base.update(kw)
    return WeeklyReport(**base)


def test_合格週報沒有問題():
    assert check_weekly(report()) == []


def test_缺段落會被指出():
    problems = check_weekly(report(achievements=[], metrics=[], review=""))
    assert any("本週成果" in p for p in problems)
    assert any("數據" in p for p in problems)
    assert any("檢討" in p for p in problems)


def test_下週計畫沒寫理由會被抓():
    problems = check_weekly(report(next_plan=[PlanItem("做新商品", "")]))
    assert any("理由" in p and "做新商品" in p for p in problems)


def test_重要決定不能出現在已執行():
    for action in ["下架記帳範本", "開一個新事業線：電子報", "調整定價策略為全面降價", "購買網址", "付款升級方案"]:
        problems = check_weekly(report(executed=[action]))
        assert any("重要決定" in p for p in problems), action


def test_重要決定放在待討論就沒問題():
    assert check_weekly(report(discussion=["是否下架連續四週零銷量的照顧表單"])) == []


def test_沒有待討論事項時週報寫明():
    assert "本週沒有需要和你討論的事" in render_weekly(report(discussion=[]))


def test_週報五段都出現在文字中():
    text = render_weekly(report())
    for h in ["■ 本週成果", "■ 數據", "■ AI 檢討", "■ 下週計畫", "■ 待討論事項"]:
        assert h in text


def test_預算申請四項齊全才合格():
    ok = BudgetRequest(item="自訂網址一年", amount=450, why="使用者回饋網址難記", if_not="維持現在的免費網址")
    assert check_budget(ok) == []
    bad = BudgetRequest(item="", amount=0, why="", if_not="")
    problems = check_budget(bad)
    for label in ["買什麼", "金額", "為什麼", "不買會怎樣"]:
        assert any(label in p for p in problems)


def test_預算金額必須是數字():
    assert any("金額" in p for p in check_budget(BudgetRequest("網址", "大約幾百元", "好記", "維持現狀")))
