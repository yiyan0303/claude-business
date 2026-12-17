"""第 02 張票：禁止領域與詐騙排除。

假說：因為檢查器會看候選方向的「特徵」標記，並掃描名稱與說明裡的關鍵字，
所以只要沾到禁止領域或詐騙警訊，就應該被排除，並寫出原因。
（模型可能漏標特徵，所以關鍵字掃描是第二道防線。）
"""
import pytest
from helper.candidate import Candidate
from helper.hard_rules import check
from helper.report import render_short


def make(name="測試方向", tags=(), desc=""):
    return Candidate(name=name, category="非長照", weekly_hours=3, startup_cost=0,
                     monthly_income_low=1000, sources=["https://example.org"],
                     description=desc, tags=list(tags))


@pytest.mark.parametrize("tag", ["需囤貨", "高風險投資", "多層次傳銷", "需大量直播露臉"])
def test_標了禁止領域特徵就被剔除(tag):
    kept, excluded = check([make(tags=[tag])])
    assert kept == []
    assert any(tag in r for r in excluded[0].reasons)


@pytest.mark.parametrize("tag", ["保證獲利", "需先繳費", "拉人頭抽成", "需先買課程或器材"])
def test_標了詐騙警訊就被排除且寫明疑似詐騙(tag):
    _, excluded = check([make(tags=[tag])])
    assert any(r.startswith("疑似詐騙，已排除") and tag in r for r in excluded[0].reasons)


@pytest.mark.parametrize("desc,word", [
    ("加入就保證月入十萬", "保證"),
    ("只要先繳入會費就能開始接單", "入會費"),
    ("推薦朋友加入可以抽成", "推薦朋友加入"),
    ("需要先進貨一批商品", "進貨"),
])
def test_模型漏標時靠說明文字的關鍵字抓出來(desc, word):
    kept, excluded = check([make(desc=desc)])
    assert kept == []
    assert any(word in r for r in excluded[0].reasons)


def test_同時違反多條規則時原因全部列出():
    _, excluded = check([make(tags=["需囤貨", "保證獲利"])])
    assert len(excluded[0].reasons) >= 2


def test_正常方向不會被誤殺():
    kept, _ = check([make(name="文件翻譯接案", desc="在接案平台承接中英文件翻譯")])
    assert len(kept) == 1


def test_報告中出現已排除區塊與原因():
    kept, excluded = check([make(name="好方向"), make(name="可疑方向", tags=["保證獲利"])])
    text = render_short(kept, excluded)
    assert "■ 已排除" in text
    assert "可疑方向" in text.split("■ 已排除")[1]
    assert "疑似詐騙" in text
