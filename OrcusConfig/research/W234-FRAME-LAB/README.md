# W234 / W234b · 仅固件的帧寄存器观测与探测读鉴相实验

[W234b 更新器](../../release/W234B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-LAMZU-ORCUS-H20-8K-Mouse-W234b-PHASE-DETECTOR-LAB-UPDATER-MOUSE-ONLY.exe) · [W234b 更新包说明](../../release/W234B-MOUSE-1.10-CUSTOM-UPDATER/README.md) · [W234 回退](../../release/W234-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W234-MOUSE-ONLY.exe) · [W233 回退](../../release/W233-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W233-MOUSE-ONLY.exe) · [W234 实机结论](RESULTS.md)

**W234b（`0x022F`）未刷写、未实机验证**；W234（`0x022E`）已实机验证并排除 8 kHz 每拍整帧重启（结论见 `RESULTS.md`）。W234b 在 W234 上只新增 `op 5 / 6 / 7`，用于验证 R1（`07:42` σ-Δ 锁相 + 探测读鉴相）的硬件前提，原厂热路径仍 100% 不动。

## 为什么先做这个

W228–W233 都靠**主机位移节拍**间接推断曝光，需要匀速手移、A/B/C 多组对照，且被平滑滤波混淆。[Hyperdrako 在 PAW3950 上的记录](../HY41-FRAME-LAB/)提到 `01:53` 每帧变化一次，Nuitfanee 的帧同步稿则把 `07:40=41→40` 当作帧括号，但两者在 ORCUS 上都没有证据。W234 换一个思路：鼠标**静止放在垫上**，固件在一条 HID 命令里短时接管 SPI，用轮询读反复采样同一个寄存器，记录每次**值变化的时间戳**（GRTC 1 MHz）。如果某寄存器逐帧变化，时间戳间隔就是帧周期，边沿就是帧相位——这就是后续闭环需要的**相位观测源**。

## 固件做了什么、没做什么

- **不改**原厂运动热路径：IRQ421/IRQ418、TIMER130/131、DPPIC、USB、RF、解码器、时钟全部原厂字节。开机行为与 1.10 一致，没有自动接管，SensorLock 硬件路径不存在。
- 只在**有线** HID 命令期间接管 SPI（目标 0、长度 8、`op 0x7a`），单条命令最长约 70 ms，期间光标冻结；命令结束立即恢复原厂读取。
- SPI 接管/恢复序列逐条复制实机验证过的 W193+ 路径（`TASKS_STOP` → 清事件 → `ENABLE=0` → `0x610=FFFFFFFF` → `ENABLE=7`），会中止在途的原厂 burst，并保证 SPIM 以启用态、原厂 END 中断重新武装结束。
- 写过 `07:40` 或帧周期寄存器的操作（op 1/2/3）**退出时强制回放原厂配方**；回放前 Bank 0 选择写重试最多 8 次，失败则**不回放**（状态 5），避免把配方写进错误 bank。
- 192 条原厂配方事务与 stock 逐项一致（`factory_equal`）。

| 状态 | 含义 |
|---|---|
| 0 idle / 1 ok | 正常 |
| 4 spi_timeout | 某笔传输未在约 0.3 ms 内结束；已回放原厂配方 |
| 5 bank_restore_fail | Bank 0 写失败；**未回放**，请运行 `reinit` 或断电重连 |
| 6 replay_fail | 原厂回放返回失败 |
| 7 no_edge_timeout | op 2 在 64 次读内没等到边沿（该寄存器不变或周期太长） |
| 8 busy / 9 bad_dma_ptr / 10 sensor_not_ready | 原厂忙 / DMA 指针不符 / 原厂传感器未就绪（`0x2300F37D≠1`） |

协议 `0x022E`（W234）/ `0x022F`（W234b）。`OrcusH20Config` 驱动会拒绝该版本（页 8 布局不同），这是预期行为；W234 / W234b 只用 `probe234.py`。

## W234b 新增操作（0x022F）

| 命令 | 固件 op | 目的与判据 | 需要动手？ |
|---|---|---|---|
| `burst-pair --banks 0,7 --gaps 10,30 --duration 40` | op 5 | 读 3B `[16,0,0]` → `gap_us` → 读 7B `[16,0×6]`；验证部分读是否清 MOTION bit7、7B Δ 是否仍在、Bank 7 与 Bank 0 是否一致 | **是**（40 s 内持续慢移） |
| `burst-scan --bank 0 --duration 40` | op 6 | 连续 3B `[16,0,0]` 读并记录 `RX[2]` bit7 `0→1` 时间戳，无歧义测原厂周期 | **是**（40 s 内持续慢移） |
| `write-window --delays 5,20,40,70 --u-val 92 --duration 40` | op 7 | 等到 motion `0→1` 边沿后延迟 `delay_us` 写 `07:42=U`，再扫 `0x17` 检查是否停帧（退出强制回放） | **是**（40 s 内持续慢移） |

## 刷写

1. 仅在有线连接、保留原厂镜像与 W233 回退包的测试机上使用未签名实验更新器；设备无法枚举时软件回退可能失效。
2. 刷完用 `python -B OrcusConfig/research/W234-FRAME-LAB/probe234.py info` 确认 `firmware: W234`。Crystal 接收器不需要更新。

## 命令

在仓库任意位置运行 `python -B OrcusConfig/research/W234-FRAME-LAB/probe234.py <命令>`，均可加 `--out <json>` 保存。

| 命令 | 固件操作 | 需要动手？ |
|---|---|---|
| `info` | 只读页 8 | 否 |
| `discover [--moving]` | op 4 扫 Bank 0 `02..7E`，对每个有变化的寄存器再做 op 0 扫描 | `--moving` 时 12 秒内持续慢移 |
| `scan --bank N --reg R [--raw] [--repeat K]` | op 0：重复读 R，记录 16 个变化时间戳 / 前 32 个原始值 | 否 |
| `sweep --bank N --start R --count C [--allow-bank1]` | op 4：逐个寄存器数变化次数 | 否 |
| `hold-0740 --bank N --reg R [--holds 300,600,1000]` | op 1：写 `07:40=41`，保持 N µs 后写 `40`，全程读 R | 否 |
| `pulse-0740 --bank N --reg R [--phases 10,30,50,70] [--width 10]` | op 2：等到 R 的边沿，延迟 phase µs 发 41→40 脉冲，再看后续边沿 | 否 |
| `period-0742 --bank N --reg R [--points U,sf;...]` | op 3：写 `07:42=U`（可选 `06:53=06:62=sf`）后读 R 测周期 | 否 |
| `reinit` | 强制 Bank 0 + 原厂回放 | 否 |

非零 bank 必须显式 `--allow-bank1`（寄存器 0x7F 永远拒绝）。`--allow-bank1` 只是标志名，对任何非零 bank 生效。已知 Hyperdrako 记录提示 Bank 1 长驻可能诱发长帧/慢时钟，所以非零 bank 的扫描只做短时、可回放的 op。

## 实验顺序与判读

**A. 找观测源**（`discover`）。看 `changing regs` 和每个寄存器的 `period_fit_us`：

- 某寄存器 `changes` 接近采样数 ÷ (帧周期 ÷ 9 µs)，周期拟合落在 90–130 µs → 它逐帧变化，就是帧相位观测源。
- 周期是毫秒级 → 传感器处于静止降帧（rest 模式）。用 `discover --moving`，在 12 秒窗口内持续慢移；`SQUAL`/`Raw`/位移寄存器在运动下每帧都会变。
- Bank 0 什么都没变 → 用 `sweep --bank 1 --start 0x50 --count 16 --allow-bank1` 单独看 `01:53`。

**B. `07:40` 是否停/启帧**（`hold-0740 --reg <观测源>`）。`t_start` 取 `41` 落地时刻，`t_release` 是真实保持长度。

- 三种保持长度下 `edges_before_release` 都为 0，且 `first_edge_after_release` 大致恒定（≤ 一个帧周期）→ **`41` 暂停帧更新、`40` 重新启动**。这意味着逐拍 `41→40` 可以任意重定帧相位——W228+ 的 A 组假设成立，但原因不是"上升沿触发"，而是"释放重启"。
- 保持期间边沿照常出现 → `07:40` 不门控帧引擎，W228–W233 的 A/B/C 位移对照不可能产生信号，应停止该路线。

**C. 边沿同步脉冲**（`pulse-0740`）。模拟器给出的判据：若脉冲重触发帧引擎，四个相位下 `first_edge_after_release` 应当**基本相同**（模拟：恒 97 µs）；若无效，它随相位变化（模拟：53 → 108 µs）。C 用来区分"每次 41→40 都重启"与"只有长保持才重启"。

**D. 标定帧周期**（`period-0742`）。名义周期 `U × slowfast × 1.25 µs`。核对实测步长是否 1.25 µs、`U=100,sf=1` 是否落在 125 µs（8 kfps 工作点），并读出 RC 漂移幅度。这条给后面无论哪条路线都要用的开环初值。

**E. 任何一步的结论都只到"寄存器层"**：它证明的是帧引擎的时序行为，不是光学曝光起止，也不是每份 USB 报告的帧龄。要宣称 SensorLock，仍需在 B/C 成立后做固定相位的跨拍、变速、抬落与长时间漂移验证。

## 路线决策

- B 成立（`41/40` 停启帧）→ 下一版固件：在 USB SOF 固定相位发 `41→40`，固定触发到读取的延迟，每报告恰好一帧，且**不依赖传感器 RC 频率**。这是最接近 XBAB 描述的纯固件方案。
- B 不成立但 A 找到观测源 → 走 Hyperdrako 式 `07:42` 相位锁：以观测源为鉴相、`07:42` 为执行器做离散 PI/σ-Δ，需要先验证 `07:42` 的安全写窗口。
- A 在运动和静止下都找不到逐帧寄存器 → 仅固件没有相位观测源，退回 W233 的位移节拍对照，或考虑 MOTION 引脚硬件捕获（需板级确认）。

## 复现

```powershell
Set-Location OrcusConfig/research/W234-FRAME-LAB
python -B build234.py        # 生成 W234.hex，打印 SHA-256 与剩余代码池
python -B test234.py         # 16 组固件离线验证（Unicorn 跑真实 Thumb）
python -B test_host234.py    # 主机工具 HID 帧 → 真实固件 → 主机解析 往返
```

[test234.json](test234.json) 记录 HEX 摘要。`test234.py` 的模拟传感器建模了 `ENABLE=7` 才能启动、`TASKS_STOP` 中止在途传输、Bank 0 写失败等外设事实；本轮离线审计据此修掉了上个草稿的五个实机缺陷：Bank 0 跳过 bank 选择导致 op 1/3 读到 Bank 7、`xfer` 超时路径覆盖 LR 造成死循环、Bank 0 重试计数器被 `wr` 覆盖造成无限重试、`claim` 不中止在途原厂 burst 且 STOP 后不重新 ENABLE、Bank 0 写失败仍回放。
