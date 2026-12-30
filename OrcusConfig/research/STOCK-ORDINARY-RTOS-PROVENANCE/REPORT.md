# 原厂普通输入/USB/RTOS 源码语义来源

## 范围与证据等级

本机既有 `FLASH-MOTION-LAB/sdk/PROVENANCE.md` 确认原厂标识 Zephyr `v4.1.99-1612683d4010`、NCS `v3.1.0-6c6e5b32496e`；该本地目录只有部分精确版本公开参考，没有完整 Zephyr kernel tree。因此本次只一次性查阅官方 `nrfconnect/sdk-zephyr` 固定 commit `1612683d4010` 的8个普通公开源码文件及既有普通路径，不查上游最新版本、不下载二进制、不复制源码文件、未涉及安全机制或设备。

**Strong**=固定版本公开 API 实现的独特逻辑、字段访问、参数或普通直接 caller 与原厂普通指令相符，且符合之前同路径 native 测试。是高可信语义对应，**没有 ELF 原始符号和精确构建 `.config`，不是逐指令重编译证明**；配置条件分支、优化及部分内联仍可能不同。Compatible=普通标准语义吻合、不能保证实现来源或配置；Arithmetic only=已知纯运算，不命名未知编译器符号。19个已明确普通局部范围、52个区分性指令锚点在 stock/W134 完全一致，17个已知普通 caller/veneer 在原厂成立，其中因采样所有权已修改的2个 W134 原位置不再匹配，不硬说具体应用代码未变化。

## 1. 两种队列不是一回事

### 固定 record queue：Zephyr `k_msgq`

[q-msg fixed commit](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/msg_q.c#L39-L62) 及 [put/get/purge 逻辑](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/msg_q.c#L120-L380) 私下只对齐普通分支：

- `e0855fc` ↔ `k_msgq_init`，字段结构的连续写入和初始化相符：每份记录大小、条数上限、固定缓冲起止、读写游标、已用数。普通已知原厂 motion init（`e07f20e`）直接调用这一入口，旧8×4B notification与 W134 8×10B 实际 record所有权是应用配置差别。
- `e07d3e0` ↔ `z_impl_k_msgq_put`，队列未满且已有等待者时拷贝规定字节到等待接收缓冲，否则写固定环槽、移动写指针并增加已用计数。满且不等待的实际原始返回为 -35（对应此构建源码的 `-ENOMSG` 语义，不外推其它平台 errno）。
- `e07d494` ↔ `z_impl_k_msgq_get`，取固定记录、推进读游标、减少计数；有等待发送者时将等待者提供的数据填补腾出的槽。空且不等待为同类拒绝。普通 wheel/button worker、USB driver software worker 也使用这个固定消息队列；它们并不自动与动量报告 owner 相同。
- `e08561a` ↔ `z_impl_k_msgq_purge`，清除已用计数并使读游标追上写游标，源正规分支还结束等待者；既有原厂 motion producer 通过 `e087d66` veneer 调用。因之前 W134 native 回放已证明满8槽后 purge，下一份保留最新记录，固定源现在可解释为什么不是“只丢最旧一个”。本次不重复大量模拟。

这是重新确定 ordinary 标准 API 意义，不代表物理传感器采样或原厂应用策略都正常，也不证明真实何时满环。更不能把更换队列容量/跳过返回当低延迟安全修复。

### Intrusive pointer queue：Zephyr `k_queue` / FIFO 宏

官方固定 [queue.c 普通 append](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/queue.c#L123-L191)、[get/peek](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/queue.c#L313-L385) 以及 [FIFO API](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/include/zephyr/kernel.h#L2442-L2547) 与 W151 普通源消息对应：

- `e0857d0` ↔ `k_queue_append`：传入已存在节点，不另行分配 wrapper；普通 source publish `e06e018` 已知直接调用。队列取得的是节点指针，不把业务 payload 复制到固定环槽。
- `e07d6ec` ↔ `z_impl_k_queue_get`：从头取节点，空且不等待返回空指针。已知 USB consumer 的普通 RAM veneer 指向该入口；此前 W151 证实原节点的单独 allocator/free 仍须消费方负责。
- `e0857fa` ↔ `z_impl_k_queue_peek_head`：读取头节点但不移除，不等于独立新所有权或在途提交保证。上游 `k_fifo_put`/`get`/`peek_head` 是这一层的宏语义，无法从最后编译代码唯一区分应用原先宏名或直接 API 调用。

这解释为什么 W150/W154 的普通发送契约不能只靠“queue get=传输完成”。当前8字节报告在独立堆节点上的复制、源队列指针、USB class队列和最终 USB 完成是不同生命周期的状态，不能互相替代；已有真实路径回归不变。

## 2. 普通 USB mutex 与完成回调边界

固定 [mutex.c](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/mutex.c#L98-L265) 与 `e07d55c`/`e07d64c` 高一致：空闲或当前持有者重入会增加锁计数，另一个持有者且零等待返回拒绝 (原先 W153 -16)；解锁只减少未清尽的重入计数，最终释放阶段才转交等待者或清当前持有者。已知 ordinary 内部字段 owner=+8、次数=+12、原优先级=+16，与公开顺序和本地原 native 数据吻合。

新增明确确认普通 USB enqueue software wrapper `e082bac` 使用已知 controller API 的两个 lock/unlock slot；原普通 lock callback `e083034` 最后以全1的普通 timeout 参数调用同一 mutex lock，普通 unlock callback `e083162` 调同一 mutex unlock。全1参数与既有正常 `K_FOREVER` 用法一致。给出 caller 关系而不进入其其它服务或硬件初始化。官方 [thread API 约束](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/include/zephyr/kernel.h#L2946-L2988) 明确互斥锁不是 ISR 原语。W153 实际原始锁和驱动软件队列证据已有；这里不造“直接从SOF/ISR再发一份”优化，也不把线程重入等同报告所有权完整。

## 3. SPI 普通信号量

固定 [sem.c `give`](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/sem.c#L85-L110) 与既有普通 `e07d750` 对应强。已知正常 SPI completion `e06d7fe` 直接调用。已有等待者的正常源码行为是交付并唤醒，不等待者时将 count 增至不超过 limit。

本轮新增小型**纯虚拟普通信号量**无等待者四组：初始 count/limit 为0/1、1/1、1/2、2/2，native give 后为1、1、2、2，stock/W134相同。没有实际 SPI、没有 IRQ 输入、没有创建真实线程或硬件。`sem_take/init` 的其它已证普通 app caller不足，本轮不命名猜测的地址、不给未知 wake/retry 方案。此证据仅归因正常完成通知标准 API，不证明物理逐帧、传感器光学同步或报告每帧一份。

## 4. 延迟普通 work 是 reschedule，不是仅命名为 submit；此前队列/对象变量名勘误

官方 [work.c 初始化](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/work.c#L856-L871)、[reschedule/async cancel](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/kernel/work.c#L910-L1051) 以及 [flag 定义](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/include/zephyr/kernel.h#L3771-L3825) 对应：

| 既有普通入口 | 高可信对应 |
|---|---|
| e08599e | `k_work_init_delayable`，注册普通 callback、设 delayable 静态标记 |
| e07db68 | `k_work_reschedule_for_queue`，先处理原有延迟计划，再请求新计划 |
| e085830 | 对应源内部 `unschedule_locked` 语义，处理仍处于 delayed 的 work |
| e0859ba | `k_work_cancel_delayable`，异步取消普通延迟工作，不是同步 join |

实际正值请求入口 `e07db68` 的 ABI `r0=queue, r1=dwork, r2/r3=timeout`：普通原始代码在 r1 对象+0xC 置 delayed 标志，并在 r1+0x28 保存 first argument（queue），r1+0x10 为已有 timeout 子对象。原先 `STOCK-USER-STATUS-DETAIL` 与 `STOCK-PROFILE-SAVE-DETAIL` 的局部 fixture 变量名把 queue/work 反写，记录的参数顺序、tick值和同一对象请求结果正确，**现在补此勘误而不修改旧文件**：

| 已知普通调用 | 正确 queue（软件虚拟对象参考） | 正确 dwork | 已证请求 |
|---|---|---|---:|
| 普通 rate apply 请求 | 0x2300a8a8 | 0x2300a958 | 157 ticks |
| 普通 global save 请求 | 0x2300ad28 | 0x2300ae08 | 18750 ticks |
| 已知 ordinary idle shutdown work | 0x2300a650 | 0x2300a700 | 合法秒数×31250 ticks |

复用已确认普通 idle work 初始化和合法60→300秒的两次请求，原生 replay 新核对 dwork 保存正确 queue 指针；两个请求的 delayed 标志0x108，第二次对先前尚 delayed 的 timeout 发出取消请求，再请求新 tick。普通 async cancel 后回0x100。真实链接 timeout list、工作线程/执行回调始终未执行；由公开标准可将此前“是否 reschedule”更精确归为**对仍 delayed 的同一对象尝试重排**，不等于真实正在跑的 handler同步取消、真实介质完成或真实休眠。

所以普通设置触发的保存18750 ticks 仍只是名义600ms 调度请求；若同一合法 work 还未到期，后一次请求具有重新安排该 timeout 的标准语义，但若任务已 dequeued/正在 running，不能宣称旧 callback已消失。实际 save worker 内容和物理持久化继续 unknown。普通 rate 的157 ticks 同理，不能当输入报文延迟或重排光学相位。

## 5. memcpy/memset 与时间换算的来源留有编译边界

原厂普通 `e0885fc` 前向逐字节 copy（保持目标原始返回），`e08864a` 普通逐字节 fill，匹配固定 [minimal libc 的 byte fallback](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/lib/libc/minimal/source/string/string.c#L269-L343) 的语义。公开源码还有配置允许的字对齐优化；native 简短 bytewise 体说明我们的观察与 size-oriented 路径相容，但无法唯一证明构建配置或编译器来自该 libc，亦非 `memmove` 重叠契约。本轮不重跑既有 W158 字节复制回归，也不更新最小 copy 优化候选。

固定 [time_units.h round-up helper](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/include/zephyr/sys/time_units.h#L671-L684) 与 [K_MSEC/K_SECONDS](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/include/zephyr/kernel.h#L1343-L1363) 普通语义相容。真实普通 `e06ff10` 以31250与1000常量计算正值向上除整，`e06d1a0` 已有 normal 秒数转换对等；已有证实5→157和60s→1875000。旧 `e0682a8` 可称普通64-bit unsigned division helper，被这两个正常转换调用，**没有精确编译器 runtime源码或符号依据，不命名猜测 `__aeabi_*` 实现**。物理系统时钟测量仍缺失，所有换算不是端到端延迟测量。

## 6. 交付

`verify_rtos_provenance.py` 的复现 pin17个既有普通证据，保存19个 scoped普通代码段（14组强语义对应、4组兼容、1纯算术），52个特征锚点；独立 native sem 4组及已知 idle work role/rearm 小对照，两镜像一致、重复JSON一致。保留精确版本官方来源链接/行段，未复制完整公开源码正文或声称下载后全文 hash。无未知硬件、设备、固件、权限、保护、安全隔离、配对/鉴权、签名加密、真实 NVM 或刷机操作；没有完整固件反编译或新可刷版本宣称。
