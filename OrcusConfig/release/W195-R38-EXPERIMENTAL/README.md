# ORCUS H20 8K 有线 W195 实验固件 · 逐帧帧同步控制 + 原厂 DMA 读

适用于 37B0:0042，原厂 0.0.1.9。只改鼠标 CPURAD。基于 W194：保留原厂 DMA 缓冲
TX `0x2FC0E800` / RX `0x2FC0E814`、GPIO P0.07 软件片选、原厂 Bank0 7 字节运动读、
DF78 抑制原厂 poll 和诊断页（page 4/5/6、snapshot/compare）。

## W195 改动（SensorLock 第 2 步：加入逐帧 C0 41 → C0 40 与 Bank 切换）

- 同步配置写入（W194 已有）现在结束时**保持 Bank07**（首帧 `FF 07 → C0 40` 后不再切回 Bank0），
  以便逐帧控制写落在 `07:40`。
- 逐帧 5 相，全部使用原厂 DMA 缓冲（TX `0x2FC0E800`、RX `0x2FC0E814`），TX 指针均 4 字节对齐：

| phase | 触发 | 发送 | 长度 | 说明 |
|---|---|---|---:|---|
| 0 | CC0=32 (2 µs) | `C0 41` (`0x2FC0E800`) | 2 | Bank07 置 `07:40.bit0` |
| 1 | CC1=96 (6 µs) | `C0 40` (`0x2FC0E804`) | 2 | Bank07 清 `07:40.bit0` |
| 2 | CC4=752 (47 µs) | `FF 00` (`0x2FC0E808`) | 2 | 切回 Bank0 |
| 3 | CC3=900 (56.25 µs) | `16 00×6` (`0x2FC0E80C`) | 7 | Bank0 原厂运动读，RX `0x2FC0E814`；门禁 `RX[2]&0xF7==0xB7`，解码 `0xE07EEE0(RX+1,6)` |
| 4 | CC5=1400 (87.5 µs) | `FF 07` (`0x2FC0E81C` = RX+8) | 2 | 回到 Bank07 准备下一帧 |

- TIMER131 CC0/CC1/CC3/CC4/CC5 全部发布到 SPIM START 通道（CH0）；CC2=2000 清计数保持 125 µs。
- GPIO P0.07 软件片选：每个 END 先拉高，延时约 0.5 µs 后拉低为下一次传输做准备；
  `FF 07` 暂存在 RX 缓冲 +8（`0x2FC0E81C`），7 字节读只覆盖 `RX[0..6]`，不冲突。
- `stop`/`reinit` 先切 Bank0，再通过原厂 `0xE07F311` 配置重放恢复原厂传感器配置；
  TIMER130 在重放完成后重启。
- 诊断保留：`snapshot`/`compare`、GET page 4（原厂 END 快照）、page 5/6（SPIM/GPIO 寄存器）、
  `stats` 的 `frames/errors/decoded/feed_rx`。

## 预期结果

- `feed` 返回 `a0`，`feed_rx` 的 `RX[2]` 为 `B7/BF`，`decoded` 与 `frames` 同步增长。
- 移动鼠标光标正常移动；`stop` 正常返回 `mode=0`。
- 若第一次 `feed` 因原厂 SPI 忙被拒（`a3`/`0x12`），重试一次或先 `reinit --yes`。

## 实机采集

刷写有风险，请先准备备用鼠标和 Recovery。在发布目录运行（采集期间持续移动鼠标）：

~~~powershell
python.exe Tools/w167_diag.py snapshot
python.exe Tools/w167_diag.py compare --yes > W195-compare.json
~~~

若异常：

~~~powershell
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py reinit --yes
~~~

## 离线回归

`test195.py` 通过：diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`；
验证了 5 相逐帧序列、原厂 DMA 缓冲布局、Bank07 配置写入、门禁/解码、GPIO 软件片选、
真实解码/队列/回调/USB 报告投递、stop 触发原厂重放。

更新器 SHA-256 为 `f10c0b50b5572c36bbf60103b21ec453208d480d1613dd69a7beffeab38f22b1`；`W195.hex` SHA-256：
`0a677f6cdce83eaf798cc6121a284f67f13287d0fc618d7a3f990c40fda31f8f`。
完整文件哈希见 SHA256SUMS.txt。
