# ORCUS H20 8K · W262 SensorLock 启用死机热修（当前版本）

[驱动 1.44](../../h20-driver/OrcusH20Config-W262.exe) · [仅鼠标更新器](../../release/W262-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W262-EDGE-LAB-MOUSE-ONLY.exe) · [哈希](summary.json)

## 实测故障（W261，2027-01-01）

用户报告：**打开 SensorLock 后鼠标立即卡死**，驱动应用弹窗「以下项目未通过读回校验：启用 SensorLock：诊断命令发送失败」。

「诊断命令发送失败」来自 HID `SetFeature` 失败（OrcusDriver.cs:259）——控制传输在 USB 层就没有应答，说明固件不是忙，而是**整个崩了**（HardFault 后控制端点停止工作）。

## 根因：guard 使用了 ISR 未保存的 r7

接管 ISR 的上下文约定是 `push {r0-r6,lr}` / `pop {r0-r6,pc}`（hw167.py 入口/全部出口）——**r7 不在保存集内**。整个 ISR 路径（advance/recovery/p3/wrap/自适应控制器，W256–W260 实机验证过的代码）都不碰 r7；`recipe253` 里用 r7 的块都自带 `push {r3-r7,lr}`，合规。

W261 重写 deadline 守卫时把定时器基址从 r5 换成了 **r7**：

```armasm
ldr r7,=0x5f9a3000      ; W261 guard，被 advance 入口 bl 调用，无 r7 保存
loop: movs r0,#1
      str r0,[r7,#0x54]
```

守卫门控条件是 `HW+126 >= 128`（已锁定）且 `r3 ∈ 1..3`——**启用 SensorLock 后每一拍都命中**。第一拍就把被打断代码（主循环/RF 协议栈）的 r7 覆盖成 0x5f9a3000，被打断流下一次解引用 r7 即 HardFault → 整机挂死 → 所有命令（包括诊断）失败、光标冻结。时序完全吻合：点「应用」→ 锁定字节置位 → 数微秒内死机 → 校验命令失败弹窗。

离线测试为何没抓到：harness 的 `run_guard` 从不设置也不校验 r7，22 个用例全绿，而真机一启用就死。

**验证**：直接在交付的 W261 hex 上给 r7 下毒 0xA5A5A5A5 再跑守卫，返回时 r7 = 0x5f9a3000——实锤。

## W262 修复（协议 0x024A）

1. **守卫基址寄存器 r7 → r5**：r5 在守卫调用点是死寄存器（advance 自行重载），且在 `push {r0-r6}` 保存集内——W256–W260 的守卫一直用 r5，实机验证安全。守卫指令字节数不变，回绕感知推进语义（W261 的核心修复）原样保留。
2. **新增 callee-saved 回归**：每个守卫用例都对 r7–r11 下毒并在返回后校验；另有 r7–r11 × {推进/布防/放弃} 3 条路径的中毒矩阵，以及守卫反汇编无 r7 的静态检查。该回归在 W261 hex 上精确复现失败。
3. 其余全部不变：exit 完整泵对、0x20 IPR、deadline 预算、自适应、全部既有选项。

空间来源：无——寄存器编码同宽，全部池地址与 W261 一致。

## 离线验证

- `test_guard262`：30 个语义用例（回绕推进、边界 48/47、放弃、豁免相位、禁用旁路；W260 对照复现每拍放弃）+ r7–r11 中毒矩阵全过
- `test_rate262`：42 个发布边界用例 + 12 组 A/B 回放全绿——W262 全部 6 组 profile 跑满 **8000.0 Hz**（W255 对照 slow_address 2000 Hz、contention 6872.5 Hz）；contention 档才有跳过（31 次），normal/slow_address 为 0
- 全套件绿：test262（配方/运动/接管/工厂等 520+ 子项，sha256 与交付 hex 一致）/ adaptive 100 / lock 5 / kick 15（含 schema 0x024A 应答字节）
- W261→W262 字节 diff 仅 14 字节（守卫寄存器字段 + schema 立即数），布局逐字节对齐

## 刷 W262 后待实机验证

与 W261 相同的关注点：**辅助跳过 ≈0、标记偏早/偏晚非零、有效标记 >0、中心 U 离开 90**。现在启用 SensorLock 不应再死机；锁定生效后看 MousePlotter 无线 counts 散布是否收窄。
