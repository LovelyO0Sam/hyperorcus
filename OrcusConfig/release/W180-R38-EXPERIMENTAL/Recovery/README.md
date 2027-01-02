# W180 回退说明

W180 仅修改 ORCUS H20 8K 有线鼠标（37B0:0042）CPURAD，接收器无需更改；原厂 0.0.1.9
更新器容器与原厂镜像未改动。W180 未做硬件验证，属于实验固件。

- 优先回退稳定版 W134：`ORCUS-H20-W134-FIFO-MOUSE.exe`（对应 `W134-RELEASE.hex`）。
- 对照回退 W165：`ORCUS-H20-W165-MOUSE-ONLY.exe`（对应 `W165-CPURAD.hex`）。
- 原厂恢复：使用对应型号原厂 0.0.1.9 升级器（本目录若未包含 STOCK 包，请从 W166 发布的 Recovery 目录取得）。
- 刷写前确认唯一目标、稳定供电、不要中途断开；恢复后先用 `OrcusFactory166.exe` 或原厂工具只读核对身份。

注意：W180 的 `grant4` 会写 MRAM_11 PERIPHCONF 条目 161（`0x0E1FFD00..0x0E1FFD0F`）。
若新条目被 IronSide 拒绝导致鼠标不枚举，需通过 SWD 调试器（AP0 + DEBUGWAIT）把该行写回
`{0x5F9A0688,0x00030100,0xFFFFFFFF,0xFFFFFFFF}`（或整行 FF）后复位；本发布包不含 SWD 自动恢复工具。
