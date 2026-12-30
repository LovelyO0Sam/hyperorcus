# HY41 上游证据账本（本地镜像 refs/，离线可复核）

拉取时间：2026-12-28 09:56–09:57 SGT。全部为只读克隆，未修改上游。

| 目录 | 仓库 | HEAD | 与 HY41 的关系 |
|---|---|---|---|
| `refs/v4` | Qiye-Theideamaker/ViperV4Pro-OpenConfig | `25a23e4` 2026-12-28 07:39 SGT `release(v1.13.03)` | 防变砖硬件特征校验；40 拍帧同步训练与寄存器契约 |
| `refs/v3` | Qiye-Theideamaker/ViperV3Pro-OpenConfig | `83d3959` 2026-12-28 07:39 SGT `release(v2.1.03)` | `OpenV3 v1.20.01` 非阻塞硬件闭环帧同步 C 源码 + 仿真 |
| `refs/hyperdrako` | gitlab.jaceee.dev/open/hyperdrako `dev` | `54d2896` 2026-12-18 07:55 SGT `0.5.2-alpha.10` | 真实传感器逐帧物理测量、PI+ΣΔ、停帧/暂停故障 |
| `refs/puresync` | shaiuxx/WLMouse-Beast-X-V2-PureSync | `14ae0b6` 2026-12-26 08:01 SGT `v1.1.0` | Locked/Raw/Free、Auto Port Timing、Sync Recovery |
| `refs/rawm` | gusTavPeres/rawm-fw | `eec154d` | nRF54H20 三模单核架构参考，无 ORCUS 映射 |
| `refs/titan1` | Keroroa/titan1-m1k-firmware | `8bd978f` | PMW3360 125 µs SOF 对齐旧例 |
| `refs/dareu` | optozorax/dareu-a970 | `c2ba353` | 有线单向 loader 架构旧例 |
| `refs/zaunkoenig` | zaunkoenig-firmware/m1k-firmware | `696f6a7` | AVR 时代参考 |

## 1. Viper V4 Pro（今日 v1.13.03）

- `refs/v4/CHANGELOG.md` / `refs/v4/ViperConfig4/FirmwareManager.cs`：今日新增原厂正品硬件特征校验（防异常搬板变砖）、接收器三路灯光对齐、流式 UI、免管理员更新优化。
- `refs/v4/docs/TECHNICAL_NOTES.md` §2–§3、§5（Focus Pro 50K Gen-3，PID `0x5A`）：
  * `b24:40 = 0x41` 运行使能、`b24:41` 锁相分频（`0x10`=16K, `0x11`=8K, `0x12`=4K, `0x13`=2K, `0x14`=1K）、`b24:46 = 0x80` 8K 锁相开关。
  * 训练：写 `b24:40=0x11`、`b24:43=0x80`，关中断按精确 125 µs 向同步引脚发送 **40 个硬件脉冲**，再退出训练态 `b24:43=0x00`、写 `b24:41`、写 `b24:40=0x41`。
  * 明确警告：`b24:40 = 0x00 → 0x41` 跳过 40 拍训练会导致半失锁与周期性跳跃；无线回锁通过 `4K→8K` 轮询切换触发原厂 `Mode B→Mode A` 重训（约 0.4 s，无需断电）。
  * `b6:53` 内部帧周期参数、`b6:6B` 静止死区、`b12:4D/b24:54` 落地平滑；V3 的 `b13:48/4F`、`b7:42` FPS 表在 V4 已失效。
  * **不可移植性**：ORCUS 的 `07:40` 在原生 Thumb 回放中是 `0x41→0x40` 配置括号，内部写 `07:42`，不是 40 拍脉冲训练；芯片为 PAW NEXT I，不是 Focus Pro 50K Gen-3。

## 2. Viper V3 Pro（今日 v2.1.03，OpenV3 v1.20.01）

- `refs/v3/README.md` 与 `refs/v3/OpenV3Pro/openv3_stage3.c`（875 行）、`sim_stage3_pll.c`（10 场景）：
  * `RAM_LINK_MODE` 实测 `1=RF / 4=USB`；今日修复有线/无线链路模式识别反转（有线误触发卡顿、无线高回报率帧同步异常）。
  * 硬件捕获：`GPIOTE[7]` (`0x4000611C`/`0x4000652C`, `P1.00` 下降沿) → `PPI CH[12]` (`0x4001F570/574`) → `TIMER4 TASKS_CAPTURE[4]` (`0x4001B050`)；`CC[4..5]` 原厂空闲。
  * 非阻塞执行：`fs_write_0742_nonblock` 以 60 ns 原子尝试抢 `RAM_SPI_BUSY`，忙则直接跳过本拍；保存/屏蔽 `SPIM3_INTENSET=0xFFFFFFFF`、`SPIM3_RXD/TXD_PTR/MAXCNT` 轮询 5 笔 2B 短写（约 18 µs），结束时清 `EVENTS_END/STOPPED`、清 `NVIC_ICPR1 bit15` 并恢复 `INTENSET`；完全不调用依赖 `SPIM3_IRQ` 的原厂阻塞 `SPI_WRITE`。
  * 控制律 `fs_pll_step`（`openv3_stage3.c:387-492`）：`p_nom=0x14`、`p_min/p_max=p_nom±1`、`FS_TARGET_LEAD_US=18`；按回报率自适应死区与提前量（8K: 5/18, 4K: 8/20, 2K: 14/24, 1K: 26/30）；`raw_age>5000` 丢弃；`idle_cnt>=6` 冻结归位 `p_nom` 且冷却 16 拍；非标称 P 单脉冲刹车回 `p_nom` 并冷却 24 拍；积分阈值 `deadband*2`、钳位 ±240。
  * 原厂正品传感器硬熔断：`Bank 0 reg 0x00 == 0x59`（Focus Pro 35K Gen-2），非原厂零写入旁路。
  * `sim_stage3_pll.c` 10 场景均为 16K/20K 与 1K–8K 组合、`±50ppm`、TIMER4 清零、静止冻结；`step_us=3.125` 是 35K Gen-2 的假设步长，**不是 ORCUS 系数**。

## 3. HyperDrako dev `54d2896`（真实物理证据核心）

- `plan/66-sensor-timing-lab.md`：Teensy 光探头 + 独立 SPI 时序；拟合 `frame = 1.24888 µs × P − 0.156 µs`（残差 0.032 µs rms，最大 0.081）；P 写入跨帧约取新旧长度中点，下一帧才全新长度，末 20 µs 写入延后一帧；帧时钟自有振荡器，小时级漂移 ~0.26%，快门变化不驱动帧；静帧 2 分钟 10% 捕获有停顿（频繁 P 写升到 36%）；`0x01:53` 每帧变化 1 次，闪光重心后 45–48 µs，SQUAL 晚 ~2.2 µs。
- `plan/67-pause-phase-hold.md`：静止时无 MOTION 边沿，飞轮仅能保持 ~0.2–0.3 s；双读 `0x01:53`（`t1−L` 与 `t1`）判变化早晚；`fx_wr` 12.9 µs、`fx_rd` 16.8 µs；运动稳态变化沿在 ~113–117 us 后；暂停探测 ref=128 µs 曾把相位保持在 ±2–3 µs/4 s，但**每 8 读一次的 bank-1 探测把传感器推入 90–95 µs 长帧态**（plan/67 末与 plan/70 §2 隔离实验：锁关闭或 idle probe off 10/10 正常，lock+probe ~3/10 长帧）；tail-SPI 探测造成 `0x2300A8F4` 卡 1 死锁。
- `plan/70-frame-lock-open-issues.md`：硬件 MOTION 捕获路径 `GPIOTE130 IN → DPPIC130 ch3 → PPIB → DPPIC134 ch3 → TIMER132 CC4`（工作于 1 MHz/100 µs 周期，>40k 边沿 0 漏）；PI + 一阶 Σ-Δ（acquire `kp=273, ki=6`；track `kp=80, ki=2`，Q16/tick，16 ticks=1 µs；`FL_RMAX=0.95`、base ±3/4、acc ±1.5、离群门 15 µs）；写保护默认开（边沿前 10 µs 到后 4 µs，推迟 20/49654 写）；IRQ105 提到 level 3；`>2 ms` 缺口后重写 P（`fl_cur=0xFF`）；`FL_CALN=96` 边沿校准、`FL_PSETTLE=8`、`FL_RAVG_N=512`；仍未解决的问题包括偶发长帧态、~1/30 burst 失锁、p90−mean 6–9 µs、level-2 黑窗（读后 64–88 µs）。
- `plan/78-onset-regrid.md`（alpha.10 最新修复）：onset 额外读改为网格读以避免暂停后双报告；但 **regrid 与 frame-lock 组合仍不兼容**：2/10 min 停帧（0 对比），移动 `fl_t` 复现 BusFault 崩溃；因此发布版 `--frame-lock` 镜像保持字节不变。
- `fw/motion/mouse_motion.c` 提供实际 `fl_edge/fl_sd/fl_apply` 实现（仅作对照，未移植）。

## 4. PureSync v1.1.0

- `README.md`：`Locked`（1:1 光帧/USB poll，Standard shutter）、`Raw`（20K 全速）、`Free`（自由跑 + Standard/Fast 快门）；Auto Port Timing 主机扫描 ~1.5 ms 测 `hostTinUs`，`Safe 22 / Opt 16 / Turbo 12 / Ultra 10 µs` 提前量，3 秒滑动检查接收器硬件漏微帧（`0 slips` / borderline / too tight）；Wireless Sync Recovery `Smooth/Balanced/Fast/Turbo`（Turbo 约 3 ms 1:2 锁相）；Low-Latency RF 与 Fast Click Scan 8K 相位锁定；Dual-Bank 验证后提交 + 一键原厂恢复。
- `puresync-app/src/app.js` 中可见 `hostTinUs`、`tinLocked`、`dglTinMarginMode`、`dTx/dDefers/dCoal` slip 统计、`ackGainMode`。
- **固件源码未公开**（`firmware/puresync/*.hex` 仅二进制）；所有数值属于 WLMouse Beast X V2 (`0x36A7:A856/A857`)，不能当 ORCUS 参数。

## 5. 与 W120/W121/W124 的衔接

- `W121-LAB/analyze.py` 的门槛（20 MSa/s、≥10 点/脉冲、≥5 MHz 带宽、SNR≥10、≤500 ns 相对不确定度、≥3 段共 10,000 合格微帧、P99+不确定度 ≤2 µs）在 `hy41_core.Calibration.actuator_allowed` 中作为硬闸门前半；`exposure_mapping.independently_verified` 对应后半。
- `W124-LAB/feedback_contract.py` 的资格失效、deadline、未知结果隔离/禁止重试在 `FeedbackGate` 与 `FrameServo.on_unknown_write_outcome` 中以具体执行器语义落地。
- `FLASH-MOTION-LAB/capture_contract.py` 的 channel-3/CC lease、端点清除与 QUARANTINE 保留为实机接入前置条件，HY41 未擅自启用。
