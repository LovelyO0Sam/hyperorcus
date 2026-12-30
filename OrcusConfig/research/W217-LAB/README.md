# ORCUS H20 W217 / Crystal R42

实验固件，未实刷。保留 R42 和 W215 的 8 kHz、分频 1 接管条件，保留 TIMER131/DPPIC133/SPIM130 五相硬件 SensorLock 与 CC5 END 硬件捕获。W217 私有诊断版本 0x0220。Qiye-Theideamaker 原项目的非商业派生版本。

**OrcusUpdate.exe 只校验三个 HEX 和两份原厂程序，更新按钮只启动原厂 1.10，可能覆盖已刷版本。无法用它安装 W217。** 保留目录结构。Panel/Orcus217.exe 为 W217 诊断工具，W215/W216 请用旧面板。

同一实验系列提供一份本地社区实验构建的 W217/R42 固件更新器，位于
[`release/W217-R42-1.10-CUSTOM-UPDATER`](../../release/W217-R42-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的内置打包组件重新生成载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W217 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R42 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，请按实验固件流程评估兼容性。
生成入口为 [`Build-W217-R42-Updater.ps1`](../../release/W217-R42-1.10-CUSTOM-UPDATER/Build-W217-R42-Updater.ps1)。

离线交付目录为 [`release/W217-R42-1.10-OFFLINE`](../../release/W217-R42-1.10-OFFLINE/README.md)，含校验工具、面板、候选 HEX、证据与回退目录骨架。

## 实机基线

Baseline 两份文件来自 W215（不是 W217 的新实测）。无线长窗口 29.909 秒、197 组快照、7501.98 逻辑帧/秒，14895 次跨周期，错误与恢复增量均为零。逻辑帧加跨周期计数约为每秒 8000，符合错过比较点的现象。短窗口第四阶段跨周期更多，长窗口第二阶段更多。各阶段低八位差值为下限，诊断中继会增加无线负载。

## 改动与代价

- **中断优先级层级（针对无线跨周期与中断延迟）**：原厂鼠标 CPURAD 在运行态把 RF slot（IRQ 0x28）和 RF ACK（IRQ 0x2C）设为 0xE0，TIMER130（IRQ 0x1A2，延时解码挂在其向量）为 0xE0，SPI END（IRQ 0x1A5）为 0x80。原厂临界区大量使用 `BASEPRI=0x60`，会屏蔽这些 0x60–0xFF 的中断，导致 8 kHz 相位/END 路径可能被 USB、线程切换或 RF 中断拖延。W217 在 `arm_b` 写入 NVIC IPR：SPI END→0x00（最高）、TIMER130→0x20、RF slot/ACK→0x40（高于 USB 0x80 与 `BASEPRI=0x60`，低于传感器路径），停止时恢复 0xE0/0xE0/0xE0/0x80。该改动降低了相位比较与 SPI END 的抢占延迟，代价是 RF 中断不再能抢占 8 kHz 传感器路径，其对无线协议时序的净影响必须在实机测量。
- **五相触发点提前（针对全链路延迟）**：CC 从 32、416、768、1120、1616 调整为 32、416、688、960、1312 ticks。七字节运动读取由 1120 提前到 960（约 10 微秒），Bank07 复归由 1616 提前到 1312（约 19 微秒）。保留硬件 END 捕获、CC5 捕获判别与相位伺服，未测光学曝光。
- 以 16 MHz、最短周期 1991 ticks、短传输 57 ticks、长传输 137 ticks 建模。五段可用余量从 W216 的 327、295、295、359、350 变为 327、215、215、215、654 ticks；W214 为 295、279、279、343、430，W215 为 327、263、263、343、430。固定种子 8000 周期压力模型中 W217 各阶段零错过（模型注入延迟上限 212 ticks，低于 215 余量），但中间三段余量小于 W216，必须实机复测；该模型不代表实机吞吐。
- **有线/无线切换防卡死**：`slew208` 在中断屏蔽区比较当前传输状态 `0x2300E707` 与接管时保存值（状态区 `HW+0x69`），不一致时调用原厂系统复位例程 `0x0E06D1B0`（AIRCR.SYSRESETREQ），由设备自行复位重新初始化，替代原先需要人手拨动开关/重新上电的卡死路径。复位不保留 RAM 中的接管状态，复位后的接管取决于既有启动流程。
- 保留 W216 的重复 RF ACK 抑制（同源同序号、间隔小于 250 微秒不重置参考与待消费标记）、端点来源一致性检查、成对 DMA 快照与无线自检；接收器 R42 逐字节未改。
- 未改传感器寄存器配方、SPI 时钟、USB 报告格式或主机侧时序。所有测试与证据均为 Unicorn 离线模型，`physical_tested` 为 `false`。

## 构建与证据

在 OrcusConfig/research/W217-LAB 使用 `python -B release217.py` 重新构建离线目录（会运行 `regression.py` 的全部 20 组回归、生成面板与校验工具、打包并逐文件校验）。随后运行 `python -B build_updater_1.10.py --replace` 生成本地社区实验更新器。Evidence 目录含模拟结果、优先级/复位用例日志与基线文件。

`regression.py` 覆盖：rx/test41、native_expiry、usb41、firmware、test210、test_compare、test_loop、test_extra、test_diag、test_early_publish、test_fast0_wrap、test_copy8、test_copy8_heap、test_host、test_wireless_ref、coupled、audit214、deadline、replay215、test_updater。
