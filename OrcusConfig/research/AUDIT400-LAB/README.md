# AUDIT400 — 阶段汇总 3（AUDIT383–399）

17 个提交，固件保持 **W293**（schema 0x0268）、
配置器 **1.83**、池 **33B/8B**，无固件变更。

- 工具链：AUDIT383 立即数/位域截断守卫（Keystone
  静默回绕 32 位外立即数、ubfx/sbfx 越界），
  AUDIT384 新守卫下 21 代历史镜像逐字节一致。
- 池回收再评估 AUDIT385：23 个宽指令候选均有
  理由，无等价瘦身值得 W294。
- arm/start/stop 全链精确差分：hw_start 门序、
  hw_arm_a 门/故障码、hw_arm_a2 busy claim、
  hw_arm_b 终态、hw_sync_enter 门/U 选择/恢复、
  quiesce、hw_stop_a/b/b2/c、hw_sensor_reinit、
  hw_init 冷启动。
- legacy 三件套：apply（含畸形 flags 与失败
  注入）、load/save 记录校验。
- axis253 重试、rf_sum253 饱和、snapshot_words、
  stamp210 精确差分。
- 配置器一致性扩大 AUDIT388（PackR1/ParseR1/
  probe/版本）；驱动 exe 本机无 csc 未编译。

安全警告不变：**W273/W274/W276 不要刷**（合并
分支跳野，W277 已修复；配置器 1.83 全模式警告
并拒绝 AutoRecovery）。未声称零 bug，未声称
实机效果；实机残余（曝光锁相、接收器转发空闲
探针、点击排序、暖复位 selector2、W293 loaded
采样含 HW+136/140/138、watchdog delta、无运动
率）仍待实机数据。
