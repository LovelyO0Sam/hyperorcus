# W213 安全实测协议（需人工刷写与确认）

## 实测基线

- W212/R41 无线 30 s：`7648.5 Hz`、跨周期 `10368`、`distinct_ref_ts=1`、`valid=[0]`、`service=105589`、`no_ref=123339`、`short/long=0/0`。
- W213-v1（删除延迟服务捕获，已否定）无线 30 s：`6891.1 Hz`、跨周期 `33070`、`distinct_ref_ts=79`、`distinct_seq=46`、`valid=[0,2]`、`service=0`、`no_ref=191559`、`short/long=6768/1127`、年龄 14–64 µs。参考已发布但年龄抖动导致过校正。
- W212/R41 有线 30 s：`7999.9 Hz`、跨周期 `0`、`short/long=15113/1815`、年龄集中 30–36 µs。
- W213-v1 有线 30 s：`8002.3 Hz`、跨周期 `1`、`short/long=71129/36829`、年龄 4–64 µs（同样过校正）。

## 本版（W213 修订版）验证目标

恢复抖动抵消服务捕获 + 保留 `ref208` 4*n 丢包容错 + 1024 ticks 半周期边界后，预期：
- 无线 `distinct_ref_ts`、`distinct_seq`、`valid` 持续更新；`service`、`no_ref` 大幅下降；
- 无线年龄回到 30–36 µs 紧带，`short/long` 与跨周期显著低于 W212 和 v1，逻辑帧率回升并接近 8000 Hz；
- 有线保持 W212 水平（`7999.9 Hz`、跨周期 0、错误/恢复 0、校正约 1.7 万次/30 s）。

## 操作步骤（仅鼠标，接收器 R41 不刷）

1. 确认 `Recovery/` 与 `Previous/` 完好；不要打 ZIP，不要同时刷接收器，不要连续重试升级器。
2. USB 连接鼠标，运行 `Mouse/ORCUS-H20-W213-MOUSE-ONLY.exe`；失败立即停止并用 `Recovery/` 回滚。
3. 刷写后用 `Panel/Orcus213.exe` 点「读取鼠标」确认模式 3、帧计数递增、无错误/恢复。
4. 拔 USB 线，运行 `python Tools/measure213.py radio 30`；插线运行 `python Tools/measure213.py wired 30`，把生成的 `W213-radio-*.json` / `W213-wired-*.json` 提供给我以定稿 `manifest.json` 与证据记录。

帧率/跨周期/拒绝计数仍是逻辑与硬件定时器证据，**不是 USB 总线速率或光学曝光到 USB 延迟**；`exposure_lock_verified` 保持 `false`。
