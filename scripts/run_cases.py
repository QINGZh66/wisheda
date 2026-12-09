#!/usr/bin/env python3
"""一键跑 3 个测试案例：加载各案例 design.json，做本地复核并输出通过/失败。

用法：
    python3 scripts/run_cases.py
    python3 scripts/run_cases.py --root examples

只做本地 JSON/器件/网络级检查；DRC、打板、实测均不在此脚本内，
对应状态一律为“待实测”，不编造通过结果。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# 让脚本无需 pip install 也能 import src/wish_eda
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from wish_eda.check import check_design  # noqa: E402
from wish_eda.parse import parse_prompt  # noqa: E402
from wish_eda.design import design_from_req  # noqa: E402


CASES = [
    {
        "name": "case1-555-typec-breath-led",
        "prompt": "做一块锂电池供电、能 Type-C 充电的 555 呼吸灯板",
        "expected": "充电+555振荡+LED驱动三块，9器件，DRC待实测",
    },
    {
        "name": "case2-temp-humidity-board",
        "prompt": "做一块温湿度传感器小板，3.3V 供电，I2C 输出",
        "expected": "传感器+I2C+3.3V，3器件，DRC/实测待实测",
    },
    {
        "name": "case3-usb-serial-min-system",
        "prompt": "做一块 USB 转串口加 LED 按键最小系统",
        "expected": "USB转串口+LED按键，6器件，DRC/实测待实测",
    },
]


def main() -> int:
    ap = argparse.ArgumentParser(description="跑 WishEDA 3 个测试案例")
    ap.add_argument("--root", default=str(ROOT / "examples"))
    args = ap.parse_args()
    root = Path(args.root)
    passed = 0
    failed = 0
    print("WishEDA 测试案例（本地检查；DRC/实测：待实测）")
    print("=" * 60)
    for case in CASES:
        name = case["name"]
        design_path = root / name / "design.json"
        print(f"\n[{name}]")
        print(f"  需求：{case['prompt']}")
        print(f"  预期：{case['expected']}")
        try:
            if not design_path.exists():
                print(f"  结果：FAIL —— 缺少 {design_path}")
                failed += 1
                continue
            design = json.loads(design_path.read_text(encoding="utf-8"))
            # 1) 本地复核 design.json
            result = check_design(design)
            # 2) 反向验证：parse → design 是否与入库的 design.json 一致（分块一致）
            req = parse_prompt(case["prompt"], product_name=design.get("product_name"))
            regenerated = design_from_req(req)
            blocks_match = regenerated["schematic_blocks"] == design["schematic_blocks"]
            if not blocks_match:
                print(f"  结果：FAIL —— parse/design 再生分块不一致：{regenerated['schematic_blocks']} vs {design['schematic_blocks']}")
                failed += 1
                continue
            if not result["ok"]:
                print(f"  结果：FAIL —— {result['errors']}")
                failed += 1
                continue
            print(f"  本地检查：PASS（{result['parts_count']} 器件，{result['nets_count']} 网络）")
            for w in result["warnings"]:
                print(f"  提醒：{w}")
            print(f"  DRC：待实测")
            passed += 1
        except Exception as e:  # noqa: BLE001 - 汇总输出，不中断其他案例
            print(f"  结果：FAIL —— {e}")
            failed += 1
    print("\n" + "=" * 60)
    print(f"通过：{passed} / {len(CASES)}，失败：{failed}")
    print("下一步：在装有嘉立创 EDA 专业版 + CLI Skill 的机器上跑 build / DRC，补实测记录。")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
