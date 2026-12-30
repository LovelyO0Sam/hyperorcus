# 接手提示词：ORCUS H20 8K 鼠标 SensorLock 仅固件实现（续 W234）

> 把本文全文作为第一条消息交给新 agent。工作目录 `D:\code\ViperV4Pro-OpenConfig`，主要在 `OrcusConfig/` 下。

## 0. 你的任务

接手 ORCUS H20 8K 鼠标（nRF54H20 CPURAD + **定制** PAW3955）与 Crystal 8K 接收器的固件研究。目标：**仅靠固件**把传感器帧完成时刻锁到 USB 相位，实现 XBAB SensorLock 语义（每个 8K 报告恰好一帧、零丢帧、帧龄 ~10–20 µs、不依赖传感器 RC 漂移）。参考 https://xbabtech.com/blog/sensorlock/ 。

上一轮（W234，2026-12-30）已经**实机证明**了帧控制机制、标定了帧周期、并算出"每拍整帧重启"在 8 kHz 不可行。**不要重做已完成的实验，不要重试已排除的路线**，从第 5 节 W234b 开始。

## 1. 环境与规矩

- 鼠标 USB `37B0:0042`（配置接口 `MI_02`，HID Feature 65 字节），接收器 `37B0:0036`。设备当前**有线连接，运行 W234（协议 0x022E）**。
- 固件 = 用 Keystone 对原厂 1.10 CPURAD Intel HEX 做二进制补丁；测试 = Unicorn 跑真实 Thumb 代码。工具链 Python 3.13 + capstone/keystone/unicorn/pefile/cryptography；7-Zip 在 `C:\Program Files\7-Zip`；原厂 1.10 安装器在 `D:\Orcus\1.10`。
- **刷写由用户手动完成**（运行你生成的更新器 EXE）。你通过 HID 与设备对话：`OrcusConfig/research/W225-LAB/w167_diag.py`（`find_mouse`）、`OrcusConfig/research/W234-FRAME-LAB/probe234.py`。
- 更新包：`python -B OrcusConfig/updater-builder/build_orcus_updater.py --mouse <hex> --label <LABEL> --mouse-label <L> --output OrcusConfig/release/<LABEL>-1.10-CUSTOM-UPDATER --note "..."`。生成后核对 `manifest.json` 里 `packed_sha256` == 你的 HEX SHA、`stock_layout_equal=true`。
- 项目文化：**不过度宣称**。所有结论标注"离线验证 / 实机测得 / 推断"。未刷写的构建必须写明"未实机验证"。每个 lab 有 README，`OrcusConfig/CHANGELOG.md` 顶部加条目，记忆写 `.workbuddy-ai/memory/YYYY-MM-DD.md`。
- 回退包必须保留（`release/` 下 Previous/Recovery，原厂镜像 `research/DEEPSEEK-STOCK-LAB/v1.10/`）。

## 2. 先读（按顺序）

1. `OrcusConfig/research/W234-FRAME-LAB/RESULTS.md` — 本轮全部实机结论与可行性预算（最重要）。
2. `OrcusConfig/research/W234-FRAME-LAB/README.md` — W234 协议/命令/判读。
3. `.workbuddy-ai/memory/2026-12-30.md`、`2026-12-29.md`、`2026-12-28.md` — W 系列历史、实机踩坑。
4. `OrcusConfig/research/W230-LAB/FIRMWARE-ONLY-EXPOSURE.md` — 仅固件/系统侧路线图。
5. 做 W235 时再读：`OrcusConfig/research/W225-LAB/hw167.py`（硬件路径 ISR：`_bench`、`advance`、`route`、`arm_b` 的 CC 值）、`phase210.py`（`slew208` 相位伺服：SOF 参考死区 30–34 µs、±6 tick；CC5 字面量 1616 兼作 END 捕获锁存；`watchdog(b, extended)`）、`fifo.py`（`patch`）、`test210.py`（ISR 仿真台架：`bench`/`hw_feed`/`real_pipeline`/`realign`/`route_order`/`wrap_stats`/`main(builder, artifact, output)`）、`regression.py`。
6. `OrcusConfig/research/HY41-FRAME-LAB/refs/hyperdrako/CHANGELOG.md` — PAW3950 帧锁的实机经验：P 写入相对帧边沿的时刻（lock edge time）不对会触发传感器 **~2.5 s 复位/掉帧**，改 edge time 曾直接把鼠标搞死机；**Bank 1 `0x01:53` 空闲/暂停探测会把 PAW3950 带进 90–95 µs、P 无法控制的帧状态（~3/10 次开机）**，该功能已被移除——在 ORCUS 上未验证，Bank 1 需 `--allow-bank1`，不要长驻探测。其 12k 锁台架实机 data age 均值 17.5–19.7 µs、p90 21.5–29 µs，~1/25 burst 丢锁后下一拍恢复（R1 的参考目标）。
7. `OrcusConfig/W2_FINAL_DEADLINE_AUDIT.md` — 原厂 USB 提交/完成路径（`0xE06E0D8` 提交、`0x2300D398` 端点 busy、`0x23002C5C` IN 完成路径）。

## 3. 已确立的硬件事实（W234 实机测得，直接引用，不要重测）

**帧配置与周期**
- 原厂寄存器：`07:40=40`、`07:42=25h`、`06:53=06:62=01`、`06:6D=A8`、`06:6E=90`、`06:4E=10`、`06:4F=88`、`05:44=04`。上个 agent 的 `hw_sync_enter` 写的 `06:53/62=03, 06:6D=8F, 06:6E=70, 07:42=19` 是 Nuitfanee 文档值，**不是原厂值**。
- 周期 = **1.36 µs × U**（U=60→81.5、80→109.3、100→136.1、120→163.2 µs）；公开模型的 1.25 µs 和 10.67 kFPS 假设都是错的。U≤37 都 ~50–55 µs：传感器 **~20 kfps 物理下限**，原厂就在下限，**每个 8K 报告积分 2.27 帧（2:2:3 节拍 = 原厂的 aliasing）**。
- `06:53/06:62`（sf）写入锁存**不稳定**（同一 sf=4 一次无效一次 ×4；sf=5 引发一次 `replay_fail`）。不要放进热路径。

**寄存器（Bank 0 不是标准 PixArt 布局）**
- 逐帧变化（p≈0.8–0.93/帧）：`0x07`（raw sum）、`0x17`（正常 95–120；**31–42 = 未收敛态**）。慢变：`0x08`、`0x0A`（shutter 26–28）、`0x69`。
- `0x02` 恒 `0x24`（**不是** Motion 寄存器）、`0x03/0x04` 恒 0（不是 ΔX/ΔY）。`0x16`/`0x02` 只在运动时变。
- **Bank 7 镜像 Bank 0 的数据寄存器**（`0x16`=`0x24`、`0x17`/`0x07` 逐帧变，两 bank 一致）：数据寄存器全局，**运动突发读可在 Bank 7 做**，不必每拍 FF 00/FF 07。"Bank 7 读不到运动"是 W193 之前 DMA 缓冲区问题的伪影。
- 原厂突发读：TX `16 + 6×00`，RX 7 字节；原厂门禁 `RX[2]&0xF7==0xB7`（RX[1]=observation，RX[2]=motion 字节，静止时 observation=`0x24`）。

**`07:40` bit0 = 帧引擎停/启**
- 保持 `41`：200–1500 µs 内寄存器**零更新**（16/16）。
- `41→40` 释放：**重置帧相位**——边沿同步 10 µs 脉冲在 4 个相位下，释放→首边沿恒 ~100 µs（20/20）。
- **锁存到首帧完成 L_latch ≈ 105 µs ≈ 2 帧**（W234 的 `t_release` 比锁存晚 6.5 µs）。与保持时长无关。
- 停顿（~700 µs 才有首帧）**只在 `0x17` 起始值 31–42 时发生**（每次 op 结束的原厂回放重新初始化，偶尔未收敛就被重启撞上）；正常态 0/25；W204 60 s 连续运行 0 错误。

**杂项**
- W234 轮询每样本 22.3 µs（SPIM 单次启动 ~6 µs），时间戳 ±22 µs。
- `0x2300E1EC` 是原厂自己的 SPI 忙标志：claim 时原厂事务在途 → 状态 8（~5%），**主机重试即可**（已加）。
- `0x2300F37D==1` 是原厂"传感器就绪"，claim 前置条件。

## 4. 已排除的路线（不要重试）

- **8 kHz 每拍 `41→40` 整帧重启**：L 105 + SPIM 启动 ~2 + 写 ~2 + 7 字节读 ~7 + ISR 链 ~5 ≈ 121 µs，三种顺序（W221+ 原序 / [读,41,40] / 三相 Bank 7）都差 7–10 µs。4 kHz 可行但帧龄更大、回报率减半，劣于原厂。
- **W202–W233 的"硬件 SensorLock"**：在重启后 44 µs 就读 → 读到**上一拍帧**；运行窗口 101 µs ≈ L → 这是"跨周期"和 short/long 校正的来源。别再把它当作已实现。
- **开环固定 U**：帧龄 0→125 µs 线性锯齿（U=92 时 ~0.1 s 周期），即 XBAB 说的"仅设 8000 fps 不行"。
- **主机/系统侧闭环**：只能验证/标定，无法观测曝光。

## 5. 下一步：W234b（鉴相语义）→ W235（R1：`07:42` σ-Δ 锁相）

### 5a. W234b — 在 W234 上加三个 op（小改动，再刷一次）

目的：验证"探测读"鉴相器的前提。位置 `OrcusConfig/research/W234-FRAME-LAB/build234.py`，在 `rd`（单字节读）旁加一个 N 字节突发读助手：TX `[addr, 0×n]`、`MAXCNT=n+1`、RX n+1 字节到 `0x2FC0E814`，用现有 `xfer`（超时路径已修 LR 覆盖问题）。

- **op 5 突发对**：bank 选择后，CS 低读 `[16,0,0]`（3 字节）→ 延时 `gap_us` → 再读 `[16,0×6]`（7 字节）→ CS 高；返回两组原始字节 + 两次 END 的 GRTC 时间戳。要回答：(1) 3 字节部分读的 byte2 是否就是 motion 字节、bit7 是否"自上次读后有新帧"；(2) **部分读是否清 MOTION 锁存**（随后 7 字节读 bit7 是否变 0）；(3) 部分读之后 7 字节读的 Δ 是否仍是同一帧（Δ 锁存到完整读才清？）；(4) Bank 7 与 Bank 0 的 7 字节是否逐字节一致。
- **op 6 突发扫描**：每 ~22 µs 读一次 `[16,0,0]`，记录 motion bit 0→1 的时间戳（复用 op 0 的 16 条时间戳缓冲）。运动时这就是 **p=1 的帧边界标记**，用来无歧义测原厂周期和 L。
- **op 7 帧后写窗口**：等到 motion 0→1 边沿，延时 `arg0` µs 写 `07:42=arg1`，再扫 `0x17` 看帧是否继续（Hyperdrako 窗口警告的实机版；强制回放）。

op 5/6/7 都走现有 claim/finish，写过寄存器的强制回放。扩展 `test234.py`（SimSensor 加突发/锁存模型）和 `test_host234.py`。协议升 0x022F，`probe234.py` 加命令。**op 5/6/7 需要用户在窗口内持续缓慢移动鼠标**（motion 位只在运动时置位）；之前两次让用户配合都因时间窗口没对上而失败——改用 ≥40 s 长窗口循环采集，事后按"该次是否有 bit7"筛选。

### 5b. W235 — R1 固件（仅在 5a 的 (1)(2)(3) 成立后做）

设计：传感器自由运行 U=92（125.12 µs），σ-Δ 在 91/92 间抖动使平均 = USB 周期 125.0。每拍：**探测读**（3 字节，在 `t_p`）→ **正式读**（7 字节，`t_p+~10 µs`）→ 解码/入队（沿用 W225 路径）。探测位（探测读看到 bit7=1 ⇒ 帧已到 ⇒ "早"）进 σ-Δ 累加器；溢出时写 `07:42`（在帧完成后、下一帧开始前的安全窗口，即正式读之后、与本拍报告无关的时间）。帧完成时刻被锁在 `t_p` 附近，正式读帧龄 ~10 µs，零丢帧。

实现建议：在 `hw167.py` 加 `extended=235` 变体，基于 W225（`extended=False` 那条线）：
- 保留：`arm_a/arm_a2/stop_a/stop_b/stop_c` 的 SPI 接管与恢复序列、原厂 DMA 缓冲、DF78/E1EC 抑制、`sensor_reinit`（Bank 0 重试 + 原厂回放）、watchdog、IRQ418 延迟解码、`fifo.py` 分发、诊断页 4/5/6/7、自动接管。
- 去掉：每拍 FF 00/FF 07（Bank 7 直接突发读）、`hw_sync_enter` 的 Nuitfanee 配置写入（只写 `7F 07` 选 Bank 7）、ForceFPS/Downshift/平滑/B·C 实验组、W231–233 探针。
- 相位序列改为 [探测读, 正式读, (条件) 07:42 写]；`advance` 的 TX 偏移/MAXCNT、`hw_isr` 里 `p3` 触发相位与 `cmp r3,#3` 的 AMOUNT 检查、`p3` 尾部下一相位、`slew208` 死区、`hw_realign` 的 CC 复位都要跟着改。
- 新增两个计数器并暴露到页 4/8：**USB 迟到**（在 phase-0 END 采样端点 busy `0x2300D398`，前一拍报告仍在飞 ⇒ 没赶上 IN）、**丢帧/未变**（正式读 bit7=0 或与上拍相同）。
- 页 8 运行时可调（SET 后 stop→arm 生效）：`t_p` 偏移、正式读偏移、U 基值。**一次刷写，主机扫参**。
- 测试：`test210.py` 的顺序相关用例（`bench`/`route_order`/`wrap_stats`/`realign`/`hw_feed`/`real_pipeline`）按新顺序写 `test235.py`，其余原样跑；`regression.py` 全套。

**一个没人测过的关键量**：主机 IN 令牌相对 SOF 的时刻 T_in。此前 W212 有线实机 30 s "7999.9 Hz、0 跨周期"只说明**报告速率和定时器相位稳定**，**不代表每拍报告赶上了本拍 IN**（晚到的报告会挤到下一拍 IN，速率仍是 8 kHz）。T_in 至今没有任何测量。W235 必须用 USB 迟到计数（phase-0 END 时 `0x2300D398` 仍为 busy ⇒ 上一拍报告还没发完）把 T_in 的下界测出来，再定 `t_p`。

### 5c. 实机判据

W235 成功 = 持续运动下：正式读 bit7=1 占比 ≥ 99.9%（丢帧 ≤ 0.1%）、USB 迟到 ≈ 0、主机 Raw Input 8 kHz 且无周期性间隙、帧龄（正式读 END − 探测边沿）目标均值 ~15–20 µs、光标无 2:2:3 抖动感（用户主观）。失败模式与对策：丢帧高 → `t_p` 提前或 σ-Δ 增益下调；迟到高 → 整体前移；写窗口停帧（寄存器停更 >1 ms）→ 只在探测位=1 后 ≥ 20 µs 写，并复现 Hyperdrako 的 edge-time 教训。

## 6. 实机操作流程

1. 离线构建 + 全部测试通过 + 生成更新包 + 核对哈希 → 把 EXE 路径和 SHA 给用户，**请用户刷写**（不要自己运行更新器）。
2. 刷完 `python -B probe234.py info`（W234b 用新协议号）确认，再跑实验。所有实验你通过 HID 自己跑；需要运动的实验给用户 ≥ 40 s 窗口。
3. 每轮结束把原始数据存 `evidence/`，结论写 `RESULTS.md`，CHANGELOG 加条目，记忆文件追加。
4. 任何异常（光标不动/`replay_fail`/`busy` 持续）：`probe234.py reinit`，必要时请用户断电重连；不要连续重试写寄存器的 op——**原厂回放后传感器 ~150 ms 内可能处于 `0x17`≈31–42 未收敛态，此时做重启类 op 会停顿 ~700 µs**。

## 7. 必须遵守的安全规则（上一轮实机审计修掉的坑）

- **HID 帧布局**（实机验证过）：65 字节 Feature 报告 `q[3]=target, q[4]=8, q[5]=1, q[6]=op, q[8]=0x7a, q[9:13]=nonce, q[13:15]=magic, q[15:]=payload`；固件 PACKET = `q[1:]`。响应 `a[1]=status, a[4]=len, a[6]=op, a[8]=0x7a, a[15:17]=schema, a[17:]=words`。**A3 拒绝帧没有长度字节**，先判 A3 再查长度。任何新主机工具都要写"主机帧→真实 Thumb→主机解析"往返测试（`test_host234.py` 是模板）。
- **H20 SPIM130 寄存器**（从实机验证的 hw167.py 反推，与 54L 不同）：`0x104=STOPPED, 0x108=END, 0x304/0x308=INTENSET/CLR (bit2=END, IRQ421, NVIC ICPR 0xE000E2B4 bit5), 0x500=ENABLE (**7**=开), 0x610` 接管/恢复时写 `0xFFFFFFFF`, `0x704=RXD.PTR / 0x708=RXD.MAXCNT / 0x70C=RXD.AMOUNT / 0x73C=TXD.PTR / 0x740=TXD.MAXCNT / 0x744=TXD.AMOUNT`。
- **SPI 接管/恢复序列**（复制 W193+ 实机验证版，别自创）：`TASKS_STOP → 清 0x100/104/108 → ENABLE=0 → 0x610=FFFFFFFF → ENABLE=7 → 清事件`；会中止在途原厂 burst。恢复同序列后 `MAXCNT=0, INTENSET=4`。DMA 只能用原厂缓冲 `0x2FC0E800/0x2FC0E814`（其它 RAM 的 RX 是脏的）。
- **原厂回放 `0x0E07F348` 前必须 `WR(0x7F,0)` 成功**（重试 ≤8 次），失败则**不回放**（否则配方写进错误 bank，光标死到断电）；成功后 `0x2300F37D=1`。claim 前置：`[0x2300BB78/7C]`=`0x2FC0E814/E800`、`DF78==0`、`E1EC==0`、`F37D==1`。
- **Keystone 手写 Thumb 的坑**：叶函数里加 `bl` 必须保存 LR（`xfer` 超时路径曾 `bx lr` 自跳转死循环）；循环计数器放 r4–r7 或栈，**不放 r0–r3/r12**（`wr`/`delay` 会覆盖 r2/r3/r12）；条件分支用显式 `.w`，绝对 `bl` 目标不要被 Keystone 的短分支扩展改写。
- **GRTC `0x5F99C770` 只能在运行态的线程上下文读**，早期 boot hook 里读会砖（W203）。
- **测试纪律**：断言不能对空集合空洞为真（上个草稿的 op3 测试因此漏掉 Bank 7 读错）；每个"修改寄存器"的 op 结束必须回到可验证状态。
- 原厂热路径（IRQ421/418、TIMER130、解码、USB、RF）在诊断固件里**一律不动**；SensorLock 固件里只在已验证的接管框架内改。

## 8. 产出要求

- 每个 HEX：`build*.py` 可复现，SHA-256 写进 CHANGELOG/manifest/记忆。
- 每个 lab：README（协议、判读、回退、未验证项）、测试脚本与 JSON 结果、`evidence/` 原始数据。
- 文档语言中文，数字带单位，"测得/推断/未验证"分清。不要宣称"实现 SensorLock"直到 5c 的判据在实机成立。
