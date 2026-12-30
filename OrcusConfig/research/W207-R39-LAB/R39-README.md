# Crystal 8K 接收器 R39 · CRCOK 硬件 RF 捕获实验（无线 SensorLock 方向）

适用于 37B0:0036 Crystal 8K 接收器，原厂 0.0.1.9，仅改接收器 CPURAD，CPUAPP 保持原厂。
基于 R38（软件 SOF 时间戳 + 软件 RF 捕获 + 有界租约/ACK 相位反馈），新增 R17C 的 CRCOK 硬件捕获：
- 启动时在原 TIMER131 初始化区（0xE0B1B50）检查位图/CHEN/PUBLISH/SUBSCRIBE/分频，通过后申请 DPPIC020 ch3，
  RADIO.PUBLISH_CRCOK → TIMER020.SUBSCRIBE_CAPTURE[7]（CC7 硬件捕获 CRCOK 时刻），并置状态标志。
- R38 tail 的软件 TASKS_CAPTURE[5]/CC5 替换为读取 CC7 硬件捕获（并清 CC7），其余相位/租约/ACK 反馈逻辑不变。
- setup 检查失败时不申请硬件通道，CC7 保持 0，tail 因范围检查拒绝样本（无 RF 反馈，原厂无线链路不受影响）。

**未实机验证（model_only）**。硬件访问可能导致故障、失联或无法进入升级模式；刷前务必保留 Recovery。
若刷入后无线掉链、光标异常或无法连接：先断电重插；仍异常时用 Recovery/CRYSTAL-8K-R38-RECEIVER-ONLY.exe
刷回 R38，或用 Recovery/STOCK-receiver.exe 刷回原厂 0.0.1.9。刷写过程中保持 USB 连接。

建议配合 W206 鼠标（无线模式启用硬件 SensorLock）测试；先核对接收器能正常连接/移动，再观察无线 8K 是否稳定。
离线验证：test39.txt（setup 守卫/冲突/成功写入，tail 读取 CC7 而非 CC5）。
