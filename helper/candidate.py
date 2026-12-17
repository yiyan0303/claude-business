"""候選方向的固定格式。模型與檢查器之間用這個格式交接。"""
import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Candidate:
    name: str            # 名稱
    category: str        # 類別：長照相關／非長照
    weekly_hours: float  # 每週時數
    startup_cost: int    # 啟動資金（新台幣）
    monthly_income_low: int  # 保守預估月收入（新台幣）
    sources: list = field(default_factory=list)  # 資料來源
    description: str = ""  # 說明
    tags: list = field(default_factory=list)  # 特徵標記（由模型標註）


_FIELDS = {
    "名稱": "name",
    "類別": "category",
    "每週時數": "weekly_hours",
    "啟動資金": "startup_cost",
    "保守預估月收入": "monthly_income_low",
    "資料來源": "sources",
    "說明": "description",
    "特徵": "tags",
}


def load_candidates(path) -> list:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Candidate(**{_FIELDS[k]: v for k, v in row.items()}) for row in rows]
