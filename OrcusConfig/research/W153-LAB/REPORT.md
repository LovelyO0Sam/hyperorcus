# W153 原厂普通USB独立重试的有限源级参考与新所有权反例

**结论：有一条在人工已知同一失败生命周期、普通输入 owner 真正等待、原driver线程、既有controller mutex无等待预锁的条件下，可以原生正常提交的路径；现有固件并无可验证的失败epoch/在途descriptor归属契约，不能部署。** 同时确认一个与 W149 满环丢滚轮独立的原厂普通输入缺陷：直接按键report完成可能错误弹出其后入环的正常运动report。原厂/W134均可复现；实际触发频次未测。本目录仅主机 Python 源级参考和原生虚拟CPU验证，没有补丁字节、固件镜像、自动刷写、实际设备或物理MMIO。

## 1. 原有上下文和锁契约

W152 已证明原始USB软件SOF driver worker与真实普通完成回调在同一 driver dispatch线程。此次原厂实际普通TCB创建停点验证：该driver线程priority=-8（cooperative），声明栈1024B；W151 的普通 input owner priority9。SOF新工作可在普通owner的正常执行间隙进入，不可假设两者串行。原 FIRST 原生路径先peek普通ring head/检查busy，然后写软件staging缓冲，再在后续 submit helper 中置busy、生成driver descriptor。原completion同样使用现有busy并处理ring，不含 head identity。

既有controller软件API的 driver enqueue 会调用原 controller lock wrapper（普通调度锁+递归mutex K_FOREVER），**仅调用已有函数不等于非阻塞安全**。原native mutex本身支持已知 K_NO_WAIT：其它线程owner时返回-16，不进入原scheduler wait；同一owner递归进入。由原厂原software endpoint初始化（在物理callback之前停止）及既有设备绑定/enable软件wrappers实际运行，物理初始化、start、endpoint启用callback仅为明确成功stub；原始endpoint登记使用实际原厂数据对象。实际测试可在driver线程先 K_NO_WAIT 取得现有同一mutex（计数1），通过原FIRST的真实driver enqueue锁递归到计数2；完成既有 enqueue software FIFO/事件通知后原inner release至1，source-level outer release至0，scheduler lock恢复。没有增加或假设额外mutex、原始资源或优先级。

原始低层 endpoint software enqueue 也实际执行到将driver描述符接入已存在软件endpoint queue，而不是仅mock整个enqueue。已有driver物理传输、buffer allocator和物理启动结果保留为fixture；仅在确已存在于原native endpoint queue的描述符上供给正常成功completion（原native nonblocking endpoint dequeue+completion callback）。不证明真实USB排程、DMA或物理完成。

## 2. 有条件的正常参考正向和拒绝范围

`retry_contract.py` 是非部署的逻辑源级参考。逻辑门槛为：ring非空、busy=0、已知普通driver线程上下文、有线mode2活动、原consumer**实际等待指定输入FIFO**、原driver软件enable及原已存在endpoint ready、无software pending/completion list，且**可验证同一失败epoch/原有头归属**。最后一项目前只能由本次模型先验提供，并非原厂已验证的字段或新猜测资源。普通ring为空/有效busy时先拒绝，不多调用submit、mutex或allocator；原SOF用户callback本来是单条返回，任何真实guard都会有额外检查成本，不能宣传“零指令/周期开销”。

本次用真实原get K_FOREVER运行到原内部wait-list插入后、真实context切换之前停下，验证TCB的等待状态和所属FIFO指针；再显式供应已知driver上下文（不执行实际CPU切换）。在真实原软件SOF callback入口停下，将纯Python参考条件的效果施于虚拟软件调用；不写任何执行指令。

原厂/W134、FS/HS、两种初始driver提交失败共8组；每组完整链：
- 原head尚在ring、原输入已释放、无在途；参考取得无等待锁后一次原FIRST，allocation仍失败，ring/busy/owner保持，返回并释放外锁。
- 下一独立SOF事件、fixture允许allocation时，参考执行一次真实原native提交，软件endpoint queue准确出现旧head对应descriptor。原生inner递归mutex计数2，正常归还，未走known scheduler等待入口。
- 在途状态再给SOF，拒绝提交；供应已接受descriptor普通completion后ring为空再给SOF，拒绝提交。源FIFO等待状态完全不变。
- 每次最多一次attempt；没有循环忙等或无限阻塞。实际物理allocator/driver时序未知；虚拟嵌套栈下界：失败112B、成功192B（不含父调用栈，parent也在evidence中列明），**不等于1024B总栈上界已验证**。实际allocator与其它调用未执行完整，故不能保证栈余量。
- 不添加跨SOF持续失败重试预算/退避；如果部署按每SOF重试，可在长时不可恢复失败时产生反复开销，必须另外证明限额与停止。此参考不在用户设备运行。

另对两镜像各6类负对照：真实epoch未知、普通owner活跃、mutex其它线程拥有（原native K_NO_WAIT 返回-16）、同线程已拥有mutex异常重入、原普通连接停止、driver软件状态disabled。全部拒绝，没有额外普通submit/原kernel wait、ring或mutex状态变化。

## 3. 两个独立真实阻塞证据

**(a) 未检查普通owner等待的无条件SOF FIRST 可重复旧head。** 原本普通FIRST进行正常peek和busy=0检查后暂停；在另一个合法driver软件服务上下文中供给SOF FIRST的未守门调用，接受旧head A，供给其正常成功completion，ring已空且busy0；恢复原暂停FIRST的旧栈snapshot后，它仍把A提交一次。两镜像原生路径都可复现。此处为明确条件性普通交错，真实发生频率未知；已有source waiter 门槛才有意义，单靠busy不能替代owner串行。

**(b) 相同可见状态不能证明“同一失败epoch”。** 另一组原正常失败后owner真正等待，ring1/busy0。执行已有应用通知断开1→连接0→配置5（物理driver disable/enable仍为既有成功fixture），状态依次mode0/1/2、connected0/1/1，busy0、ring1、consumer仍waiting。恢复mode2后，参考中的所有已知本地软件门槛与初始失败时完全相同，仅“可验证同一失败epoch”变为false，这个字段没有原厂已证实现。参考必须拒绝；无法把软件空列表/模式/BUSY零直接当作真实无旧descriptor完成的证明。原厂普通恢复、本地取消成功stub与实际主机是否在取消前收到报告不是一个量。

已有普通mutex的递归行为和wait gate在限定正向模型有用，但完整原厂生产/取消/完成身份仍不闭合。不能以虚拟成功条件替代硬件所有权或未经证实的新epoch存储。

## 4. 新独立缺陷：直接按键完成弹出未发送的普通运动head，环未满也发生

使用 W139 已有合法普通按钮mapping（同样的普通dispatcher和已知外围callback fixture），此次不stub掉 USB submit 函数；原 native button→原 native submit→原 USB 类描述符创建及既有 driver边界接受真实执行。ring开始为空，按键按下直接发出按钮report，busy=1，ring仍0。随后合乎普通配置的wheel+XY消息实际经原producer分配/append、普通consumer读取/入ring并release；busy为1，FIRST不能发送新ring head。此后供给之前已实际接受的直接按键report的普通完成：原completion只以busy和当前ring非空判断要pop旧head，并未核对descriptor是否来自ring，**因此错误弹出后来的运动head，从未将其提交给driver。**

两镜像各4种普通顺序对照（共8）：

| 普通事件顺序 | 应有运动wheel/X/Y | 模型完成的运动wheel/X/Y |
|---|---|---|
| 直接按键完成后才来运动 | 1 / 5 / -3 | 1 / 5 / -3 |
| 直接按键在途→运动A入环→按键完成 | 1 / 5 / -3 | 0 / 0 / 0 |
| 直接按键在途→运动A、B入环→按键完成 | -1 / -2 / 6 | -2 / -7 / 9 |
| 运动先在途，随后按钮走普通队列 | 1 / 5 / -3 | 1 / 5 / -3 |

第三组说明不是“当时没有USB机会”，而是普通head A被错弹、B正常送达。正常按钮状态的独立报告顺序不是此表结论（只检查表中运动合计）。确实走的是已知正常按钮direct路径与普通入环路径，非异常/非法queue metadata、非安全/权限操作。实际硬件该顺序是否发生或造成用户卡顿仍未测。

这一个普通所有权问题比满环才发生的W149更直接：**BUSY代表有USB描述符(或准备提交)，不代表这个描述符必然对应当前report ring head。** 未解决时不应新增抢提交路径，亦不能拿已有completion当作可靠的head授权。后续若考虑修复，应先确认所有普通提交分支 distinct ownership 和取消/失败生命周期；不能随意增加未知flag/MMIO、跳过原完成callback、释放未拥有消息或改变按钮/运动优先级。

## 5. 复现和边界

`python -B audit153.py` 输出确定性 JSON；原厂/W134各一真实driver TCB创建、8组正向重试（各2次最多一次、busy/empty拒绝）、12组负门槛、2组新生命周期不可辨别反例、2组条件无guard重复、8组直接按键所有者反例及对照；两镜像结果一致，重复JSON一致。原厂普通锁/commit函数8个范围逐字节相同；原W150/W151/W152固定证据哈希。候选只提供 `retry_contract.py` 可读条件参考，**无可部署候选**。原厂115µs cadence未改变，未进行实机延迟/停帧/SensorLock测量。没有任何新firmware/receiver/release/updater。

