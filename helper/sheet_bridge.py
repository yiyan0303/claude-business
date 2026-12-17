"""Claude 試算表「方向清單」與程式內方向清單格式的互轉。

讀取時依表頭名稱對應欄位（不依位置），所以舊版面、調換過順序的版面都讀得懂。
學員負責的欄位（USER_FIELDS）AI 一律不覆寫。
"""
HEADER = ["方向名稱", "狀態", "你的理由", "你的審核", "修改意見", "AI 進度", "成品連結",
          "類別", "每週所需時數", "啟動資金", "保守預估月收入", "資料來源", "實驗結果",
          "最後更新日期", "修改次數"]
_TO_RECORD = {"你的理由": "學員理由"}
_NUMERIC = {"每週所需時數", "啟動資金", "保守預估月收入", "修改次數"}
USER_FIELDS = ["狀態", "學員理由", "你的審核", "修改意見"]


def _plain(v):
    if isinstance(v, dict):
        for k in ("number", "date", "value"):
            if k in v:
                return v[k]
    return v


def _convert(col, v):
    if col in _NUMERIC:
        return 0 if v in (None, "") else (int(v) if float(v).is_integer() else float(v))
    if col == "資料來源":
        return [s for s in (v or "").split("、") if s]
    return "" if v is None else str(v)


def from_sheet_rows(rows: dict) -> list:
    """rows：試算表讀出來的 {列號: [儲存格...]}，第一列為表頭。"""
    keys = sorted(rows, key=int)
    header = [_plain(h) for h in rows[keys[0]]]
    out = []
    for key in keys[1:]:
        cells = [_plain(c) for c in rows[key]]
        if not any(c not in (None, "") for c in cells):
            continue
        by_name = dict(zip(header, cells))
        out.append({_TO_RECORD.get(col, col): _convert(col, by_name.get(col)) for col in HEADER})
    return out


def to_sheet_rows(records: list) -> list:
    rows = []
    for r in records:
        row = []
        for col in HEADER:
            v = r.get(_TO_RECORD.get(col, col))
            if col == "資料來源":
                v = "、".join(v or [])
            row.append(None if v == "" else v)
        rows.append(row)
    return rows


def merge_ai_update(sheet_record: dict, ai_record: dict, clear_review: bool = False) -> dict:
    """以 AI 的版本為底，但學員負責的欄位一律保留試算表上的值。

    唯一例外（學員決定）：處理完一輪審核後，可把「你的審核」清空。
    """
    merged = dict(ai_record)
    for f in USER_FIELDS:
        merged[f] = sheet_record.get(f, "")
    if clear_review:
        merged["你的審核"] = ""
    return merged
