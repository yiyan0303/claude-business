"""硬條件檢查器。

兩道防線：
1. 看模型標註的「特徵」
2. 掃描名稱與說明裡的關鍵字（防止模型漏標）
"""
from dataclasses import dataclass

MAX_WEEKLY_HOURS = 20
MAX_STARTUP_COST = 50000

# 禁止領域：特徵名稱 → 關鍵字
FORBIDDEN = {
    "需囤貨": ["囤貨", "進貨", "庫存"],
    "高風險投資": ["炒股", "當沖", "期貨", "虛擬貨幣", "加密貨幣", "外匯保證金"],
    "多層次傳銷": ["傳銷", "直銷", "下線"],
    "需大量直播露臉": ["直播"],
}

# 詐騙警訊：特徵名稱 → 關鍵字
SCAM = {
    "保證獲利": ["保證", "穩賺", "零風險"],
    "需先繳費": ["入會費", "保證金", "先繳", "先付"],
    "拉人頭抽成": ["推薦朋友加入", "拉人頭", "招募會員抽成"],
    "需先買課程或器材": ["先購買課程", "先買課程", "購買器材", "購買入門套組"],
}


# 關鍵字前面出現這些字，代表是否定說法，不算觸發
NEGATIONS = ["不需要", "不需", "不用", "無需", "免"]

# 正常用語：這些片語裡的關鍵字不算觸發
SAFE_PHRASES = {"保證": ["品質保證"]}


def _in_safe_phrase(word, text, i):
    """位置 i 的關鍵字是否屬於某個正常用語（例如「品質保證」裡的「保證」）。"""
    for phrase in SAFE_PHRASES.get(word, []):
        offset = phrase.find(word)
        if text[i - offset:i - offset + len(phrase)] == phrase:
            return True
    return False


def _found(word, text):
    """關鍵字是否真的出現（排除否定說法與正常用語）。只要有一處算數就回傳 True。"""
    start = 0
    while (i := text.find(word, start)) != -1:
        start = i + 1
        negated = any(text[:i].endswith(n) for n in NEGATIONS)
        if not negated and not _in_safe_phrase(word, text, i):
            return True
    return False


@dataclass
class Excluded:
    candidate: object
    reasons: list
    kind: str = "rule"  # rule：違反規則或疑似詐騙；known：已在清單中或否決過


def _hits(c, table):
    """回傳 [(特徵, 觸發依據)]。"""
    text = f"{c.name} {c.description}"
    found = []
    for tag, words in table.items():
        if tag in c.tags:
            found.append((tag, "特徵標記"))
            continue
        word = next((w for w in words if _found(w, text)), None)
        if word:
            found.append((tag, f"說明中出現「{word}」"))
    return found


def check(candidates):
    kept, excluded = [], []
    for c in candidates:
        reasons = []
        if c.weekly_hours > MAX_WEEKLY_HOURS:
            reasons.append(f"每週需 {c.weekly_hours} 小時，超過上限 {MAX_WEEKLY_HOURS} 小時")
        if c.startup_cost > MAX_STARTUP_COST:
            reasons.append(f"啟動資金 {c.startup_cost:,} 元，超過上限 {MAX_STARTUP_COST:,} 元")
        for tag, why in _hits(c, FORBIDDEN):
            reasons.append(f"屬於不碰的領域：{tag}（{why}）")
        for tag, why in _hits(c, SCAM):
            reasons.append(f"疑似詐騙，已排除：{tag}（{why}）")
        if reasons:
            excluded.append(Excluded(c, reasons))
        else:
            kept.append(c)
    return kept, excluded
