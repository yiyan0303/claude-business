"""整條流程：取得模型輸出 → 解析（失敗重試一次）→ 比對清單 → 硬條件 → 選方向 → 格式檢查。"""
from helper.direction_list import filter_known, add_new
from helper.hard_rules import check
from helper.model_output import parse_model_output, FormatError
from helper.report import Report, validate, WEEKLY_NEW_COUNT

MAX_ATTEMPTS = 2


def _pick(kept, kind):
    if kind == "short":
        return kept[:1]
    # 完整週報：先長照、非長照各挑一個，再補滿三個
    picked = []
    for cat in ("長照相關", "非長照"):
        first = next((c for c in kept if c.category == cat), None)
        if first:
            picked.append(first)
    picked += [c for c in kept if c not in picked]
    return picked[:WEEKLY_NEW_COUNT]


def run_once(kind, fetch, rows, today, decisions=()):
    """fetch：呼叫一次就回傳模型的文字輸出。回傳 (報告, 寫回後的方向清單或空清單)。"""
    errors = []
    parsed = None
    for _ in range(MAX_ATTEMPTS):
        try:
            parsed = parse_model_output(fetch())
            break
        except FormatError as e:
            errors.append(str(e))

    if parsed is None:
        report = Report(kind="short", new=[], decisions=list(decisions),
                        notes=[f"本次未能取得新方向（模型輸出格式兩次都不正確：{errors[-1]}）"])
        return report, []

    fresh, known = filter_known(parsed.candidates, rows)
    kept, excluded = check(fresh)
    report = Report(kind=kind, new=_pick(kept, kind), decisions=list(decisions) + parsed.decisions,
                    excluded=known + excluded, plan=parsed.plan if kind == "weekly" else None,
                    notes=[f"網頁要求：{s}（未照做）" for s in parsed.suspicious])
    report.problems = validate(report)
    return report, add_new(rows, report.new, today=today)
