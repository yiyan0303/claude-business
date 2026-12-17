"""發布決定狀態機。

只在「AI 進度＝待你同意發布」且學員填了「你的決定」時處理，處理完清空「你的決定」。
上線的唯一入口是 may_go_live：沒有學員的「同意發布」，任何東西都不會公開。
"""
MAX_REVISIONS = 2
WAITING = "待你同意發布"


def may_go_live(item: dict) -> bool:
    return item.get("AI 進度") == WAITING and item.get("你的決定") == "同意發布"


def process_decision(item: dict, today):
    """回傳 (更新後的項目, 動作)。動作：上線、修改、待討論、下架，或沒有動作時為空。"""
    decision = item.get("你的決定")
    if item.get("AI 進度") != WAITING or decision not in ("同意發布", "要修改", "不要"):
        return dict(item), None
    r = dict(item)
    r["你的決定"] = ""
    r["最後更新日期"] = today.isoformat()
    if may_go_live(item):
        r["AI 進度"] = "已上線"
        r["上架日期"] = today.isoformat()
        return r, "上線"
    if decision == "不要":
        r["AI 進度"] = "已下架"
        return r, "下架"
    if item.get("修改次數", 0) >= MAX_REVISIONS:
        r["AI 進度"] = "待討論"
        return r, "待討論"
    r["AI 進度"] = "修改中"
    r["修改次數"] = item.get("修改次數", 0) + 1
    return r, "修改"
