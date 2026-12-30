# Crystal 8K R2 USB 队列异常退出保护（接收器独立实验包）

R2 = 已交付R1 + CPURAD唯一1字节差分（flash 0x0E0C3F18，RAM 0x23001BFC 的 BLS 从失败直接返回改为原有 BASEPRI 恢复路径）。当 USB 队列容量异常/未初始化，原代码返回0却可能遗留0x60中断屏蔽；现在恢复调用前状态。正常报文16字节、容量25不触发，正常路径没有添加任何指令，不是已经实测的延迟改善，也不是 SensorLock。现有R1优化保留，CPUAPP 原厂HEX字节不变，无协议变化，无新硬件资源，无0xAA发送器或ACK owner修复；鼠标不需要更新。若没有异常，不建议仅为此保护频繁刷机。

## 手动测试（可选，未做实机刷写验证）
1. 只针对 LAMZU ORCUS Crystal 8K 0.0.1.9（接收器 App USB ID 37B0:0036、BL 37B0:0037）。先保存/记录现有配置、确保另一只鼠标或键盘可用，关闭配置软件，拔掉无关升级设备。接收器直接插稳定USB口，鼠标退出有线模式。不要运行其它型号的升级器。
2. 使用 `Get-FileHash -Algorithm SHA256 .\CRYSTAL-8K-R2-RECEIVER-ONLY.exe` 与 `SHA256SUMS.txt` 比对，解压完整目录。运行该文件，确认升级器显示 R2 和目标接收器，手动点击 Update；不要中途拔接收器或断电。若识别不符或错误，停止，不连续反复刷写。
3. 如 PASS，关闭升级器，按提示重插接收器，检查无线重连、移动、按键、滚轮、1/2/4/8k、睡醒和正常有线/无线切换。对比设置一致的测试，不认为PASS意味着实际延迟降低。
4. 异常时优先用 `recovery-r1/` 的上一版接收器手动包，或 `recovery-beta10/`、`recovery-beta7/` 的对应接收器包。只恢复接收器；鼠标沿用现有版本。恢复安装包已做内容与哈希、归档检验，实际降级尚未执行。不要刷写bootloader、不要切换其它设备。

技术复现：`D:\SuperLamzu\.venv\Scripts\python.exe -B phase_receiver_usb_guard.py` 是纯离线旧/新真实Thumb回归。`phase_receiver_usb_guard_package.py` 为独立打包流程（会拒绝覆盖已存在输出）。具体测试数量、实际差分及校验在 `R2-manifest.json`。没有任何实机操作或新注册表/设备配置写入。