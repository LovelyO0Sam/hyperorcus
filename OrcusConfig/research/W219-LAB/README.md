# ORCUS H20 W219 / Crystal R42

实验固件，未实刷。基于 W218 的抬起后光标卡死修复版，保留 R42 和 8 kHz、分频 1 接管条件，以及 TIMER131/DPPIC133/SPIM130 五相硬件 SensorLock 与 CC5 END 硬件捕获。W219 私有诊断版本 0x0222。Qiye-Theideamaker 原项目的非商业派生版本。

**OrcusUpdate.exe 只校验三个 HEX 和两份原厂程序，更新按钮只启动原厂 1.10，可能覆盖已刷版本。无法用它安装 W219。** 保留目录结构。Panel/Orcus219.exe 为 W219 诊断工具，旧版面板不可用于 W219 schema。

同一实验系列提供一份本地社区实验构建的 W219/R42 固件更新器，位于
[`release/W219-R42-1.10-CUSTOM-UPDATER`](../../release/W219-R42-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的内置打包组件重新生成载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W219 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R42 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，请按实验固件流程评估兼容性。
生成入口为 [`Build-W219-R42-Updater.ps1`](../../release/W219-R42-1.10-CUSTOM-UPDATER/Build-W219-R42-Updater.ps1)。

离线交付目录为 [`release/W219-R42-1.10-OFFLINE`](../../release/W219-R42-1.10-OFFLINE/README.md)，含校验工具、面板、候选 HEX、证据与回退目录骨架。

## 现场证据（W218 无线卡死时通过接收器中继只读采集）

- 接收器中继页 7：`mode=3`，`frames` 约 6.0M 且以约 8000/s 增长，`errors=0`，`lifts_mod256=1`，`lift_pause=0`，`pending=0`。
- 页 4 计时：`rejected.lift=4003`（停止增长），`rejected` 其余原因中仅 `no_ref` 持续增长（无线参考未建立）；`unpaired`（`HW+0x7b`，位于 `RX[2]&0xF7==0xB7` 门禁之后）逐次读取持续变化。
- 说明五相触发、SPI 读取、长度校验与运动门禁都在 8 kHz 运行；解码调用持续发生。卡死发生在门禁之后的运动样本投递/原厂回调链，而按键和滚轮走独立报告路径所以仍正常。
- 卡死只由一次抬起事件触发（`lifts=1`）：抬起样本使 `lift_pause` 置位约 0.5 秒（4003 帧）后被清除，此后不再有运动样本变成光标位移。

## 修复内容（相对 W218）

- **解码后的运动样本不再向原厂回调传入抬起位（主要修复）**：自定义运动 worker 的 `dispatch` 在调用原厂运动回调（`0xE072D8C`）前把样本第 1 字节（lift 位）强制写 0。原厂回调只在末尾用该位进入抬起状态机（`0xE06A0A4`：置 `0x2300BA50` 标志并 `k_sem_give(0x230092EC)`，会触发调度切换）；在原厂线程被 W2xx 自建 worker 替换、且抬起位由自建 fifo 令牌注入的条件下，该分支被怀疑导致运动投递链停止，而 `frames`/门禁/解码计数照常增长。W219 仍由自建路径用真实采样字节（`RX[1]` bit3、bit7）维护 `HW+0x6A` 抬起暂停与 `lifts_mod256` 计数，只屏蔽交给原厂回调的副本。若启动前原厂遗留 `0x2300BA50=1`，首个屏蔽样本会走原厂非抬起分支将其清零。
- **恢复 W201–W216 的抬起暂停解除条件**：W218 曾放宽为任意门禁通过且 bit3=0 的样本即清除暂停，可能在鼠标仍在空中时恢复 `07:40` 脉冲。W219 恢复为要求 bit3=0 且 bit7=1 的有效落面运动样本才清除 `lift_pause`；放回后需要一次新的运动样本（与 W202 以来原设计一致）。
- **保留 W218 的其余修复**：只将 SPI END 优先级提到 `0x20`（停止时按保存值恢复），TIMER130/RF 优先级保持原厂；五相触发点 `32、416、768、1120、1616` ticks；`slew208` 检测到 `0x2300E707 & 3` 传输切换时调用原厂系统复位 `0x0E06D1B0`，避免有线/无线切换卡死。
- 保留 W216 的重复 RF ACK 抑制、端点来源一致性检查、成对 DMA 快照与无线自检；接收器 R42 逐字节未改。
- 未改传感器寄存器配方、SPI 时钟、USB 报告格式或主机侧时序。所有测试与证据仍为离线 Unicorn 模型，`physical_tested` 为 `false`。

## 构建与证据

在 OrcusConfig/research/W219-LAB 使用 `python -B release219.py` 重新构建离线目录（运行 `regression.py` 全部 20 组回归、生成面板 `Orcus219.exe` 与校验工具、打包并逐文件校验）。随后运行 `python -B build_updater_1.10.py --replace` 生成本地社区实验更新器。Evidence 目录含模拟结果与日志。

`regression.py` 覆盖：rx/test41、native_expiry、usb41、firmware、test210、test_compare、test_loop、test_extra、test_diag、test_early_publish、test_fast0_wrap、test_copy8、test_copy8_heap、test_host、test_wireless_ref、coupled、audit214、deadline、replay215、test_updater。`test_loop` 新增 `dispatch` 抬起位屏蔽用例（真实回调桩接收到的第 1 字节恒为 0，令牌 128 时不调用回调），`test210`/`test134` 相应更新了回调输出期望。
