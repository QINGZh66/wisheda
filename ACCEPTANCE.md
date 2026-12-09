# WishEDA 立项目标逐项验收表

#嘉立创EDA AI生态热身赛

立项：AI Agent 赛道，项目名 WishEDA — 许愿式硬件开发 Agent。
目标：一句话产品需求 → 自动生成可编辑、可打板的嘉立创 EDA `.eprj3` 原理图、PCB、BOM 和制造文件；改需求时增量改版、保留已锁定约束，并闭环复验 DRC / 网表。

> 状态说明：凡未在嘉立创 EDA 专业版客户端内实测过的项，一律写“待实测”，不编造通过结果。

## 验收项

| # | 立项目标 | 验收标准 | 状态 |
|---|---|---|---|
| 1 | 一句话需求解析 | `wish-eda parse` 能把 3 个案例的一句话需求解析为结构化 JSON，含产品名、电源、接口、功能、锁定约束 | 已实现（本地可跑），见 `scripts/run_cases.py` |
| 2 | 需求 → design.json | `wish-eda design` 对 3 个案例产出结构完整、器件无重复位号、电源网络齐全的 `design.json` | 已实现（本地可跑） |
| 3 | design.json → .eprj3 | 在装有嘉立创 EDA 专业版 + easyeda-eprj3 CLI Skill 的机器上，用 Skill 的 build 流程把 case1 的 `design.json` 转为可打开的 `.eprj3` | 待实测（`wish-eda build` 目前为对接骨架，只做检查与提示） |
| 4 | DRC / 网表闭环复验 | EDA 客户端内 DRC 通过、网表与原理图一致；`wish-eda check` 本地网表/器件检查通过 | 本地检查已实现；客户端 DRC：待实测 |
| 5 | 增量改版保留锁定约束 | 改需求后重新 `design`，`locked_constraints` 不变，输出变更清单 | 已实现（逻辑在 `design.py`，含测试案例） |
| 6 | BOM / 制造文件导出 | `wish-eda export` 产出 BOM CSV；Gerber / CPL 在 EDA 客户端内导出 | BOM 已实现；Gerber / CPL：待实测 |
| 7 | 3 个可运行测试案例 | `examples/` 下 3 个案例各有 `design.json` + README，`run_cases.py` 全部校验通过 | 已实现（本地可跑） |
| 8 | 开源交付 | GitHub 公开仓库、中文 README、MIT 许可证、话题 `#嘉立创EDA AI生态热身赛` 完整保留、从启动起连续 Commit | 待做：需新建 GitHub 公开仓库并推送本脚手架 |
| 9 | 演示视频 | 演示目标用户、使用场景、真实输入与可核验结果，对照立项目标说明已实现功能、现有限制及复现方法 | 待做 |
| 10 | 多模型验证 | 同一组测试样例、同一版 design.json，在至少两家模型上跑 `parse`/`design` 并记录通过情况 | 待做 |
| 11 | 报名立项 | 在 oshwhub 赛事页用本人嘉立创账号完成报名立项，信息提交后不可修改，提交前逐项核对 | 待做：需用户提供 GitHub 用户名/仓库地址后填写 |

## 3 个案例验收明细

- case1-555-typec-breath-led：解析出锂电池 + Type-C 充电 + NE555 + 呼吸灯；design.json 含充电、555 振荡、LED 驱动三块；本地 check 通过；DRC / 打板：待实测。
- case2-temp-humidity-board：解析出温湿度传感器 + I2C + 3.3V；design.json 含电源、传感器、上拉电阻；本地 check 通过；DRC / 传感器实测：待实测。
- case3-usb-serial-min-system：解析出 USB 转串口 + LED + 按键；design.json 含 USB、串口、LED、按键；本地 check 通过；DRC / 串口实测：待实测。
