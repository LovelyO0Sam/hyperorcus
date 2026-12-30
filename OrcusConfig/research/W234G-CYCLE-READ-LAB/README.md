# W234G：多周期门控 + 每周期读取 Motion_Burst（op10 cycle-read）

**实验固件，未刷写、未实机验证，不是 SensorLock 固件。** W234G 是 W234F 的超集：保留 W234D/E/F 的全部功能，并新增 **op10 `cycle-read`**。有线鼠标专用，schema 0x022F。

## 要回答的问题

W234E 的 gate-train 验证了“释放→首帧→暂停→暂停期间无额外帧”的控制时序；W234F 的 pause-read 验证了单周期在暂停前/后读取 Motion_Burst 的路径。下一步是把两者合起来：

> 连续多个周期，每个周期都释放一次、等首帧、读一次 7 字节 Motion_Burst、暂停，再进入下一周期；每个周期是否都能拿到首帧延迟和有效位移？

这验证的是多周期“一周期一帧一读”的控制/读取路径，默认周期 500 µs，**不是 8 kHz 时序**。轮询 SPI 探针不足以证明 125 µs 周期的性能，也不做 USB SOF/RF 相位、报告取数延迟、模式切换/落地或长期可靠性。

## op10 行为

每次命令运行 1–4 个周期（固件内部把 count 限制在 1..4，interval 限制在 200..2000 µs）：

1. 如果带 `--sync`，先写公共同步配置；`--sync --w233-order` 则写 W233 原版最终寄存器（05/05、8F/70、U=0x14）。
2. 在 Bank 7 写 `07:40=41` 初始暂停，然后每个周期在目标时刻写 `40` 释放。
3. 轮询目标寄存器（默认 `7:17`）直到首次变化；记录首帧延迟。
4. 默认顺序（flags bit5=0）：先做 7 字节 Motion_Burst `0x16 + 0x00×6`，保存 RX 数据，再写 `41` 暂停。
5. `--read-after-pause`（flags bit5=1）：先写 `41` 暂停，等待 `gap_us`（`--pause-delay-us`）后读 Motion_Burst。
6. 下一周期再次写 `40`。最多四个周期的记录写入 32 字节结果窗口。

每个周期 8 字节记录：

```
<HBBhh
  首帧延迟(us)   RX[1]  RX[2]  ΔX(s16)  ΔY(s16)
```

`changes` 是观察到首帧的周期数，`done` 是完成周期数；旧结果字 3 的 `t_pulse`/`t_release` 是首/末次释放偏移，主机据此算平均释放间隔。主机在 flags 中设置 bit2，确保 op10 退出时也强制回放原厂配方（op10 不在探针内置的强制回放 op 列表里）。

**限制**：op10 不重复 W234E 的“暂停期间继续扫描额外边沿”步骤；它专注于每周期读取路径。暂停是否可靠由 W234E gate-train 单独验证。

## 离线验证

`test234g.py` 通过，包含原 W234b/C/D/E/F 全部回归，并新增：

- `op10_cycle_read`：3 个 500 µs 周期、先读后暂停；每周期记录都是 `[首帧约 99 µs, RX1=A4, RX2=BF, ΔX=2, ΔY=-1]`；`changes=3`、`done=3`、首末释放差约 1000 µs。
- `op10_cycle_read_pause_first`：单周期先暂停 50 µs 再读，仿真（预锁存运动）得到 `[99, A4, BF, 7, -4]`。
- `op10_no_edge`：2 个周期无目标变化时记录全零、`changes=0`、`done=2`，退出回放正常。

**仿真器修正**：原 SimSensor 在写 `40` 释放时只重置 `frame_origin`，没有重置 `last_motion_frame`，导致重复释放后的后续周期索引相同、运动不再锁存。W234G 的测试副本把 `last_motion_frame` 在释放时重置为 -1；这是测试模型修正，不改变真实传感器行为。真实多周期运动数据仍需实机验证。

## 产物与刷写

| 文件 | SHA-256 |
|---|---|
| [W234G.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W234G-CYCLE-READ-LAB/W234g.hex>) | `7144745b13c2ce4fc99d453d5e9cdd369f481ec2c770a8c580fbc3ed50c8dce9` |
| [W234G 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W234G-CYCLE-READ-1.10-CUSTOM-UPDATER/ORCUS-H20-W234G-CYCLE-READ-MOUSE-ONLY.exe>) | `d655ab7bd9abf5728f60d6d4a435e41d4ebb2317013ea84d2668eecb108c31e5` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`、未上机。保留 W240B/W240/W239/W238/W237/W233/W233S/W234D/W234E/W234F/Previous/Recovery/原厂 1.10；接收器不动。**刷写前关闭驱动**；只手动刷鼠标更新器；`info` 仍显示 `W234b`（协议 0x022F）。

**顺序建议**：你当前已经打开了 W234E 更新器进程，且 W234E/W234F 都还没有实机数据；建议先完成 W234E 的 gate-train 和 W234F 的 pause-read，再做多周期 cycle-read。W234G 是当前最全的超集，若确认跳过前面的，也可以直接刷 W234G，它包含全部命令。

## 实机测试命令

测试需要鼠标在垫上**持续缓慢移动**；Motion_Burst 的 motion 位和 ΔX/ΔY 只有运动时才非零。每次运行默认 4 个周期、周期 500 µs；用 `--repeat` 多次运行。注意：

- `--interval-us` 是每个周期之间的时间（µs）；
- `--interval` 是两次独立运行之间的等待（秒）。

```powershell
python -B OrcusConfig/research/W234G-CYCLE-READ-LAB/probe234g.py info

# 4 个周期，先读后暂停，公共同步配置
python -B OrcusConfig/research/W234G-CYCLE-READ-LAB/probe234g.py cycle-read `
  --interval-us 500 --count 4 --sync --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234G-CYCLE-READ-LAB/evidence/cycle-read-sync.json

# 4 个周期，先暂停 50 us 再读
python -B OrcusConfig/research/W234G-CYCLE-READ-LAB/probe234g.py cycle-read `
  --interval-us 500 --count 4 --sync --read-after-pause --pause-delay-us 50 `
  --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234G-CYCLE-READ-LAB/evidence/cycle-read-pause-first-50-sync.json

# 对照：不写同步配置
python -B OrcusConfig/research/W234G-CYCLE-READ-LAB/probe234g.py cycle-read `
  --interval-us 500 --count 4 --read-after-pause --pause-delay-us 50 `
  --repeat 20 --interval 0.05 `
  --out OrcusConfig/research/W234G-CYCLE-READ-LAB/evidence/cycle-read-pause-first-stock.json
```

摘要会给出 `motion_cycles=有运动周期数/总周期数`，并逐周期打印 `lat`、`rx1`、`rx2`、`dx`、`dy`、`motion`。

## 判读

- 先读后暂停的每个周期应能返回有效的 `RX2=BF`、`motion=True` 和非零位移；若某些周期没有，先检查鼠标是否持续运动、是否目标寄存器漏边沿。
- 先暂停后读若也能得到相同数据，说明暂停不会破坏已锁存的本帧数据；若只有先读后暂停正常，则必须把读取放在暂停之前。
- 如果 500 µs 周期下每个周期都有首帧和有效位移，这只证明多周期控制+读取路径；**8 kHz 的 125 µs 时序、报告取数截止、USB/RF 相位和绝对延迟仍未证明**。
- 不要把 `motion_cycles` 接近总周期数误写成 SensorLock；独立验证仍缺失。

## 复现

```powershell
cd OrcusConfig/research/W234G-CYCLE-READ-LAB
python -B build234g.py
python -B test234g.py
```

日志：`test234g.log`、`build-updater.log`。
