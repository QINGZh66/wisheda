# 案例 1：锂电池供电、Type-C 充电的 555 呼吸灯板

官方练习对应案例：嘉立创 EDA 报名前必做练习——“做一块锂电池供电的 555 呼吸灯板，要能 Type-C 充电”。

## 一句话需求

做一块锂电池供电、能 Type-C 充电的 555 呼吸灯板

## 设计要点

- 充电块：USB-C 接口（J1）+ TP4056 充电芯片（U1），给 3.7V 锂电池充电。
- 555 振荡块：NE555（U2）+ 电阻电容，产生呼吸灯所需的缓慢变化信号。
- LED 驱动块：三极管 S8050（Q1）驱动红色 LED（D1），实现呼吸渐亮渐暗。
- 电源轨：5V（Type-C 输入）、3.3V；板框 50×30mm，双层板。
- 器件 LCSC 编号均为“待选型”，须在选型确认后补齐。

## 预期结果

- `wish-eda parse` 识别出电源=锂电池 + Type-C 充电、主芯片=NE555、功能=呼吸灯。
- `wish-eda design` 产出含充电、555 振荡、LED 驱动三块的 design.json（9 个器件、7 个网络）。
- `wish-eda check` 本地网表 / 器件检查通过。
- DRC、打板验证：**待实测**（须在嘉立创 EDA 专业版客户端内生成 `.eprj3` 并跑 DRC）。

## 运行

```bash
python3 scripts/run_cases.py
wish-eda check --design examples/case1-555-typec-breath-led/design.json
wish-eda export --design examples/case1-555-typec-breath-led/design.json --out out/case1-bom.csv
```
