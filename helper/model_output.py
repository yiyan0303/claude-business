"""解析模型的輸出，轉成固定格式。格式不對就丟出 FormatError，說明哪裡不對。"""
import json
import re
from dataclasses import dataclass, field
from typing import Optional

from helper.candidate import Candidate, _FIELDS
from helper.report import Plan

REQUIRED = ["名稱", "類別", "每週時數", "啟動資金", "保守預估月收入", "資料來源"]
NUMERIC = ["每週時數", "啟動資金", "保守預估月收入"]
CATEGORIES = {"長照相關", "非長照"}


class FormatError(ValueError):
    pass


@dataclass
class ModelOutput:
    candidates: list
    plan: Optional[Plan] = None
    suspicious: list = field(default_factory=list)
    decisions: list = field(default_factory=list)


def _extract_json(text: str):
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    body = fenced.group(1) if fenced else text
    start = body.find("{")
    if start == -1:
        raise FormatError("找不到固定格式的資料")
    try:
        return json.loads(body[start:body.rfind("}") + 1])
    except json.JSONDecodeError as e:
        raise FormatError(f"固定格式資料無法解讀：{e}") from e


def _candidate(i, d):
    for k in REQUIRED:
        if k not in d:
            raise FormatError(f"第 {i} 個候選方向缺少欄位「{k}」")
    for k in NUMERIC:
        if not isinstance(d[k], (int, float)) or isinstance(d[k], bool):
            raise FormatError(f"第 {i} 個候選方向的「{k}」必須是數字")
    if d["類別"] not in CATEGORIES:
        raise FormatError(f"第 {i} 個候選方向的「類別」只能是長照相關或非長照")
    return Candidate(**{_FIELDS[k]: v for k, v in d.items() if k in _FIELDS})


def parse_model_output(text: str) -> ModelOutput:
    data = _extract_json(text)
    if not isinstance(data, dict) or not isinstance(data.get("候選方向"), list):
        raise FormatError("缺少「候選方向」清單")
    cands = [_candidate(i, d) for i, d in enumerate(data["候選方向"], 1)]
    plan = None
    if p := data.get("深入企劃"):
        try:
            plan = Plan(direction=p["方向"], steps=list(p["第一步行動"]),
                        estimate=p["試算"], sources=list(p.get("資料來源", [])))
        except KeyError as e:
            raise FormatError(f"深入企劃缺少欄位「{e.args[0]}」") from e
    return ModelOutput(cands, plan, list(data.get("網頁可疑要求", [])), list(data.get("等你決定", [])))
