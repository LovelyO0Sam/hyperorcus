# AUDIT440 — 阶段汇总 6（AUDIT431–439 + CFG184）

10 个提交，固件保持 **W293**（schema 0x0268）、
池 **33B/8B**，配置器 **1.83 → 1.84**。

- 工具链两处真实静默/崩溃修复：AUDIT431
  .2byte label 发零、.quad/.8byte label abort、
  .zero 负数段错误、.align 负数 FPE、.fill 负
  计数消失、数据表达式溢出消失/回绕、.arm/
  .code 32 切 ARM 态；AUDIT437 .text 段错误、
  leb128 label abort、incbin/include 发空、
  前导零八进制、align fill 字节截断。每处守卫
  后历史重建 21 代逐字节一致（AUDIT432/438），
  W293 哈希不变。
- 混合游走扩大 AUDIT433：抬放 flag + 降档 +
  计数饱和预置，200×200 逐 op 精确。
- 中断交错 AUDIT434：hw_advance 每边界被
  producer/cfg 抢占精确串行化；嵌套 advance
  描述符撕裂 200 例普查，调用点仅 ISR 侧，
  记录不硬改。
- 配置器 AUDIT435 全表面普查（AutoRecovery
  边界+20000 步模糊、拒绝表并集）发现 18 处
  陈旧升级目标，CFG184 修为 W293（1.84，
  驱动 exe 本机无 csc 未编译）。
- 池回收再评估 AUDIT436：碎片图精确、尾共享
  不抵新代际；文档普查 AUDIT363–435 齐全。
- 回归批跑 AUDIT439 6/6。

安全警告不变：**W273/W274/W276 不要刷**。
未声称零 bug/实机效果；实机残余仍待数据
（曝光锁相、接收器转发空闲探针、点击排序、
暖复位 selector2、W293 loaded 采样）。
