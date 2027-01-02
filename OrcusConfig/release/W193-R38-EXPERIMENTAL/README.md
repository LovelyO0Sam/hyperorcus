# ORCUS H20 8K 有线 W193 实验固件

适用于 37B0:0042，原厂 0.0.1.9。只改鼠标 CPURAD。未做实机验证。保持 W192 的 TIMER131 → DPPIC133 → SPIM130、GPIO P0.07 软件片选和 7 字节读取。feed 不写同步配置，不切 Bank，尚未启用曝光锁定。

## DMA 对照

原厂初始化和 poll 离线执行得到 TX 0x2FC0E800、RX 0x2FC0E814。W193 核对 [0x2300BB7C] 和 [0x2300BB78] 后使用这两个缓冲。地址不符或 SPI 忙时拒绝接管。原厂模式下，IRQ 在 END 保存最近一次符合指针和 0x16 条件的收发数据。feed 模式下，IRQ 在 END 保存 RX，只有双向 AMOUNT 都为 7 且 RX[2] 为 B7/BF 才计入 decoded，并调用 0xE07EEE0(RX+1,6)。

## 实机采集

刷写有风险，请先准备备用鼠标和 Recovery。仅在确认设备匹配后使用 Mouse/ORCUS-H20-W193-MOUSE-ONLY.exe。重新连接后先确认原厂路径能移动光标。在发布目录运行以下命令，采集期间持续移动鼠标。

~~~powershell
python.exe Tools/w167_diag.py snapshot
python.exe Tools/w167_diag.py compare --yes > W193-compare.json
~~~

snapshot 只读。compare 先读原厂快照，再启动 feed 约两秒，最后在 finally 中请求 stop。若进程中断、设备超时或光标未恢复，请执行下列命令，必要时重新插拔。

~~~powershell
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py reinit --yes
~~~

- before.stock_tx、stock_rx 是原厂 END 缓冲，最多显示 9 字节，按 AMOUNT 截断。feed.stock_rx 仍是上次原厂快照。feed.stats.feed_rx 是硬件触发的最近一帧，按线序显示。
- 比较 start 和 feed.stats 的 frames、decoded 增量。decoded 只表示调用解码器的次数。还需观察光标及 stopped.mode 是否回到 0。
- changed 列出两次实时寄存器读数的差异。GET 4 为原厂 END 快照，GET 5/6 分页读取配置、DMA 和 GPIO，时间点不同。P0_OUT 是输出锁存值，无法证明引脚波形。若仍无有效帧，需用逻辑分析仪核对 CS、SCK、MOSI 和 MISO，特别是 CS 建立时间与帧间高电平宽度。
- 原厂配置事务、模拟中断和 USB 队列测试见 Evidence/test193.json。离线注入 RX 无法验证实机 DMA 可见性或传感器返回值。

更新器 SHA-256 为 `f4847266e8a1fb96fd5768089c3e9723f69fce8c5afed6da56c5691a6dbeb294`。完整文件哈希见 SHA256SUMS.txt。
