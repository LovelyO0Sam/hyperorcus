# W234E：07:40 闭环门控探针——每个释放周期等首帧后暂停

**实验固件，未刷写、未实机验证，不是 SensorLock 固件。** W234E 是 W234D 的超集：保留 W234D 的同步 hold/pulse、W233 原顺序对照，并新增 **op8 `gate-train`**。有线鼠标专用，schema 仍为 0x022F。

> 后续 [W234F](../W234F-PAUSE-READ-LAB/README.md) 保留本探针全部功能，并新增 op9 `pause-read`（暂停前/后读 Motion_Burst）。若尚未刷写 W234E，可直接使用 W234F。

## 要回答的问题

W234 实机已证明：`07:40=41` 暂停帧更新，`40` 恢复并重定相位；释放后传感器会继续自由运行。W234C 实机证明公共同步配置会改变帧行为，但单次脉冲后仍会自由运行。于是下一步不是再找“一次性触发”，而是验证一个门控原语：

> 每个周期释放一次 `07:40=40`，等到本周期首个帧边沿后立刻写 `41` 暂停；下一周期再释放。若能稳定做到每周期恰好一帧、暂停期间零额外边沿、释放到首帧延迟稳定，就具备了做“一报告一帧”调度器的基本原语。

这是 8 kHz SensorLock 的必要条件，但**还不是完整 SensorLock**：本探针不做 Motion_Burst 读取、不做 USB SOF/RF 时隙控制、不测光学采帧到 USB 传输的绝对延迟、不处理模式切换/落地。

## op8 的具体行为

`gate-train` 只在 Bank 7 运行，目标寄存器默认 `7:17`（`0x17` 与 Bank 0 的逐帧数据寄存器一致，W234 实机验证过）。流程：

1. 读取目标寄存器作为基线。
2. 在预定周期起点写 `07:40=40` 释放帧引擎。
3. 轮询目标寄存器，等到第一次变化；记录从释放写完成到该次读完成的时间（µs）。
4. **立即**写 `07:40=41` 暂停。
5. 重新读取一次目标寄存器作为暂停后的基线，然后继续轮询到下一周期前的安全点；若暂停期间目标寄存器仍变化，额外变化会计入 `changes`。
6. 下一个周期再次写 `40` 释放。

每个周期的首边沿延迟（0 表示该周期没有观察到边沿）存入 32 字节结果窗口的 16 个 `u16`；`changes` 是全部观察到的变化数，`done` 是完成的周期数；旧的结果字 3 中 `t_pulse`/`t_release` 存放首/末次释放相对训练起点的偏移，主机据此计算平均释放间隔。

### 同步配置选项

- 无 `--sync`：不写同步配置，使用探针进入前的原厂寄存器。
- `--sync`：写公共同步配置 `00:40 |= 0x80`、`0D:48=FC`、`06:53/62=03`、`06:6D/6E=8F/70`、`07:42=19`。
- `--sync --w233-order`：同样先写同步表，再写 W233 原版 8K FPS 配置 `06:53/62=05`、`07:42=14`，`06:6D/6E` 保持 `8F/70`。

`sync_common` 现在会先显式切回 Bank 0，再读写 `00:40` 和 `0D:48`，因为 op8 在 setup 之后才执行同步配置，而 setup 已切到 Bank 7。仿真测试已经覆盖了这一点。

所有写入类操作退出时仍强制回放原厂配方。

## 为什么默认是 250 µs，而不是 125 µs

本探针用轮询 SPI 读目标寄存器，单次读约 20–22 µs；每周期在下一周期前还要留出暂停/释放的写入余量。250 µs 周期下可以干净地观察“释放→首帧→暂停→暂停期间无帧”，是验证控制原语的安全工作点。

固件允许 120–1000 µs，但 **125 µs 不是本探针能可靠测 8 kHz 的时序路径**：在 24 µs 的暂停前安全余量下，可能还没轮询到 L≈100 µs 的首帧就进入暂停，结果出现 `cycles_with_edge < done`，不能据此判定传感器在 8 kHz 下失败。8 kHz 的脉冲/读取时序必须由硬件定时器/DPPI 路径（类似 W233 的 `TIMER/DPPIC/SPIM` 链路）实现，而不是这个轮询探针。

## 离线验证

`test234e.py` 通过，包含原 W234b/C/D 全部回归，并新增：

- `op8_gate_train`：模拟传感器下 4 个 250 µs 周期得到 `changes=4`、`done=4`、每周期首边沿约 99 µs、首末释放间隔 749 µs；暂停扫描没有额外变化；退出回放正确。
- `op8_gate_train_w233_order`：`--sync --w233-order` 使用 05/05、8F/70、U=0x14，并在 2 个周期内每个周期只观察到一个边沿。

这些是 Unicorn 对真实 Thumb 的仿真断言，不代表实机结果。

## 产物与刷写

| 文件 | SHA-256 |
|---|---|
| [W234E.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W234E-GATE-TRAIN-LAB/W234e.hex>) | `8d1cda17d98e2cab03cdcadc9bba9fe9cb11dcee47bd0343734f47bd59d3b79f` |
| [W234E 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W234E-GATE-TRAIN-1.10-CUSTOM-UPDATER/ORCUS-H20-W234E-GATE-TRAIN-MOUSE-ONLY.exe>) | `60f71373f04d1d3dd807afd5ed56c0d7e39a5c229d4879f447a42f53e2747db7` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`、未上机。保留 W240B/W240/W239/W238/W237/W233/W233S/W234D/Previous/Recovery/原厂 1.10；接收器不动。**刷写前关闭驱动**；只手动刷鼠标更新器；W234E 只接受有线 target 0，`info` 仍显示 `W234b`（协议是 0x022F）。

如果还没刷 W234D，可直接刷 W234E；W234D 的 `hold-0740 --sync`、`pulse-0740 --sync`、`period-0742 --sync --w233-order` 在 W234E 上同样可用。

## 实机测试命令

在仓库根目录执行：

```powershell
python -B OrcusConfig/research/W234E-GATE-TRAIN-LAB/probe234e.py info

# 原厂寄存器，250 us 周期门控训练
python -B OrcusConfig/research/W234E-GATE-TRAIN-LAB/probe234e.py gate-train `
  --interval-us 250 --count 8 `
  --out OrcusConfig/research/W234E-GATE-TRAIN-LAB/evidence/stock-gate-250.json

# 公共同步配置
python -B OrcusConfig/research/W234E-GATE-TRAIN-LAB/probe234e.py gate-train `
  --interval-us 250 --count 8 --sync `
  --out OrcusConfig/research/W234E-GATE-TRAIN-LAB/evidence/sync-gate-250.json

# W233 原版最终寄存器状态
python -B OrcusConfig/research/W234E-GATE-TRAIN-LAB/probe234e.py gate-train `
  --interval-us 250 --count 8 --sync --w233-order `
  --out OrcusConfig/research/W234E-GATE-TRAIN-LAB/evidence/w233-gate-250.json
```

如果时间允许，再用 `--interval-us 200 --count 8 --sync` 看门控在更短周期下是否仍每周期一个首边沿。**不要用 `--interval-us 125` 的结果直接判断 8 kHz 成败**；那超出轮询探针的可靠时序范围。

## 判读

正常（门控原语成立）的期望是：

- `changes == done`，且 `cycles_with_edge == done`：每个释放周期观察到一个变化，暂停期间没有额外变化。
- `release_interval_avg_us` 接近请求的 250 µs；大幅超出说明轮询/暂停写入把周期拉长了。
- `pulse_first_edge_us` 稳定在释放后约 100 µs（具体值看配置），不是随机分布在 0–250 µs。

需要警惕：

- `changes > done`：暂停期间仍出现变化（`41` 没有可靠停帧）或写入太晚；检查 `cycles_with_edge` 和首边沿时间。
- `cycles_with_edge < done`：目标寄存器是概率性逐帧变化，或该周期首帧没在暂停前出现。若只在 `125 µs` 出现，优先归因于探针轮询限制；若 250 µs 也大量出现，需要改用更可靠的帧标记或硬件捕获。
- 即使 250 µs 每周期恰好一帧，也只证明门控原语；**不是 8 kHz、不是一报告一帧、不是 SensorLock**。

若出现停帧/反向/状态 5/6，立即停止；运行 `reinit`，失败则断电重连或刷回 W240B。

## 下一步（如本探针成立）

1. 用硬件定时器/DPPI 在 8 kHz 周期产生释放/暂停，并测量首帧到读取的固定延迟。
2. 在暂停窗口内验证 Motion_Burst `0x16` 能否安全读到本周期位移；这决定“暂停后读”是否可行。
3. 接入 USB SOF / 无线时隙相位，做报告取数前的截止时间调度。
4. 再谈模式切换、落地、长时间可靠性和绝对延迟；目前没有 37/80 µs 证据。

## 复现

```powershell
cd OrcusConfig/research/W234E-GATE-TRAIN-LAB
python -B build234e.py
python -B test234e.py
```

日志：`test234e.log`、`build-updater.log`。
