"""需求 JSON → design.json（原创设计生成器）。

design.json 是 WishEDA 自己的中间格式：原理图分块、器件清单、
网络表、PCB 布局约束。真正的 .eprj3 由 build.py 对接
easyeda-eprj3 Skill 生成，这里不伪造 .eprj3 文件。
"""
from __future__ import annotations

import json
from pathlib import Path

from .parse import load_req

# 每类功能一块“积木”：分块名、典型器件、网络。原创手工整理，
# 数值均为设计起点，须经 DRC / 实测复核，不声称已验证。
BLOCKS = {
    "charging": {
        "block": "typec_charging",
        "parts": [
            {"designator": "J1", "value": "USB-C 16P", "footprint": "USB-C-16P", "lcsc": "待选型"},
            {"designator": "U1", "value": "TP4056", "footprint": "SOP-8", "lcsc": "待选型"},
            {"designator": "R1", "value": "1.2k", "footprint": "0603", "lcsc": "待选型"},
        ],
        "nets": ["VBUS", "BAT+", "GND"],
    },
    "555": {
        "block": "ne555_oscillator",
        "parts": [
            {"designator": "U2", "value": "NE555", "footprint": "SOP-8", "lcsc": "待选型"},
            {"designator": "R2", "value": "10k", "footprint": "0603", "lcsc": "待选型"},
            {"designator": "C1", "value": "10uF", "footprint": "0603", "lcsc": "待选型"},
        ],
        "nets": ["VCC", "TRIG", "OUT", "GND"],
    },
    "breathing_led": {
        "block": "led_driver",
        "parts": [
            {"designator": "D1", "value": "LED 红", "footprint": "0603", "lcsc": "待选型"},
            {"designator": "Q1", "value": "S8050", "footprint": "SOT-23", "lcsc": "待选型"},
            {"designator": "R3", "value": "330", "footprint": "0603", "lcsc": "待选型"},
        ],
        "nets": ["OUT", "LED+", "GND"],
    },
    "sensor": {
        "block": "sensor_i2c",
        "parts": [
            {"designator": "U3", "value": "SHT30", "footprint": "DFN-8", "lcsc": "待选型"},
            {"designator": "R4", "value": "4.7k", "footprint": "0603", "lcsc": "待选型"},
            {"designator": "R5", "value": "4.7k", "footprint": "0603", "lcsc": "待选型"},
        ],
        "nets": ["3V3", "SDA", "SCL", "GND"],
    },
    "usb_serial": {
        "block": "usb_to_serial",
        "parts": [
            {"designator": "J2", "value": "USB-C 16P", "footprint": "USB-C-16P", "lcsc": "待选型"},
            {"designator": "U4", "value": "CH340C", "footprint": "SOP-16", "lcsc": "待选型"},
            {"designator": "Y1", "value": "12MHz", "footprint": "HC49S", "lcsc": "待选型"},
        ],
        "nets": ["VBUS", "D+", "D-", "TXD", "RXD", "GND"],
    },
    "io": {
        "block": "led_button_io",
        "parts": [
            {"designator": "D2", "value": "LED 绿", "footprint": "0603", "lcsc": "待选型"},
            {"designator": "S1", "value": "按键 6x6", "footprint": "6x6mm", "lcsc": "待选型"},
            {"designator": "R6", "value": "10k", "footprint": "0603", "lcsc": "待选型"},
        ],
        "nets": ["3V3", "LED+", "KEY", "GND"],
    },
}


def _blocks_for(req: dict) -> list[dict]:
    chosen: list[dict] = []
    if req.get("charging"):
        chosen.append(BLOCKS["charging"])
    if req.get("main_ic") == "NE555":
        chosen.append(BLOCKS["555"])
    if req.get("function") == "breathing_led":
        chosen.append(BLOCKS["breathing_led"])
    if req.get("sensor"):
        chosen.append(BLOCKS["sensor"])
    if req.get("main_ic") == "CH340" or req.get("interface") == "USB 转串口":
        chosen.append(BLOCKS["usb_serial"])
    if req.get("input") == "按键" or req.get("load"):
        # LED/按键块只在有明确输入或指示需求时加入，避免无端膨胀
        if req.get("input") == "按键":
            chosen.append(BLOCKS["io"])
    if not chosen:
        # 兜底：至少给一块电源 + 一块 IO，明确标注为待人工确认
        chosen = [BLOCKS["io"]]
    return chosen


def design_from_req(req: dict, previous: dict | None = None) -> dict:
    """生成 design.json。previous 为上一版 design.json 时，保留其锁定约束。"""
    locked = dict(req.get("locked_constraints") or {})
    if previous:
        # 增量改版：保留上一版锁定约束，并记录变更
        locked = dict(previous.get("locked_constraints") or locked)
    blocks = _blocks_for(req)
    parts: list[dict] = []
    nets: list[str] = []
    for b in blocks:
        parts.extend(b["parts"])
        for n in b["nets"]:
            if n not in nets:
                nets.append(n)
    design = {
        "format": "wisheda-design/0.1",
        "product_name": req.get("product_name", "wisheda-board"),
        "raw_prompt": req.get("raw_prompt", ""),
        "locked_constraints": locked,
        "power_rails": req.get("power_rails", ["5V", "3.3V"]),
        "schematic_blocks": [b["block"] for b in blocks],
        "parts": parts,
        "nets": nets,
        "pcb": {
            "outline_mm": locked.get("board_outline_mm", [50, 30]),
            "layers": 2,
            "note": "布局/布线由 easyeda-eprj3 Skill 在 EDA 客户端内完成，本文件只给约束，不伪造走线",
        },
        "changes_vs_previous": [],
        "drc_status": "待实测",
        "notes": "器件 LCSC 编号待选型确认；所有数值均为设计起点，须经 DRC / 实测复核",
    }
    if previous:
        prev_blocks = set(previous.get("schematic_blocks") or [])
        now_blocks = set(design["schematic_blocks"])
        design["changes_vs_previous"] = sorted(now_blocks - prev_blocks)
    return design


def design_file(req_path: Path, out: Path, previous_path: Path | None = None) -> dict:
    req = load_req(req_path)
    previous = None
    if previous_path and Path(previous_path).exists():
        previous = json.loads(Path(previous_path).read_text(encoding="utf-8"))
    design = design_from_req(req, previous=previous)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(design, ensure_ascii=False, indent=2), encoding="utf-8")
    return design
