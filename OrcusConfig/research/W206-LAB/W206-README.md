# ORCUS H20 8K 有线 W206 实验固件 · SensorLock 默认开启

适用于 37B0:0042，原厂 0.0.1.9。只改鼠标 CPURAD。基于 W205（含 mode 2 中断保护与 0x10 重试修复），并移除了无线传输标志对硬件 SensorLock 的屏蔽：保留原厂 DMA 缓冲
TX `0x2FC0E800` / RX `0x2FC0E814`、GPIO P0.07 软件片选、原厂 Bank0 7 字节运动读、
DF78 抑制原厂 poll 和诊断页（page 4/5/6、snapshot/compare）。

## 默认行为

有线首次运动任务分发后等待约 3 秒（让 USB 枚举与主机配置完成），再完成 1 次原厂运动任务分发即自动接管，无需驻留程序，也不需要先手动 feed。若接管时原厂 SPI 忙、首笔同步写失败或接管前 E1F1 被抢占（0x10、0x12、0x13、0x17），每隔 250 次分发（约 31 ms）重试，最多 255 次（约 8 秒窗口）。其他拒绝（守卫不符、DF78 被占用等）不会自动循环。stats 中 auto_remaining 为剩余分发次数、auto_retries_left 为剩余重试预算、auto_busy 表示自动启动正在执行。mode=3 表示接管中。先 stop 再修改传感器配置或探测 DPPIC。

W206 不在启动早期访问 GRTC，避免 W203 更新后无法启动的问题；所有自动启动逻辑只在原厂运动 worker 线程运行。

抬起时暂停同步脉冲，phase 0 和 1 改发 FF 07，继续读取运动数据。放回并检测到有效运动后恢复脉冲。lift_pause 表示暂停状态，lifts_mod256 是本轮接管以来抬起次数的低 8 位。此功能没有测量曝光时间或验证 USB SOF 锁相。

在发布目录运行以下命令。monitor/compare 只读取状态；自动启动等待中会先等待接管完成（最多 20 秒），不改变接管状态。stop 取消本次通电的自动启动，feed 可手动重新开启。重新上电后恢复默认开启。接管期间主机驱动写入传感器配置（DPI、回报率等）可能不生效，可先 stop 再修改，改完重新上电或 feed。

~~~powershell
python.exe Tools/w167_diag.py stats
python.exe Tools/w167_diag.py monitor --seconds 60
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py feed --yes
~~~

已开启时 compare 只测量 2 秒并保持开启。已手动关闭时 compare 临时启动并在测量后停止。若需要恢复 W202 行为（首次移动后 3 秒再接管），使用 Recovery 下的 W202 鼠标更新器。

## W206 中断分工

SPIM130 END 在接管期间使用优先级 0x40，只处理帧时序、数据快照与触发 IRQ418。原厂 TIMER130 周期任务继续运行。IRQ418 复制运动样本，调用原厂解码，再转入原厂中断。停止时恢复 IRQ421 原优先级。callbacks 计数位于运动 worker 调用原厂回调之前，不能代替物理 USB 记录。pending 表示尚未消费的运动样本。统计时可能有一个样本在途。没有直接曝光传感器读数。

## 接管检查

第一笔同步配置前先检查并设置 DF78，阻止新 poll。复查 E1F1、BB80、BB84。同步写入期间保持 mode=0 和 E1F1=0，让原厂 IRQ 完成同步传输。写入结束后再接管 DMA。配置中途写入失败时，尝试切回 Bank0 并调用原厂重放，然后释放 DF78。仅收到 a3 且 mode=0、status 为 0x10、0x12、0x13 或 0x17 时，工具最多重试 5 次。compare 会报告 busy_retries 和 retry_statuses。

| 拒绝状态 | 含义 |
|---|---|
| 0x01 | 入口条件不满足 |
| 0x10 | 配置写完后发现 SPI 忙，检查光标，必要时 reinit |
| 0x12 | 第一笔同步写入返回失败 |
| 0x13 | 抑制 poll 后复查发现 SPI 未就绪，未写配置 |
| 0x14 | 部分写入后失败，Bank0 和原厂重放调用返回成功 |
| 0x15 | 恢复失败，执行 reinit，通信不可用时重新插拔 |
| 0x16 | DF78 已被占用，保留其原值 |
| 0x17 | 原厂 SPI 忙，尚未配置传感器 |
| 0x20–0x22 | TX、RX 指针或 SPIM 基址不符 |
| 0x23–0x2B | SPIM 配置或引脚不符 |
| 0x2C–0x35 | TIMER131 中断、快捷方式、发布或订阅寄存器非零 |
| 0x36–0x37 | DPPIC133 通道在探测前或清除后仍开启 |

工具从第 4 页读取拒绝时的寄存器值。W206 沿用 W200 的修复，避免了 W199 入口处超范围的 CBNZ 跳转。停止时在同一中断临界区关闭 TIMER、SPIM 和 DPPIC，退出临界区后再重放原厂配置。原厂重放失败会返回拒绝。

feed.stock_rx 是最近一次原厂路径快照。接管期间以 feed.stats.feed_rx 为准。

## W206 时序

沿用 W200 同步配置，接管时保持 Bank07。SPIM130 PRESCALER 保持 2。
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
- W199 在 2.031836 秒内成功解码 16219 帧，约 7982.4 Hz。W206 保持同一时序。刷写前请准备备用鼠标与恢复包。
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
python.exe Tools/w167_diag.py compare --yes > W206-compare.json
~~~

compare 的 interval 给出主机两次 stats 请求之间的估算运动读取帧率 estimated_frame_hz、长度错误 errors 和未进入解码的完整读 rejected_reads。目标接近 8000 Hz，且两项错误均为 0。均值不能证明每一帧都没有抖动，也不代表实测 USB 报告率。

查看 stopped.wraps_p1_to_p4。四个计数分别表示从前一相 END 到 phase 1、2、3、4 的 END 处理时观察到了 CC2 周期边界。每次 feed 清零，各计数在 255 饱和。正常跨帧的 phase 0 和恢复阶段不统计。事件标志只能说明跨过至少一次边界，不能精确计数多个周期，也不能区分 ISR 延迟与实际传输延迟。若第 1 和第 3 项高，优先检查 C0 41 → C0 40 和 FF 00 → 运动读。

若 compare 收到不可重试的 a3 拒绝，会报告 mode/status/phase。若 HID 传输失败，记录页码和 WinError。接管结果不明时尝试一次 stop，不自动重复 feed。若 mode=0 但光标仍异常，可用 reinit 恢复。

若异常：

~~~powershell
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py reinit --yes
~~~

## 离线回归

`test206.py` 通过：auto_start 7、recipe_equal 7、deferred 9、register_guards 26、repeated_stop 50、takeover 18、wrap_stats 5、route_order 10、realign 21、diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`；
验证了 5 相逐帧序列、原厂 DMA 缓冲布局、Bank07 配置写入、门禁/解码、GPIO 软件片选、
真实解码/队列/回调/USB 报告投递、stop 触发原厂重放。

更新器 SHA-256 为 `__EXE_SHA__`；`W206.hex` SHA-256：
`__HEX_SHA__`。
完整文件哈希见 SHA256SUMS.txt。

