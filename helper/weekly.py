"""週報與預算申請：固定結構、格式檢查、產出文字。

重要決定（下架、開新事業線、改定價策略、花錢）只能放在「待討論事項」，
出現在「已執行」就判定不合格，因為最後決定權在學員。
"""
from dataclasses import dataclass, field

IMPORTANT_DECISION_WORDS = ["下架", "新事業", "定價策略", "調整定價", "購買", "付款", "花錢", "預算", "升級方案"]


@dataclass
class PlanItem:
    what: str
    why: str


@dataclass
class WeeklyReport:
    achievements: list            # 本週成果
    metrics: list                 # 數據
    review: str                   # AI 檢討
    next_plan: list               # 下週計畫（PlanItem）
    discussion: list = field(default_factory=list)  # 待討論事項
    executed: list = field(default_factory=list)    # 本週已執行的動作


@dataclass
class BudgetRequest:
    item: str      # 買什麼
    amount: object  # 金額（新台幣）
    why: str       # 為什麼需要
    if_not: str    # 不買會怎樣


def check_weekly(r: WeeklyReport) -> list:
    problems = []
    if not r.achievements:
        problems.append("週報缺少「本週成果」")
    if not r.metrics:
        problems.append("週報缺少「數據」")
    if not r.review:
        problems.append("週報缺少「AI 檢討」")
    if not r.next_plan:
        problems.append("週報缺少「下週計畫」")
    for p in r.next_plan:
        if not p.why:
            problems.append(f"下週計畫「{p.what}」沒有寫理由")
    for action in r.executed:
        word = next((w for w in IMPORTANT_DECISION_WORDS if w in action), None)
        if word:
            problems.append(f"重要決定不能自己執行，必須放進待討論事項：「{action}」（出現「{word}」）")
    return problems


def check_budget(b: BudgetRequest) -> list:
    problems = []
    if not b.item:
        problems.append("預算申請缺少「買什麼」")
    if not isinstance(b.amount, (int, float)) or isinstance(b.amount, bool) or b.amount <= 0:
        problems.append("預算申請的「金額」必須是大於零的數字")
    if not b.why:
        problems.append("預算申請缺少「為什麼需要」")
    if not b.if_not:
        problems.append("預算申請缺少「不買會怎樣」")
    return problems


def render_weekly(r: WeeklyReport) -> str:
    parts = [
        ["【經營週報】"],
        ["■ 本週成果"] + [f"・{a}" for a in r.achievements],
        ["■ 數據"] + [f"・{m}" for m in r.metrics],
        ["■ AI 檢討", r.review],
        ["■ 下週計畫"] + [f"{i}. {p.what}（理由：{p.why}）" for i, p in enumerate(r.next_plan, 1)],
        ["■ 待討論事項"] + ([f"{i}. {d}" for i, d in enumerate(r.discussion, 1)]
                          or ["本週沒有需要和你討論的事。"]),
    ]
    return "\n\n".join("\n".join(p) for p in parts)
