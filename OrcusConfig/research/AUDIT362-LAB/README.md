# AUDIT362 — 通宵阶段汇总（2027-01-03 凌晨）

固件保持 W293（schema 0x0268，HEX 20b82069…，
池 33B/8B），配置器升 1.83。本阶段 13 个提交
全部推送，未刷机、未声称实机效果，驱动 exe 本机
无 csc 未编译（Windows 上 build_driver.py --v183
+ test_r1_v183.ps1）。

## 工具链守卫（assemble 只拒绝、永不改字节）
- AUDIT351：绝对条件分支超窄加宽目标算错、
  cbz/cbnz #abs 截断、bl/blx 回绕、.hword/.word
  超限静默丢弃、.fill 截断。
- AUDIT352：字面量池超距只打印 stderr 却返回错
  字节；奇地址汇编错位。
- AUDIT360：寄存器列表重复静默去重。
- AUDIT353：新守卫下 21 代历史镜像逐字节重建；
  W274/W276 已知 bhs.w 故障专用放行开关。

## 发现并修复的真实问题
- CFG183：W273/W274/W276 合并分支跳野（全模式）
  此前驱动只警告 W276 自适应、AutoRecovery 还会
  自动恢复；1.83 全模式警告 + 拒绝自动恢复。
  **W273/W274/W276 不要刷**（W277 已修）。
- AUDIT358：AUDIT332 的 WR 失败路径因 Unicorn
  JIT 缓存从未真正运行；改钩子桩后真实通过。

## Unicorn 扩大扫描（全过）
- AUDIT354 sync_enter 600 组随机不变量。
- AUDIT356 队列 12000 op 与模型逐 op 一致。
- AUDIT357 cfg_set8 20000 组畸形配置字。
- AUDIT359 冷启动垃圾 RAM 800 组。
- AUDIT355 池回收普查：无等价瘦身值得 W294。
- AUDIT361 配置器故障表/文案一致性。

## 实机残余（不硬改，方法见 AUDIT321/296）
曝光锁相、接收器转发空闲探针、点击排序、暖复位
selector2、W293 loaded 采样（HW+136/140/138 增量、
watchdog delta、无运动率）。下一步候选：edge281
自适应控制器 Unicorn 差分、hw_isr 全事件随机
交错、delivery 饱和计数扫描。
