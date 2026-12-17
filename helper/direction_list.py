"""方向清單：跨次記憶。

目前先用本機檔案；第 07 張票再換成 Claude 試算表，欄位保持一致。
"""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

from helper.hard_rules import Excluded

COLUMNS = ["方向名稱", "類別", "狀態", "學員理由", "每週所需時數", "啟動資金",
           "保守預估月收入", "資料來源", "實驗結果", "最後更新日期"]


def _key(name: str) -> str:
    """全形轉半形、轉小寫、去掉空白與標點，用來判斷是否同一方向。"""
    s = unicodedata.normalize("NFKC", name).lower()
    return re.sub(r"[\s\W_]+", "", s)


def same_name(a: str, b: str) -> bool:
    return _key(a) == _key(b)


def load_list(path) -> list:
    p = Path(path)
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def save_list(path, rows) -> None:
    Path(path).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


def filter_known(candidates, rows):
    known = {_key(r["方向名稱"]): r for r in rows}
    new, excluded, seen = [], [], set()
    for c in candidates:
        k = _key(c.name)
        r = known.get(k)
        if r and r["狀態"] == "否決":
            why = f"（理由：{r['學員理由']}）" if r["學員理由"] else ""
            excluded.append(Excluded(c, [f"你之前否決過{why}"], kind="known"))
        elif r:
            excluded.append(Excluded(c, [f"已在方向清單中（目前狀態：{r['狀態']}）"], kind="known"))
        elif k in seen:
            continue
        else:
            seen.add(k)
            new.append(c)
    return new, excluded


def add_new(rows, candidates, today=None) -> list:
    today = (today or date.today()).isoformat()
    added = [{
        "方向名稱": c.name, "類別": c.category, "狀態": "新發現", "學員理由": "",
        "每週所需時數": c.weekly_hours, "啟動資金": c.startup_cost,
        "保守預估月收入": c.monthly_income_low, "資料來源": list(c.sources),
        "實驗結果": "", "最後更新日期": today,
    } for c in candidates]
    return list(rows) + added
