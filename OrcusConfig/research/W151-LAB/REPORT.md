# W151 原厂普通USB消息所有权与已有重试/唤醒机制（离线证据）

**结论：找到了真实原厂非破坏 peek 和无等待 get，可作为普通源消息 FIFO 保留/按序消费的部分基础；未找到现成闭合的“report ring有空间→唤醒待提交owner”和跨生命周期清理契约，W150 的修复不可部署。** 此次完整运行原厂与 W134 的普通分配、入队、读取、释放、报告消费、已有USB完成回调和既有 suspend/resume。所有 RAM/CPU 为虚拟，物理 USB/IRQ/实际 OS context-switch 仍是明确外部边界。没有修改镜像、寄存器/权限、设备IO、刷写或生成固件。

## 1. 原厂真实消息容量及所有权

原厂普通输入源在允许有线、mode2、没有普通暂停屏障的条件下，以已存在原厂共享 allocator 分配24B消息对象。原 allocator 额外加入4B owner 前缀；普通消息第一4B为 intrusive 单链链接，接着长度、type、内容。原厂 append 不额外分配 wrapper：原生 allocator trace 只出现24B请求及其28B底层分配。已有等待者时，append 直接把原消息指针交给等待者 TCB（队列 head/tail 留空），将 waiting state 清为 ready；否则将原对象按FIFO尾接。原生产者返回1说明成功交给本地 event owner，不说明USB实际传输。

本次不是虚构 heap 或 allocator 返回值：在虚拟 CPU 执行原厂已有两个 heap 初始化循环，其一是普通消息使用的既有8KiB公共池。原厂、W134结果相同：空池254条合法普通事件成功，255次自然分配失败；队列 head/tail 未变，raw allocator 没有第二次 wrapper 分配。通过 actual get 取出一条但不 release，则仍然无空间，下一次 allocation 失败。release 精确回归原 owner/free 地址，随后新事件立即重用旧地址并按FIFO尾排。逐次 native get/free 保持FIFO和极值输入；全部释放后第二轮仍可分配254条，地址集合一致。

**254不是专用队列容量或实机当下余量。** 只是空公共 heap、没有其他分配者的原生上界实验。真实共享池可能已被其他正常任务占用或碎片化；延迟保留一条也会占有一份内存，即便已从FIFO摘除。释放后裸指针地址可以重用，不可当作 epoch/事件身份。外层 report ring 容量则确为25，二者不同。

## 2. 已有可使用的一半契约：非破坏 peek-head、nonblocking get

原厂已有正常内核 peek（有限直接调用扫描中出现在另一个普通USB队列），实际用相同 intrusive FIFO 回放：连续 peek 不 unlink、不 release；后续正常 producer append 后最早对象仍在队首；再按原生无等待 get 取出匹配对象，release一次；队列为空时两者返回0。验证负/正 wheel -127/+127、XY +32767/-32768等合法边界。

在现有普通 USB 单消费者前提下，可用原有非破坏 peek 保留最早事件，直到 report 接受后再 get/free，或从等待 get 唤醒的已分配消息直接保留其 owner。**但这只是存储/取出基础，不是重新调度协议。** 普通 source append 的已知路径会唤醒对应等待 TCB；测试用已知 priority6 motion 当前、priority9 USB 等待状态，append 后 USB ready、motion仍为当前首选（未执行真实 context-switch）。原厂已有 heap free 的 waiter 通知是 heap 自己的等待列表，不是USB报告环的空间事件。

## 3. 没有闭合的完成唤醒：真实 native 输入循环只有后继消息驱动重试

普通USB完成回调，在已有提交 busy 条件下，pop旧 report head、peek下一条、清除普通busy并尝试原驱动提交；它没有向普通输入 event FIFO append、没有使其等待 TCB ready。两镜像各4组：最后一条完成、继续正常提交下一条、继续时 driver allocfail、继续时 enqueuefail。report ring depth 均减1，event FIFO 与其 waiting TCB 字节保持精确一致，无 append/wake调用。真实USB timing、IRQ和硬件取消没有测量。

第一次普通提交失败（原生 USB 类 allocator/driver enqueue 的合法失败 fixture）：真实 producer 分配并 append，真实 consumer get/入report ring/release消息，随后调用普通 FIRST 尝试提交。失败后 report ring仍保留旧 head，busy=0、无在途描述符，event FIFO空。没有 completion 可以自动触发重试；原生消费者下一循环走 K_FOREVER 空FIFO，进入已有 wait-list helper 前停止虚拟CPU（未执行系统切换）。这是已有代码选择的真实路径，不需要模拟不合法 ring 状态。

在另一正常条件对照中，供给下一条真实普通输入消息（正常消费者开始下一get之前）会驱动同一个原生消费循环再次调用 FIRST，按顺序完成之前保留的旧 head 与新 head。极值 -127、+127 均保持原 bytes；每消息只 release一次。**已有重试是普通新消息/仍有在途完成驱动的重试，不等于无新输入、最后一条失败的保证。** 有限 direct/literal 扫描定位普通 FIRST veneer 的直接用户为原普通消费循环；不能宣称已排除所有不可见的动态调用，但受审计实际路径没有现成容量唤醒。

因此以下都不足以修W150：
- 原队首 peek 后等下一条消息：如果原 queue非空，普通 get 会拿走最早者，不能伪作等待容量；如果等待队列为空，则 report 完成不唤醒，最后一个待处理事件可被搁置。
- 持有当前消息后忙等、在原锁内阻塞或无限重试：没有确认 wake，阻塞有界性和共享heap余量均不成立。
- reappend 到原队列尾：改变FIFO；push-front也不能解决无 wake、已转交 waiter 和生命周期。
- heap allocator 唤醒不是 report ring space notification。不能把普通内核其他 signal/sem 当已授权/已绑定的新USB通知。
- 简单返回拒绝仍会触发W150发现的原消费者释放。现有 peek/get 只是可能的构件，不是可以直接安装的完整修复。

## 4. 原厂普通 suspend/resume 不是消息 flush 或 epoch 清理

W146 过去对普通 shutdown 的更外层诊断把这里相关的 USB owner 停/恢复 helper 作为边界。本次实际执行这两个原厂路径，不触及其它低层资源。原厂源码明确 ordinary suspend 调用既有线程 suspend，ordinary resume 先调用正常6个报告环复位，再恢复原线程。后者是 resume，**不是 thread abort**。

- 原USB消费线程 state2等待数据、report ring3条：执行原 suspend→state0x12（等待+挂起），report ring仍3；原 resume→state2，report ring变0；source FIFO wait-list逐字不变，没有把新可用报告空间转换成消息通知。
- 另一个条件性虚拟调度：原 consumer 已真实 get 第一事件并 release、留1条report ring，第二条执行原 get 后在真实函数返回点拥有消息指针、后面2条仍排队。将这个正常owner执行上下文暂停，原生 suspend/resume 在另一虚拟栈与已知正常调度数据 fixture 中执行，report ring原数据清空；已取出的原指针和两个还未取出的FIFO消息均保留。恢复到原函数真实中断点继续执行，模型USB报告顺序是2、3、4（之前ring中的1已由原复位清除）。这种排序是供给的合法普通路径，不是实机调度发生率。原厂 backlog 语义、真实 USB host 在取消前是否收到旧报告仍未知。

不能把仅存于旧运行周期的消息直接视为新模式事件，也不能武断丢弃它们；必须有可验证的 epoch/queue owner 处理策略。既有 resume 不提供完整清空或旧 owner 失效的保证。

## 5.下一步及结果

若要真正整合W150，必须设计并证明 **明确与现有普通USB ring容量/driver失败重试相关的通知和 owner**，同一生命周期下最早消息仅在实际ring接受后消耗，失败保留；确认取消/重连的原厂事件语义；不推测新资源、不占用未知存储、不阻塞原锁、不扩大缓冲、不更改原厂115µs cadence。当前没有可证明完整现成能力。建议不出固件。

测试：两镜像 native 空池254条穷尽/完整释放/254条再次填满；真实 peek+append FIFO极值各4条；两镜像各2个普通 append唤醒；各4个正常USB完成场景；各4个 driver初始失败及后续普通输入对照；各2个普通 suspend/resume 的阻塞/实际已取owner场景。所有两镜像可观察结果相同。原有W146/W149/W150源码/evidence固定哈希，W150结论保留。版本镜像及其他文件不修改。

复现：`python -B audit151.py`（stdout JSON）。单进程原生虚拟RAM；无设备/实际 MMIO/固件生成。两次独立运行JSON完全一致。此结果不代表SensorLock、帧曝光、真实端到端延迟或当前实机队列深度。

