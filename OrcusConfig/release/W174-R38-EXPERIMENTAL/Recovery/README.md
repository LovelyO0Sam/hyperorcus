# W174 回退说明

W174 仅修改 ORCUS H20 8K 有线鼠标（37B0:0042）CPURAD，接收器无需更改；原厂 0.0.1.9
更新器容器与原厂镜像未改动。W174 为只读诊断固件，未做硬件验证。

- 优先回退稳定版 W134：`ORCUS-H20-W134-FIFO-MOUSE.exe`（对应 `W134-RELEASE.hex`）。
- 对照回退 W165：`ORCUS-H20-W165-MOUSE-ONLY.exe`（对应 `W165-CPURAD.hex`）。
- 原厂恢复：使用对应型号原厂 0.0.1.9 升级器（本目录若未包含 STOCK 包，请从 W166 发布的 Recovery 目录取得）。
- 刷写前确认唯一目标、稳定供电、不要中途断开；恢复后先用 `OrcusFactory166.exe` 或原厂工具只读核对身份。

W174 本身不写 PERIPHCONF；此前 W172/W173 写入的条目 174..176 仍在 MRAM 中，刷回旧固件不会移除。
若需要移除，需通过 SWD 把 `0x0E1FFD70..0x0E1FFD8F` 整行写回 `FF` 后复位。
