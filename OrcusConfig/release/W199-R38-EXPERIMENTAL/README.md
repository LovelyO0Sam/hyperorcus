# ORCUS H20 8K 有线 W199 实验固件 · 同步写入前抑制原厂 poll

适用于 37B0:0042，原厂 0.0.1.9。只改鼠标 CPURAD。基于 W198：保留原厂 DMA 缓冲
TX `0x2FC0E800` / RX `0x2FC0E814`、GPIO P0.07 软件片选、原厂 Bank0 7 字节运动读、
DF78 抑制原厂 poll 和诊断页（page 4/5/6、snapshot/compare）。

## W199 接管顺序

第一笔同步配置前先检查并设置 DF78，阻止新 poll。复查 E1F1、BB80、BB84。同步写入期间保持 mode=0 和 E1F1=0，让原厂 IRQ 完成同步传输。写入结束后再接管 DMA。配置中途写入失败时，尝试切回 Bank0 并调用原厂重放，然后释放 DF78。未自动重试 feed。

| 拒绝状态 | 含义 |
|---|---|
| 0x01 | 入口条件不满足，可能已有 SPI 事务 |
| 0x10 | 配置写完后发现 SPI 忙，检查光标，必要时 reinit |
| 0x12 | 第一笔同步写入返回失败 |
| 0x13 | 抑制 poll 后复查发现 SPI 未就绪，未写配置 |
| 0x14 | 部分写入后失败，Bank0 和原厂重放调用返回成功 |
| 0x15 | 恢复失败，执行 reinit，通信不可用时重新插拔 |
| 0x16 | DF78 已被占用，保留其原值 |

feed.stock_rx 是最近一次原厂路径快照。接管期间以 feed.stats.feed_rx 为准。

## W199 时序

沿用 W198 同步配置，接管时保持 Bank07。SPIM130 PRESCALER 保持 2。
按 SPI 8 MHz、TIMER131 16 MHz 估算，第一笔写结束到第二笔开始约 18 µs。
这些时间是定时器目标，实际 SCK、CS 高电平是否达到 300 ns 和曝光同步仍需实测。

| phase | 触发 | 发送 | 长度 | 说明 |
|---|---|---|---:|---|
| 0 | CC0=32 (2 µs) | `C0 41` (`0x2FC0E800`) | 2 | Bank07 置 `07:40.bit0` |
| 1 | CC1=352 (22 µs) | `C0 40` (`0x2FC0E804`) | 2 | Bank07 清 `07:40.bit0` |
| 2 | CC4=672 (42 µs) | `FF 00` (`0x2FC0E808`) | 2 | 切回 Bank0 |
| 3 | CC3=992 (62 µs) | `16 00×6` (`0x2FC0E80C`) | 7 | Bank0 原厂运动读，RX `0x2FC0E814`；门禁 `RX[2]&0xF7==0xB7`，解码 `0xE07EEE0(RX+1,6)` |
| 4 | CC5=1536 (96 µs) | `FF 07` (`0x2FC0E81C` = RX+8) | 2 | 回到 Bank07 准备下一帧 |

- TIMER131 每次只允许一个比较事件发布到 SPIM START 通道。END 处理先关闭当前唯一的发布端，更新 DMA、拉低 CS、执行 DSB 后，只开放下一相。CC2=2000 清计数保持 125 µs。
- W198 实机成功采集的 2.032012 秒内，16221 帧均进入解码，约 7982.7 Hz。前两次接管分别发生同步写入拒绝和 HID 通信失败。W199 保留上述时序，尚未实机验证。
- GPIO P0.07 软件片选：每个 END 先拉高，循环延时 32 次 后拉低为下一次传输做准备；
  `FF 07` 暂存在 RX 缓冲 +8（`0x2FC0E81C`），7 字节读只覆盖 `RX[0..6]`，不冲突。
- `stop`/`reinit` 先切 Bank0，再通过原厂 `0xE07F311` 配置重放恢复原厂传感器配置；
  TIMER130 在重放完成后重启。
- 诊断保留：`snapshot`/`compare`、GET page 4（原厂 END 快照）、page 5/6（SPIM/GPIO 寄存器）、
  `stats` 的 `frames/errors/decoded/feed_rx`。

## 长度校验与失步恢复

END 逐相核对 RXD 和 TXD 的 AMOUNT。长度不符时 errors 加一，暂停并清零 TIMER131，
用临时 phase 5 单独发送 FF 07。成功后再次清计数，从 CC0 开始 phase 0。恢复传输也失败时停在 mode 2，请执行 stop。
last_bad_amount 按 00 PP TT RR 显示最近异常的相位、TX 和 RX 长度，例如 00030202。
若 phase 0 双向长度均为 0，需结合 errors 判断。相同长度的写相错位无法仅凭 AMOUNT 区分。

last 和 feed_rx 仅保留最近一次长度正确的 phase 3 读。frames 统计此类读，decoded 统计通过门禁并调用解码器的次数。
检查 frames 持续增长、errors=0、last=00FF0707、decoded=frames，且光标正常。单看相等的计数不足以证明未失步。

## 预期结果

- `feed` 返回 `a0`，`feed_rx` 的 `RX[2]` 为 `B7/BF`，`decoded` 与 `frames` 同步增长。
- 移动鼠标光标正常移动；`stop` 正常返回 `mode=0`。
- 若 feed 返回 a3，先查 stats。mode=3 时已接管，无需重复 feed。

## 实机采集

刷写有风险，请先准备备用鼠标和 Recovery。在发布目录运行（采集期间持续移动鼠标）：

~~~powershell
python.exe Tools/w167_diag.py snapshot
python.exe Tools/w167_diag.py compare --yes > W199-compare.json
~~~

compare 的 interval 给出主机两次 stats 请求之间的估算运动读取帧率 estimated_frame_hz、长度错误 errors 和未进入解码的完整读 rejected_reads。目标接近 8000 Hz，且两项错误均为 0。均值不能证明每一帧都没有抖动，也不代表实测 USB 报告率。

查看 stopped.wraps_p1_to_p4。四个计数分别表示从前一相 END 到 phase 1、2、3、4 的 END 处理时观察到了 CC2 周期边界。每次 feed 清零，各计数在 255 饱和。正常跨帧的 phase 0 和恢复阶段不统计。事件标志只能说明跨过至少一次边界，不能精确计数多个周期，也不能区分 ISR 延迟与实际传输延迟。若第 1 和第 3 项高，优先检查 C0 41 → C0 40 和 FF 00 → 运动读。

若 compare 收到明确的 a3 拒绝，只读 stats 并报告 mode/status/phase。若 HID 传输失败，记录页码和 WinError。接管结果不明时尝试一次 stop，不自动重复 feed。若 mode=0 但光标仍异常，可用 reinit 恢复。

若异常：

~~~powershell
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py reinit --yes
~~~

## 离线回归

`test199.py` 通过：takeover 18、wrap_stats 5、route_order 10、realign 21、diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`；
验证了 5 相逐帧序列、原厂 DMA 缓冲布局、Bank07 配置写入、门禁/解码、GPIO 软件片选、
真实解码/队列/回调/USB 报告投递、stop 触发原厂重放。

更新器 SHA-256 为 `fe89d30c3e0cc1c4ce43b5b865cf1e785455187592be77cef152a87b065eade2`；`W199.hex` SHA-256：
`ae5dc213d6ef90bfe27d9c765bbfc2882953d4864f3b5fcb72af6e1df5e8f7bd`。
完整文件哈希见 SHA256SUMS.txt。
