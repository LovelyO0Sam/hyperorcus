# W211 / R41 实验包（基于 W210C / R41）

目标硬件：LAMZU ORCUS H20 8K 鼠标（37B0:0042）与 Crystal 8K 接收器（37B0:0036），原厂 0.0.1.9。非商业研究，沿用 Qiye-Theideamaker/ViperV4Pro-OpenConfig 与 SuperLamzu 原厂升级器封装。所有镜像仅经过离线回归生成；升级有失联、卡帧或无法再升级的风险，保留 `Recovery/`，不要同时运行两个升级器，刷写中不要断电。

## 本轮变更（相对 W210C/R41）

鼠标 CPURAD 合并了已独立离线验证的三项关键路径优化（来自 `research/DOT-W210C-FAST0-COPY8-COMPACT-LAB`）：

1. **FAST0 相位 0 跨周期快路径**：保持外设写序、阶段计数、诊断计数与所有门限不变；48 个精确差分用例通过，phase 0 路径少 4–5 条虚拟指令，其他相 -1 条。
2. **42 字节 compact COPY8**：普通 8 字节前向拷贝用两组 4 字节前向复制，逐字节先读后写、重叠顺序与 ABI 完全一致；152 个定长用例少 15 条虚拟指令，288 个非定长用例 +3 条；真实原生普通堆容量/复用不变。
3. **早发布（EARLY-PUBLISH）**：在 phase 1 比较器发布之前仅拆分原始 CC5 锁存读取与服务配对，随后沿用原 96 ticks 服务差、249 µs 参考年龄与 30–34 µs 死区；144 个差分用例发布前少 15 条虚拟指令，总计 -1 条。

接收器 CPURAD 与 R41 **逐字节相同**。曾离线试验把 R41 的扩展 ACK 从每 4 SOF 降到每 8 SOF 并放宽鼠标参考窗口，但旧 `test_loop` 检出该放宽会误接受丢一拍 ACK 的序列（阶段完整性回归），因此**未纳入本包**；无线反馈占空比的真实收益也尚未有同钟实测依据。

控制面板 `Panel/Orcus211.exe` 修复：

- 无线中继查询失败不再误报协议版本不匹配，明确提示鼠标可能处于有线连接。
- 接管/停止后第二次时序快照若未同步，保留已生效的模式结果并提示复查，不再把成功操作报为失败。
- 控制结果不确定时锁定控制按钮，直到只读刷新成功，防止重复接管/停止。
- 「最近相位字段」改称「反馈参考龄（软件）」，明确不是光学曝光相位；新增「阶段跨周期累计」与 3 秒有线帧计数自检（返回主机时间上下界及 `counter_epoch_verified=false` / `usb_rate_verified=false` / `exposure_lock_verified=false`）。
- 集成 host monitor 的回绕/重叠读窗防护（11 项离线单测通过）。

## 硬件 SensorLock 与全链路边界（必须如实理解）

- 鼠标在接管模式（mode 3）已由 TIMER131 六路比较器（CC0/1/3/4/5 驱动五相 SPIM130 事务，CC2 周期基准）与 DPPIC133 路由实现硬件触发五相传感器读；phase 0 的 SPIM END 由 DPPIC133 通道 1 锁存至 CC5，用于中止捕获并测量中断服务差；同一五相事务内与 phase 3 运动读配对。
- 这证明**控制写与运动读在固件时序程序中关联**，但**未取得逐次光学曝光身份或独立曝光时间基准**。因此不宣称已实现物理曝光级 SensorLock，也不宣称最低端到端延迟已测得。
- USB SOF 仍是软件回调；接收器 SOF 与 ACK 使用 ADDRESS 相对计时和 GRTC，ACK 往返时延未标定。无线 6606 Hz / 有线 7663 Hz 的主机事件到达率来自 `research/DOT-W210C-LINK-EVIDENCE`，不是 USB 总线速率或物理曝光到 USB 的延迟；`frames + wrap_total ≈ 8000 Hz` 表明阶段跨周期事件与无线帧率下降相关，但需在真实无线连接下用同钟证据确认方案收益。
- 无线双向相位闭环现为 R41 SOF → 扩展 ACK → 鼠标参考 → phase 0 CC5 捕获 → CC2 六计数 Bang-Bang 调整（每 500 µs ACK 一次，死区 30–34 µs，±0.375 µs/次）；属于软件/定时器闭环，RF 飞行时延与光学相位均未标定。
- 停帧恢复：IRQ421 连续 16 次无进展时检查 END/STOPPED/STARTED，分别重触发 IRQ、有界 Bank07 重对齐或请求 STOP 并丢弃迟到 END；第二次重对齐失败进入模式 2（中断保护）。硬件不响应或 IRQ418 停摆仍可能需要人工恢复。

## 离线回归

`release211.py` 按顺序运行鼠标 10 组（firmware / test210 / test_compare / test_loop / test_extra / test_diag / test_early_publish / test_fast0_wrap / test_copy8 / test_copy8_heap）、主机监视器 11 项、接收器 3 组（test41 / native_expiry / usb41）及单文件面板 `--smoke`，并逐字节校验升级包载荷与最终 HEX。全部为虚拟/指令级执行，**不是实机测量**。

## 回退

`Recovery/` 为已验证的 OEM/原厂与 W206/R39 回退包；`Previous/` 保留 W210C/R41。不要仅凭版本号推断兼容性。
