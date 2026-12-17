"""Claude 試算表「經營清單」與程式格式互轉。

依表頭名稱讀寫；學員欄位（你的決定、修改意見）AI 不覆寫，
唯一例外：處理完一輪決定後可清空「你的決定」。
"""
OPS_HEADER = ["項目名稱", "你的決定", "修改意見", "AI 進度", "事業類型", "連結", "上架日期",
              "本週銷量或使用人數", "累積收入", "AI 檢討", "修改次數", "最後更新日期"]
OPS_USER_FIELDS = ["你的決定", "修改意見"]
_NUMERIC = {"本週銷量或使用人數", "累積收入", "修改次數"}


def _plain(v):
    if isinstance(v, dict):
        for k in ("number", "date", "value"):
            if k in v:
                return v[k]
    return v


def _convert(col, v):
    if col in _NUMERIC:
        return 0 if v in (None, "") else (int(v) if float(v).is_integer() else float(v))
    return "" if v is None else str(v)


def ops_from_rows(rows: dict) -> list:
    keys = sorted(rows, key=int)
    header = [_plain(h) for h in rows[keys[0]]]
    out = []
    for key in keys[1:]:
        cells = [_plain(c) for c in rows[key]]
        if not any(c not in (None, "") for c in cells):
            continue
        by_name = dict(zip(header, cells))
        out.append({col: _convert(col, by_name.get(col)) for col in OPS_HEADER})
    return out


def ops_to_rows(records: list) -> list:
    return [[None if r.get(col, "") == "" else r.get(col) for col in OPS_HEADER] for r in records]


def ops_merge(sheet_record: dict, ai_record: dict, clear_decision: bool = False) -> dict:
    merged = dict(ai_record)
    for f in OPS_USER_FIELDS:
        merged[f] = sheet_record.get(f, "")
    if clear_decision:
        merged["你的決定"] = ""
    return merged
