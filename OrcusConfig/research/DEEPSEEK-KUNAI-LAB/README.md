# DEEPSEEK-KUNAI-LAB（独立研究目录）

tekkusai Kunai 官方更新文件（`OrcusConfig/kunai-firmware`）的格式、版本、公开证据边界，以及与 ORCUS ZERO（nRF54H20 + 定制 PAW3955「PAW NEXT I」）SensorLock 兼容性的只读研究。

**纯离线**：未解密、未恢复密钥或签名、未修改原文件、未访问设备/调试口、未刷机、未生成固件。

## 核心结论

- **没有从这批文件得到可读的 SensorLock 实现。** 97.49 release 是 `KUNAIUP3` 签名/保护封装；96.86–97.49 tester 的载荷高熵、无可用 ARM 向量表；公开主机代码明确原样发送存储字节、由 loader 持钥匙/验签。
- **版本矩阵已核清：** 5 行发布记录（96.86、97.47、97.48、97.49 tester、97.49 release），35 个物理 bin、32 个唯一内容；鼠标包为 `NRF54L15_8K`，接收器包为 `NRF54L05_8K`。全部哈希与发布表一致。
- **SensorLock 公开证据是产品声明，不是控制实现。** 97.47 写有“Major SensorLock improvements.”；97.49 声称 8 kHz 无线 sensor→USB 72 µs（原测 79.1 µs）、唤醒后更快恢复。XBAB 公开文章称每 8 kHz 报告恰好一帧、Kunai 帧捕获→USB 约 80 µs，并明确完整机制尚未公开。
- **曝光诊断 ≠ SensorLock 反馈。** 网页的 `Fast Shutter` 明确缩短每帧曝光；有线 `Sensor View` 暴露 16 位 `exposure`，但 Status 是自上次以来的读数聚合，约 1 ms 一次、含一或几次读取，没有帧号、时间戳、相位误差、控制量或 SPI 调度信息。
- **实际相位控制、SPI 时序、停帧恢复均未由本批文件证实。** 15 个 `recovery_files` 是更新/维修用签名镜像，不是运行时停帧恢复。
- **ORCUS 兼容判断：** PAW3955 家族重叠只是“可行性增强”；Kunai 与 ORCUS 的主控/射频/板级/更新路径不同，没有代码或寄存器可移植证据。不要据此改 ORCUS 的 SensorLock 状态、写序列或控制面板。

详见 [REPORT.md](REPORT.md) 与 [HANDOFF-DOT.md](HANDOFF-DOT.md)。

## 快速复现

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\DEEPSEEK-KUNAI-LAB
python -B verify_all.py
```

脚本只用 Python 3 标准库。`verify_all.py` 两次生成确定性 JSON，断言 35/32 文件/唯一哈希、无哈希/长度失配、运行前后输入文件不变，并运行 10 项 `unittest`。

## 文件

| 文件 | 说明 |
|---|---|
| [REPORT.md](REPORT.md) | 完整中文报告：格式/版本、公开资料、四项 SensorLock 问题、ORCUS 兼容性、复现与来源 |
| [HANDOFF-DOT.md](HANDOFF-DOT.md) | 给 Dot 的精简交接：可纳入项目文档的事实、不可实施项、下一步证据门槛 |
| [analyze_kunai.py](analyze_kunai.py) | 只读盘点、头/manifest 解析、哈希、表面熵/向量表检查 → [firmware_inventory.json](evidence/firmware_inventory.json) |
| [extract_host_surface.py](extract_host_surface.py) | 只读 HTML 证据抽取 → [host_surface.json](evidence/host_surface.json) |
| [test_kunai_lab.py](test_kunai_lab.py) | 10 项离线测试 |
| [verify_all.py](verify_all.py) | 一键确定性复现与测试 |
| [evidence/references.json](evidence/references.json) | 本地/外部来源、等级、时间和限制 |

## 边界

**未宣称**实机 SensorLock、逐帧曝光反馈、实际 SPI 时序、停帧恢复、端到端延迟或 ORCUS 兼容实现；所有未能从公开数据证实的内容均明确标为 U/推测。  
**未修改** `OrcusConfig/kunai-firmware`、Dot 现有文件或任何发布物。
