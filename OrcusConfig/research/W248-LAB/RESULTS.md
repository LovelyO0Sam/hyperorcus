# ORCUS H20 8K W248 实验版 · 0x023D

[配置器 1.32](../../h20-driver/OrcusH20Config-W248.exe) · [鼠标 1.10 更新器](../../release/W248-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W248-ADAPTIVE-LAB-MOUSE-ONLY.exe) · [校验清单](../../release/W248-MOUSE-1.10-CUSTOM-UPDATER/SHA256SUMS.txt) · [上一版 W247](../W247-LAB/RESULTS.md) · [下一版 W250](../W250-LAB/RESULTS.md)

仅离线验证。未运行更新器，未刷写。更新器未签名，仅包含鼠标固件。无线模拟使用 Crystal R45，其他接收器固件的参考帧兼容性未知。确认设备版本和原厂恢复途径后再考虑实验。

## W249 修复：抬鼠标后光标不动（2026-12-31）

实机反馈 W248 复发 W218 的「抬起鼠标后光标不动，按键/滚轮正常」。W219 的修复只在队列消费端 dispatch（0xE0864FC）屏蔽 lift 位；R1 的 `hw_deferred` 把 ISR 快照（HW+0x58/0x5C）直接交给 producer（0xE07EF18），样本状态字节未经屏蔽。探针复现：lift 样本以 `AC BF 01 00 02 00` 到达 producer，byte0 bit3=1 会进入原厂抬起状态机（0xE06A0A4 置 0x2300BA50 + k_sem_give 0x230092EC），卡死运动投递而按键正常——与 W218 只读中继实测特征一致。

修复：`hw_deferred` 在 `strd` 快照后用三条指令清除 sp+1 的 bit3（`ldrb r0,[sp,#1]` / `bic r0,r0,#8` / `strb r0,[sp,#1]`），与 dispatch 屏蔽完全一致。真实 lift 状态仍由 `hw_isr_p3` 记入 HW+0x6a 驱动暂停门控与 lifts 计数；XY、gate 字节与 token 计算不受影响（lift 位此前参与 token bit1，屏蔽后统一为非 lift 值，与队列路径行为一致）。

[探针](probe_fix.py)确认修复后样本 `A4 BF 01 00 02 00`（仅 bit3 清零）。[抬鼠回归](test_lift248.py)覆盖有线/无线 × 连续/逐拍/自适应，验证 lift→land→move 投递存活与暂停位正确。[test248](test248.json) 192 项原厂行为对照与 50 次启停全绿；逐拍 26 组、自适应 104 组、恢复 180 组、[无线](wireless248.json) 524 拍与[选项](test_options248.py) 540 包全部通过。新 HEX SHA256 `955ccf74a3cdadf1fee6eee69805787e3030cdb1e490b178424b6bc4ab359a02`。更新器已用修复后 HEX 重打包：`ORCUS-H20-W248-ADAPTIVE-LAB-MOUSE-ONLY.exe` SHA256 `7e866880f07ce5779d556563fdfcf866ae964d2c070be6682c9772a047af2e78`（内嵌明文校验为 `955ccf74…`，Lab 模式不自动刷写）。

附带发现：当前工作区源码下 W246/W247 对照构建因 `hw167_body` 代码池不足失败（预先存在，与本次六字节无关）；[model248](comparison0.json)/[stress248](stress248.json) 的 W247 对比引用发布时 JSON。

## 相位与故障恢复

有线以 USB SOF 为参考，允许读 END 相对参考的时间差为 0–130 µs，沿用有线节拍容差。无线以 ACK 携带的相位重建 SOF，允许 0–249 µs。晚于 END 1–63 µs 才到达的参考留给下一拍。正常无线参考间隔内最多复用三拍校正。异常捕获、参考超时、传输源切换或节拍重新初始化时清除旧校正。保留 W247 的窗口控制与 DMA 发布顺序。取消了页 8 未导出的旧配对计数。

[故障回放](references248.json)覆盖两种门控各六种情况，分别为有线 SOF 已过期、链路过渡、无线转有线、无效 END、ACK 已过期、ACK 节拍不合格。注入相同的偏差时，W247 在故障拍选择 1991 ticks，W248 恢复 1997 ticks。另测了有效期和跨拍暂存边界、计时回绕及 180 组服务延迟。相关代码见 [phase210.py](../W225-LAB/phase210.py) 和 [test_references248.py](test_references248.py)。

## 驱动与选项

选择 8000 Hz，勾选允许接管，按需选择逐拍门控或自适应窗口，点击 APPLY。无线时拔掉鼠标线，保留接收器并重新读取。移动鼠标并采样 2 秒。有效参考下最近 END 后的括号显示相对于目标的有符号偏差，单位 µs，按 125 µs 回绕。开关写入后只接受 0 或 1 的读回值。

连续模式用 U 调周期，普通门控用 U 调释放点，自适应窗口初值为 2×U−103 µs。增益 0 固定窗口并保存门槛，恢复增益 1–4 后门槛生效。接管时关闭原厂 Motion Sync，指定高 DPI 滤波会覆盖 Ripple，旧五相固定 FPS 与 B/C 组不可同时使用。取消允许接管并 APPLY 退出。无法停止时完全断电重启，注意电池供电。断电重置时序，保留高级调节和固件。

[选项测试](test_options248.py)从编译后的 WinForms 驱动生成包，分别通过有线及接收器转发路径，验证 CPI 降档、Set-down 平滑、死区、高 DPI 滤波的 90 种组合在三种模式下的模拟 SPI 写入，每条链路 270 组。[无线测试](wireless248.json)共 524 拍，送达 130 个参考，接受 129 个，首个用于建立节拍。[原厂对照](test248.json)192 项一致，50 次启停通过。另通过 26 组普通门控和 104 组自适应测试。

## 验证范围

[有线模型](comparison0.json)、[无线模型](comparison1.json)排除固定窗口与预期全空读的四组对照后，每条链路 38,400 拍，空读 96，多帧完成 401。[突变测试](stress248.json)每条链路 14,400 拍，空读 52，多帧完成 2,007。以上计数均与 W247 相同。模型假设释放重置曝光、暂停保留已完成位移，假设不成立时可能丢失运动。[中断统计](budget248.json)仅统计指令，不能确认硬件截止时间。

还需同步观察光学曝光、SPI、无线传输和 USB 报告才能验证 [XBAB SensorLock](https://xbabtech.com/blog/sensorlock/) 描述的同步目标。当前没有实测一报告一帧或端到端延迟。

## 离线复现

在本目录使用 PowerShell，沿用仓库的 Python、Unicorn 和 .NET Framework 构建环境。构建命令会更新本版 HEX 和带版本号的驱动。

```powershell
python ../../h20-driver/build_driver.py --w248
python build248.py
python ../../h20-driver/test_driver.py --w248
Push-Location ../../h20-driver
try { powershell -NoProfile -File test_r1_w248.ps1 } finally { Pop-Location }
foreach ($test in 'test248','test_references248','test_recovery248','test_gate248','test_adaptive248','test_wireless248','test_options248','budget248','model248','stress248') {
    python "$test.py"
    if ($LASTEXITCODE -ne 0) { throw $test }
}
python test_lift248.py
python probe_fix.py
```
