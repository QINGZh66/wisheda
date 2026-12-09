"""design.json 复核：真实的本地检查（JSON/器件/网络级）。

能查的：位号重复、器件缺值、电源网络缺失、网络为空。
不能查的：EDA 客户端 DRC（线宽/间距/铺铜等）——那部分明确标
“待实测”，不在这里伪造通过。
"""
from __future__ import annotations

import json
from pathlib import Path


def check_design(design: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    parts = design.get("parts") or []
    nets = design.get("nets") or []
    if not parts:
        errors.append("器件清单为空")
    seen: set[str] = set()
    for p in parts:
        d = p.get("designator", "")
        if not d:
            errors.append("存在无位号器件")
        elif d in seen:
            errors.append(f"位号重复：{d}")
        else:
            seen.add(d)
        if not p.get("value"):
            errors.append(f"器件 {d} 缺少 value")
        if p.get("lcsc") == "待选型":
            warnings.append(f"器件 {d}（{p.get('value')}）LCSC 编号待选型确认")
    if not nets:
        errors.append("网络表为空")
    if "GND" not in nets:
        errors.append("缺少 GND 网络")
    rails = design.get("power_rails") or []
    for rail in rails:
        token = rail.replace("V", "").strip()
        if rail not in nets and f"{token}V" not in nets and "VCC" not in nets and "3V3" not in nets:
            warnings.append(f"电源轨 {rail} 未在网络表中以同名出现（可能以 VCC/3V3 命名，请人工确认）")
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "parts_count": len(parts),
        "nets_count": len(nets),
        "drc_status": "待实测",
        "drc_note": "本地检查只覆盖 JSON/器件/网络级；线宽、间距、铺铜等 DRC 须在嘉立创 EDA 专业版客户端内跑，当前未实测",
    }


def check_file(path: Path) -> dict:
    design = json.loads(Path(path).read_text(encoding="utf-8"))
    result = check_design(design)
    result["design"] = str(path)
    return result
