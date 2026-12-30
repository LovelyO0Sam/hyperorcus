# W237 无线相位参考与配置中继

**W237 已完成无线实机协议确认与驱动 1.19 无线可逆读写，尚未达到 SensorLock 判据。** 实机结果见 [RESULTS.md](RESULTS.md)；主证据 `evidence/rf-20261230-121408.json`（43 s 运动窗口）。只更新鼠标；保留现有 Crystal 接收器、频表与配对。W237 不改变 W236 的单次 7 B 读取、运动门控、默认 20 µs / U=90 / 增益 1 / 40 拍及自动接管。

后续离线版本 W238（0x0233，修复长重传锚点并增加参考/空读诊断，未刷写）见 [W238-LAB](../W238-LAB/README.md)。本目录 `rf237.py` / `analyze_rf.py` 已支持 0x0233 与页 7 新诊断字段。

## 当前实机结论（2026-12-30）

- 无线只读：`wired 0 / receiver 1`，schema **0x0232**，mode **3**，页 7 来源 **RF**，seq 与 accepted 递增。
- 43 s 运动窗口：读 344,621 全部解码，错误 0；命中 **95.03%**（活动空读 16,766 / 命中 320,711），活动覆盖 97.93%；页 7 读 344,623、接受参考 74,987，参考覆盖 **87.04%**；END 相位中位 22 µs。5 s 分段命中 86.98%–99.33%，U 始终 90、Q15 积分未饱和。未达到持续命中 ≥99.9%，也没有主机 Raw Input、独立帧龄、零多帧或 USB 迟到证据。**不是 SensorLock。**
- 驱动 1.19：经 Crystal 只读显示 W237 / Crystal 8K / 8000 Hz；页 8 可逆写入实机通过（stop→mode 0→仅把 N 从 40 改 64，SET 字节 `14 5A 41`→GET 一致→arm mode 3→恢复 20/90/1/40 并 arm，读回一致）。
- 暂不生成 W238。单个窗口的运动分段差异明显（早段命中低、连续空读多；后段 98.6%–99.3%），无法把与 W236 基线 99.689% 的差异归因于固件；需先做稳态运动对照。详见 RESULTS.md。

## 协议与判读

协议 0x0232。target 0 有线长度 8；target 2 无线支持 GET 4/6/7/8 与 SET 9/10/15，长度 8。仅无线 SET 8 使用长度 16（`q[15:18]` 为相位 0–124 µs、U 80–105、增益低 3 位与 N 高 5 位合并字节），其他长度拒绝，防止 Crystal 截掉参数尾部。先判 A3 拒绝，再查长度、nonce、magic 与 schema。无线成功可能是状态 2，另有 A0/A1；A4 表示中继未取得鼠标状态（本轮在线缆仍连接时观察到）。

- 页 8（GET 8，`q[17:]` 的 12 个小端 u32）：w0 低字节起为 watchdog、读 END 相位、U 基值、合并字节（低 3 位增益，高 5 位为 N/8，0 代表默认 40）；w1 低字节为 mode，最高字节为 status；w2..6 为读取、错误、本地 USB busy、活动空读、命中；w7 为有符号 Q15 积分与余数；w8 为 U、连续位移、加速剩余、空读长度（255 表示弱运动）；w9 高字节为最近 END 相位；w10 解码数；w11 第二字节为溢出。
- 页 7：w1 读数；w5 四字节为 seq、来源（1 USB / 2 RF）、待消费来源、最近 END 相位；w8 接受参考计数。
- 页 6：w3 非零命中、w5 有效参考、w6 异常跨拍、w8 回调、w10 合格空读、w11 连续空读段。
- 命中率 = Δhit/(Δhit+Δmiss)；活动覆盖 = (Δhit+Δmiss)/Δreads；参考覆盖 = 4×Δaccepted/Δreads（同一页 7 计数），是相对名义每 4 拍一次机会的比例，不是空口送达率。只在 mode 3 且计数连续时做无符号差分；无线不可套用有线 accepted/reads ≥80% 的筛选。静止时无新参考是正常现象（本轮重装后静止见 src=0、accepted=0）；必须移动后再测。无线下 `busy` 只是鼠标本地端点占用，不能推断 T_in 或 USB 迟到。

## 操作

在本目录执行只读工具，不会自动刷写或写参数：

```powershell
python -X utf8 -B rf237.py 4                      # 只读快速确认（页 8/7）
python -X utf8 -B rf237.py 43 --wait-motion 20    # 运动触发，约 5 s 分段快照
python -X utf8 -B analyze_rf.py                   # 输出 rf-summary.json
```

`--wait-motion 20` 会轮询页 8，连续两段活动覆盖 ≥50% 后开始正式 43 s 窗口，并在约每 5 s 保存页 8/7/6 全快照；期间不要同时运行其他 HID 轮询程序。正式窗口结束后工具自动保存 `evidence/rf-YYYYMMDD-HHMMSS.json`。`analyze_rf.py` 对不合格/残缺样本标 `invalid_reasons`，不 assert；历史 W236 样本归入 `legacy`。

驱动目录 `../h20-driver` 的验证脚本（仅在 `Receiver=true`、W237 0x0232、mode 3 时使用）：

```powershell
powershell -NoProfile -File .\live_read237.ps1        # 只读 2 s 采样，写 live_r1.png
powershell -NoProfile -File .\wireless_r1_test.ps1    # 可逆 N=40→64→40，stop/SET/GET/arm 并保存 JSON
powershell -NoProfile -File .\wireless_sample.ps1     # 只读、带运动等待的 2 s 采样
```

`wireless_r1_test.ps1` 不清除/不修改 DPI、消抖、配对与接收器频表，不调用全量 APPLY；恢复原始参数与初始接管状态（默认 mode 3），并在 `evidence/driver-wireless-write.json` 记录每一步。若写超时，先只读核实状态；只有 mode 0 且 status 为 0x13/0x17 才有限退避，其他情况停止并按 RESULTS.md 的恢复步骤处理。

可选主机证据：`../W225-LAB/HostTiming.exe --radio-once` 只采目标 37B0:0036 的运动时间戳，需鼠标持续移动、前台失焦即丢弃；本轮未测。

用户手动刷写仍使用 `../../release/W237-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W237-RF-R1-LAB-MOUSE-ONLY.exe`（本轮未运行更新器，未重新刷写）。未签名实验固件可能导致停顿或无法枚举，准备备用输入设备。切换无线时需拔掉鼠标 USB 线；若仍有线接口出现，接收器 target=2 中继会回 A4。恢复失败请断电重连，仍可枚举时手动刷回 W236 或原厂；保留 Previous、Recovery 与原厂 1.10。

## 复现与测试

```powershell
python -B build237.py
python -B test237.py
python -B test_wireless237.py
python -B test_analyze237.py
# 驱动目录
python -B test_driver.py --w237
powershell -NoProfile -File test_r1.ps1
# 共享代码回归
python -B ../W236-LAB/regression236.py
python -B ../W225-LAB/rx/test45.py
```

W237.hex SHA-256 `dc79f934067659b7eba7b0d9daef2e36053fa304ae462798fa091f3833a13f91`；鼠标更新器 `591b1b5856836b26768cb3428ada004f6af602cf41b0713f3a894e7e250ba7dc`；驱动 `21831334ef12565938d41b8aa366bc20aa87c0e4ef2e634f590f33010b5dc094`。`build_driver.py --w237` 会重新生成 EXE，当前环境重编摘要与已发布不同（PE 时间戳等非确定性）；未改驱动源码时不要覆盖已发布 EXE。重打包更新器会改变随机盐/IV 与 EXE 摘要，输出到新目录。

## 仍未验证

持续运动命中 ≥99.9%、零多帧/零丢帧、真实光学帧龄 10–20 µs、USB 迟到接近 0、主机 Raw Input 约 8 kHz 且无周期间隙、稳态运动下 N=40/64 对照、运动中的驱动 MeasureR1 采样、长时间稳定性与不同 RF 环境。达到这些判据前不宣称 SensorLock。
