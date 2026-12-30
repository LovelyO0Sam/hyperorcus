# 交给 Dot 的 Kunai SensorLock 研究交接

日期：2026-12-28  
研究对象：`OrcusConfig/kunai-firmware`（tekkusai Kunai 官方更新包与同页主机 Web 应用）  
交付物：本目录的确定性证据、报告和只读脚本。结论均可在本目录离线复现。

## 一句话结论

**Kunai 的公开资料和受保护更新包能证明 SensorLock 的产品级声明与版本节奏，不能证明其逐帧曝光反馈、相位控制、SPI 时序或停帧恢复实现；与 ORCUS PAW NEXT I 只有 PAW3955 家族层面的可行性关联，没有可移植的代码、寄存器或控制算法。**

## 可纳入整合的已证实事实

1. **版本/格式边界（V）：** 5/5 行、35 个物理 bin（32 个唯一哈希）均与发布表一致。鼠标 Nordic 为 `NRF54L15_8K`，接收器 Nordic 为 `NRF54L05_8K`（纠正旧说明中“Nordic 统称 54L15”）。97.49 release 为 `KUNAIUP3`，另有 15 个 USB 鼠标更新恢复镜像；旧路由为 ComUsb/49 字节报告。
2. **没有可读固件逻辑（V）：** 所有抽出的载荷熵约 7.988–7.999 bits/byte、无合理 ARM 向量表；主机注释写明发送存储字节原样、loader 持 transport key/验签。不可在研究中把主机页面误当作固件，或把“有 SensorLock”写成“已获得实现”。
3. **公开声明（D）：** 97.47 发布说明称 SensorLock 大幅改进；97.49 声称 8 kHz 无线 sensor→USB 72 µs（原测 79.1 µs）及唤醒后更快恢复；XBAB 称每 8 kHz 报告一帧、Kunai 帧捕获→USB 约 80 µs，完整机制尚未公开。保留出处和“厂商/项目方声明、非本实验室测量”标签。
4. **公开曝光接口（V）：** `Fast Shutter` 是每帧缩短曝光的设置；有线 `Sensor View` 提供 16 位 `exposure` 状态字段，但约 1 ms 聚合、无帧号/时间戳/误差/控制/SPI 日程。不能写成 SensorLock 的逐帧反馈。
5. **更新恢复语义（V）：** 15 个 `recovery_files` 是更新/维修签名镜像，sequence 15、16、17、19–30；不是运行时传感器停帧恢复。
6. **兼容性（D+U）：** PAW3955 家族重叠只增强“PAW3955 固件控制帧时序可能可行”的家族判断；Kunai nRF54L15/nRF54L05 与 ORCUS nRF54H20 不同，且定制 PAW NEXT I 的寄存器/时序/保护带未测。没有任何可移植细节。

## 不可纳入实现的内容

- 不新增/启用 ORCUS SensorLock 开关、控制面板项、寄存器写序列或固件补丁。
- 不把 Kunai 的 `Fast Shutter`、`Sensor View` 的 `exposure` 数值或 97.49 `recovery_files` 转写为 SensorLock 的反馈、执行器或恢复逻辑。
- 不把 XBAB 的机制概述、Nuitfanee 设计稿、Hyperdrako 的 PAW3950/nRF54H20 记录或 XA25 的 SPI 示例当作 Kunai 实际实现或 ORCUS 已验证参数。
- 不改写 ORCUS 既有边界：P0.08/07:40/07:42 的未知项、Motion Sync 与 SensorLock 的区别、未完成 G1–G4 的结论均维持。

## 下一步证据门槛

1. 通过授权渠道取得 tekkusai/XBAB 承诺分享的 SensorLock 实现说明或代码；仅靠这 35 个受保护文件不能补齐。
2. 若获得明确授权的明文 Kunai 调试镜像，再查传感器脚本、反馈/定时器/中断、SPI 写入与模式/停帧恢复；当前不预设 `07:40`、`07:42` 或任何地址。
3. ORCUS 仍需自己的实际帧/曝光观测、合法相位执行器、写保护带与停帧恢复验证；本次 Kunai 研究不满足这些门槛，也不授权刷机。

## 交付文件

- [REPORT.md](REPORT.md)：完整报告与来源。
- [evidence/firmware_inventory.json](evidence/firmware_inventory.json)：逐文件证据。
- [evidence/host_surface.json](evidence/host_surface.json)：主机 HTML 行号/原文证据。
- [evidence/references.json](evidence/references.json)：来源等级与限制。
- [verify_all.py](verify_all.py)：`python -B verify_all.py` 一键复现（10 项测试）。

说明：本次根会话的可见 agent 树中没有名为 Dot 的成员，故以本文件作为交接载体；未声称已直接送达 Dot 或已修改 Dot 的代码/发布物。
