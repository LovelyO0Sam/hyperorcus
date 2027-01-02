# AUDIT382 — 通宵阶段汇总 2（AUDIT363–381）

固件保持 W293（schema 0x0268，池 33B/8B），配置器
1.83。本阶段 19 个提交全部推送，纯测试/文档，
未刷机、未声称实机效果，驱动 exe 本机无 csc 未编译。
**W273/W274/W276 不要刷**（合并分支跳野，W277 已修）。

## AUDIT362 候选完成
- AUDIT363 edge281 自适应控制器精确差分：40000 拍
  gate+adaptive 整块 HW 逐字节一致；stall/stale
  垃圾值 255+1=256 仍触发阈值不回绕。
- AUDIT364 hw_isr 全事件随机交错：18000 次调用
  6 条路由全覆盖，事件寄存器清零精确。
- AUDIT365 delivery 饱和计数：20000 组快照精确；
  桶/屏障饱和 255，merge/recovery/probe/skip u16
  回绕，真实路径驱动后读回。

## 扩大精确差分（全过）
- AUDIT366 hw_advance DMA/CS/subscribe/publish 20000。
- AUDIT367 deadline guard 35000（含 live capture）。
- AUDIT368 NEXT 经 END 路径 30000。
- AUDIT369 hw_wrap 30000（含 exit r6 sticky）。
- AUDIT370 hw_isr_p3 30000；AUDIT371 control242
  40000（rearm 时计数重启为 1 的语义确认）。
- AUDIT372 hw_realign 30000；AUDIT373 getXY 序贯
  排空 12757 pop；AUDIT374 putXY 序贯 22936 put
  （首个功能测试；token 字节整体移位 nibble 字）。
- AUDIT375 dispatch 20000；AUDIT376 分发器全网格
  1042 组真实回复尾；AUDIT377 motion_watch 状态机
  30000；AUDIT378 motion_completion 30000；
  AUDIT379 motion_hard 写序 2000。
- AUDIT380 producer/consumer 抢占普查：standalone
  异常方向被 hw_deferred primask 守卫封死。
- AUDIT381 hw_deferred 20000。

## 残余
实机残余不变（曝光锁相、接收器探针、点击排序、
暖复位 selector2、W293 loaded 采样）。下一步候选：
arm/start、legacy、axis/rf_sum、汇编器守卫扩大、
池回收再评估、历史镜像重建、配置器一致性扩大。
