# FLASH-MOTION-LAB（独立研究目录）

针对 LAMZU ORCUS ZERO 原厂 0.0.1.9 CPURAD（nRF54H20 + PAW NEXT I）的 MOTION 硬件边沿捕获独立研究。
与 Dot 的 W55/R27 及其他版本完全隔离：只读原厂 HEX 与项目内既有只读审计记录，不写任何 `control-studio-w*`、
`research/W5*` 或 `release/` 文件，不刷写、不修改安全权限。

## 快速复现

```powershell
& "C:\Users\root\AppData\Local\Programs\Python\Python313\python.exe" -B verify_all.py
```

要求 Python 3.13 + `capstone` + `unicorn`（本机已具备）。输出证据在 `evidence/`：

| 文件 | 内容 |
|---|---|
| `evidence/gppi_routes.json` | 原厂 GPPI/IPCT 表解码 + 精确 nrfx 规则推导唯一 channel 3 |
| `evidence/spi_grtc.json` | 原厂 SPIM130/TIMER130/GRTC 初始化离线 Thumb 重放 |
| `evidence/capture_contract.json` | 544 组捕获/停帧恢复状态机与故障注入（模型） |
| `evidence/static_scan.json` | 原厂 HEX 向量表与外设字面量扫描 |

## 结论摘要

- **实质进展**：把 GPIO→GRTC 候选路线从“分配器碰巧选到 channel 3”收紧为**唯一合法 channel 3**（原厂 ROM 掩码 ∩ 精确 NCS 3.1.0 nrfx 连通规则 ∩ E2 实机软件位图 = `0x08`），并证明 GRTC CC7/13/14 在原厂归属集合中、SPIM130 END 无 CPURAD DPPI 路径（只有 IRQ 421 软件锚点）。详见 `HARDWARE-CAPTURE-REPORT.md`。
- **边界**：SPU/PPIB/UICR 实际授权、GPIOTE130 通道可用性、P0.08 是否逐曝光帧触发、PAW NEXT I 帧相位控制接口仍为 U；**未宣称实机 SensorLock 或最低延迟**。所有仿真与模型均标为 model-only。
- **下一步**：按 `EXPERIMENT-PLAN.md` 由用户逐阶段授权，Stage 1 只读快照 → Stage 2 外部物理波形/光电测量 → Stage 3 门控被动单路捕获 → Stage 4 才评估闭环。

## 目录

- `hexmap.py` / `static_scan.py` / `disasm.py`：原厂 HEX 只读解析与反汇编工具。
- `arm_replay.py`：最小 Unicorn Thumb 合成 MMIO 重放框架（无物理 I/O）。
- `gppi_evidence.py` / `spi_grtc_evidence.py`：可复现静态/重放证据生成器。
- `capture_contract.py` / `test_flash_motion_lab.py`：条件式捕获与停帧恢复契约及测试。
- `sdk/`：精确匹配版本 NCS 3.1.0 / Zephyr `1612683d4010` / hal_nordic `2f5d4e58` 的参考源码与文档（仅文本，不含厂商二进制）。
- `HARDWARE-CAPTURE-REPORT.md` / `EXPERIMENT-PLAN.md`：完整证据分级报告与实验方案。
