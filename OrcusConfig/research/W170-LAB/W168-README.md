# ORCUS ZERO H20 W168 · W167 修复版（启动初始化/魔数保护）+ 硬件 FrameSync 链路原型

仅供非商业研究，基于 Qiye-Theideamaker/ViperV4Pro-OpenConfig 与本地 W166 实验分支。
**W168 仅修改 37B0:0042 ORCUS H20 8K 有线鼠标 CPURAD；接收器无需更改（沿用 R38 或原厂）。
本版本只做离线构建、Unicorn 指令回放与模型验证，未刷机、未上电测量、未验证实机表现。**
W166 的“有线软件 PLL / 无线反馈”可选实验已从 W167 移除以腾出代码空间；原厂寄存器/运动路径保持。
固件仍报告 schema `0x0166`，因此 W166 的 `OrcusFactory166.exe` / `ReadOnly.exe` 可继续识别和配置常规设置；
W168 私有硬件页使用新 magic 范围，W166 的同步试验命令不再存在。

## 文件与设备

| 项目 | 路径 | 说明 |
|---|---|---|
| 手动升级器 | `Mouse/ORCUS-H20-W168-MOUSE-ONLY.exe` | 原厂 0.0.1.9 更新器容器，手动 Update 模式 |
| 固件 HEX | `Mouse/W168-CPURAD.hex` | 离线复核用 |
| 诊断工具 | `Tools/w167_diag.py` | 纯 Python + ctypes HID，无需安装依赖 |
| 面板源码 | `Tools/W167Panel.cs` | 可选 WinForms 源码（本环境未能编译 EXE） |
| 证据 | `Evidence/test167.json` | 离线回归结果 |
| 回退 | `Recovery/` | W134 稳定回退、W166 对照、原厂恢复工具 |

使用前核对 `SHA256SUMS.txt`、型号、供电与回退工具。设备身份不符、连接不稳或多个同类目标时停止。
W168 为实验固件（修复 W167 未初始化状态区导致鼠标不动的问题，见 BUGFIX-W168.md），刷写可能导致鼠标无法启动，请先准备备用鼠标和原厂升级器。

## 相对 W166 的变化

### 1. SPI 永久无 END / 无 STOPPED 的硬恢复

W166 在连续收不到 END/STOPPED 时只会周期性发 `TASKS_STOP`，若硬件永久无回执会一直停帧。
W167 保留 W166 的 32/48 次 STOP 重试，并新增：

- 第 64 次连续失败机会仍无 END、无 STOPPED 时，进入硬恢复：`TASKS_STOP`、清事件、`ENABLE=0`、清 NVIC
  IRQ421 pending、重新写入原厂 SPIM130 配置（SCK=P0.03、MOSI=P0.05、MISO=P0.06、CSN 断开、
  PRESCALER=2 即 8 MHz、CONFIG=6、ORC=0xFF、CSNDUR=2、CSNPOL=0、INTEN=4、ENABLE=7），清 TX/RX
  MAXCNT、拉高 GPIO P0.07、清驱动 busy 并归还信号量。8 kHz 下约 8 ms（按调度机会计数，非独立时钟）。
- 硬恢复后置位抑制字节；若旧事务的迟到 END 在下一事务启动前到达，不会投递旧样本；每次新 SPI 启动
  （`0xE06DC34` 入口 trampoline）清除抑制字节，因此下一帧正常样本只投递一次。
- 硬恢复不修改传感器参数、不新增中断优先级；未完成的采样本身不能补回，但传感器在下次成功读取时
  会给出累计位移（若旧事务已部分清除了传感器运动数据则仍会丢失该帧，需实机确认）。
- 未解决：若调度线程本身停止、IRQ 长期被屏蔽或总线物理损坏，软件恢复仍无法运行；这些场景需外部
  看门狗或断电恢复。

### 2. 硬件能力只读快照 / DPPIC133 归属探测（GET op 0x7a，magic 0x7f50+page）

- page 0 `snapshot`：DPPIC133 CHEN、TIMER131 PRESCALER/BITMODE/SHORTS/CC0..5/比较发布、SPIM130
  ENABLE/PRESCALER/CONFIG/CSNPOL/PSEL.CSN/CSNDUR/SCK-MOSI-MISO/订阅/发布、GPIO P0.07 PIN_CNF/OUT。
- page 1 `grant`：用 FAULTMASK+CCR.BFHFNMIGN 的容错读取 UICR `0x0FFF8068/6C/70`、IronSide boot report
  `0x2F88F980/984`、PERIPHCONF 前 174 项 FNV-1a、174..511 槽位扫描与槽位 174..177 原文。**纯只读**。
- page 2 `probe`：读 DPPIC133 CHEN → 写 `CHENSET=0xFF` → 读 CHEN → 写 `CHENCLR=0xFF` → 读 CHEN。
  置位后读回的位图即 CPURAD 实际可用的 DPPIC133 通道；自恢复清除。若未授权，写入通常被忽略。
- page 3 `stats`：硬件 bench 状态、帧数、错误、端点、最近 RX 16 字节。

### 3. 8 MHz 硬件触发 bench（SET op 0x7a，magic 0x7f58 arm / 0x7f59 stop）

默认关闭、显式确认后才启动。启动条件（任一不满足即拒绝，不修改硬件）：

1. 有线 active（transport=0、TIMER_READY=1、SENSOR_READY=1），正常运动 SPI 空闲；
2. SPIM130 处于原厂配置且 PSEL.CSN 断开、TIMER131 无发布/订阅/中断、DPPIC133 CHEN=0；
3. `probe` 可置位通道至少 3 个（用于 START / SUSPEND / RESUME 三条路由）。

启动后（状态码 0x10/0x11）：
- 置 busy 阻止原厂运动读并让 watchdog 忽略（mode≠0）；GPIO P0.07 先拉高；
- SPIM130 `ENABLE=0 → PSEL.CSN=7 → ENABLE=7`（硬件片选，P0.07，低有效；PSEL 只在禁用时写）；
- TIMER131 16 MHz、32 位、PRESCALER=0、SHORTS=COMPARE2_CLEAR(0x4)，CC0..5 =
  `32, 96, 2000, 764, 752, 832`（即 2 / 6 / 125 / 47.75 / 47 / 52 µs，D=46 µs）；
- TX 缓冲 `C0 41 | C0 40 | 00 00 00 00 | 16 FF×8`；CC0/CC1/CC4 发布到 START 通道，
  CC3→SUSPEND、CC5→RESUME；DPPIC133 选最低 3 个可用通道并使能；
- IRQ421 由 W167 接管（向量表指向 `hw_isr`）：
  - 第 1 个 END：TX 指针切到 `tx+4`、长度 2（第二个控制写）；
  - 第 2 个 END：TX 指针切到 `tx+8`、TX/RX 长度 9（0x16 + 8 字节读，带 SUSPEND/RESUME 地址-数据间隙）；
  - 第 3 个 END：记录 RX/TX AMOUNT 与 RX[0]、帧数+1、复位下一帧缓冲并清 TIMER 比较事件；
  - 非 bench 模式直接跳回原厂 ISR `0xE06D7A0`。
- 停止：停 TIMER131、清路由/事件/CC、`ENABLE=0` 后恢复 SPIM130 原厂配置与 PSEL.CSN=0xFFFFFFFF、
  拉高 P0.07、清 DPPIC133 CHEN 与 NVIC pending、清 busy、状态归零。mode=0 时停止是空操作。

**限制**：bench 不把样本写入运动队列，不修改传感器 `07:40/07:42`，因此**不是完整的 SensorLock/曝光锁相**；
它验证的是硬件触发/硬件片选/8 MHz 时序链本身。传感器写入 `C0 41/C0 40` 的 ORCUS 语义尚未实机确认。

## DPPIC133 / TIMER131 / 片选关键结论

- **DPPIC133 不是原厂 CPURAD 已授权资源**：ORCUS 原厂镜像无 `0x5F9A1000` 字面量/记录，nrfx DPPI 表
  只有 DPPIC130/132/134/020；同 SoC 的 HyperDrako 实机 `chainprobe` 显示未授权时 `CHENSET` 后 CHEN 保持 0。
  其 PERIPHCONF 追加条目 `{0x5F9A0680, 0x00030100}` 可授予 CH0；W167 需要至少 3 个通道，对应
  CH0/CH1/CH2（`0x5F9A0680/684/688`）。**本固件不写 PERIPHCONF**；先用 page1/page2 读取本机实际表与通道位图。
- **TIMER131**：鼠标原厂只使用 TIMER130 做读定时，TIMER131（IRQ419 默认入口 `0xE075985`）空闲；
  W167 bench 临时接管并在 stop 时清零恢复。
- **硬件片选布线**：ORCUS SPIM130 PSEL.CSN 原厂为 `0xFFFFFFFF`，CS 由 GPIO **P0.07** 软件控制
  （`0x5F938004` OUTCLR / `0x5F938008` OUTSET bit7）。SPIM130 硬件片选需在 ENABLE=0 时把
  PSEL.CSN 写为 `0x07`（P0.07；HyperDrako 板为 P2.07=`0x47`），CSNPOL=0、CSNDUR=2。
  `0x5F9A5610` 读回 `0x07` 只证明寄存器接受，仍需逻辑分析仪确认 P0.07/SCK/MOSI/MISO 波形。
- **ATK Phantom 1.1.9 是 nRF54L15 平台**（TIMER `0x500cb000`、SPIM `0x5004d000`），其 DPPI 通道是运行时
  句柄分配，不能把 ATK 通道号当成 ORCUS DPPIC133 归属证据；但它确认了 CC0/1/2=32/96/156、
  CC3/4/5=16D+36/+16/+96 与两写一读、9 字节 `0x16+FF×8` 的形态。
- **Nuitfanee** 设计稿要求每次两写一读并保持地址-数据间隙；ORCUS 8 MHz 下字节 16 ticks，W167 把暂停请求
  (CC3=16D+28) 落在命令字节内、由硬件在字节边界暂停，CC5=16D+96 恢复，形成约 4 µs 间隙。
  该时序为离线模型（`conditions.json` 3125/3125 组合），未在 ORCUS 上测波形。

## 使用建议（先只读，再探测，再 bench）

```powershell
python w167_diag.py snapshot
python w167_diag.py grant
python w167_diag.py probe --yes      # 写 CHENSET/CHENCLR，自恢复
python w167_diag.py stats
python w167_diag.py arm --yes        # 仅当 probe 显示 >=3 个通道；可能停帧
python w167_diag.py stop             # 必须执行，恢复原厂 SPIM130/TIMER131
```

若 `probe` 可置位通道 <3，`arm` 会返回 A3 且状态码 3，不会改动 SPIM130/TIMER131。此时需要先取得
本机 `grant` 页面输出（IronSide 版本、UICR 指针、表 FNV、槽位内容），再决定是否追加 DPPIC133 的
PERIPHCONF 授权；W167 不自动写该表。

## 复核

源码在 `OrcusConfig/research/W167-LAB`。运行 `python -B firmware.py`、`python -B test167.py`。
离线回归：普通运动队列 768 例、硬恢复 16 例（8 模式/速率 × 2 掩码，含迟到 END 抑制与下一帧投递）、
bench 模式 watchdog 忽略 1 例、硬件页面 8 例、bench arm/ISR/统计/停止/拒绝 6 例全部通过。
所有外设、DPPI、DMA 与中断均为 Unicorn 模型，未访问真机。
