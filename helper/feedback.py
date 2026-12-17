"""回饋流程：把學員的「值得考慮／不用了」寫回方向清單，並挑選深入企劃的方向。"""
from helper.direction_list import same_name

STATUS_BY_ANSWER = {"值得考慮": "有興趣", "不用了": "否決"}


class FeedbackError(ValueError):
    pass


def apply_feedback(rows, feedback, today):
    """feedback：[(方向名稱, 值得考慮或不用了, 理由)]。回傳新的方向清單，不改動原本的。"""
    rows = [dict(r) for r in rows]
    for name, answer, reason in feedback:
        if answer not in STATUS_BY_ANSWER:
            raise FeedbackError(f"「{name}」的回饋只能是值得考慮或不用了，收到的是「{answer}」")
        target = next((r for r in rows if same_name(r["方向名稱"], name)), None)
        if target is None:
            raise FeedbackError(f"方向清單裡找不到「{name}」")
        target["狀態"] = STATUS_BY_ANSWER[answer]
        if reason:
            target["學員理由"] = reason
        target["最後更新日期"] = today.isoformat()
    return rows


def pick_plan_direction(rows):
    """優先接續「企劃中」，其次「有興趣」；同狀態挑最久沒更新的。都沒有就回傳空的。"""
    for status in ("企劃中", "有興趣"):
        pool = [r for r in rows if r["狀態"] == status]
        if pool:
            return min(pool, key=lambda r: r["最後更新日期"])
    return None
