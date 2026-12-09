"""对接 easyeda-eprj3 Skill 生成 .eprj3 的骨架（占位，未实测）。

本文件不伪造 .eprj3、不声称已生成可打板工程。它只做三件事：
1. 检查本机是否装好 Node.js、嘉立创 EDA 专业版、easyeda-eprj3 Skill；
2. 把 design.json 复制到输出目录，备好给 Skill 的输入；
3. 打印下一步命令（按 Skill 文档执行 build.js 等脚本）。

真正的 .eprj3 生成与 DRC 必须在装好 EDA 专业版 + CLI Skill 的
机器上跑，当前状态为“待实测”。
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

SKILL_INSTALL_CMD = (
    "npx skills add https://github.com/easyeda/easyeda-eprj3-skill --skill easyeda-eprj3"
)


def _which(cmd: str) -> str | None:
    return shutil.which(cmd)


def _skill_present() -> list[str]:
    candidates = [
        Path.home() / ".claude" / "skills" / "easyeda-eprj3",
        Path(".claude") / "skills" / "easyeda-eprj3",
    ]
    return [str(p) for p in candidates if p.exists()]


def build(design_path: Path, out_dir: Path) -> dict:
    design = json.loads(Path(design_path).read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "design.json"
    target.write_text(json.dumps(design, ensure_ascii=False, indent=2), encoding="utf-8")
    node = _which("node")
    skills = _skill_present()
    ready = bool(node and skills)
    next_steps = [
        "1. 安装最新版嘉立创 EDA 专业版并打开一次",
        f"2. 安装 CLI Skill：{SKILL_INSTALL_CMD}",
        "   并按其 SKILL.md 安装配套的 easyeda-pro-format-skill",
        "3. 按 Skill 文档执行其 build 流程（例如 node scripts/build.js --design design.json --dir <project>），把 design.json 转为 .eprj3",
        "4. 在 EDA 客户端内打开 .eprj3，跑 DRC，确认无误后再导出 Gerber/BOM/CPL",
    ]
    return {
        "ok": False,  # 骨架阶段永远不谎称已生成 .eprj3
        "status": "待接通 EDA 客户端",
        "design_json": str(target),
        "eprj3": None,
        "node_available": bool(node),
        "skill_found": skills,
        "ready_to_build_eprj3": ready,
        "next_steps": next_steps,
        "note": "未生成 .eprj3；DRC 待实测",
    }
