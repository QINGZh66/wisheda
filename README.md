# WishEDA — 许愿式硬件开发 Agent

#嘉立创EDA AI生态热身赛

> 赛道：AI Agent 赛道
> 一句话目标：输入一句话产品需求，自动生成可编辑、可打板的嘉立创 EDA `.eprj3` 原理图、PCB、BOM 和制造文件；改需求时增量改版、保留已锁定的设计约束，并闭环复验 DRC / 网表。

本仓库为原创脚手架，全部代码与案例均为本项目新写，未搬运任何他人参赛项目。

## 适用人群

不会画板子、没时间画板子的创客、学生、产品经理：说一句话，就能拿到一份能打开、能改、能打板的工程起点。

## 工作流

```
一句话需求
  → wish-eda parse      解析为结构化需求 JSON
  → wish-eda design     需求 JSON → design.json（原理图分块 / 器件选型 / PCB 布局约束）
  → wish-eda build      对接 easyeda-eprj3 Skill 生成 .eprj3（需安装嘉立创 EDA 专业版）
  → wish-eda check      网表 / 器件 / 电源网络复核（DRC 需在 EDA 客户端内完成，见下）
  → wish-eda export     导出 BOM（CSV）；Gerber 需在 EDA 客户端内导出
```

增量改版：`parse` 产出的需求 JSON 里有 `locked_constraints`（已锁定的约束，如板框尺寸、接口位置、电源轨）。再次改需求时，只改未锁定部分，`design` 会保留锁定约束并输出变更清单。

## 安装步骤

### 1. 环境要求

- Python 3.11+
- Node.js 18+（仅 `build` 对接 EDA 客户端时需要）
- 嘉立创 EDA 专业版（最新版，仅 `build` 生成 / 打开 `.eprj3`、跑 DRC、导出 Gerber 时需要）

### 2. 安装本项目

```bash
git clone <你的 GitHub 仓库地址>
cd wisheda
pip install -e .
wish-eda --help
```

不安装也可以直接跑（见“快速试跑”）：

```bash
python3 scripts/run_cases.py
```

### 3. 安装嘉立创 EDA CLI Skill（`build` 必需）

官方 easyeda-eprj3 Skill：

```bash
npx skills add https://github.com/easyeda/easyeda-eprj3-skill --skill easyeda-eprj3
```

同时须安装 `easyeda-pro-format-skill`（easyeda-eprj3 Skill 的强制配套 Skill，见其 SKILL.md 说明）。
安装后按 Skill 文档用其 `scripts/build.js` 等脚本把 `design.json` 转为 `.eprj3` 工程。
本仓库 `wish-eda build` 目前是**对接骨架**：它会检查 Skill 是否已安装、生成待转化的 `design.json`，并打印下一步命令；只有在装好 EDA 专业版 + CLI Skill 的机器上，才能真正产出 `.eprj3` 并跑 DRC。

## 快速试跑

```bash
# 1. 解析一句话需求
wish-eda parse --prompt "做一块锂电池供电、能 Type-C 充电的 555 呼吸灯板" --out out/req.json

# 2. 生成 design.json
wish-eda design --req out/req.json --out out/design.json

# 3. 复核（网表 / 器件 / 电源检查；DRC 待实测）
wish-eda check --design out/design.json

# 4. 导出 BOM
wish-eda export --design out/design.json --out out/bom.csv

# 5. 一键跑 3 个测试案例
python3 scripts/run_cases.py
```

## 测试案例与预期结果

仓库须包含至少 3 个可运行的测试案例，见 `examples/`，每个案例都有 `design.json` 和说明。以下预期结果均为**设计预期**，DRC / 实测状态见各案例 README，凡未在 EDA 客户端实测过的均写“待实测”，不编造通过结果。

| 案例 | 一句话需求 | 预期结果 |
|---|---|---|
| case1-555-typec-breath-led | 锂电池供电、Type-C 充电的 555 呼吸灯板 | `parse` 识别出电源=锂电池+Type-C 充电、主芯片=NE555、功能=呼吸灯；`design` 产出含充电、555 振荡、LED 驱动三块的 design.json；`check` 通过网表/器件检查；DRC、打板验证：待实测 |
| case2-temp-humidity-board | 温湿度传感器小板，3.3V 供电，I2C 输出 | `parse` 识别出传感器、I2C、3.3V；`design` 产出含电源、传感器、上拉电阻的 design.json；`check` 通过网表/器件检查；DRC、传感器实测读数：待实测 |
| case3-usb-serial-min-system | USB 转串口 + LED 按键最小系统 | `parse` 识别出 USB 转串口、LED、按键；`design` 产出含 USB、串口、指示 LED、复位按键的 design.json；`check` 通过网表/器件检查；DRC、串口联通实测：待实测 |

跑 `python3 scripts/run_cases.py` 会逐个加载 3 个案例的 `design.json` 做校验，并输出通过 / 失败清单。

## 目录结构

```
wisheda/
├── README.md
├── ACCEPTANCE.md          立项目标逐项验收表
├── LICENSE                MIT
├── pyproject.toml
├── src/wish_eda/
│   ├── cli.py             wish-eda 入口：parse / design / build / check / export
│   ├── parse.py           一句话需求 → 结构化需求 JSON
│   ├── design.py          需求 JSON → design.json
│   ├── build.py           对接 easyeda-eprj3 Skill 的骨架（需 EDA 专业版）
│   ├── check.py           网表 / 器件 / 电源复核（DRC 占位，待实测）
│   └── export.py          BOM 导出；Gerber 导出说明（需 EDA 客户端）
├── examples/
│   ├── case1-555-typec-breath-led/
│   ├── case2-temp-humidity-board/
│   └── case3-usb-serial-min-system/
├── scripts/run_cases.py   一键跑 3 个案例
└── out/                   本地运行产物（不入库）
```

## 当前状态：哪些已做、哪些待接通

- 已做（本地可跑）：`parse`、`design`、`check`（JSON/网表/器件级）、`export`（BOM CSV）、`run_cases.py`。
- 待接通 EDA 客户端（占位，未实测）：`build` 生成真正的 `.eprj3`、EDA 客户端内 DRC、Gerber / CPL 导出、实物打板验证。以上在代码与文档里均已明确标注“待实测”，不声称已通过。
- 多模型验证：待做。计划用同一组测试样例、同一版 design.json，在至少两家模型上跑 `parse`/`design`，记录通过情况，见 `ACCEPTANCE.md`。

## 下一步

1. 在 GitHub 新建一个**公开**仓库（赛事要求：赛事期间新建、公开、保留从启动起真实连续的 Commit 记录），把本脚手架推送上去。
2. 在仓库 README 顶部保留话题 `#嘉立创EDA AI生态热身赛`（已保留）。
3. 去 [oshwhub 赛事页](https://oshwhub.com/activities/ai-hardware-tool-ecosystem) 点“报名立项”，用已注册的嘉立创账号（客编 14970475A）填立项信息：赛道=AI Agent 赛道，项目名=WishEDA，项目目标、GitHub 仓库地址、开源许可证=MIT、预期完成时间=2027-02-10。**立项提交后不可再修改，提交前请逐项核对。**
4. 报名立项通过后，在装有嘉立创 EDA 专业版 + CLI Skill 的机器上跑通 case1 的 `.eprj3` 生成与 DRC，补上实测记录，再录演示视频。

## 开源许可证

MIT，见 `LICENSE`。
