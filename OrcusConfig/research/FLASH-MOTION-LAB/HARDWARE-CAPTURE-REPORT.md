# FLASH-MOTION-LAB — ORCUS ZERO 原厂 MOTION 硬件边沿捕获研究报告

基线：`DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex`，SHA-256
`a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed`。
匹配 SDK：`sdk-zephyr@1612683d4010`（Zephyr v4.1.99-1612683d4010 / NCS v3.1.0-6c6e5b32496e），
`west.yml` 锁定 `sdk-hal_nordic@2f5d4e5868ab573eac932fa4bc142565073c3c04`（nrfx）。
证据分级：**V** 从原厂 HEX / 固定版本 SDK 直接读出；**D** 厂商文档；**H** 附理由的推断；**U** 实机未知。
全部脚本离线运行，未访问 HID、未刷写、未修改 SPU/UICR/PPIB/安全服务。

## 1. 实质进展（相对 W54）

**唯一合法候选 DPPI 通道被收紧为 channel 3，不再是“软件分配器碰巧选到 3”。**
这是把原厂 ROM 的 GPPI 记录表与精确版本 nrfx 的连通规则交叉推导得到的：

| 记录（ROM 地址） | DPPIC | 软件分配位图 RAM | publish mask | subscribe mask | PPIB |
|---|---|---|---|---|---|
| DPPIC130 (`0x0E089DA4`) | `0x5F922000` | `0x230074E4` | `0xFF` | `0xFF` | — |
| DPPIC132 (`0x0E089DBC`) | `0x5F991000` | `0x230074E0` | `0x05` | `0x08` | — |
| DPPIC134 (`0x0E089DD4`) | `0x5F9B1000` | `0x230074DC` | `0x05` | `0x08` | — |
| DPPIC020 (`0x0E089DEC`) | `0x53022000` | `0x230074D8` | `0x3F` | `0x3F` | `0x53023000` |
| IPCT130 (`0x0E089E04`) | `0x5F921000` | `0x230074EC` | `0xFF` | `0xFF` | — |
| IPCT020 (`0x0E089E14`) | `0x53024000` | `0x230074E8` | `0xFF` | `0xFF` | — |

对照 `sdk/nrfx_gppi_dppi_ppib.c` 的 `local_connection_create()`：GPIOTE130（APB130）与 GRTC（APB132）同属 Global domain 且都不是 main APB，路径必须经 main APB（DPPIC130），三处 DPPIC 使用**同一通道号**；候选通道为
`DPPIC130.pub & DPPIC130.sub & DPPIC132.sub & live_mask130 & live_mask132`。
用 E2 只读实机快照（`0xFB` / `0x0D` / `0x09` / GRTC free `0x6080`）代入后，交集为 `0x08`，即**只有 channel 3**。同一交集对 GPIO→TIMER132（DPPIC134）也只给出 channel 3，因此这两条路线互斥，不可能同时跑“时间戳 + 计数”双路。这解释了 W54 的冲突观察，并给出原因（V+D+H）。

ORCUS 的 DPPIC130 掩码 `0xFF/0xFF` 明显宽于 HyperDrako DK 的 `0x3F/0x05`（`chain_sync_static.md` §1），进一步证实板级授权不可移植。

**GRTC 捕获通道归属有更强的静态支撑（V+D+H）。**
离线重放原厂 `0x0E07B078` 得到 `0x0BAD0000`，并写出 `GRTC+0x11C/0x134/0x138/0x13C = 0`，即 `EVENTS_COMPARE[7/13/14/15]`，对应代码常数 `0xE080`。E2 实机 `GRTC free = 0x6080` 表明 CC15 已被原厂运行时占用，余下 **CC7 / CC13 / CC14**。匹配 HAL（`sdk/nrf_grtc.h`）给出 `CC[n]` 52 位读法（先 `CCH` 后 `CCL`）与 `SUBSCRIBE_CAPTURE[n] = GRTC + 0x80 + 4n`、`CC[n] = GRTC + 0x520 + 16n`。
推论（H，非实机证明）：CPURAD 已能写 CC7/13/14 的事件与比较寄存器，说明这些 CC 的 SPU 归属很可能已包含 CPURAD；但 `SUBSCRIBE_CAPTURE` 的实际捕获权限仍需一次授权只读确认。

**SPI START/END 的硬件边沿路线被排除，但 END 中断是合法锚点（V+D）。**
离线重放原厂 `0x0E06D820`（SPIM130）得到 `INTENSET(0x304)=0x4`（END）、`ENABLE(0x500)=0x7`、`PRESCALER(0x52C)=0x2`、`PSEL` 与 `ORC=0xFF`，**对 `SUBSCRIBE_*(0x80..0xDF)` 与 `PUBLISH_*(0x180..0x1DF)` 零写入**；原厂镜像中 `0x5F9A1000`（DPPIC133）既无记录也无对齐字面量。SPIM130 位于 APB133，GRTC 位于 APB132，因此 CPURAD 上没有 `SPIM130 EVENTS_END → DPPI → GRTC` 的合法硬件路径。可用的合法替代是 SPIM130 END IRQ 421（`sdk/nrf54h20.dtsi`）中软件读取 GRTC SYSCOUNTER（52 bit）作为停帧/恢复锚点。

**SPU 与 IPC 边界（V+D）。**
NCS 3.1.0 `abi_compatibility.rst` 明确：IronSide SE v22.2.0+14 起全局 SPU 默认 owner 为 APPLICATION，必须用 `UICR.PERIPHCONF` 显式授予 radio core 全局外设访问；`ug_nrf54h20_ironside.rst` 说明 PERIPHCONF 由 IronSide SE 在启动时按 allow-list 写 SPU/PPIB/IPCMAP 并读回校验。因此 PPIB 桥向、GPIOTE/DPPIC/GRTC 通道 SPU 归属**只能由安全域一次性配置**，CPURAD 不可写、也不可用 `ipc_to_sysctrl` 查询：`ug_nrf54h20_architecture_ipc.rst` 列出 System Controller 服务仅为时钟/MRAM/DVFS/温度/L2CACHE/功率输出，不是 SPU 查询服务。W54 的 boot-report 版本线索在匹配版本 NCS 3.1.0 文档里确认存在（RAM20，含 IronSide SE 版本、UICR 错误描述），但原厂 CPURAD 镜像无 `0x4D69546F` 魔数或 DK boot-report 地址字面量，ORCUS 映射仍为 U。

## 2. 合法捕获路径（条件式，未启用）

```
P0.08 (MOTION, active-low; DIR bit8=0, PIN_CNF[8]=0x0C, SENSE=off; E2 实机)
  │  nrfx_gpiote.c gpiote_input_configure(p_pull_config=NULL, p_handler=NULL,
  │      trigger=HITOLO, p_in_channel=ch) -> 仅写 GPIOTE130 CONFIG[ch]
  ▼
GPIOTE130 CONFIG[ch] = 0x20081 (MODE=Event, HiToLo, PSEL=8)
  │  EVENTS_IN[ch] -> PUBLISH_IN[ch] = 0x80000003 (GPIOTE130 + 0x180 + 4*ch)
  ▼
DPPIC130.ch3 (main APB) ── PPIB (secure-domain UICR) ── DPPIC132.ch3
  │  两控制器 CHENSET bit3；软件分配位图 0x230074E4/0xE0 扣 bit3
  ▼
GRTC SUBSCRIBE_CAPTURE[cc] = 0x80000003 (GRTC + 0x80 + 4*cc), cc ∈ {7,13,14}
  │  TASKS_CAPTURE[cc] 锁存 52-bit SYSCOUNTER 到 CC[cc] (GRTC + 0x520 + 16*cc)
  ▼
SPIM130 EVENTS_END (IRQ 421, stock INTENSET bit2) 读 GRTC SYSCOUNTER 作为停帧锚点
```

前置硬条件（全部 U，必须由用户在授权实验中逐项确认，缺一即停）：
1. GPIOTE130 专属事件通道空闲且 SPU 归属 RADIOCORE；原厂分配掩码基址 `0x230074CC`（P0 实例索引 1 → `0x230074D0`），代码固定候选掩码 `0xFB`（排除 bit2），E2 未读实际值。
2. DPPIC130.ch3、DPPIC132.ch3 的 `CHEN` 与 SPU 归属、PPIB 130→132 方向已在 UICR.PERIPHCONF 授予 CPURAD。
3. 选定 GRTC CC 的 `CCEN`/`SUBSCRIBE_CAPTURE` 捕获权限与 `EVENTS_COMPARE` 一致。
4. `GPIOTE130.LATENCY` 全局寄存器不可改（影响其他用户）；P0.08 `PIN_CNF[8]`/`DIR` 不改写；不配置 GPIOTE 中断；不占用 DPPIC130.ch2 / DPPIC134.ch2（原厂 TIMER132→P2.07 输出正在使用）。

## 3. 停帧恢复与逐帧投票契约

`capture_contract.py` 给出 544 组离线状态机/故障注入，0 次 MMIO：
- **ARM 门禁**：精确 lease epoch、channel 3、CC∈{7,13,14}、8 项寄存器读回完全匹配、P0.08 pin metadata 无占用、SPIM130 END 已使能。
- **边沿新鲜度**：`EVENTS_IN` 事件计数必须恰为 1（无丢边/重复）；GRTC CC 52 bit 高先低后高一致；`(now - ts) & ((1<<52)-1) < 125 µs`；epoch 未撤销。任一失败立即拒绝，不把旧边沿交给 U 执行器。
- **停帧恢复**：任何结束路径先撤销 pending U；U 写入仅在 `owner=1` 且 RF idle 且已接受新鲜边沿时预约；恢复义务（restore debt）跨帧保留，不因实验停止而清零；端点清除（PUBLISH/SUBSCRIBE/CHEN/CCEN/CONFIG 读回）与快照恢复都确认后才允许归还 lease，否则进入 QUARANTINE 并要求重新上电，禁止把可能被污染的资源交回原厂分配器。
- **硬件锚点而非纯软件看门狗**：窗口以 SPIM130 END 与 GRTC SYSCOUNTER 界定时序；单 CC 只能给出“最后一次捕获时刻”，不能推断捕获次数或每帧覆盖率。

## 4. 仍然无法回答的关键问题（U / 非实机证实）

1. **板级授权**：UICR.PERIPHCONF / SPU_FEATURE_{GPIOTE_CH,DPPIC_CH,GRTC_CC,GPIO_PIN} / PPIB 方向、IPCT 通道连接均未实机读出，且当前无已文档化且已授权的非侵入读取接口。
2. **P0.08 是否逐曝光帧触发**：PAW NEXT I 的具体型号、MOTION 引脚与曝光帧的 1:1 关系、边沿→曝光相位传递函数均未证实。PAW3950/3955 的 MOTION 在数据非零时拉低、SPI 读后清除，因此静止/低运动时不会有每帧边沿。XBAB SensorLock（有线 37 µs / 无线 80 µs）依赖对传感器帧时序的固件控制，而 ORCUS 上不存在已验证的等价控制接口。
3. **完整 SensorLock**：需要逐帧曝光相位反馈 + 可控帧相位执行器 + 与 USB/RF 时隙的共同基准；仅凭 GPIOTE→GRTC 捕获或 P0.08 电平采样**不能**宣称实现完整 SensorLock 或最低延迟。

## 5. 参考与溯源

- 原厂固件：`bin/source/firmware/ORCUS/mouse/DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex`（由 `bin/stock` 原厂自解压包核对 SHA-256）。
- 精确版本 SDK 文件保存在 `sdk/`，来源 `nrfconnect/sdk-zephyr@1612683d4010`、`nrfconnect/sdk-nrf@v3.1.0`、`nrfconnect/sdk-hal_nordic@2f5d4e5868ab573eac932fa4bc142565073c3c04`。
- 对照项目：`D:/code/hyperdrako/out/analysis/chain_sync_static.md`、`sensor_paced.md`、`sensor_phase.md`；`ChuJianXx/v6s-research`；`OpenMouse-Project/mouse-protocol`；`Nuitfanee/PAW3950-PAW3955-Frame-Sync`；`Qiye-Theideamaker/ViperV3Pro-OpenConfig` 与 `ViperV4Pro-OpenConfig`；`qimosakuyu/ViperV3ProFirmwareTools`；`Nuitfanee/SuperLamzu`；XBAB Tech《SensorLock - minimizing timing jitter and latency simultaneously》(https://xbabtech.com/blog/sensorlock/)。
- 项目内已证实边界：`PHASE_EDGE_NEXT.md`、`PHASE_OB_E*/E7_LIVE_RESULTS.md`、`E5_LIVE_RESULTS.md`、`research/W54-R27/UPSTREAM-W53.md`、`MOTION-PHASE-COVERAGE.md`。
