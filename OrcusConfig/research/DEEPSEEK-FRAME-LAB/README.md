# DEEPSEEK-FRAME-LAB（独立研究目录）

ORCUS ZERO（nRF54H20 + 定制 PAW3955「PAW NEXT I」）传感器端帧同步/逐帧曝光、`07:40/07:42` 时序控制、单路 GRTC 边沿计数与故障恢复研究。  
**纯离线**：未访问实机、未刷写、未改 SPU/UICR/PPIB/安全权限；不修改 Dot（W60/R27）与 FLASH-MOTION-LAB 文件。

## 核心结论

- **MOTION P0.08 未被证实是逐帧曝光信号。** 公开 datasheet 语义是 active-low 数据就绪/运动标志、读后清除；PAW3950/3955 无 Viper 式硬件 Frame Sync；Motion Sync 只缓冲/缩放、不改帧率。现有证据不支持“开启 Frame Sync 后 MOTION 变成每帧曝光脉冲”。需 Stage 2 光电/示波器验证。
- **原厂 `07:40.bit0` 是跨整段配置的全局括号**：84 条原厂脚本每条恰好 `0x41 → 0x40`，中间 131–261 次写、跨 12–17 个 Bank；不是已证实的逐帧触发位。Dot W60 每帧 `C041/C040` + `C219` 属于 Nuitfanee 未验证设计假设，Stage 2 前不应扩大。
- **单通道计数方案**：同一 DPPI channel 3 扇出到 GRTC CC（时间戳）+ TIMER133 Counter（精确计数）。Hyperdrako 在另一块 nRF54H20 上已用同型拓扑（GPIOTE130→DPPIC130 ch3→PPIB→DPPIC134 ch3→TIMER132 捕获）。ORCUS 需额外授权 DPPIC134 CHEN bit3、PPIB 130→134、TIMER133；否则只能保留最近边沿。
- **计数契约**：`Δcount==1` 才投票；`==0` 无边沿（静止/低速）；`>1` 多边沿，GRTC 只剩最后一个，前 N−1 个不可恢复，必须拒绝投票。计数器只暴露丢失，不恢复时间戳。
- **静止/低速**：MOTION 静止无边沿 → 无传感器相位反馈；冻结投票、保持/恢复标称、首次运动重捕获；不宣称静止锁相。
- **07:42** 是帧周期执行器候选（第三方模型 `U×fast×1.25 µs`）；Dot 同步配置 `(19,03,03)` 名义 93.75 µs = 4/3 帧/125 µs，不是 1:1，必须实测。

## 快速复现

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\DEEPSEEK-FRAME-LAB
& "C:\Users\root\AppData\Local\Programs\Python\Python313\python.exe" -B verify_all.py
```

## 文件

| 文件 | 说明 |
|---|---|
| `SENSOR-FRAME-SYNC-REPORT.md` | 完整研究报告：证据分级、寄存器语义、三问回答、闭环方案、Stage 0–4、故障恢复、Dot 整合建议 |
| `sensor_stock_audit.py` | 原厂 84 条传感器写轨迹离线审计（Unicorn/Thumb，无硬件）→ `evidence/sensor_stock_audit.json` |
| `fanout_gate_audit.py` | channel 3 扇出到 TIMER133 的静态门槛审计（DPPIC134/PPIB/TIMER133 记录、E2 掩码、DTSI/头文件偏移）→ `evidence/fanout_gate_audit.json` |
| `edge_count_contract.py` | 单通道 GRTC+TIMER133 计数/恢复契约，781 用例 → `evidence/edge_count_contract.json` |
| `motion_hypotheses.py` | MOTION 假设、名义周期/边沿模型 → `evidence/motion_hypotheses.json` |
| `closed_loop_model.py` | 多边沿/静止/写保护带契约模型 → `evidence/closed_loop_model.json` |
| `references.json` | 来源 URL、提交/哈希与要点 |
| `verify_all.py` / `test_deepseek_frame_lab.py` | 一键复现与离线测试 |

## 边界

所有结论分级为 V/D/P/H/U；模型输出全部 `model_only=true`、`mmio_accesses=0`、`hardware_verified=false`。  
**未宣称实机 SensorLock、逐帧曝光或最低延迟；未生成固件、未刷写。**
