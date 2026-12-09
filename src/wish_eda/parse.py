"""一句话需求 → 结构化需求 JSON（原创规则解析器，非复制他人代码）。

解析只做关键词 + 结构抽取，不声称理解任意硬件语义；
无法识别的部分原样保留在 raw_prompt 里，供人工复核。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# 关键词 → 结构化线索（原创小词典，按案例需求手工整理）
POWER_HINTS = [
    ("锂电池", {"power_source": "lithium_battery", "battery": "3.7V 锂电池"}),
    ("Type-C", {"power_source": "typec_5v", "charging": "Type-C 5V 充电"}),
    ("type-c", {"power_source": "typec_5v", "charging": "Type-C 5V 充电"}),
    ("3.3V", {"power_rails": ["3.3V"]}),
    ("5V", {"power_rails": ["5V"]}),
]

FUNCTION_HINTS = [
    ("555", {"main_ic": "NE555", "function": "555 定时/振荡"}),
    ("呼吸灯", {"function": "breathing_led", "load": "LED 呼吸灯"}),
    ("温湿度", {"sensor": "温湿度传感器", "interface": "I2C"}),
    ("DHT22", {"sensor": "DHT22", "interface": "单总线"}),
    ("SHT", {"sensor": "SHT3x", "interface": "I2C"}),
    ("USB转串口", {"interface": "USB 转串口", "main_ic": "CH340"}),
    ("USB 转串口", {"interface": "USB 转串口", "main_ic": "CH340"}),
    ("转串口", {"interface": "USB 转串口", "main_ic": "CH340"}),
    ("CH340", {"interface": "USB 转串口", "main_ic": "CH340"}),
    ("串口", {"interface": "UART"}),
    ("LED", {"load": "LED 指示"}),
    ("按键", {"input": "按键"}),
    ("按钮", {"input": "按键"}),
]


def parse_prompt(prompt: str, product_name: str | None = None) -> dict:
    """把一句话需求解析为结构化需求 JSON。"""
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("需求为空：请给出一句话产品需求")
    req: dict = {
        "product_name": product_name or "wisheda-board",
        "raw_prompt": prompt,
        "power_source": "unknown",
        "power_rails": [],
        "main_ic": None,
        "sensor": None,
        "interface": None,
        "function": None,
        "load": None,
        "input": None,
        "charging": None,
        "battery": None,
        # 已锁定的设计约束：增量改版时必须保留，见 design.py
        "locked_constraints": {
            "board_outline_mm": [50, 30],
            "keep_power_rails": True,
            "keep_interface_position": True,
        },
        "unrecognised": [],
    }
    for keyword, fields in POWER_HINTS + FUNCTION_HINTS:
        if keyword in prompt:
            req.update({k: v for k, v in fields.items() if v})
            if "power_rails" in fields:
                for rail in fields["power_rails"]:
                    if rail not in req["power_rails"]:
                        req["power_rails"].append(rail)
    if req["power_rails"] == []:
        req["power_rails"] = ["5V", "3.3V"]
    # 简单兜底：没有识别到任何功能时标记出来，不编造
    if not any([req["main_ic"], req["sensor"], req["function"], req["interface"]]):
        req["unrecognised"] = [prompt]
    return req


def parse_file(prompt: str, out: Path, product_name: str | None = None) -> dict:
    req = parse_prompt(prompt, product_name=product_name)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(req, ensure_ascii=False, indent=2), encoding="utf-8")
    return req


def load_req(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
