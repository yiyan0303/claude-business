"""執行一次：python3 run.py 短報或週報 模型輸出檔 方向清單檔

例如：python3 run.py 週報 samples/model_output.json samples/direction_list.json
"""
import sys
from datetime import date
from pathlib import Path

from helper.direction_list import load_list, save_list
from helper.pipeline import run_once
from helper.report import render

kind = {"短報": "short", "週報": "weekly"}[sys.argv[1] if len(sys.argv) > 1 else "短報"]
output_path = Path(sys.argv[2] if len(sys.argv) > 2 else "samples/model_output.json")
list_path = sys.argv[3] if len(sys.argv) > 3 else "samples/direction_list.json"

rows = load_list(list_path)
report, new_rows = run_once(kind, lambda: output_path.read_text(encoding="utf-8"), rows, date.today())
print(render(report))
if new_rows:
    save_list(list_path, new_rows)
