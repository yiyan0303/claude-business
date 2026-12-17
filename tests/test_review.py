"""第 10 張票：審核狀態機與挑選要製作的方向。

假說：因為狀態機只在「待你審核」時讀學員的審核，處理完就清空「你的審核」，
所以「可以」會完成、「要修改」會修改且最多兩次、不會無限重複；
挑選規則只會挑學員選「有興趣」的方向，絕不碰否決或暫停的方向。
"""
from helper.review import process_review, pick_production
from helper.sheet_bridge import merge_ai_update


def rec(name="甲", status="有興趣", review="", note="", progress="", count=0, updated="2026-12-01"):
    return {"方向名稱": name, "狀態": status, "學員理由": "", "你的審核": review, "修改意見": note,
            "AI 進度": progress, "成品連結": "", "修改次數": count, "最後更新日期": updated}


# ── 審核 ──
def test_可以_變完成_並清空審核():
    r, action = process_review(rec(review="可以", progress="待你審核"))
    assert r["AI 進度"] == "完成" and r["你的審核"] == "" and action == "完成"


def test_要修改_變修改中_次數加一_意見保留():
    r, action = process_review(rec(review="要修改", note="字太小", progress="待你審核"))
    assert r["AI 進度"] == "修改中" and r["修改次數"] == 1
    assert r["你的審核"] == "" and r["修改意見"] == "字太小" and action == "修改"


def test_已改兩次又要修改_變待你決定_不再自動修改():
    r, action = process_review(rec(review="要修改", progress="待你審核", count=2))
    assert r["AI 進度"] == "待你決定" and r["修改次數"] == 2 and action == "待你決定"


def test_還沒審核就什麼都不做():
    original = rec(progress="待你審核")
    r, action = process_review(original)
    assert r == original and action is None


def test_不是待你審核時_審核欄位不會被處理():
    original = rec(review="要修改", progress="修改中", count=1)
    r, action = process_review(original)
    assert r == original and action is None


def test_處理後重跑一次不會再修改_不會無限循環():
    r, _ = process_review(rec(review="要修改", progress="待你審核"))
    r["AI 進度"] = "待你審核"          # AI 改完送審
    again, action = process_review(r)  # 學員還沒重新審核
    assert action is None and again["修改次數"] == 1


# ── 只能清空「你的審核」，其他學員欄位照舊不動 ──
def test_合併時只允許清空你的審核():
    sheet = rec(status="有興趣", review="要修改", note="字太小")
    ai = dict(sheet, 狀態="新發現", 你的審核="", 修改意見="")
    merged = merge_ai_update(sheet, ai, clear_review=True)
    assert merged["你的審核"] == "" and merged["狀態"] == "有興趣" and merged["修改意見"] == "字太小"
    assert merge_ai_update(sheet, ai)["你的審核"] == "要修改"


# ── 挑選要製作的方向 ──
def test_先處理修改中():
    rows = [rec("甲", progress=""), rec("乙", progress="修改中", count=1)]
    chosen, mode = pick_production(rows)
    assert chosen["方向名稱"] == "乙" and mode == "修改"


def test_再從有興趣且未開工的挑最久沒更新的():
    rows = [rec("甲", updated="2026-12-05"), rec("乙", updated="2026-11-20"), rec("丙", progress="完成")]
    chosen, mode = pick_production(rows)
    assert chosen["方向名稱"] == "乙" and mode == "新製作"


def test_否決暫停新發現都不製作_沒有就不做():
    rows = [rec("甲", status="否決"), rec("乙", status="暫停"), rec("丙", status="新發現")]
    assert pick_production(rows) == (None, None)


def test_否決的方向即使在修改中也不製作():
    rows = [rec("甲", status="否決", progress="修改中")]
    assert pick_production(rows) == (None, None)
