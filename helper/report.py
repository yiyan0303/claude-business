"""報告產出與報告格式檢查。

報告先組成固定結構（Report），再交給 validate 檢查、render 產出文字。
"""
from dataclasses import dataclass, field
from typing import Optional

WEEKLY_NEW_COUNT = 3


@dataclass
class Plan:
    direction: str
    steps: list
    estimate: str
    sources: list = field(default_factory=list)


@dataclass
class Report:
    kind: str                 # short：短報；weekly：完整週報
    new: list                 # 新方向
    decisions: list           # 等你決定的事項
    excluded: list = field(default_factory=list)
    plan: Optional[Plan] = None
    notes: list = field(default_factory=list)     # 安全與執行紀錄
    problems: list = field(default_factory=list)  # 格式檢查發現的問題


def validate(r: Report) -> list:
    """回傳問題清單；空清單代表合格。"""
    problems = []
    if r.kind == "weekly":
        if r.plan is None:
            problems.append("完整週報缺少深入企劃")
        elif not r.plan.sources:
            problems.append(f"深入企劃（{r.plan.direction}）的試算缺少來源")
        if len(r.new) != WEEKLY_NEW_COUNT:
            problems.append(f"完整週報應有三個新方向，目前有 {len(r.new)} 個")
        cats = {c.category for c in r.new}
        if r.new and not {"長照相關", "非長照"} <= cats:
            problems.append("完整週報的新方向中，長照相關與非長照應至少各一個")
    elif len(r.new) > 1:
        problems.append(f"短報只放一個新方向，目前有 {len(r.new)} 個")
    for c in r.new:
        if not c.sources:
            problems.append(f"「{c.name}」的收入試算缺少來源")
    return problems


def _new_section(r):
    lines = ["■ 本週新發現"]
    if not r.new:
        lines.append("本次沒有符合條件的新方向。")
    for c in r.new:
        lines += [
            f"・{c.name}（{c.category}）",
            f"  每週約 {c.weekly_hours} 小時｜啟動資金 {c.startup_cost:,} 元｜保守估計月收入 {c.monthly_income_low:,} 元",
            f"  來源：{'、'.join(c.sources) if c.sources else '（缺）'}",
        ]
    return lines


def _plan_section(p):
    lines = ["■ 深入企劃", f"方向：{p.direction}", f"試算：{p.estimate}", "第一步行動："]
    lines += [f"  {i}. {s}" for i, s in enumerate(p.steps, 1)]
    lines.append(f"來源：{'、'.join(p.sources) if p.sources else '（缺）'}")
    return lines


def _decision_section(r):
    lines = ["■ 等你決定"]
    if not r.decisions:
        lines.append("本次沒有需要你決定的事。")
    lines += [f"{i}. {d}" for i, d in enumerate(r.decisions, 1)]
    return lines


def _excluded_section(r):
    rule = [e for e in r.excluded if e.kind != "known"]
    known = [e for e in r.excluded if e.kind == "known"]
    if not (rule or known):
        return []
    lines = ["■ 已排除"]
    lines += [f"・{e.candidate.name}：{'；'.join(e.reasons)}" for e in rule]
    if known:
        lines.append(f"另有 {len(known)} 個已在清單中或你否決過的方向，已略過。")
    return lines


def render(r: Report) -> str:
    title = "【副業週報】" if r.kind == "weekly" else "【副業短報】"
    parts = [[title], _new_section(r)]
    if r.kind == "weekly" and r.plan:
        parts.append(_plan_section(r.plan))
    parts.append(_decision_section(r))
    ex = _excluded_section(r)
    if ex:
        parts.append(ex)
    if r.notes or r.problems:
        parts.append(["■ 安全與執行紀錄"] + [f"・{n}" for n in r.notes]
                     + [f"・格式檢查發現問題：{p}" for p in r.problems])
    return "\n\n".join("\n".join(p) for p in parts)


def render_short(kept, excluded=(), decisions=()) -> str:
    """短報捷徑：取第一個留下的方向。"""
    return render(Report(kind="short", new=list(kept)[:1], decisions=list(decisions),
                         excluded=list(excluded)))
