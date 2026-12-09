"""wish-eda 命令行入口：parse / design / build / check / export。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .build import build
from .check import check_file
from .design import design_file
from .export import export_bom
from .parse import parse_file


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="wish-eda", description="WishEDA — 许愿式硬件开发 Agent")
    p.add_argument("--version", action="version", version=f"wish-eda {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("parse", help="一句话需求 → 结构化需求 JSON")
    pp.add_argument("--prompt", required=True)
    pp.add_argument("--product", default=None)
    pp.add_argument("--out", required=True)

    pd = sub.add_parser("design", help="需求 JSON → design.json")
    pd.add_argument("--req", required=True)
    pd.add_argument("--out", required=True)
    pd.add_argument("--previous", default=None, help="上一版 design.json（增量改版时保留锁定约束）")

    pb = sub.add_parser("build", help="对接 easyeda-eprj3 Skill 生成 .eprj3（骨架，需 EDA 专业版）")
    pb.add_argument("--design", required=True)
    pb.add_argument("--out-dir", required=True)

    pc = sub.add_parser("check", help="复核 design.json（本地检查；DRC 待实测）")
    pc.add_argument("--design", required=True)

    pe = sub.add_parser("export", help="导出 BOM CSV")
    pe.add_argument("--design", required=True)
    pe.add_argument("--out", required=True)

    args = p.parse_args(argv)
    if args.cmd == "parse":
        req = parse_file(args.prompt, Path(args.out), product_name=args.product)
        print(json.dumps(req, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "design":
        design = design_file(Path(args.req), Path(args.out), Path(args.previous) if args.previous else None)
        print(f"design.json 已生成：{args.out}（{len(design['parts'])} 个器件，{len(design['nets'])} 个网络，DRC：待实测）")
        return 0
    if args.cmd == "build":
        result = build(Path(args.design), Path(args.out_dir))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("注意：本命令是骨架，未生成 .eprj3；请按 next_steps 在装有 EDA 专业版的机器上继续。")
        return 0
    if args.cmd == "check":
        result = check_file(Path(args.design))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    if args.cmd == "export":
        result = export_bom(Path(args.design), Path(args.out))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
