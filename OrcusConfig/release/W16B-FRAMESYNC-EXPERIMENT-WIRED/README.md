# ORCUS H20 8K 有线 W16B 实验

仅用于本项目匹配的 0.0.1.9 鼠标。基于精简原厂分支，覆盖 W15/W17，无接收器改动。尚未在实机上运行。先准备备用输入设备，备份设置，确认可进入厂商更新模式。回退需要更新器能识别设备，不能保证救砖。

1. 核对 W16-manifest.json 的 SHA-256。接好有线鼠标，移除接收器。手动运行名称含 W16B 的 MOUSE-ONLY 更新器。不要运行回退文件作为安装步骤。
2. 重新连接后先验证原生移动、按键、滚轮及 8000 Hz 配置，关闭其它配置工具。在此目录 PowerShell 运行下列命令，每行单独执行。仅在 W16B 上使用。
   
       .\W16-Control.exe status
       .\W16-Control.exe enable
       .\W16-Control.exe status

3. 在鼠标垫上持续移动，多次读取 status。active=1 且 compare_owned=timebase=1、fault=0、cycles 持续增长才表示软件调度运行。status=3 单独只表示已经配置。cycles 为本次上电累计完成的周期数，不代表新曝光次数。exits 是撤销比较通道的累计次数。
4. 测试静止、抬鼠、重新放置。低质量、抬起、异常模式、静止且质量连续相同 16 次或时序故障会退出实验并请求恢复快照。首次等待 SOF 的上限是 16 次原生 CC0 回调，取得时基后连续 3 次边界未更新 SOF 会退出。若中断完全停止，计数不会推进。恢复后 fault 可能保留，确认原生移动恢复后才手动再次 enable。没有自动重启。
5. 结束前执行 .\W16-Control.exe disable，再执行 status。确认 active、request、queued、snapshot、compare_owned、timebase 均为 0。若持续 pending、status=4、无响应或掉报，请停止实验，断电重连，保持默认关闭。按需手动运行 RECOVERY-W15-MOUSE-ONLY.exe 或 RECOVERY-ORCUS-STOCK-MOUSE.exe。

目标为相对本地周期起点 46、50 µs 发 C0 41 和 C0 40，91 µs 发 16，保持 CS，96 µs 发八个 FF，106 µs 检查完成。使用比较中断和分段 DMA，实际 START 有软件开销。没有 END 或 STOPPED 证据时不会强制解锁总线，可能需要断电。请同步记录 USB SOF、CS、SCK、MOSI、MISO、USB IN 和 status 输出，检查命令间隔、读间隙及是否漏周期。离线回放不验证物理间隔、传感器曝光、真实队列或中断预算。参考 Nuitfanee 公开方案，ATK 1.1.9 仅佐证命令字节。
