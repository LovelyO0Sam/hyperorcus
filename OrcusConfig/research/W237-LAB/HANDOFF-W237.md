# 接手提示词：ORCUS H20 8K 鼠标 SensorLock 仅固件实现（续 W237 / Crystal R45 / 驱动 1.19）

> 把本文全文作为第一条消息交给新 agent。工作目录 `D:\code\ViperV4Pro-OpenConfig`，主要在 `OrcusConfig/` 下。用户最新消息原文：“W237 刷好了，已经切回无线。”

## 0. 你的任务

接手 ORCUS H20 8K 鼠标（nRF54H20 CPURAD + 定制 PAW3955）与 Crystal 8K 接收器的固件和驱动研究。目标是仅靠固件把传感器帧完成时刻锁到 USB 相位，在无线 8 kHz 下实现每报告恰好一帧、零丢帧、帧龄约 10–20 µs、不依赖传感器 RC 漂移。参考 https://xbabtech.com/blog/sensorlock/ 。主机只负责设置、观测和验证。

**从第 5 节 W237 无线实测开始。** 用户已经手动刷好 W237 并切回无线，下一步由你操作主机。不要让用户再刷一次、再切换一次或重复 W234–W236。先只读确认协议，再验证无线相位参考与驱动 1.19 的无线读写，最后根据证据决定是否需要 W238。请直接开展工作，不要只回复计划。

**证据边界**：用户已确认刷写，但交接时尚未读取 W237 实机协议，也没有 W237 无线 SET 的实机成功记录。W237-LAB 中已有无线数据来自 W236。用户反馈“现在延迟确实低”属于主观感受。不要把定时器读数、运动命中率、RF 参考或软件接管等同于真实光学锁相。

## 1. 环境与规矩

- Windows / PowerShell，Python 3.13，使用 `python -B`；中文输出可用 `python -X utf8 -B`。固件由 Keystone 对原厂 1.10 CPURAD Intel HEX 打补丁，Unicorn 跑真实 Thumb，另有 capstone、pefile、cryptography。7-Zip 在 `C:\Program Files\7-Zip`，原厂安装器在 `D:\Orcus\1.10`。
- 有线鼠标 `37B0:0042 MI_02`，Crystal 接收器 `37B0:0036`，65 B HID Feature。当前预期有线 0 个、接收器 1 个。此前接收器回应 R45 频表命令，已保存和活动频点均为 2480 MHz。**保留现有接收器、配对和频表**，不调用频表 SET、恢复出厂或清除配置。
- 用户手动刷写更新器，agent 不运行更新器。若后续生成新版本，保留原厂、Previous、Recovery、W235–W237 和现有驱动备份。不要清理工作区中大量未跟踪的用户文件。原厂镜像位于 `OrcusConfig/research/DEEPSEEK-STOCK-LAB/v1.10/`。
- 驱动目录 `D:\code\ViperV4Pro-OpenConfig\OrcusConfig\h20-driver`。新版 1.19 已覆盖 `OrcusH20Config.exe` 并保留同版 `OrcusH20Config-W237.exe`，同步到 `OrcusConfig/release/H20-DRIVER-ENDGAME-UI/`。原版备份 `OrcusH20Config-Previous-AC5D78931520.exe`。
- W237 产物校验见 `OrcusConfig/research/W237-LAB/evidence/verified.json`。HEX SHA-256 为 `dc79f934067659b7eba7b0d9daef2e36053fa304ae462798fa091f3833a13f91`。更新器 SHA-256 为 `591b1b5856836b26768cb3428ada004f6af602cf41b0713f3a894e7e250ba7dc`。驱动 SHA-256 为 `21831334ef12565938d41b8aa366bc20aa87c0e4ef2e634f590f33010b5dc094`。已核对包内 HEX 与原厂布局。

## 2. 先读（按顺序）

下列 lab 路径均相对 `OrcusConfig/research/`。

1. `W237-LAB/README.md`、`RESULTS.md`、`rf237.py`、`analyze_rf.py`、`test_wireless237.py`。先弄清哪些是 W236 无线实测，哪些是 W237 离线结果。
2. `W236-LAB/README.md`、`RESULTS.md`、`probe236.py`、`test_host236.py`、`compare236.py`。重点看运动触发、分段统计和门控。**probe236.py 仅支持有线 0x0231，不能直接用于 W237 无线。**
3. `W235-LAB/RESULTS.md`、`W234-FRAME-LAB/RESULTS.md`、`README.md`，以及仓库根目录 `.workbuddy-ai/memory/2026-12-30.md`、`OrcusConfig/CHANGELOG.md` 顶部。
4. `W225-LAB/hw167.py` 的 extended=237 路径、`phase210.py` 的 ref208/ack208/slew208、`recipe235.py` 的协议、`recipe236.py` 的控制器、`fifo.py`、`test_wireless_cfg.py` 的中继裁剪。接收器看 `W225-LAB/rx/R45.md`、`radio45.py`、`test45.py`、`dual.py`。
5. `OrcusConfig/h20-driver/OrcusDriver.cs`、`SensorLockPage.cs`、`RadioPair.cs`、`live_read237.ps1`、`test_r1.ps1`、`test_driver.py`。关注 DiagRequest、Diag、ReadSensorCfg、WriteR1、SensorStop、SensorArm、ApplyAll、MeasureR1。
6. 若改传感器时序，读 `HY41-FRAME-LAB/refs/hyperdrako/CHANGELOG.md` 和 `OrcusConfig/W2_FINAL_DEADLINE_AUDIT.md`。写窗口不对有约 2.5 s 复位风险；不要长驻探测 Bank 1。

## 3. 已确立的硬件事实（W234 / W234b 实机测得，直接引用，不要重测）

**帧配置与周期**
- 原厂寄存器：`07:40=40`、`07:42=25h`、`06:53=06:62=01`、`06:6D=A8`、`06:6E=90`、`06:4E=10`、`06:4F=88`、`05:44=04`。早期 `hw_sync_enter` 写的 `06:53/62=03, 06:6D=8F, 06:6E=70, 07:42=19` 是 Nuitfanee 文档值，**不是原厂值**。
- 周期 ≈ **1.36 µs × U**（U=60→81.5、80→109.3、100→136.1、120→163.2 µs）；公开模型的 1.25 µs 和 10.67 kFPS 假设都是错的。U≤37 都 ~50–55 µs：传感器 **~20 kfps 物理下限**，原厂就在下限，**每个 8K 报告积分 ~2.27 帧（2:2:3 节拍 = 原厂 aliasing）**。
- W234b `op 7` 实机测得：写入 `07:42=92` 后实测帧周期中位数 **129 µs**（有效间隔均值 **127.9 µs**），比理论值 `92×1.36≈125.1 µs` 偏慢约 2%。因此 W235 起 **`U_base` 默认应设为 90**（并通过页 8 在 80–105 间可调）。
- `06:53/06:62`（sf）写入锁存**不稳定**（同一 sf=4 一次无效一次 ×4；sf=5 引发一次 `replay_fail`）。不要放进热路径。

**寄存器与突发读格式（W234b `op 5/6` 实机修正）**
- 逐帧变化（p≈0.8–0.93/帧）：`0x07`（raw sum）、`0x17`（正常 95–120；**31–42 = 未收敛态**）。慢变：`0x08`、`0x0A`（shutter 26–28）、`0x69`。
- `0x02` 恒 `0x24`（**不是** Motion 寄存器）、`0x03/0x04` 恒 0（不是 ΔX/ΔY）。
- **Bank 7 镜像 Bank 0 的数据寄存器**（`op 5` 实机确认 Bank 7 与 Bank 0 突发输出一致）：**运动突发读可在 Bank 7 做**，不必每拍 FF 00/FF 07。
- 原厂突发读：TX `16 + 6×00`，RX 7 字节；**真正的 MOTION 位是 `bit7`**（静止 `0x24`，运动 `0xA4`，抬起时 bit3 置位为 `0x2C`；而原厂门禁字节恒为 `0xBF`）。
- **关键禁忌（W234b `op 5` 实机测得）**：**独立 3 字节部分突发读（拉高 CS）会清除 `bit7` 与当帧 `ΔX/ΔY`**（Bank 0 有 38/50、Bank 7 有 49/61 在随后的 7B 正式读中归零）。**不能拆分“3B 探测读 + 7B 正式读”**。

**`07:40` 与帧后写窗口（W234 + W234b `op 7` 实机测得）**
- `07:40` bit0 = 帧引擎停/启：保持 `41` 时寄存器零更新（16/16）；`41→40` 重置帧相位，锁存到首帧完成 `L_latch ≈ 105 µs ≈ 2 帧`。停顿（~700 µs）只在 `0x17` 起始值 31–42（未收敛态）时发生；正常态 0/25。
- **帧后写 `07:42` 安全窗口（`op 7`）**：在 `bit7` `0→1` 边沿后延迟 `5–80 µs`（实际 `wr_end` 落在边沿后 `37–199 µs`）写入 `07:42=92`，**158/158 有效运行均继续正常出帧**，无长时间停帧。

**杂项**
- W234 轮询每样本 22.3 µs（SPIM 单次启动 ~6 µs），时间戳 ±22 µs。
- `0x2300E1EC` 是原厂自己的 SPI 忙标志：claim 时原厂事务在途 → 状态 8（~5%），**主机重试即可**（已加）。
- `0x2300F37D==1` 是原厂“传感器就绪”，claim 前置条件。

## 4. 已排除的路线（不要重试）

- **8 kHz 每拍 `41→40` 整帧重启**：L 105 + SPIM 启动 ~2 + 写 ~2 + 7 字节读 ~7 + ISR 链 ~5 ≈ 121 µs，三种顺序（W221+ 原序 / [读,41,40] / 三相 Bank 7）都差 7–10 µs。4 kHz 可行但帧龄更大、回报率减半，劣于原厂。
- **“3B 探测读 + 7B 正式读”双读方案**：W234b `op 5` 实机已证伪——3B 部分读会清零随后 7B 读的当帧 `ΔX/ΔY`。
- **W202–W233 的“硬件 SensorLock”**：在重启后 44 µs 就读 → 读到**上一拍帧**；运行窗口 101 µs ≈ L → 这是“跨周期”和 short/long 校正的来源。别再把它当作已实现。
- **开环固定 U**：帧龄 0→125 µs 线性锯齿（U=92 时 ~0.1 s 周期），即 XBAB 说的“仅设 8000 fps 不行”。
- **主机/系统侧闭环**：只能验证/标定，无法观测曝光。


## 5. 下一步：W237 无线实测与驱动 1.19 读写闭环

### 5a. 这几版实际做了什么

- W235（0x0230）改为 Bank 7 单次 7 B 读，RX[1] bit7 参与鉴相，RX[2] B7/BF 门禁，RX[1] bit3 置位按抬起处理。位移原样延迟解码，U 变化才写 07:42。CC0=32 tick，CC1=800 tick，读写起点相隔 48 µs，CC2=1997±6 tick，CC5 捕获读 END。设定相位是 SOF 到读 END 的目标。实测积分曾长期触底。
- W236（0x0231）默认 END 20 µs、U=90、增益 1、连续门槛 40 拍。任一轴绝对位移 ≥2 counts 为强位移。连续第 8 拍起 Q15 积分 +1。先连续 N 拍强位移，再空读一拍，下一拍恢复强位移才积分 −1280 并加速 14 拍。微动、抬起、无效门禁或连续空读退出调节。运动后的前 4 拍空读仍计 miss。门控不删除位移。增益 0 可作短时固定 U 对照，不能作为最终锁相实现。
- W237（0x0232）沿用上述控制器，恢复按 ACK 报告相位校正时间的参考节拍判定。原始到达时间只用于短重传和中断顺序等判断。接收器正常每四个 SOF 给一次 E1 参考，允许丢组、序号回绕和重传。无线链路延时尚未独立标定。W237 新增无线 GET 6，修复无线 SET 8 长度，接收器无需更新。
- 已离线验证 W237 固件 24 组、编译驱动 12 组配置经中继裁剪进入真实 Thumb、R45 ACK 构造器到鼠标 524 拍，130 个到达组中首组建立基准、接受 129 个。旧版和驱动回归已过，不需要先重做所有构建。

### 5b. 对照基线（均为升级前的数据）

- W235 有线 20/40 µs 端点忙 3.56% / 74.82%。busy 只能反映本地端点占用，不能单独推出 T_in，也不能用鼠标端 busy 推断无线接收器 USB 迟到。
- W236 有线 40/64 拍各 40 s，共 640,673 读全部解码，活动命中 97.34% / 97.38%，busy 36.97% / 4.54%。运动分布不同，无法归因于门槛。16 个段末快照未再见积分触底。
- **W236 无线主基线**为 `W237-LAB/evidence/rf-20261230-115121.json`。页 8 两次快照间读 344,418、解码 344,418、错误 0、hit 343,346、miss 1,072，命中 99.68875%。页 7 略短的 43 s 窗口内读 343,997，约 7999.95 次/s，接受 80,578 个参考，按每四拍一个估算覆盖 93.70%。23 个快照来源均为 RF，最近 END 相位中位数 22 µs，范围 7–34 µs。静止 2 s 曾见 0 个新参考且来源仍为 RF。此时应先移动再测，不可仅凭 src=2 宣称锁定。
- W236 无线没有同步 Raw Input 或光学帧龄证据。此前 5,824 / 5,888 Hz 来自 **W235 有线**非零运动事件。用户误点鼠标曾使前台程序退出，优先后台 HID；不得把中断的前台记录算入结果。

### 5c. 实机判据与判读

- 要宣称 SensorLock，需要持续运动命中 ≥99.9%、USB 迟到接近 0、主机 Raw Input 持续约 8 kHz 且无周期性间隙、独立帧龄证据约 10–20 µs、无多帧累积及用户无明显节拍抖动。缺哪个就明确写出来。bit7 不能独自区分一帧和多帧，空读也可能只是没有位移。
- 命中率 = Δhit / (Δhit+Δmiss)，活动覆盖 = (Δhit+Δmiss)/Δreads。分母为零用未知，别把 qualified 当全部 miss。无线参考覆盖估算 = 4×Δaccepted/Δreads，使用同一页 7 的计数；这是相对名义参考机会的比例，不能当作空口送达率。各页独立采样，不能强求完全同步。仅在 mode 3 且计数连续时做无符号差分。无线不可套用有线 accepted/reads ≥80% 的筛选条件。
- 固件读频、接收器 USB 频率、Windows 非零运动事件率、曝光到报告延迟分别记录。END 相位是读完成相对参考的时间，不是光学帧龄。既看全窗口，也报 5 s 分段、异常和无效原因。

## 6. 实机操作流程（现在从这里开始）

**第一步，只读确认。** 直接执行以下 PowerShell 命令，不要自动刷写。

```powershell
Set-Location 'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\W237-LAB'
python -B rf237.py 4
```

- 预期 wired 0、receiver 1、schema 0x0232。确认模式 3、页 8 参数与页 7 的 src、seq、参考增量。若仍为 0x0231、目标不符或超时，先诊断连接，禁止按 W237 发参数 SET。若刚上电或静止，轻移唤醒，首次原厂回调后等至少 3 s 再移动。模式 0 或 2 先保留原始状态。
- `rf237.py` 只读页 8 和页 7，**不会自动等待运动**。用明确的用户提示协调开始时间，收到“现在开始画圈”再跑 43 s。或仿照 W236 的 wait_motion 增加运动触发、至少 40 s 正式窗口及独立 5 s 快照。期间不要同时运行其他 HID 轮询程序，结束立即通知用户停手。

```powershell
python -B rf237.py 43
python -B analyze_rf.py
```

保存原始 JSON 文件名。分析脚本会处理目录中的历史 W236 文件，按 schema、时长、活动覆盖和文件名隔离。已有脚本遇到不合条件的完整样本可能 assert，保留异常证据并改为标记无效，不要删数据或把异常统计成通过。

**第二步，驱动只读与可逆写入。**

```powershell
Set-Location 'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\h20-driver'
powershell -NoProfile -File .\live_read237.ps1
```

- 上述脚本加载编译后的版本化 EXE，只读并运行 2 s 采样，会写 live_r1.png。先给旧图留副本。确认 W237、Crystal、8000 Hz、当前接管模式和无线参数控件可编辑。用户需要移动时留足准备时间。
- 只在确认 W237、连接健康且完成默认基线后，验证驱动的无线页 8 实际读写。先保存当前配置和模式。优先直接调用编译后 OrcusDevice 的 Open、ReadSensorCfg、SensorStop、WriteR1、SensorArm 和 ReadSensorCfg，避免用全量 APPLY 改动无关的档位。确认 Receiver=true。先 stop 并核实 mode 0，等待至少 250 ms，使用 SensorCfg.PackR1 只改一个参数（默认 N=40 时可试 64），SET 后 GET 逐项核对，再 arm 确认 mode 3。保存每步结果。若用户没有要求保留实验值，结束恢复原参数和初始接管状态，读回确认。不得修改 DPI、消抖、配对、接收器频表或其他原厂配置。
- 严禁把写超时当作失败并立即重发。先只读核实状态。仅明确的写前忙 0x13/0x17 且 mode 0 才可有限退避。光标不动、持续 busy、回放失败或错误增长先停止实验。已确认目标后可一次 reinit，失败请用户断电重连；必要时有线手动回退 W236。不要拿仅支持有线 W236 的脚本操作无线 W237。
- 若无线改参成功，优先固定 END 20 µs、U=90、增益 1，对照 N=40/64，尽量控制运动速度并交替顺序。再按需要固定门槛对照增益 0/1。不要把用户刚才的动作当成下一窗口的准备确认。无线 Raw Input 如需另测，仅采目标 37B0:0036 的运动时间戳，不记录键鼠按键或坐标。既往 `W225-LAB/HostTiming.cs` 支持 --radio-once，前台失焦即丢弃。
- **先给出 W237 实机结论再决定 W238。** 参考缺失优先看 ACK 节拍、参考消耗与 RF 延迟。参考稳定但运动空读多则检查长空读、合格修正和非零密度。若仅主机事件率差则分离主机处理、RF 和 USB 队列问题。不要直接重新走已证伪路线。

## 7. 必须遵守的安全规则（上一轮实机审计修掉的坑）

- **HID 帧布局**（实机验证过）：65 字节 Feature 报告（以下 q[4]=8 为默认短帧，W237 无线 SET 8 例外） `q[3]=target, q[4]=8, q[5]=1, q[6]=op, q[8]=0x7a, q[9:13]=nonce, q[13:15]=magic, q[15:]=payload`；固件 PACKET = `q[1:]`。响应 `a[1]=status, a[4]=len, a[6]=op, a[8]=0x7a, a[15:17]=schema, a[17:]=words`。**A3 拒绝帧没有长度字节**，先判 A3 再查长度。任何新主机工具都要写“主机帧→真实 Thumb→主机解析”往返测试（`test_host234.py` 是模板）。
- **H20 SPIM130 寄存器**（从实机验证的 `hw167.py` 反推，与 54L 不同）：`0x104=STOPPED, 0x108=END, 0x304/0x308=INTENSET/CLR (bit2=END, IRQ421, NVIC ICPR 0xE000E2B4 bit5), 0x500=ENABLE (**7**=开), 0x610` 接管/恢复时写 `0xFFFFFFFF`, `0x704=RXD.PTR / 0x708=RXD.MAXCNT / 0x70C=RXD.AMOUNT / 0x73C=TXD.PTR / 0x740=TXD.MAXCNT / 0x744=TXD.AMOUNT`。
- **SPI 接管/恢复序列**（复制 W193+ 实机验证版，别自创）：`TASKS_STOP → 清 0x100/104/108 → ENABLE=0 → 0x610=FFFFFFFF → ENABLE=7 → 清事件`；会中止在途原厂 burst。恢复同序列后 `MAXCNT=0, INTENSET=4`。DMA 只能用原厂缓冲 `0x2FC0E800/0x2FC0E814`（其它 RAM 的 RX 是脏的）。
- **原厂回放 `0x0E07F348` 前必须 `WR(0x7F,0)` 成功**（重试 ≤8 次），失败则**不回放**（否则配方写进错误 bank，光标死到断电）；成功后 `0x2300F37D=1`。claim 前置：`[0x2300BB78/7C]`=`0x2FC0E814/E800`、`DF78==0`、`E1EC==0`、`F37D==1`。
- **Keystone 手写 Thumb 的坑**：叶函数里加 `bl` 必须保存 LR；循环计数器放 r4–r7 或栈，**不放 r0–r3/r12**（`wr`/`delay` 会覆盖 r2/r3/r12）；条件分支用显式 `.w`，绝对 `bl` 目标不要被 Keystone 的短分支扩展改写。
- **GRTC `0x5F99C770` 只能在运行态的线程上下文读**，早期 boot hook 里读会砖（W203）。
- **测试纪律**：断言不能对空集合空洞为真；每个“修改寄存器”的 op 结束必须回到可验证状态。
- 原厂热路径（IRQ421/418、TIMER130、解码、USB、RF）在诊断固件里**一律不动**；SensorLock 固件里只在已验证的接管框架内改。


### W237 无线协议补充（优先于旧版短帧示例）

- 有线 target=0，长度 8。无线 target=2，GET 4/6/7/8 和 SET 9/10/15 长度 8。**无线 SET 8 必须 q[4]=16**，q[15:18] 为相位 0–124 µs、U 80–105、N 与增益合并字节。低 3 位增益 0–4，高 5 位掩码 0xF8 得 N，0 表示默认 40，其他为 8–248 的 8 倍数。用非零奇数 nonce，检查 target、op、nonce、magic 和 schema。无线成功可能为 2，另有 A0/A1。A3 先判拒绝，不能先判长度。
- 页 8 的 w0 从低字节起为 watchdog、相位、U 基值、合并参数；w1 低字节为模式，高字节为状态；w2..6 是读数、错误、本地 USB busy、活动空读、命中；w7 是有符号 Q15 积分与余数，w8 是 U、连续位移、加速剩余、空读长度（255 代表弱运动），w9 高字节为最近 END 相位，w10 解码数，w11 第二字节为溢出。模式 0 时部分字段复用为原厂快照。
- 页 7 的 w1 读数，w5 四字节为序号、来源（1 USB / 2 RF）、待消费来源、最近 END 相位，w8 接受参考计数。页 6 的 w3 非零命中、w5 有效参考、w6 异常跨拍、w8 回调、w10 合格空读、w11 连续空读段。详见 W236 和 W237 的 README。
## 8. 产出要求

- 每个 HEX：`build*.py` 可复现，SHA-256 写进 CHANGELOG/manifest/记忆。
- 每个 lab：README（协议、判读、回退、未验证项）、测试脚本与 JSON 结果、`evidence/` 原始数据。
- 文档语言中文，数字带单位，“测得/推断/未验证”分清。不要宣称“实现 SensorLock”直到 5c 的判据在实机成立。

- 本轮先更新 `W237-LAB/RESULTS.md`、`README.md`、`OrcusConfig/CHANGELOG.md` 顶部和 `.workbuddy-ai/memory/YYYY-MM-DD.md`。明确区分用户报告已刷、协议实机确认、无线读写实测、离线仿真和推断。修改驱动时同步版本、测试和旧版备份。
- 复现命令：在 W237-LAB 中执行 `python -B build237.py`、`python -B test237.py`、`python -B test_wireless237.py`；驱动目录执行 `python -B build_driver.py --w237`、`python -B test_driver.py --w237`、`powershell -NoProfile -File test_r1.ps1`。改动共享代码后再跑 W236-LAB/regression236.py 和 W225-LAB/rx/test45.py。使用新输出目录打包，不覆盖已发布目录。
- 若确需新 HEX，在仓库根目录使用 `python -B OrcusConfig/updater-builder/build_orcus_updater.py --mouse <hex> --label <LABEL> --mouse-label <L> --output OrcusConfig/release/<LABEL>-1.10-CUSTOM-UPDATER --note "..."`。核对 manifest.json 内 packed_sha256 等于 HEX 文件 SHA-256、stock_layout_equal=true 和 EXE 摘要，给出用户手动刷写路径，未上机前注明未实机验证。
