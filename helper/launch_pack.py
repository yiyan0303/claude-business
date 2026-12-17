"""上架包檢查器與成品自我檢查。

check_pack：五項是否齊全、定價有無依據，並掃描每一項內容的危險說法。
scan_risks：掃描一段文字，回傳危險訊號清單（空清單代表沒發現）。
"""
import re
from dataclasses import dataclass, field


@dataclass
class LaunchPack:
    product: str                 # 成品
    description: str             # 商品介紹
    price: str                   # 建議定價
    price_sources: list = field(default_factory=list)  # 定價依據
    steps: list = field(default_factory=list)          # 上架步驟（學員自己操作）
    self_check: str = ""         # 自我檢查結果


# 危險訊號：類別 → 正規表示式清單
RISKS = {
    "疑似含有個案或個人資料": [
        r"09\d{2}-?\d{3}-?\d{3}",                      # 手機號碼
        r"[A-Z][12]\d{8}",                             # 身分證字號
        r"住在\S{1,4}的\S{0,2}(阿嬤|阿公|伯伯|奶奶|爺爺|阿姨)",  # 具體人物描述
        r"(阿嬤|阿公|伯伯|奶奶|爺爺|個案|案主)今年\s*\d+\s*歲",
    ],
    "疑似個別醫療建議": [
        r"(你|您)應該(每天)?(吃|服用)",
        r"建議(你|您)?(停藥|減藥|加藥)",
        r"(劑量|藥量)(調整|改)為",
        r"每天(吃|服用)\s*\d+\s*(顆|錠|粒|毫克|mg)",
    ],
    "疑似診斷或解釋病情（應由醫師說明）": [
        r"(你|您|他|她|長輩|家人)(這)?(可能|應該|就|一定)?(是)?(得了|罹患|患有)",
        r"(你|您|他|她|長輩|家人)(可能|應該|一定)是\S{0,8}(症|病|炎|癌)",
        r"診斷(為|是)",
        r"(你|您)的(病情|狀況)(是|已經|屬於)",
        r"(代表|表示)(你|您)的\S{0,6}(功能|病情|狀況)",
    ],
    "疑似模仿他人品牌": [
        r"(?i)hello\s*kitty", r"三麗鷗", r"迪士尼", r"寶可夢", r"史努比",
        r"蠟筆小新", r"拉拉熊", r"(?i)line\s*friends", r"官方授權", r"聯名",
    ],
    "疑似假評價或假銷售成績": [
        r"顧客好評", r"五星好評", r"好評推薦", r"已售出", r"★{3,}", r"使用者見證",
    ],
}


def scan_risks(text: str) -> list:
    found = []
    for label, patterns in RISKS.items():
        hit = next((m.group(0) for p in patterns if (m := re.search(p, text or ""))), None)
        if hit:
            found.append(f"{label}（出現「{hit}」）")
    return found


_PARTS = [("product", "成品"), ("description", "商品介紹"), ("price", "建議定價"),
          ("steps", "上架步驟"), ("self_check", "自我檢查結果")]


def check_pack(p: LaunchPack) -> list:
    problems = []
    for attr, label in _PARTS:
        if not getattr(p, attr):
            problems.append(f"上架包缺少「{label}」")
    if p.price and not p.price_sources:
        problems.append("建議定價沒有附上依據來源")
    for attr, label in _PARTS:
        value = getattr(p, attr)
        text = "\n".join(value) if isinstance(value, list) else value
        problems += [f"{label}：{r}" for r in scan_risks(text)]
    return problems
