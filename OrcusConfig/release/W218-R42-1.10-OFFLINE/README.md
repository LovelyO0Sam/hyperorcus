# ORCUS H20 W218 / Crystal R42

实验固件，未实刷。基于 W217 的稳定性修复版，保留 R42 和 W215 的 8 kHz、分频 1 接管条件，以及 TIMER131/DPPIC133/SPIM130 五相硬件 SensorLock 与 CC5 END 硬件捕获。W218 私有诊断版本 0x0221。Qiye-Theideamaker 原项目的非商业派生版本。

**OrcusUpdate.exe 只校验三个 HEX 和两份原厂程序，更新按钮只启动原厂 1.10，可能覆盖已刷版本。无法用它安装 W218。** 保留目录结构。Panel/Orcus218.exe 为 W218 诊断工具，旧版面板不可用于 W218 schema。

同一实验系列提供一份本地社区实验构建的 W218/R42 固件更新器，位于
[`release/W218-R42-1.10-CUSTOM-UPDATER`](../../release/W218-R42-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的内置打包组件重新生成载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W218 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R42 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，请按实验固件流程评估兼容性。
生成入口为 [`Build-W218-R42-Updater.ps1`](../../release/W218-R42-1.10-CUSTOM-UPDATER/Build-W218-R42-Updater.ps1)。

离线交付目录为 [`release/W218-R42-1.10-OFFLINE`](../../release/W218-R42-1.10-OFFLINE/README.md)，含校验工具、面板、候选 HEX、证据与回退目录骨架。

## 修复内容（相对 W217）

- **撤回 W217 的 NVIC 优先级层级改动（主要修复）**：W217 把 TIMER130 提到 `0x20`、RF slot/ACK 提到 `0x40`、SPI END 提到 `0x00`。原厂鼠标 CPURAD 使用 `BASEPRI=0x60` 保护运动、传输与射频共享状态，原厂把所有外设中断放在优先级数值 ≥ `0x60`，因此 `BASEPRI=0x60` 临界区可以屏蔽它们。W217 把 TIMER130/RF 提到 `0x60` 之上后，这些原厂临界区不再能屏蔽对应 ISR，原厂状态机与运动/射频处理可被重入抢占；这会在抬起、切换传输等触发原厂状态更新的时刻造成状态破坏或挂死，表现为“光标不动”。W218 恢复 W216 行为：只把 SPI END (`0xE000E5A5`) 从保存值改为 `0x20`，停止时写回保存值；不修改 TIMER130 (`0xE000E5A2`) 与 RF slot/ACK (`0xE000E428/0xE000E42C`) 的优先级。
- **撤回 W217 的五相比较点改动**：CC 恢复为 `32、416、768、1120、1616` ticks（W216 时序）。W217 的 `32、416、688、960、1312` 将中段余量压到 215 ticks，虽通过模型扫描但低于已有实机版本使用的余量；W218 恢复为模型余量 `[327,295,295,359,350]`，与 W216 相同，并大于 W215 的 `[327,263,263,343,430]`。代价是运动读取回到 1120（相对 W217 推后 10 微秒）；W217 的延迟实验需在稳定性确认后重新逐项验证。
- **抬起暂停（lift_pause）解除条件放宽**：原逻辑在传感器运动字节 bit3=0（已放回表面）时仍要求 bit7=1（新的运动数据）才清除暂停并恢复 `07:40` 同步脉冲。若落回表面后的首个有效样本为静止/无新运动（bit7=0），或该样本被丢失，暂停可能长期保持，传感器持续报告抬起样本并抑制光标。W218 改为：只要收到通过 `RX[2]&0xF7==0xB7` 门禁且 bit3=0 的有效样本，就清除 `lift_pause`；若仍处于抬起状态，后续 bit3=1 样本会再次置位，不会失去抬起检测能力。相应更新了 `test210.py` 的 0x24 用例期望。
- **保留有线/无线切换自动复位**：`slew208` 在中断屏蔽区比较 `0x2300E707 & 3` 与 arm 时锁存在 `HW+0x69` 低两位的传输值；不一致时调用原厂系统复位例程 `0x0E06D1B0`（AIRCR.SYSRESETREQ）。`HW+0x69` 同时在高 3 位保存 SPI END 原优先级，停止时先屏蔽低 5 位再写回，兼容动态原厂值。
- 保留 W216 的重复 RF ACK 抑制、端点来源一致性检查、成对 DMA 快照与无线自检；接收器 R42 逐字节未改。
- 未改传感器寄存器配方、SPI 时钟、USB 报告格式或主机侧时序。所有测试与证据仍为离线 Unicorn 模型，`physical_tested` 为 `false`。

## 构建与证据

在 OrcusConfig/research/W218-LAB 使用 `python -B release218.py` 重新构建离线目录（运行 `regression.py` 全部 20 组回归、生成面板与校验工具、打包并逐文件校验）。随后运行 `python -B build_updater_1.10.py --replace` 生成本地社区实验更新器。Evidence 目录含模拟结果与日志。

`regression.py` 覆盖：rx/test41、native_expiry、usb41、firmware、test210、test_compare、test_loop、test_extra、test_diag、test_early_publish、test_fast0_wrap、test_copy8、test_copy8_heap、test_host、test_wireless_ref、coupled、audit214、deadline、replay215、test_updater。
