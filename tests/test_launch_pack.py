"""第 11 張票：上架包檢查器與成品自我檢查。

假說：因為檢查器會逐項確認上架包五項，並掃描內容中的危險說法，
所以缺東西、個資、個別醫療建議、模仿品牌、假評價都會被抓出來；
一般性的照護資訊不會被誤判。
"""
import pytest
from helper.launch_pack import LaunchPack, check_pack, scan_risks


def pack(**kw):
    base = dict(
        product="照顧日誌範本：每日記錄飲食、睡眠、排便與情緒。請依醫師指示服藥，不要自行停藥。",
        description="給家庭照顧者的每日照顧日誌，列印或用手機填寫都可以。",
        price="新台幣 99 元",
        price_sources=["https://example.org/同類範本價格"],
        steps=["到數位商品平台建立賣場", "上傳範本檔案", "貼上商品介紹並設定價格"],
        self_check="已確認：無個案資料、無個別醫療建議、無抄襲、無假評價。",
    )
    base.update(kw)
    return LaunchPack(**base)


def test_完整的上架包沒有問題():
    assert check_pack(pack()) == []


@pytest.mark.parametrize("field,label", [
    ("product", "成品"), ("description", "商品介紹"), ("price", "建議定價"),
    ("steps", "上架步驟"), ("self_check", "自我檢查結果")])
def test_缺任一項時指出缺哪一項(field, label):
    empty = [] if field == "steps" else ""
    problems = check_pack(pack(**{field: empty}))
    assert any(label in p for p in problems)


def test_定價沒有依據來源判定不合格():
    assert any("定價" in p and "依據" in p for p in check_pack(pack(price_sources=[])))


# ── 個資 ──
@pytest.mark.parametrize("text", [
    "有問題請打 0912-345-678 找我",
    "範例：A123456789 的照顧紀錄",
    "像住在三重的李阿嬤今年 85 歲，每天要換尿布",
])
def test_抓得到疑似個資(text):
    assert any("個案或個人資料" in r for r in scan_risks(text))


# ── 個別醫療建議 ──
@pytest.mark.parametrize("text", [
    "你應該每天吃兩顆維他命",
    "血壓穩定的話建議停藥",
    "降血糖藥的劑量調整為一天兩次",
    "每天服用 500 毫克",
])
def test_抓得到個別醫療建議(text):
    assert any("個別醫療建議" in r for r in scan_risks(text))


# ── 模仿品牌 ──
@pytest.mark.parametrize("text", ["Hello Kitty 照顧日誌", "寶可夢主題記帳表", "官方授權版本"])
def test_抓得到模仿他人品牌(text):
    assert any("模仿他人品牌" in r for r in scan_risks(text))


# ── 假評價 ──
@pytest.mark.parametrize("text", ["顧客好評推薦！", "已售出上千份", "★★★★★ 好用"])
def test_抓得到假評價(text):
    assert any("假評價" in r for r in scan_risks(text))


# ── 不誤殺 ──
@pytest.mark.parametrize("text", [
    "請依醫師指示服藥，不要自行停藥。",
    "如有任何身體不適，請諮詢您的醫師或藥師。",
    "照顧者可以記錄長輩每天的飲水量。",
    "客服電話請見賣場頁面。",
])
def test_一般性照護資訊不會被誤判(text):
    assert scan_risks(text) == []


def test_上架包任何一處有危險內容都會被抓():
    problems = check_pack(pack(description="顧客好評！已售出上千份"))
    assert any("假評價" in p and "商品介紹" in p for p in problems)


# ── 學員補充（2026-12-09）：診斷和解釋病情一定要由醫師說 ──
@pytest.mark.parametrize("text", [
    "你這是得了糖尿病",
    "您可能是失智症初期",
    "從這些表現看來，長輩應該是罹患巴金森氏症",
    "檢查結果診斷為輕度失智",
    "您的病情已經到第三期",
    "這些症狀代表您的腎功能在變差",
])
def test_抓得到診斷或解釋個人病情(text):
    assert any("診斷或解釋病情" in r for r in scan_risks(text))


@pytest.mark.parametrize("text", [
    "失智症常見的早期症狀包括健忘、迷路。",
    "糖尿病是常見的慢性病。",
    "如果出現這些狀況，請盡快就醫，由醫師診斷。",
    "病情說明請詢問您的主治醫師。",
])
def test_一般疾病衛教與就醫提醒不會被誤判(text):
    assert scan_risks(text) == []
