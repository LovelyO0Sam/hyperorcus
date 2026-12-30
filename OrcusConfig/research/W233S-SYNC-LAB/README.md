# W233S：把公开同步配置放到 cfg_apply 之后的 W233 顺序修正版

**实验固件，仅鼠标，协议仍是 W233 的 0x022D；未刷写、未实机验证，不是 SensorLock 完成版。**

## 2026-12-30 状态更新

- W234C 已实机测试公开同步配置：配置可写、会改变帧行为，但单次 `07:40=41→40` 之后帧标记仍自由运行，没有变成“一次性只出一帧”。因此 **不能用 W234C 的单脉冲结果判定 W233S 错误或正确**。
- W234 已验证 41 暂停、40 恢复并重定相位；持续 8K 脉冲是否能门控成一拍一帧仍待实验。W233S 的最终寄存器状态与公开同步表一致，因此仍是待测候选。
- 新增 [W234D 探针](../W234D-SYNC-HOLD-LAB/README.md) 可以直接复现 W233 原顺序的最终寄存器（`--sync --w233-order`），并在同步配置下测 hold/pulse。**在 W234D 结果出来之前不要刷 W233S。**

## 为什么做这个

W233 的 `hw_sync_enter` 原本已经写入公开设计中的同步配置表（`0D:48=FC`、`06:53=03`、`06:62=03`、`06:6D=8F`、`06:6E=70`、`07:42=19`、`07:40=40`），并拥有 stock 的 07:40 帧脉冲和 Motion_Burst 读取路径。但它在写表之后又调用了旧 `cfg_apply`（`recipe226.cfg_sensor_apply`）；后者按 FPS/配置重新写 `06:53`、`06:62`、`07:42`，会把同步配置覆盖掉。

W233S 只做一件事：**保留 W233 的全部帧脉冲/读取/相位代码，但把同步表写到 `cfg_apply` 之后**，使同步模式不会被 FPS 配置立即覆盖。若公开同步配置有效，W233S 应比原 W233 更接近帧触发行为。

## 修改与验证

- `firmware87.build(extended=233, sync_after=True)` 新增可选参数；默认 `False`，因此默认 W233 及 W236–W240 字节未变。
- `hw167.install_hw` 在 `sync_after` 时把同步表循环整体移到 `cfg_apply` 之后（不是复制，所以代码池仍能容纳）。
- 反汇编确认 W233S：`0xE0866AC` 先 `bl cfg_sensor_apply`，之后才执行同步表写循环；默认 W233 相反。
- `test233s_order.py` 用真实 `hw_sync_enter` 执行并记录 WR/CFG 事件：默认 W233 首个事件是 WR（同步表），W233S 首个事件是 CFG（`cfg_sensor_apply`），之后完整写出 `0D:48=FC`、`07:42=19` 等；已通过。
- 默认 W233 重建 SHA-256 仍为 `e577e3fbefe07aeaa4279ec1fb44db266ac5c73a2b26d2050de5d4690b3c373f`，`test233.py` 通过；W236–W240 重建摘要也未变。

## 产物

| 文件 | SHA-256 |
|---|---|
| [W233S.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W233S-SYNC-LAB/W233S.hex>) | `bf3ebd3ab320a187e9107357035b00358515b241a32f8c1cddb73d6de62f35a5` |
| [W233S 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W233S-SYNC-1.10-CUSTOM-UPDATER/ORCUS-H20-W233S-SYNC-ORDER-MOUSE-ONLY.exe>) | `d3f496b62d0f7304782dc1106a768232a614640ceac96b1b48377f7e7bb0e7a5` |
| [W233 驱动 1.18](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/h20-driver/OrcusH20Config-W233.exe>) | `a5a25d794fc13501ca8d21ac1b56110e4c2d1c83ee19ef244e5ce79916e7245e` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`、`hardware_validation=not performed`。

## 使用与顺序建议

1. **先完成 W234D 的同步 hold/pulse 和寄存器对照**（见 `../W234D-SYNC-HOLD-LAB/README.md`）。W234C 已经证明单次脉冲后仍会自由运行，不能仅凭 `changes` 判定同步配置成功。
2. 若 W234D 显示同步配置下 41 仍能停帧、释放延迟和周期适合 8K，并且持续脉冲路线值得测，再刷 W233S 做完整帧触发/相位实验；若同步配置下 41/40 控制失效或周期不适合，先不要用 W233S。
3. 刷 W233S 后使用 W233 驱动 1.18（不是 W240 的 1.24 R1 驱动）；按 [W233 说明](../W225-LAB/W233.md) 的有线 8 kHz、关闭固定 FPS/MotionSync/平滑、SensorLock 接管步骤，运行固定脉宽实验。该实验只测可读边界/计数，不等于 SensorLock；若出现停帧/反向/失去枚举，停止并断电/换线，保留 W233/W240B 回退。

W233S 仍使用旧的脉冲/相位路径，没有 W235+ 的专用 SensorLock 页和 5 字节旧调节接口；它只用于回答“同步配置在 cfg_apply 之后是否能触发帧”的机制问题。

## 复现

```powershell
cd OrcusConfig/research/W233S-SYNC-LAB
python -B build233s.py
python -B test233s_order.py
```
