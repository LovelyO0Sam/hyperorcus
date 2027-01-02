# AUDIT300 — sync_enter / legacy_apply / axis 模型（发现 occupied 截断）

Unicorn 实际代码 + stock WR/RD 桩记录写序列：

- 07:42 U 选择：continuous 表值 25、gate-only 强制 91、
  adaptive 用 seed period；
- legacy_apply downshift/smooth/deadzone/highDpi 写序列，
  resting bank 7；
- 22 个写位置逐一失败注入：status 0x12/0x14/0x15、
  BUSY 释放（axis 写失败重试一次成功属预期）；
- axis guard 读回校验 + 重试，失败释放 BUSY。

**发现真实 bug**：occupied（BUSY 已占用）应返回 0x16
且零写，W292 实际返回 1 并照常写同步表。根因：
W280 gate lead U 选择使 sync_enter 的 occupied 标签
距 cbnz 138B（范围 +126），Keystone 静默截断偏移
落入 not_ready 检查。W280–W292 受影响，W293 修复
（cmp/bne）。本 lab 测试钉住 W292 的 bug 行为。
