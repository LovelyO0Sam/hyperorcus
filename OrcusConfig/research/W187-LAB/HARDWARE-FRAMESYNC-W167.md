# W167 硬件 FrameSync 调研与原型报告

日期：2026-12-28　基线：W166（鼠标 W166 / 接收器 R38）　性质：离线源码、原厂镜像回放与 Unicorn 模型；
**未刷写、未接触真机、未测量引脚波形或曝光相位**。

## 1. 结论

1. **DPPIC133 归属**：ORCUS 原厂 CPURAD 镜像中没有 DPPIC133（`0x5F9A1000`）的 nrfx 记录或对齐字面量；
   原厂 nrfx DPPI 表只有 DPPIC130/132/134/020。同一 nRF54H20 平台上 HyperDrako 的实机 `chainprobe`
   已证明：没有 UICR PERIPHCONF 授权时，向 DPPIC133 `CHENSET` 写位后 `CHEN` 仍为 0。其追加条目
   `{0x5F9A0680, 0x00030100}` 授予 DPPIC133 CH0；CH1/CH2 对应 `0x5F9A0684/688`。
   ORCUS 的 vendor PERIPHCONF 表与 HyperDrako 板不同（引脚不同），因此**不能假设 ORCUS 已有或可直接
   套用 HyperDrako 的 FNV 门禁**。W167 新增只读 `grant` 页与自恢复 `probe` 页，用本机读数确认实际
   可置位通道位图；固件不写 PERIPHCONF。
2. **TIMER131**：鼠标原厂只用 TIMER130 做读定时；TIMER131（`0x5F9A3000`，IRQ419 默认入口 `0xE075985`）
   在鼠标 CPURAD 中空闲。接收器 CPURAD 的 TIMER131 才是 SOF 定时器（另一镜像，不能混淆）。
   W167 bench 临时接管 TIMER131，停止时清零恢复。
3. **硬件片选布线**：ORCUS SPIM130 原厂 `PSEL.CSN=0xFFFFFFFF`，片选由 GPIO **P0.07** 软件控制
   （`0x5F938004` OUTCLR / `0x5F938008` OUTSET bit7；W166/`spi.py` 与 `cs.py` 均验证该写序列）。
   SPIM130 支持硬件 CSN（`SPIM130_FEATURE_HARDWARE_CSN_PRESENT=1`，核心 16 MHz，最高 8 Mbps）。
   PSEL.CSN 必须在 `ENABLE=0` 时写（HyperDrako plan/63 §9 实测：使能时写回读 `0x1FF` 被拒）；P0.07 对应
   PSEL 值 `0x07`（HyperDrako 板 P2.07 为 `0x47`）。`CSNPOL=0`（低有效）、`CSNDUR=2`。
4. **ATK Phantom 1.1.9**：是 nRF54L15 平台（TIMER `0x500cb000`、SPIM `0x5004d000`），不是 nRF54H20；
   其 DPPI 通道为运行时句柄（0x1CE80/0x1CEDC 对句柄按 5-bit 字段选通道，31 跳过），不能把 ATK 通道号
   当成 ORCUS DPPIC133 通道归属。ATK 确认的时序形态：CC0/1/2 = 32/96/156 ticks，CC3/4/5 =
   16D+36 / 16D+16 / 16D+96（16 MHz ticks，D 为 µs），两写一读、9 字节 burst、`0x16` + `FF×8`。
5. **Nuitfanee 参考**：每次两写一读（`C0 41`、`C0 40`、`16` + 8 字节读），保持地址-数据间隙；
   其 `07:40=0x41→0x40` 逐帧控制语义在 ORCUS 上仍未实机验证。
6. **W167 已移植 8 MHz 硬件触发原型到固件**（默认关闭 bench）：TIMER131 + DPPIC133 + SPIM130 硬件片选 +
   IRQ421 分相切换 TX 指针，执行两写一读的 9 字节序列；需要至少 3 个 DPPIC133 通道（START/SUSPEND/RESUME）。
   未授权时安全拒绝（状态码 3），不改硬件。该 bench 不写传感器 `07:40/07:42`，不把样本写入运动队列，
   **不是完整 SensorLock**；它是上机验证硬件链（片选、时钟、DPPI 路由、暂停/恢复）的第一步。

## 2. ORCUS 与原厂证据

| 项目 | 证据 |
|---|---|
| SPIM130 初始化 | 原厂 `0x0E06D820` 写 PSEL.CSN=0xFFFFFFFF、MISO=6、MOSI=5、SCK=3、PRESCALER=2、CONFIG=6、ORC=0xFF、CSNDUR=2、CSNPOL=0、INTEN=4、ENABLE=7；对 SUBSCRIBE/PUBLISH 零写入 |
| GPIO 片选 | P0.07：`0x5F938004` OUTCLR / `0x5F938008` OUTSET 写 0x80；`spi.py`/`cs.py` 离线重放验证 |
| TIMER131 空闲 | 鼠标镜像无 TIMER131 对齐字面量；IRQ419 向量指向默认入口 0x0E075985；W166 扫描确认 |
| DPPIC133 未授权 | 无 nrfx 记录/字面量；同 SoC 的 HyperDrako 实机 CHENSET 后 CHEN=0；PERIPHCONF 表无 SPU133 FEATURE.DPPIC 条目 |
| PERIPHCONF | UICR 0x0FFF8068/6C/70 = {~0, 0x0E1FE000, 0x200}；表项格式 8 字节（寄存器,值）；SPU133 FEATURE.DPPIC.CH[n] 基址 0x5F9A0680+4n；值 0x00030100 表示 owner=3 radio core |
| 原厂 sensor 时序 | Bank `07:40=0x41→0x40` 包住时序配置；`07:42` 等写入在括号内；15 组配方无 Nuitfanee 完整匹配 |

## 3. W167 固件改动

- **硬 SPI 恢复**（始终编入）：第 32/48 次失败机会发 STOP；第 64 次仍无 END/STOPPED 时完整复位 SPIM130、
  清 NVIC pending、清 busy、归还信号量，并置迟到 END 抑制字节；新 SPI 启动入口清除抑制字节。
  回归覆盖 8 组模式/速率 × 2 掩码，确认恢复后下一帧只投递一次。
- **硬件页面**（GET op 0x7a，magic 0x7f50+page 0..3）：snapshot / grant / DPPIC133 probe / bench stats。
  使用 `hw_peek`（FAULTMASK + CCR.BFHFNMIGN + BFSR 基线比较）安全读取 UICR/PERIPHCONF。
- **硬件 bench**（SET op 0x7a，magic 0x7f58 arm / 0x7f59 stop）：见 W167-README.md。时序：
  - TIMER131 16 MHz，BITMODE=3，PRESCALER=0，SHORTS=0x4（COMPARE2_CLEAR），CC2=2000（125 µs）；
  - D=46 µs：CC0=32(2 µs)、CC1=96(6 µs)、CC4=752(47 µs 读 START)、CC3=764(47.75 µs 请求 SUSPEND，
    落在命令字节内，由硬件在字节边界暂停)、CC5=832(52 µs RESUME)；
  - 两个 2 字节写：2 µs 开始，4 µs 结束，END IRQ 在 6 µs 前切换 TX 指针；读 9 字节在 47 µs 启动，
    约 60 µs 完成，远早于下一帧 125 µs；
  - 三条 DPPI 路由：CC0/CC1/CC4→START，CC3→SUSPEND，CC5→RESUME；DPPIC133 取最低 3 个可用通道。
- **移除 W166 可选实验**：为代码空间移除 W166 有线软件 PLL 与无线反馈补丁；原厂寄存器/运动路径保持；
  schema 仍为 0x0166，W166 Factory/ReadOnly 面板可继续做常规设置。

## 4. 仍需实机确认

1. 在 ORCUS 上运行 `w167_diag.py grant` 与 `probe`，记录 IronSide 版本、UICR 指针、表 FNV、槽位
   174..177 原文与可置位通道位图。若通道 <3，需要基于该机表摘要决定是否追加 CH0/CH1/CH2 的
   PERIPHCONF 条目（存在 IronSide allow-list 拒绝导致启动错误的风险，需先准备 SWD/恢复路径）。
2. 逻辑分析仪同一时基采集 P0.07 CS、SCK、MOSI、MISO，确认 PSEL.CSN=0x07 生效、CS 建立/保持、
   命令-数据间隙与暂停位置符合模型；再确认 IRQ421 分相切换未丢 END。
3. 受控光学/表面实验确认 `C0 41/C0 40` 与 9 字节读对 PAW NEXT I 的实际帧时序影响；在此之前不把
   bench 称作 SensorLock，不写入 `07:40/07:42`。
4. 验证硬 SPI 恢复在真实 8 kHz 调度、中断抢占与 USB 主机丢包容忍下的最坏恢复时间与位移连续性。
