# 案例 2：温湿度传感器小板

## 一句话需求

做一块温湿度传感器小板，3.3V 供电，I2C 输出

## 设计要点

- 传感器块：SHT30（U3），I2C 接口，SDA / SCL 各接一个 4.7k 上拉电阻（R4、R5）。
- 电源轨：3.3V；板框 50×30mm，双层板。
- 布局注意：传感器应远离发热器件，避免自热影响读数（布局约束，待 EDA 客户端内落实）。
- 器件 LCSC 编号均为“待选型”，须在选型确认后补齐。

## 预期结果

- `wish-eda parse` 识别出传感器、I2C、3.3V。
- `wish-eda design` 产出含电源、传感器、上拉电阻的 design.json（3 个器件、4 个网络）。
- `wish-eda check` 本地网表 / 器件检查通过。
- DRC、传感器实测读数：**待实测**（须在嘉立创 EDA 专业版客户端内生成 `.eprj3` 并跑 DRC、上电实测）。

## 运行

```bash
python3 scripts/run_cases.py
wish-eda check --design examples/case2-temp-humidity-board/design.json
```
