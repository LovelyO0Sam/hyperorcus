# W230 纯固件触发对照与主机判读工具

- `pulse_compare.py`：读取驱动 1.15 在 `文档/ORCUS-Pulse/pulse-summary.csv` 追加的每次 12 秒采集摘要，按相同条件分组比较 A/C/B 的 p3、p4、CV 和窗口数；只使用 `valid=1` 的行，不修改设备。
- `test_pulse_compare.py`：合成 A/C/B 摘要，检查分组、中位数和无效行排除。
- `pulse_model.py` / `test_pulse_model.py`：只做主机节拍预期值，说明 93.75 µs 自由运行在 8 kHz 轮询下应为 p3=0.75，100 µs 自由运行应为 p4=0.80，而“每报告强制一帧”应为 0。

运行（仓库根目录）：

```powershell
python -B OrcusConfig/research/W230-LAB/test_pulse_compare.py
python -B OrcusConfig/research/W230-LAB/test_pulse_model.py
python -B OrcusConfig/research/W230-LAB/pulse_compare.py "$HOME\Documents\ORCUS-Pulse\pulse-summary.csv"
```

CSV 由 W230 驱动的「有线采样分析」生成；必须按 `W230.md` 做 A–C–C–A 和固定 10000 档重复。脚本只比较主机位移节拍，不把结果当成逐曝光身份或传感器物理证据。

## W230 实验驱动补充 · 邻频与帧归属

[已编译驱动](../../h20-driver/OrcusH20Config-W230.exe) 的有线采样分析仍写原摘要，另写同目录 `pulse-spectrum.csv`。不保存逐点轨迹。两种配方各自连续采 A、C、C、A，每次 12 秒。用同一表面、速度、方向、CPI 和 Motion Sync，保留失败行。仓库根目录运行

```powershell
python -B OrcusConfig/research/W230-LAB/pulse_compare.py (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'ORCUS-Pulse\pulse-spectrum.csv')
```

脚本按 CSV 行序检查连续四次，要求协议 022A、Motion Sync 已知且相同、有效窗口均至少 20、valid=1、除组别位外配置一致。仍需人工确认属于同一次实验，脚本无法检测跨天、表面变化或漏记。旧摘要缺少协议和 Motion Sync，仅显示分组统计。旧版 A−C 正号说明已纠正。

每个合格窗对 96 个位移幅值去均值，以 2 × |DFT[k]| / 原幅值总和归一化。逐 k 取跨窗中位数，最后在 29–35 和 21–27 各取最大值。k 表示每 96 个非零事件中的周期数，0 表示无可分辨峰。基础看 band3，10000fps 看 band4。min(C)−max(A) 为正代表两次 A 均低于两次 C，数值只描述分离程度。先确认 C 峰随配方从约 32 移至约 24，再看 A 是否同时减弱。不能把噪声峰、带外漂移、平滑或非零事件缺失解释为锁定。峰值与旧分组极差的标度不同。

编译后 EXE 的合成回归每窗累计 96+k 帧，每帧 16 counts，30 窗。k=31 时 p3=0.02362、band3=0.40873，k=25 时 p4=0.03306、band4=0.36871。旧的 0.05 提示线在两种自由运行例子里均会漏检。以上均为模拟。

### 下一步纯固件实验设计（尚未写入设备）

[W228 时序](../W225-LAB/W228.md)沿用至 W230。若以 +26 µs 清零为触发、+70 µs 为锁存，名义余量 44 µs。假设每个触发产生一个结果，完成延迟分别为 40 或 60 µs，则稳态读取的帧号分别为 n 和 n−1，两者每拍帧号增量都等于 1。真实 SPI 生效点及完成延迟未知。见 test_pulse_model.py 的反例。

建议保持 +2/+26 写事务不变，先离线审计 +48 切 Bank 到 +101 回 Bank 之间的 SPI 完成、保护间隔和最坏中断余量。仅在有余量时，把运动读取在早、晚两相之间交替，A、C 执行完全相同的读取调制。固件在解码后、过滤和无线队列之前按本地拍号分别累计两相的样本数、零位移数、位移总量及跨拍异常，保留零样本。切换、抬起和丢拍时废弃该段。先在固定相位下做空白对照。

若每拍有固定相位的完成沿且读后清累积，早读在沿前、晚读在沿后，则稳态早读取 0 帧，晚读取 2 帧。两相在沿同侧则为 1/1。交换相位顺序并扫中心，寻找随读取时间移动的跳变，和 C 的自由运行背景比较。仅凭 1/1 仍无法判定帧龄。该实验可能造成周期性顿挫，只适用于限时诊断，需自动恢复。Crystal 只转发段末统计，不能用无线包序号替代本地拍号。此法探测的是数据可读边界，曝光起止仍未知。
