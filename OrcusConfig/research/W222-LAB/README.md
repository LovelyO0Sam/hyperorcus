# ORCUS H20 W222 / Crystal R42

实验固件，未实机验证。基于 W221（无线参考闭环 + 传输切换修复），保留 R42、8 kHz、分频 1 接管条件、TIMER131/DPPIC133/SPIM130 五相硬件 SensorLock、CC5 END 硬件捕获与 W219 抬起位屏蔽。W222 私有诊断版本 0x0225。Qiye-Theideamaker 原项目的非商业派生版本。

**OrcusUpdate.exe 只校验三个 HEX 和两份原厂程序，更新按钮只启动原厂 1.10，可能覆盖已刷版本。无法用它安装 W222。** 保留目录结构。Panel/Orcus222.exe 为 W222 诊断工具，旧版面板不可用于 W222 schema。

同一实验系列提供一份本地社区实验构建的 W222/R42 固件更新器，位于
[`release/W222-R42-1.10-CUSTOM-UPDATER`](../../release/W222-R42-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的内置打包组件重新生成载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W222 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R42 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，请按实验固件流程评估兼容性。
生成入口为 [`Build-W222-R42-Updater.ps1`](../../release/W222-R42-1.10-CUSTOM-UPDATER/Build-W222-R42-Updater.ps1)。

离线交付目录为 [`release/W222-R42-1.10-OFFLINE`](../../release/W222-R42-1.10-OFFLINE/README.md)，含校验工具、面板、候选 HEX、证据与回退目录骨架。

## 现场反馈

- W219/W220：无线回报率仍会跳到 6k 多（W220 已按方向处理有线/无线切换并忽略了过渡标记 4）。
- W215 实机长窗口遥测（`baseline/W215-radio-1798538057544728700.json`）：29.9 s、197 组快照，逻辑帧 7502/s，`wrap_total` 14895，`no_ref` 增量约 21 万（约 7000 次/秒），参考有效字节只在 0/2 间跳变。
- W221 实机 19.9 s 遥测（`W221-radio-1798548758840845000.json`）：逻辑帧 7917 Hz、跨周期 1685、`no_ref` 仍约 15 万，说明仅移除 `RADIO_STATE` 门禁后参考发布仍不稳定；W222 保留该修复并继续作为无线 6k 问题的候选基线。

## W222 相对 W221 的改动

- **新增私有配置页 8（GET/SET 魔数 0x7f58，schema 0x0225）**，供 `h20-driver` 使用：
  - `HW+0x7d` flags：bit1 = Force max Sensor fps；bits2-3 = CPI Downshift 模式（0 原厂、1 修复、2 写 `05:44=0x45` 禁用）；bit4 = SensorLock 禁用（自动接管与手动 arm 均遵循）；`HW+0x7e` = 帧率预设 id（0..12 → 8000..20000 fps）。
  - 帧率预设表（U, slow, fast）：8000=(20,5,5)、9000=(22,4,4)、10000=(20,4,4)、11000=(36,2,2)、12000=(33,2,2)、13000=(31,2,2)、14000=(29,2,2)、15000=(27,2,2)、16000=(25,2,2)、17000=(24,2,2)、18000=(22,2,2)、19000=(21,2,2)、20000=(20,2,2)。
  - CPI Downshift 修复写 `00:4E=0x03, 00:4F=0x1F, 00:51=0x03, 00:52=0x1F`（0x031F → (799+1)×50 = **40000 CPI**，PAW3955 最高 CPI；不是原厂 PAW3950 的 30000）；禁用写 `05:44=0x45`。
  - `cfg_apply` 在 `hw_sync_enter` 成功写入原厂同步表后执行；任一传感器写失败则 arm 返回失败。
  - GET 页 8 返回：w0 = flags | fpsId<<8 | mode<<16 | status<<24，w1 = fpsHz，w2 = 最高 CPI 40000，w3 = 降档目标 CPI（修复模式 40000，否则 0），w4 = U | slow<<8 | fast<<16。
  - 接收器中继（target=2）允许 page 8 GET/SET 以及 stop/arm/reinit（7f59/7f5a/7f5f）；GET 诊断页 3 仍仅限直连。
- **移除旧 W166 身份处理（`identity161`）**：非诊断 group1 命令直接回落原厂 handler，原厂配置读写不受影响；同时移除 page6 寄存器快照以腾出代码空间。诊断页保留 2/3/4/5/7/8。
- **五相定时保持 W221 已验证值** `32/416/768/1120/1616`，未改 SPI 时钟、USB 报告格式或传感器配方顺序。
- 保留 W221 的 `ack208` 无 `RADIO_STATE` 门禁、无线 4*n ACK 丢包容错、1024 ticks 半周期服务门限、传输切换方向处理与抬起位屏蔽。接收器 R42 逐字节未改。

## 离线验证

20 组鼠标/接收器回归全部通过（含新增 `sensor_cfg`：GET 默认值、ForceFPS+Downshift 修复写入传感器寄存器、`0x45` 禁用降档、SensorLock 禁用位与非法 flags 拒绝；`test_extra` 更新为允许中继 stop/arm、继续拒绝权限未开放的诊断页）。`W222.hex` SHA-256 `0741034c19361eb54de1b829d8a759761c0bf07995c7f2bbef9f31e95b9a5673`。

## 边界（必须如实保留）

- `physical_tested=false`、`exposure_lock_verified=false`、`wireless_phase_loop_verified=false`，直到实机证据支持。
- 帧计数、阶段跨周期、拒绝计数、Raw Input 到达率都不是 USB 总线速率或光学曝光到 USB 的真实延迟。
- 硬件 SensorLock 指 TIMER131/DPPIC133/SPIM130 五相硬件触发读，未证明逐次光学曝光身份。
- 不自动刷写、不打 ZIP、保留 `Recovery/` 与 `Previous/`。

## 附：单文件驱动

`OrcusConfig/h20-driver/OrcusDriver.cs` 是独立 WinForms 单文件配置器；发布物 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe` 只有单个 EXE。详见 [h20-driver/README.md](../../h20-driver/README.md)。
