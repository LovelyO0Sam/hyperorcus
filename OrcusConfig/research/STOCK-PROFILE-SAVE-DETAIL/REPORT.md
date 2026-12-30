# 原厂普通 Profile 配置保存请求：软件层证据

## 结论

进一步确认 `STOCK-USER-STATUS-DETAIL` 的 inactive DPI table 现象：它确实只更新可读普通 profile RAM，不另行置普通全局 dirty bit 或请求保存任务。后续多个合法普通设置会走同一个全局保存请求，且修改后的 inactive profile 表仍在普通配置 RAM 中。**这不等于已证原厂保存任务会序列化所有 profile，不等于实物断电后一定保留；本研究未进入实际持久化介质或未知保存 worker。** 当前 W140 只编辑选中档且已提示原厂负责持久化、不能保证断电结果，没有确认新的普通 UI bug，无需发布新面板或固件。

## 1. 普通 type8 保存请求的真实软件层语义

此前 W135/W140/ordinary profile tests 把底层 save request 当作 mock。此次仅对已知合法 type8 路径执行原厂与 W134 原始普通 CPU 指令：

```
ordinary_profile_save_request(type=8):
    if ordinary_transport_selector() == 1:
        request_existing_idle_refresh()    # boundary fixture, actual guard unknown
    ordinary_global_dirty |= 4             # original atomic operation
    request_existing_global_save_work(18750 RTOS ticks)
```

- 普通 request marker 是不带 profile 参数的全局 dirty mask（本次合法路径 OR 数值4）。不是5种 profile 对应 bit，也不能因单一 bit 就认定保存数据范围是整机所有设置。
- 既有 `e073588` 延迟任务 wrapper 给同一普通 work/queue 对象传参18750、0；调用中没有当前/目标 profile 参数，也没有在已证 wrapper 中复制 DPI 表。下层调度始终 fixture，不改变或访问真实队列对象、实际 worker、硬件或介质。
- 由既有 timeout 研究的31250 ticks/s换算，18750 tick **名义请求为600ms**。这不是实测提交介质耗时，不保证600ms后数据写入，也不能当作鼠标输入延迟。
- 已知 ordinary selector1只额外发出 idle-refresh request；selector0 对照仍设置相同 dirty bit并请求同一保存工作。Refresh 内部未知硬件门禁保持不执行，不能凭请求认定实际 idle timer 更新成功。

## 2. inactive table 后的正常后继操作

每组先在 fresh 普通 profile fixture（活动1）写 inactive profile2 的合法两档1600/3200，正常原始 GET 两档一致；dirty=0、无请求。分别运行以下用户普通合法后继操作：

| 后继操作 | 普通全局 dirty | 同一普通保存工作请求 | 后继普通状态 |
|---|---:|---:|---|
| 选择 profile2 | 4 | 1 | 先标记并请求保存，之后普通 profile apply defer；active index 已2 |
| 再选当前 profile1 | 0 | 0 | 不请求保存或 apply；profile2 表仍可读 |
| 活动 profile1 合法 LOD | 4 | 1 | profile2 表仍可读 |
| inactive profile2 选择合法 stage2 | 4 | 1 | profile2 表仍可读，未要求物理当前 CPI 切换 |
| selector0 fixture、活动 profile1 合法 Motion Sync | 4 | 1 | 同一保存工作；无普通 idle-refresh 请求 |

在四组出现保存工作请求时，测试在 scheduling **boundary fixture** 外部直接观察已知普通 profile2 表，均看到前面写入的1600/3200。这是调用时普通 RAM 中值存在的证据；**不是原厂选择该表、复制该表或已经提交该表的证据**。调用仅带相同全局工作对象/时间参数。在实际 worker 内部可能筛选 profile、使用其他缓存、读取不同时间的快照或在关机前未执行，本研究不猜测/不分析。

对照：正常活动 profile 的 DPI table 设置直接置相同全局 dirty bit并请求同一保存工作。另一组先执行正常 LOD 已有一次保存请求；在 dirty 仍4的虚拟未执行工作 fixture 写 inactive profile2 的1600/4000表，未增加请求、dirty仍4；后继合法 stage2产生第二个同一工作对象请求，外部观察新的4000仍在 RAM。这不证明实际调度是否重置、合并 pending 工作，也不证明较早/较晚快照包含哪些数据。没有增加人工 retry、未知 worker 访问或保存行为改写。

## 3. 普通软件 shutdown 的证据边界

只读此前 W146 已验证的普通 shutdown prefix（`e06d538..e06d5e4`，现原厂/W134逐字节一致）里检查本次已知的 save request / same save wrapper / scheduler 三个目标是否直接被调用：没有匹配的直接 branch。未执行 shutdown，也未调查未验证内部 callee、后部平台路径或真实 NVM。此否定结果**不能证明正常 shutdown 不保存、一定保存、清空 dirty 或等待工作执行完成**。正常下电重启后的值、是否保存了 inactive table 都保持 unknown；不建议贸然掉电验证或新增低层操作。

## 4. 当前 W140 正常路径

`FactoryProtocol.Change` 先再次读取活动 profile，再以 `before.Profile` 作为普通设置目标，确认发送前 active profile 和设备不变；之后读回核对。故本次 inactive table 路线并非已证普通 W140 编辑用户 DPI 表时会发生的路径。`FactoryForm.Change` 已向用户说明“持久化由原厂负责，不能保证断电结果”，成功文本为“请求值已读回核对”，没有把读回当完成保存。建议维持现有模型与提示；若未来正式支持后台编辑非活动档，应明确区分 RAM readback 与持久化状态、避免承诺即时保存；无需在当前面板额外发送设置或强制保存命令。用户若要确认实物重启后的值，应通过合法普通用户复读核验，不能靠本次模型证明。

## 5. 可复现性与范围

- 8个已存在普通来源 SHA pin；原厂/W134固定镜像，7个 scoped ordinary 片段及先前 shutdown prefix相同。此次新语义是 type8 global dirty + ordinary delayed work wrapper，不是完整持久化反编译。
- 每镜像5组 inactive table 后继操作、1组 active DPI table正常对照、1组已有 dirty/request 对照。两镜像一致，两次JSON确定性相同。
- `python -B verify_profile_save.py` 独立只读复现：仅虚拟合法 profile RAM、已有普通保存请求/dirty设置原始指令、明确下层 scheduler 与 refresh fixtures。未访问设备、未知资源/权限、真实 flash/NVM、配对鉴权加密签名/保护、固件生成或刷机。
