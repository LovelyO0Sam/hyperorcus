# W234F：暂停窗口能不能读 Motion_Burst？——op9 pause-read 探针

**实验固件，未刷写、未实机验证，不是 SensorLock 固件。** W234F 是 W234E 的超集：保留 W234D 的同步 hold/pulse、W233 原顺序对照和 W234E 的 op8 gate-train，并新增 **op9 `pause-read`**。有线鼠标专用，schema 0x022F。

> 后续 [W234G](../W234G-CYCLE-READ-LAB/README.md) 保留本探针全部功能，并新增 op10 `cycle-read`（连续周期内每周期读 Motion_Burst）。若尚未刷写 W234F，可直接使用 W234G。

## 要回答的问题

W234E 的 gate-train 验证的是控制原语：释放 `07:40=40` → 等首帧 → 写 `07:40=41` 暂停 → 下一周期再释放。但一报告一帧还需要把本周期位移读出来。关键问题：

> 传感器在 `07:40=41` 暂停后，Motion_Burst `0x16` 还能不能读到刚才那一帧的位移？还是必须在暂停之前读？

- **读在前**：看到首帧边沿 → 立即做 7 字节 Motion_Burst → 再写 `41` 暂停；
- **暂停在前**：看到首帧边沿 → 写 `41` 暂停 → 等待设定时间 → 在暂停状态做 7 字节 Motion_Burst。

两种顺序都必须实测：如果暂停会清掉或禁止读取已完成的帧，那么“先暂停再读”的方案就不成立；如果暂停不影响已锁存数据，就可以把门控和读取放进同一个周期。

## op9 行为

`pause-read` 的每次命令只做一个周期（避免一次命令里多次释放/暂停导致判读复杂）：

1. 如果带 `--sync`，先写公共同步配置；`--sync --w233-order` 则写 W233 原版最终寄存器（05/05、8F/70、U=0x14）。
2. 在 Bank 7 写 `07:40=41`，再写 `40` 释放，记录释放后的时间零点。
3. 轮询目标寄存器（默认 `7:17`）直到首次变化，记录**首帧延迟**；默认超时 2000 µs。
4. 根据 flags bit5：
   - 默认（bit5=0）：先做 7 字节 Motion_Burst `0x16 + 0x00×6`，保存 RX[0..6]，再写 `41` 暂停；
   - `--read-after-pause`（bit5=1）：先写 `41`，等待 `--pause-delay-us`，再读 Motion_Burst。
5. 记录读取完成时刻（相对释放），保存 RX[0..6] 和顺序位，退出时强制回放原厂配方。

结果字段：

- `t_pulse` = 首帧延迟（µs）；
- `t_release` = 读取完成延迟（µs）；
- `changes=1`、`done=1` 表示完成一个周期；
- 结果窗口 +0..6 为 RX[0..6]，+7 为 0（先读后暂停）或 1（先暂停后读）；
- 无首帧边沿时状态为 7，仍会暂停并回放原厂配置。

## 离线验证

`test234f.py` 通过，包含原 W234b/C/D/E 全部回归，并新增：

- `op9_read_before_pause`：仿真读到 `FF A4 BF 02 00 FF FF`，首帧延迟 99 µs，读取完成 105 µs，motion 位为 1；
- `op9_pause_before_read`：暂停 50 µs 后读取，仿真得到 `FF A4 BF 07 00 FC FF`，读取完成 165 µs。**注意**：SimSensor 只在 burst 读取时锁存运动，为了测试“暂停不清掉已有数据”的代码路径，这条测试预先锁存了位移；真实传感器是否在暂停后保留本帧数据，必须由实机回答。
- `op9_w233_order`：验证 05/05、8F/70、U=0x14 配置分支；
- `op9_no_edge`：超时状态 7，退出回放正常。

这些是 Unicorn/Thumb 仿真断言，不是实机结果。

## 产物与刷写

| 文件 | SHA-256 |
|---|---|
| [W234F.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W234F-PAUSE-READ-LAB/W234f.hex>) | `c7f92575110388205120738a570a7ea2b1a180888b9195851364eaa776296386` |
| [W234F 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W234F-PAUSE-READ-1.10-CUSTOM-UPDATER/ORCUS-H20-W234F-PAUSE-READ-MOUSE-ONLY.exe>) | `6856e4e31993dd982f20a135e64b92e20832460365bc4a3ab0ce757d27057bc0` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`、未上机。保留 W240B/W240/W239/W238/W237/W233/W233S/W234D/W234E/Previous/Recovery/原厂 1.10；接收器不动。**刷写前关闭驱动**；只手动刷鼠标更新器；W234F 只接受有线 target 0，`info` 仍显示 `W234b`（协议 0x022F）。

**建议直接刷 W234F**，它已经包含 W234E 的 gate-train 和 W234D 的 hold/pulse/寄存器对照。如果已经刷了 W234E，可以先跑 gate-train，再刷 W234F 做 pause-read。

## 实机测试命令

测试需要鼠标在垫上**持续缓慢移动**，因为只有运动时 Motion_Burst 的 motion 位和 ΔX/ΔY 才非零。每次命令只做一个周期，建议用 `--repeat` 连续跑多次，并在整个命令期间保持移动。

```powershell
python -B OrcusConfig/research/W234F-PAUSE-READ-LAB/probe234f.py info

# 先读后暂停：看到首帧后先读 Motion_Burst，再暂停
python -B OrcusConfig/research/W234F-PAUSE-READ-LAB/probe234f.py pause-read `
  --sync --timeout-us 2000 --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234F-PAUSE-READ-LAB/evidence/read-before-pause-sync.json

# 先暂停后读：暂停 50 us 再读
python -B OrcusConfig/research/W234F-PAUSE-READ-LAB/probe234f.py pause-read `
  --sync --read-after-pause --pause-delay-us 50 --timeout-us 2000 `
  --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234F-PAUSE-READ-LAB/evidence/read-after-pause-50-sync.json

# 对照：同样顺序但不写同步配置
python -B OrcusConfig/research/W234F-PAUSE-READ-LAB/probe234f.py pause-read `
  --read-after-pause --pause-delay-us 50 --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234F-PAUSE-READ-LAB/evidence/read-after-pause-stock.json
```

如果时间允许，再测 `--sync --read-after-pause --pause-delay-us 0` 和 `--pause-delay-us 200`，看延迟是否影响数据；以及 `--sync --w233-order` 的同一组命令。

主机摘要会打印 `motion_runs=N/总次数`，并逐条打印：

```
status=ok edge=...us read_end=...us motion=True dx=... dy=... rx=[FF A4 BF ...]
```

## 判读

1. **先读后暂停**应能在移动时读到 `motion=True` 和非零 `dx/dy`；这是确认“帧完成后读当前帧”的基线。
2. **先暂停后读**如果也返回相同的 motion/位移，说明 `07:40=41` 暂停不会清掉本帧已锁存的数据，门控架构可以采用“暂停→读→处理→下周期释放”。
3. 如果先暂停后读总是 `motion=False` 或 `dx=dy=0`，而先读后暂停正常，说明暂停后读不到本帧数据（或暂停会清锁存），则必须在暂停前读取，并通过硬件定时控制读取窗口。
4. 如果两种顺序在鼠标移动时都读不到 motion，先检查是否真的在移动、是否被别的程序占用、以及 `--timeout-us` 是否足够；再与 W234 的 op5/op6 结果对照，不要直接得出“传感器坏了”的结论。
5. 即使 pause-read 正常，也只证明一个周期的读取路径，**不是 8 kHz 时序、不是一报告一帧、不是光学延迟、不是 SensorLock**。

## 限制

- 轮询探针每周期只读一次（`--repeat` 是多次独立命令，不是连续 8 kHz 训练），测量的是命令内首帧后读取，不等价于 8 kHz 每 125 µs 出帧。
- 目标 `0x17` 逐帧变化不是 100%；超时状态 7 可能来自漏边沿、静止、或等待时间不足。
- 先暂停后读的仿真数据预置了运动锁存，不能替代实机验证。
- 本探针不控制 USB SOF/RF 时隙、不测报告取数到主机的延迟、不处理模式切换/落地或长时间可靠性。

## 复现

```powershell
cd OrcusConfig/research/W234F-PAUSE-READ-LAB
python -B build234f.py
python -B test234f.py
```

日志：`test234f.log`、`build-updater.log`。
