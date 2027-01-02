# ORCUS H20 W242 · 8 kHz 实验记录

仅离线验证。鼠标基线为 H20 8K 1.10，协议 0x0237。驱动为 [1.26](../../h20-driver/OrcusH20Config-W242.exe)。[鼠标更新器](../../release/W242-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W242-R1-SYNC-LAB-MOUSE-ONLY.exe) 已打包，未运行。无线测试沿用 Crystal R45 的参考 ACK 格式，未验证其他接收器版本。

## 控制范围

[XBAB 的 SensorLock 介绍](https://xbabtech.com/blog/sensorlock/)把曝光、SPI、无线传输和 USB 轮询纳入同步。W242 沿用 W241 的同步初始化和 R1 的读 END 相位控制。USB SOF 或 RF ACK 为读完成时刻提供参考，目标值按 125 µs 取模，±2 µs 内不校正。没有直接曝光时间戳，也没有测得无线空中延迟。参考被接受、运动命中和 SPI 接管均不能证明曝光逐帧锁定。

- 对应驱动的读相位、U、增益和门槛默认分别为 20 µs、90、1、40 拍。四项断电重置。首次读后调度 07:42 写入，之后仅在 U 改变或恢复时重新调度。U 是寄存器值，不能直接换算为实测帧周期。
- 至少一个轴的绝对位移大于 1 才计连续运动。达到门槛后出现一次无运动读、下一拍恢复强运动，调度 max(80, 基值 − 增益)，连续运动 14 拍后回基值。增益 0 或基值 80 无下调空间。连续空读、弱运动、抬起或状态无效会重置反馈。运动命中率只统计有效运动与活动窗口内空读，无法代替 USB 丢包率。
- CPI 降档、Set-down 平滑、死区和高 DPI 滤波沿用 MRAM 槽 0x1A72E0。修改高级字时才写，写失败时保持原 RAM 配置。接管与页 8 使用同一份已加载的配置。新增对 06:6B、0D:4F、00:47 的返回值检查，写失败走原厂回放路径。驱动验证的是固件返回的配置，无法从 PC 独立读取实际传感器状态。
- 原厂 Motion Sync 在同步初始化时关闭，高 DPI 指定档覆盖 Ripple。旧五相 ForceFPS、脉冲对照和五相采样不适用 R1，继续禁用。旧固件按原有能力显示。W241 没有执行 U、增益、门槛，连接该版本时驱动禁用这三项。

## 复测

从 OrcusConfig/h20-driver 运行以下 PowerShell 命令。测试使用离线窗体和 Thumb 仿真，无需 HID 设备。

~~~powershell
python build_driver.py --w242
powershell -NoProfile -File test_r1_w242.ps1
python test_driver.py --w242
Set-Location ../research/W242-LAB
python build242.py
python test242.py
python test_options242.py
python test_wireless242.py
~~~

- [固件回归](test242.json) 覆盖 12 组反馈条件、计时器相位跨界、异常长度恢复、看门狗、50 轮启停、MRAM 写失败、中断恢复、寄存器失败及 192 项原厂行为比较。启停采用动态 U 的 7/2 字节事务序列。
- 16 组版本和连接方式界面检查。高级选项 3×2×3×5 组合在有线及无线各 90 组，检查从窗体打包到模拟传感器的写入记录。无线 SET 按原有中继裁剪模型传输。
- [无线参考测试](wireless242.json) 运行 Crystal R45 和鼠标 Thumb 代码，524 拍，送达 130 个参考，首个建立基准，接受 129 个。包含重复 ACK、序号回绕和跳过一次参考。这些是合成输入。
- W240B 和 W241 重建与原 HEX 相同。W242 的 HEX SHA-256 为 47470c152302f77e936e6b350fdc42575c9fee84c60041e3853dedc63c7e09fb。更新器校验见 [清单](../../release/W242-MOUSE-1.10-CUSTOM-UPDATER/manifest.json)。

## 真机待验证

先保留当前可用固件和恢复工具。确认型号及恢复条件后再决定是否测试实验固件。分别直连 USB 和仅连接 Crystal，重新读取，选择 8000 Hz 后应用。先用增益 0 作基线，再固定 DPI、表面与移动方式比较增益 1。关注停止后起步、抬起落地、连续空读、接管退出、重插、降至 4 kHz、断电恢复及无线切换。需配合 USB 抓取和传感器侧测量确认实际间隙、相位分布和曝光延迟。
