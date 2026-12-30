# ORCUS H20 W221 / Crystal R42

实验固件，未实机验证。基于 W220（无线传输切换修复）继续收敛无线参考闭环，保留 R42、8 kHz、分频 1 接管条件、TIMER131/DPPIC133/SPIM130 五相硬件 SensorLock、CC5 END 硬件捕获与 W219 抬起位屏蔽。W221 私有诊断版本 0x0224。Qiye-Theideamaker 原项目的非商业派生版本。

**OrcusUpdate.exe 只校验三个 HEX 和两份原厂程序，更新按钮只启动原厂 1.10，可能覆盖已刷版本。无法用它安装 W221。** 保留目录结构。Panel/Orcus221.exe 为 W221 诊断工具，旧版面板不可用于 W221 schema。

同一实验系列提供一份本地社区实验构建的 W221/R42 固件更新器，位于
[`release/W221-R42-1.10-CUSTOM-UPDATER`](../../release/W221-R42-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的内置打包组件重新生成载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W221 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R42 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，请按实验固件流程评估兼容性。
生成入口为 [`Build-W221-R42-Updater.ps1`](../../release/W221-R42-1.10-CUSTOM-UPDATER/Build-W221-R42-Updater.ps1)。

离线交付目录为 [`release/W221-R42-1.10-OFFLINE`](../../release/W221-R42-1.10-OFFLINE/README.md)，含校验工具、面板、候选 HEX、证据与回退目录骨架。

## 现场反馈

- W219/W220：无线回报率仍会跳到 6k 多（W220 已按方向处理有线/无线切换并忽略了过渡标记 4）。
- W215 实机长窗口遥测（`baseline/W215-radio-1798538057544728700.json`）：29.9 s、197 组快照，逻辑帧 7502/s，`wrap_total` 14895，`no_ref` 增量约 21 万（约 7000 次/秒），参考有效字节只在 0/2 间跳变，说明绝大多数 phase-0 END 消费参考时没有可用参考。

## W221 相对 W220 的改动

- **彻底移除 `ack208` 的 `RADIO_STATE` 门禁（针对无线掉 6k+）**：W219 要求 `0x23007A24` 起三字节全非零，W220 只移除了首字节、仍保留 `+1/+2`；但遥测里 `no_ref` 持续以约 7000 次/秒增长，参考建立极不稳定。W221 不再读取 `RADIO_STATE`：任何格式正确的 E1 ACK（长度 5、tag `0xE1`、seq 为 4 的倍数、phase ≤ 124）都交给 `ref208`；`ref208` 仍强制检查 HW magic/mode 3/`TRANSPORT=1`/`TICKS==8`/`DIVIDER==1`/GRTC 高位为零、序号差非零、Δt=500·n±120 µs，并抑制 250 µs 内同序号重复帧。跨周期或停帧时 `hw_wrap` 清零序号字和参考有效字节（`HW+0x24..0x27`，4 字节写覆盖 `0x26`）。
- **硬件 SensorLock 审计（未发现逻辑 bug，五相时序不变）**：逐条核对五相 `CC0..CC5 = 32/416/768/1120/1616`、DPPIC 通道 0/1 权限与只读探测、SPIM 事务长度（2 字节短写/7 字节读）、END 长度回查、phase-0 END 的 CC5 捕获、`slew208`（`(service+8)>>4` 抖动抵消、996 ticks 服务门限、30–34 µs 死区、35–94 µs 缩短 6 ticks、其余拉长 6 ticks、995/996 半周期唯一性）、`hw_wrap` 的跨周期处理与恢复路径，未发现直接丢帧的逻辑错误。按 16 MHz、最短周期 1991 ticks、SPI 短传输 57 ticks/长传输 137 ticks 计算，五段余量为 327/295/295/359/350 ticks；压力模型 8000 周期零错过。实机偶发跨周期对应的是 >18 µs 的无线中断/临界区延迟，不是代码边界错误；W218 起已恢复原厂优先级，仅 SPI END 提升到 0x20 并按保存值恢复。要再增大余量需在实机上重排相位或压缩每帧 5 次 SPI 事务（涉及传感器配方），本期未改。
- **说明**：W220 的传输切换方向处理（忽略过渡标记 4；无线→有线不主动复位；仅有线→无线调原厂完整复位入口 `0xE07085C`）保留。`ack208` 拦截 E1 帧后在恢复 PRIMASK/寄存器后跳回原厂 `0x230038ae`（反汇编确认原厂对 A8 帧本身也直接跳到该地址，因此不吞掉原厂 A8/重试流程；W220 的 `drop` 与之等价，W221 仅整理实现与注释）。
- 保留 W219 修复：运动 worker `dispatch` 在调用原厂运动回调前屏蔽样本抬起位；恢复 W201–W216 的抬起暂停解除条件；重复 RF ACK 抑制、端点来源一致性检查、成对 DMA 快照。接收器 R42 逐字节未改。
- 未改传感器寄存器配方、SPI 时钟、USB 报告格式或主机侧时序。所有测试与证据仍为离线 Unicorn 模型，`physical_tested` 为 `false`。

## 构建与验证

在 OrcusConfig/research/W221-LAB 运行 `python -B release221.py` 重新构建离线目录（执行 `regression.py` 全部 20 组回归、面板 `Orcus221.exe` 冒烟与校验器验证、打包并逐文件校验）；随后运行 `python -B build_updater_1.10.py --replace` 生成本地社区实验更新器。Evidence 目录含模拟结果与日志。

`test_wireless_ref`/`deadline` 的 W221 断言：把 `RADIO_STATE` 三字节全部清零后，合法的 4-SOF E1 序列仍发布参考（`valid=2`），坏节拍/重复/回绕仍按原规则拒绝；`test_loop` 保持传输状态序列与 `1→4→0`、`0→4→1` 方向复位断言。全部 20 组回归通过（`W221.hex` SHA-256 `dcf89947c7244b9446c4af223e65110da982ab7c6bdc762a5441a69e27015607`）。

## 附：Endgame 风格单文件驱动

`OrcusConfig/h20-driver/OrcusDriver.cs` 是独立的 WinForms 单文件配置器（`build_driver.py` 调用 .NET Framework 4 编译器输出 `OrcusH20Config.exe`），界面按 Endgame Gear OP1 8K v2 的 Basic / Advanced Sensor / Buttons / Button Mapping 四页与 Info/APPLY 布局实现；`Buttons` 页的左/右按钮 SPDT 下拉提供 GX Speed Mode / SPDT Safe / Off 三档，并映射到 ORCUS 1.10 的共用按键消抖值 0 / 2 / 4 ms（该固件没有独立双触点 SPDT 寄存器，只是按消抖时延近似，界面已注明）。`--demo` 离线预览，`--screenshot <png>` 导出界面。
