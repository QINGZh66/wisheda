# 案例 3：USB 转串口 + LED 按键最小系统

## 一句话需求

做一块 USB 转串口加 LED 按键最小系统

## 设计要点

- USB 转串口块：USB-C 接口（J2）+ CH340C（U4）+ 12MHz 晶振（Y1），输出 TXD / RXD。
- IO 块：绿色指示 LED（D2）、6×6 按键（S1）、10k 上拉 / 限流电阻（R6）。
- 电源轨：5V（USB 输入）、3.3V；板框 50×30mm，双层板。
- 布局注意：USB D+ / D- 差分线须等长、控阻抗（布局约束，待 EDA 客户端内落实）。
- 器件 LCSC 编号均为“待选型”，须在选型确认后补齐。

## 预期结果

- `wish-eda parse` 识别出 USB 转串口、LED、按键。
- `wish-eda design` 产出含 USB、串口、指示 LED、复位按键的 design.json（6 个器件、9 个网络）。
- `wish-eda check` 本地网表 / 器件检查通过。
- DRC、串口联通实测：**待实测**（须在嘉立创 EDA 专业版客户端内生成 `.eprj3` 并跑 DRC、上电实测）。

## 运行

```bash
python3 scripts/run_cases.py
wish-eda check --design examples/case3-usb-serial-min-system/design.json
```
