# W6 / R5 手动安装包与 R5 实机结果

日期：2026-12-26。候选来源：[W6-R5.md](W6-R5.md)、[phase_hid_fused.py](phase_hid_fused.py)，本次新增
[phase_hid_fused_package.py](phase_hid_fused_package.py) 只负责将**已离线验证的镜像**封装为
独立手动安装器，不改变固件算法、RF、USB、传感器或配置。

## 1. 新封装的发布物

目录：[release/LOW-LATENCY-W6-R5](release/LOW-LATENCY-W6-R5/README-READ-FIRST.md)；
压缩包 `release/LOW-LATENCY-W6-R5.zip`，SHA-256
`0fcf9acd1a16a3069de212f53739d5171be66d7654a02478c48d5c30f7be3608`。

| 部件 | 安装器 | SHA-256 | 状态 |
|---|---|---|---|
| W6 鼠标 | ORCUS-H20-8K-W6-MOUSE-ONLY.exe | `cbe4033b11c968aa7eeaa89816d79fcf075b339d6808ce5e669bca77557f4d81` | 已封装并通过离线/嵌入镜像校验；**未刷入当前鼠标** |
| R5 接收器 | CRYSTAL-8K-R5-RECEIVER-ONLY.exe | `f69283ddaafecd97d12062d8ec5a9968af4af37a2f275dbd280bd4a866e2eec5` | **已真实刷入**，更新器显示 PASS 并正常重新枚举 |
| W5 鼠标恢复 | recovery-w5/ORCUS-H20-8K-W5-MOUSE-ONLY.exe | `0d5f400730c96f3796cef7a34434667648b3821de9569b6b2fca7ee356780516` | 未改动的 W5 安装器 |
| R4 接收器恢复 | recovery-r4/CRYSTAL-8K-R4-RECEIVER-ONLY.exe | `aa840b4dd147d82b410df1bd2aaa8842dc234fe5c8c7cae3a11d1429f81ec809` | 未改动的 R4 安装器 |

W6/R5 固件十六进制摘要：

- W6 鼠标：`0da0cda2bad6f3524c53c8d7b1c07732a423ba952d5d0423d6011a747b017298`
- R5 接收器 CPURAD：`072e81782326363d59ed5f7eb71c51255538cbe12e080806017ca72ba97c82fd`
- 接收器 CPUAPP：`d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1`（原厂未改）

封装前重新运行离线校验：

- 两端各 2,304 组固定报告：每条路径少 **3 条执行指令**，载荷、保留字节、嵌套调用、
  生命周期、抢占边界与普通队列行为一致；小鼠 32 组/接收器 24 组生命周期、96 组嵌套、
  88 组无线链路用例通过。
- 没有增加资源、没有改变 RF 协议、USB 描述符/间隔、回报率、时钟、中断优先级或
  SensorLock。**指令数不是时延**；不能宣称 W6/R5 已让有线/无线达到最低物理延迟。
- 完整机器可读复核结果在 `measurements/w6-r5-reverify.json` 和包内 `W6-R5-manifest.json`。

## 2. R5 接收器实机刷写

- 通过独立手动安装器 `CRYSTAL-8K-R5-RECEIVER-ONLY.exe`，安装器窗口标题
  `CRYSTAL 8K R5 - RECEIVER ONLY LAB`，连接设备明确显示 `37B0_0036`。
- 进度到 100%，结果 **PASS / Update Finished**；截图保存在
  `measurements/r5-flash-pass.png`。
- 更新期间鼠标保持有线连接（E7 实验软件）。更新完成后接收器重新枚举为
  `USB\VID_37B0&PID_0036\...`，包括显示设备/鼠标/键盘和厂商 HID 集合；`PhaseRateCheck.exe receiver`
  返回 `Crystal paired model 37B0:0042, version 0.0.1.9`。
- 这只证明**刷写成功、重新枚举和基本配对读取正常**；未做 R5 特定的长时间无线输入、
  丢包、休眠唤醒或物理延迟 A/B。R4 仍在包内可恢复。

## 3. W6 鼠标状态与未完成项

- W6 手动安装器已经生成，并通过封装器自带的更新器提取/固件哈希/压缩包完整性校验。
- 我尝试启动 W6 安装器时，桌面自动化对新的 `FirmwareUpdate` 实例的访问授权超时；
  按工具要求未重试、未启动安装器。检查进程也没有残留安装窗口。
- 因此 **当前鼠标仍是 E7 只读观测实验固件（有线 37B0:0042，E7 更新器 PASS）**，
  不是 W6。要恢复为较低的日常开销版本，请手动运行包内 W6 安装器并确认标题为
  `ORCUS H20 8K W6 - MOUSE ONLY LAB`、设备 `37B0_0042` 后点击 Update。或者改刷
  包内 recovery-w5 的 W5 安装器。升级不要中途断电。
- E7 已验证可正常读取版本、在普通运行时工作，且每次传感时序对照后配置都自动恢复；
  但它仍是研究观测固件，不应被描述为已验收的长期游戏固件或 SensorLock。

## 4. 总结

本轮确实做出了两项新交付：**E7 在真实鼠标上运行并得到可复现的三组运动率对照**，
以及 **R5 接收器候选从离线 HEX 变成已实际刷入、重新枚举的独立安装包**。没有取得
“最低延迟”或“SensorLock 已实现”的证据；它们仍是独立且更严格的后续门槛。
