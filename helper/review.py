"""審核狀態機與挑選要製作的方向。

只在「AI 進度＝待你審核」且學員填了「你的審核」時處理；處理完清空「你的審核」
（學員決定的例外），讓下一輪由學員重新審核，避免無限重複修改。
"""
MAX_REVISIONS = 2
BLOCKED_STATUS = {"否決", "暫停"}


def process_review(rec: dict):
    """回傳 (更新後的方向, 動作)。動作：完成、修改、待你決定，或沒有動作時為空。"""
    if rec.get("AI 進度") != "待你審核" or not rec.get("你的審核"):
        return dict(rec), None
    r = dict(rec)
    r["你的審核"] = ""
    if rec["你的審核"] == "可以":
        r["AI 進度"] = "完成"
        return r, "完成"
    if rec["你的審核"] == "要修改":
        if rec.get("修改次數", 0) >= MAX_REVISIONS:
            r["AI 進度"] = "待你決定"
            return r, "待你決定"
        r["AI 進度"] = "修改中"
        r["修改次數"] = rec.get("修改次數", 0) + 1
        return r, "修改"
    return dict(rec), None  # 看不懂的審核值：不動，留給學員


def pick_production(rows):
    """回傳 (要處理的方向, 模式)。先處理修改中，再挑有興趣且未開工的；都沒有回傳 (None, None)。"""
    active = [r for r in rows if r.get("狀態") not in BLOCKED_STATUS]
    revising = [r for r in active if r.get("AI 進度") == "修改中"]
    if revising:
        return min(revising, key=lambda r: r.get("最後更新日期", "")), "修改"
    fresh = [r for r in active if r.get("狀態") == "有興趣" and not r.get("AI 進度")]
    if fresh:
        return min(fresh, key=lambda r: r.get("最後更新日期", "")), "新製作"
    return None, None
