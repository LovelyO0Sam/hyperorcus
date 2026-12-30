# W200 回退说明

W200 仅修改 ORCUS H20 8K 有线鼠标（37B0:0042）CPURAD，接收器无需更改；原厂 0.0.1.9
更新器容器与原厂镜像未改动。W200 已做有线接管及停止测试，属于实验固件。

- 优先回退稳定版 W134：`ORCUS-H20-W134-FIFO-MOUSE.exe`（对应 `W134-RELEASE.hex`）。
- 对照回退 W165：`ORCUS-H20-W165-MOUSE-ONLY.exe`（对应 `W165-CPURAD.hex`）。
- 原厂恢复：使用对应型号原厂 0.0.1.9 升级器（本目录若未包含 STOCK 包，请从 W166 发布的 Recovery 目录取得）。

若 `feed` 后光标不动，运行 `reinit --yes` 或 `stop`（强制 Bank0 并重放原厂传感器配置）。
