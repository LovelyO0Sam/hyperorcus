# ORCUS H20 8K · W245 离线实验

基于 H20 8K 1.10，协议 0x023A。[配置器 1.29](../../h20-driver/OrcusH20Config-W245.exe) · [鼠标更新器](../../release/W245-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W245-SYNC-LAB-MOUSE-ONLY.exe) · [清单](../../release/W245-MOUSE-1.10-CUSTOM-UPDATER/manifest.json)。包内仅有鼠标固件，无线仿真配 Crystal R45。未运行更新器，未刷写。更新器未签名，真机兼容性和恢复流程尚未验证，请保留原厂镜像并确认有恢复途径后再考虑测试。

## 使用及回退

上电默认走原厂路径。有线优先，测无线时拔掉鼠标线、保留接收器并重新读取。选择 8000 Hz，在 SensorLock 页勾选允许接管，设置参数并 APPLY。先试连续模式，再单独试两种门控。移动时点采样 2 秒，检查来源、门控计数、解码数和运动命中。无线静止时可能无 ACK。取消允许接管后 APPLY 退出。若失去移动且驱动无法停止，完全断电再上电，注意电池可能仍在供电。断电清除接管和易失时序参数，固件版本不变。

## 与 W244 的区别

- [中断调度](../W225-LAB/hw167.py)先锁存读取 END、判断位移、配置 DMA 并发布下一笔事务，再做相位校正。仅在前一阶段为读取时执行校正。恢复时重置窗口与无线保持状态，已完成的门控写计数保留到重新接管。
- [参考校正](../W225-LAB/phase210.py)在抬鼠时立即清除无线保持值，避免在无新参考时继续沿用旧校正。有效 ACK 仍可覆盖随后最多三拍。
- [驱动](../../h20-driver/SensorLockPage.cs)支持 0x023A。增益为零时保留门槛并置灰。应用前检查模式与参数是否变化。门控采样增加看门狗和解码差额提示。看门狗为 8 位差值，不能区分整圈回绕。读取与解码差额也可能来自无效样本，不能直接解释为 USB 丢包。
- 计时目标、反馈和寄存器含义沿用 [W244](../W244-LAB/RESULTS.md)。连续模式调节传感器周期，逐拍模式下 U 控制释放时刻，自适应窗口初值为 2×U−103 µs。增益 1 在回退后保持，增益 2–4 定期重新试探，可能产生空读。读 END 相位是相对参考的目标，不能代表曝光相位。接管时原厂 Motion Sync 关闭，指定高 DPI 滤波覆盖 Ripple。原五相固定 FPS、B/C 组与 R1 互斥。

## 验证结果

| 离线项目 | 结果 |
|---|---|
| [调度预算](budget245.json) | 相同 48 拍输入下，读取 END 到发布的最大指令数从有线 282、无线 284 降到两者均 196。自适应读后仍只有 43 个 TIMER ticks。指令数不等同于运行周期，未模拟总线等待或抢占。 |
| [相位与恢复](test_recovery245.py) | 180 组服务延迟、相位边界、时钟回绕测试，以及两种门控下的发布顺序、抬鼠、异常长度恢复和重新接管。延迟注入仅检查时间戳重建。 |
| [固件回归](test245.json) | 192 项原厂行为一致、50 轮启停、写入失败和手动启动等。另通过 26 项门控与 72 项自适应检查。W242–244 重建与已有 HEX 逐字节一致。 |
| [驱动到寄存器](test_options245.py) | CPI 降档 3 × Set-down 平滑 2 × 死区 3 × 高 DPI 滤波 5 × 3 模式 × 2 链路，共 540 组。验证下发、读回和仿真写入。高级调节字仍保存到 MRAM。 |
| [R45 联合仿真](wireless245.json) | 524 次读取和暂停写，130 次参考送达，首次建立基准，129 次接受。 |
| [假设光学模型](model245.json) | 24 组各 1200 拍，输出与 W244 一致。暂停后位移丢失或响应超过最大窗口时可全程空读。响应突然变快时，增益 1 仍可能放行多次曝光。 |

[XBAB 文章](https://xbabtech.com/blog/sensorlock/)描述了每份 8 kHz USB 报告对应一帧的目标，未公开完整控制机制。这个实现依赖暂停后保留已完成位移和释放后重建相位。真机需要同时观测曝光边沿、SPI、无线 ACK 与 USB 上报，确认帧归属、截止时间和实际延迟。软件计数不能证明一拍一帧。

## 离线复现

从 OrcusConfig/h20-driver 执行，使用现有项目依赖。

~~~powershell
python build_driver.py --w245
powershell -NoProfile -File test_r1_w245.ps1
python test_driver.py --w245
Set-Location ../research/W245-LAB
python build245.py
python test245.py
python test_gate245.py
python test_adaptive245.py
python test_recovery245.py
python test_wireless245.py
python test_options245.py
python budget245.py
python model245.py
~~~
