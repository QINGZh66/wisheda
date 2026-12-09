"""导出 BOM（真实实现）与 Gerber 说明（占位，需 EDA 客户端）。

BOM 从 design.json 的器件清单生成 CSV，可直接用。
Gerber / CPL 不能由本脚本伪造，必须在嘉立创 EDA 专业版客户端内
从 .eprj3 导出，这里只写说明。
"""
from __future__ import annotations

import csv
import json
from pathlib import Path


def export_bom(design_path: Path, out: Path) -> dict:
    design = json.loads(Path(design_path).read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["designator", "value", "footprint", "lcsc"])
        for p in design.get("parts") or []:
            w.writerow([p.get("designator", ""), p.get("value", ""), p.get("footprint", ""), p.get("lcsc", "")])
    return {
        "bom_csv": str(out),
        "parts_count": len(design.get("parts") or []),
        "gerber_status": "待实测",
        "gerber_note": "Gerber / Drill / CPL 须在嘉立创 EDA 专业版客户端内从 .eprj3 导出，本脚本不伪造制造文件",
    }
