# W160：普通输入等待的独立事件驱动方向

继 W159，用户要求软件低延迟优先。本轮只读本机已有公开源码/说明和此前普通输入研究，不更新上游、未执行外部固件、未读保护实现，不碰设备、MMIO、原固件、权限或刷机。参考为纯 Python 单一事件所有者模型，无固件候选。

## 1. 从四类公开项目得到的可迁移原则和反例

本地 HY41 已保存公开 refs 及来源记录；本轮固定文件 SHA，不冒充在线最新。以下是实际普通源码/说明的事实，不含其他型号可移植性承诺。

| 参考（已有快照） | 实际可借鉴 | 为什么不能照搬到 ORCUS |
|---|---|---|
| [RAWM clean-room](https://github.com/gusTavPeres/rawm-fw) eec154d | 同为 nRF54H20，`nodes/h20/mouse/src/main.c` 使用普通 Zephyr timer 采样；接收数据独立唤醒 consumer，USB report_done 单独归还发送空闲信号（源码可核） | 项目 STATUS 自述未完成硬件测试；现有按钮快照在等待 timer **之前**，若等待期间按键变化，可使最新状态错过这一份采样。`usb_dev.c` 最高可阻塞2ms等空闲，而且 `m54_acc_take` 先从 accumulator 扣掉 X/Y/wheel，再提交；已知拒绝分支只归还 semaphore 后返回，没有还回被扣量。`hid_desc.c` 只保存最新按钮状态，两个采样 press/release 在消费前可被合并。不要移植这几个语义。 |
| [DAREU A970](https://github.com/optozorax/dareu-a970) c2ba353 | `firmware/main.c` 真实普通循环先 `usb_poll` 和 `wheel_poll`，再判断采样 tick 是否改变；因此 USB 服务和轮询不是必须等下一采样时点。`usb_report` 接受后才更新发送时刻、清 pending X/Y/wheel（实际普通源码）。 | 其报告有独立限频，按钮仍是最新状态/累积表示；不是通用 FIFO，也未证明 wheel 固定绝对周期。该型号的 1ms 参数和接口不能迁入H20。 |
| [Zaunkoenig M1K](https://github.com/zaunkoenig-firmware/m1k-firmware) 696f6a7、[Titan-1](https://github.com/Keroroa/titan1-m1k-firmware) 8bd978f | 两者公开源代码在同一有线 frame 参考下划分125µs子间隔，普通按钮/运动在该 loop 中处理。 | AVR/full-speed 架构；实际存在等待 frame/timer 的代码和对尚未发出的 endpoint bank 的合并/取消逻辑。ORCUS 已知报告 owner/完成无法这样安全替换，不移植，也不把“刚写入的银行”当真正 USB 完成。 |
| HyperDrako 本机公开 README | README_rlock 描述另一鼠标用独立读/slot 时间基、失去合法 grid（链路/休眠/有线）回原读路径，报告4/8k 10s锁定；README_e2e_polling 另外记录该设备的普通输入 scan timer。 | 文档自述睡眠/唤醒和体感未报告；并未证明 ORCUS 有相同可用资源或维护独立合同。本轮不解析它的补丁/硬件路线，不移植任何参数或资源。 |

关键新点：**其他源码的“采样触发”和“发送就绪”是两件事，发送不必等重新采集或下一 phase tick。**但不能把参考项目的 semaphore 等待、最新状态 accumulator 或取消/替换 bank 当成可靠低延迟接口。原 RAWM 两个普通源码反例（等待前快照、take后失败未归还）是静态源顺序；未在外国固件或其硬件执行，也未测实际发生率。公开C测试源码可见，当前 PATH 未发现 gcc/clang/CC/MSVC 编译器，未安装依赖、未编译任何外国代码。

## 2. 建议的最小软件结构：普通发送由就绪事件驱动，phase 只作度量

`event_reference.py` 定义的是未来有合法普通接口时的合同，不是新 ORCUS 运行态：

- 时间信息使用一个单调时钟。可信 marker 指定下一软件机会（模型125µs）；缺失、重复、跳号、过期只撤销 deadline 比较资格，**不阻塞、不清、不中断普通输入**。普通 source 仍独立运行，其既有115保持不变，不因 phase 等待下一整周期。
- 单一串行普通 owner、immutable FIFO head，输入发布或有授权的真实 transport-ready 通知时，如 idle 则立即尝试一次。失败保留未提交 head，不等新的 movement 才苏醒；但也不忙等、不凭空调用重试，不从无关 marker 推断 endpoint ready。
- 保留按键 press/release 与 X/Y、带符号 wheel 的顺序。队列不足显式返还 source 所有权，新的 ordinal 不可越过被拒绝的旧输入；适配器必须证明 source 可保留、排序和再交付，模型不是让 W134 无条件支持无限缓冲。
- 接受不是交付。只有对应 epoch+同一报告 owner 的可信 terminal 才退休；明确未交付可保留旧 head 等下一真实 ready；状态不明不猜测、不重试/弹出。stop 后旧 owner 不能污染新连接；仅已证排空或合法明确取消的 transition 才允许进入新 epoch。本模型只实现已排空这一安全子集，不擅自丢弃旧 pending。
- maintenance 和 wheel 各自使用原绝对 tick 轴（模型使用已知名义920/115说明 W159 默认分支，不宣称实际设备使用）；phase 不改周期、不重演错过的多个真实扫描，late tick 只计一次实际执行并记录错过数。
- 若未来真有独立采样调度能力，使用同一时钟的 `next opportunity - measured ready bound - guard`（W159合同），无门禁立即保留普通默认。现阶段该采样能力未证明，**W160 重点是报告 ready→发送等候的普通事件因果，不提供新的采样执行器**。

## 3. 少量关键因果测试（8组、确定性合成事件时间轴）

| 情况 | 参考结果 |
|---|---|
| 125µs 第一次合法提交拒绝；没有新输入；190µs 有可信 endpoint-ready；下一抽象软件机会250µs | 保留同一报告，190立即尝试成功，不等250才尝试；模型早60µs。不是设备实测，也不是原 W134 当前一定等待250（已知末份失败可能没有独立唤醒） |
| marker 缺失/过期/重复/跳号 | 191 ready、192普通输入，192立即提交，未等待重新锁定；缺失 marker 无 deadline 统计 |
| press→motion+wheel极值→release→正向wheel，容量3 | 溢出保留 source 所有权和 ordinal；按原序完整交付4份，重复旧 completion 不弹下一个 |
| 可证明未交付、重复 ready、后继普通输入 | 保持 exact FIFO head；每真实 ready event 最多一次尝试，重复 signal 或新输入不触发忙重试|
| terminal 结果不明 | 保留旧 owner，不猜测交付或自动重复发送 |
| stop/reconnect | 有旧 owner 时禁止启动新 epoch；可信旧 terminal 后可转入新连接，陈旧 ready 无效，新普通输入仍立即响应 |
| 维护/滚轮 tick | 加入/消除 phase hints 的 cadence trace 完全一致；350µs 才收到本应115/230/345的 wheel tick 时只记录345这一次实际执行和2次错过，不伪造补扫 |
| ready迟到251µs | 当即尝试，而非等下一 marker375µs，不能称原250机会已赶上 |

这些测试**是可复现参考因果，不是实际 ORCUS 路径或物理时延测试**。已有 W134 的健康成功路径已尽可能立即 enqueue/completion，参考不为这条路径虚构新的收益。潜在真实价值在报告首次拒绝后有合法 readiness 唤醒、避免无新输入时停等、避免不必要等待和确切报告边界。硬件 SOF/曝光均非这些合同的必要条件。

## 4. 能否落地：目前缺两条具体接口，不制造版本或直接更改固件

1. **原普通 transport-ready/terminal 合同**：需要原厂确实提供、不是由新 motion 或原 completion 偶然触发的 readiness notification，以及真实报告 ID 与确定出队/取消语义。W152 原 SOF class path 空、末份拒绝未发现独立 ready 唤醒；W154 direct vs queued completion 字段碰撞。本轮没有新的原厂独立接口证据。不能将 RAWM 的 completion semaphore 直接当 ORCUS 末份 rejected report 的 readiness 通知，也不能默认使用 SOF 轮询。
2. **原普通采样/维护合同和测量**：需确认独立、受支持的采样调度与维护/滚轮服务分离，并在同一版本/epoch 记录实际 ready 通知→尝试/接受的时基、owner、队深、合法模式生命周期；从 actual 软件尾延迟决定是否值得做 deadline 优化。W159 已证明共享115计时，不能修改它并把 wheel/maintenance 影响忽略。无需新曝光研究作为先决条件，但也没有可证明 adapter 就不能声称实际低延迟优化完成。

因此 W160 给出可迁移的**普通事件驱动参考合同**、明确拒绝的外国源码模式及一项可测潜力，不生成新 release/固件，不动原115。当前该线等待上述正常接口证据，非重新堆大量模型。

## 复现与验证

在本目录执行 `python -B audit160.py`，固定17个源/普通参考 SHA，检查各自实际普通源码的调用/判断顺序，运行8个轻量合成事件场景（其中无效 marker 四种子场景）。两次输出相同 JSON。无需外部 C 编译器、无需任何设备或网络。`evidence.json` 为输出，`verify.log` 记录重复验证。
