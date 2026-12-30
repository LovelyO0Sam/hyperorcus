# ORCUS 原厂普通功能总图 V5（独立快照）

**已有可证明普通功能目录进一步扩大，但不等于完整反编译。** V5 仅合并既有完成目录与源级语义证据，不重新读取原厂镜像、不反汇编其他区域、不执行固件或实际设备、不修改旧快照。所有地址按 **原厂镜像身份 + 普通独立入口地址** 去重；W134仅是对应比较版本，不能与原厂增加两倍数量。保留 V4 原有证据，局部代码范围和 caller/veneer 锚点分开。

## 1. 真实覆盖口径

| 已明确普通镜像 | 原有定义字节（代码/数据/表混合） | 普通独立入口或边界 | 明确登记的入口跨度并集 | 加上局部锚/辅助跨度的并集 |
|---|---:|---:|---:|---:|
| ORCUS 鼠标 CPURAD | 175,770 | **176** | **13,102 B** | 14,544 B |
| Crystal 接收器 CPURAD | 93,564 | **60** | 未具体声明，不填0 | 未具体声明 |
| Crystal 接收器 CPUAPP | 43,056 | 0 个已证普通独立入口 | 未知 | 未知 |
| 合计 | 312,390 | **236** | 仅鼠标已声明13,102 B | 仅鼠标已声明14,544 B |

与 V4 的214个目录地址相比，V5 净增22；**236 不是236个完整反编译函数**。当前完整简单函数只有三个已注册单指令 return 和一个真实三指令普通 USB 状态 getter，复杂函数完整恢复仍未证。其余155个有限入口/片段、56个已定位但无声明长度的入口、21个外部边界。另有75个活跃普通非入口锚（鼠标67、接收器8），相对 V4 新增28、原锚提升3、净增25；不计入独立函数数。

若用户需要理解面积：鼠标13,102/175,770约 **7.45%**，只是已声明独立入口比较面积与定义字节的比例；包括已声明普通内部锚及辅助 span 后14,544/175,770约8.27%，仍然不是反编译完成率。缺少完整可执行代码/数据分割、函数总数、构建参数和另一些镜像，实际全固件反编译百分比为未知。接收器无声明 span 用 null 而非零；不把三份不同镜像的定义字节误当同一个函数分母。

## 2. V4 后完成的七份普通目录

|目录|新独立地址|旧独立地址新增证据引用|增量性质|
|---|---:|---:|---|
|[USER-STATUS](../STOCK-USER-STATUS-DETAIL/REPORT.md)|3|0|普通 rate 枚举、延迟请求 wrapper/timeout；其他设置 marker/分支仅锚|
|[PROFILE-SAVE](../STOCK-PROFILE-SAVE-DETAIL/REPORT.md)|1|2|真实普通保存 wrapper，已知 type8 前缀、shutdown 静态对照增证；物理存储/worker未知|
|[PROFILE-DEFAULT](../STOCK-PROFILE-DEFAULT-DETAIL/REPORT.md)|0|4|普通命名模板字段/选择路径；历史 reset 前缀仅锚，不执行 reset|
|[ORDINARY-MODE](../STOCK-ORDINARY-MODE-DETAIL/REPORT.md)|0|4|普通模式描述符/数学 cap 的静态区别；普通 GET 内部 route 不计独立入口|
|[WIRED-LIFECYCLE](../STOCK-WIRED-LIFECYCLE-DETAIL/REPORT.md)|9|1|8新独立入口、1原锚因真实普通 caller 证据提升、原 app handler 增证；2完整简单 return|
|[ORDINARY-USB-PROVENANCE](../STOCK-ORDINARY-USB-PROVENANCE/REPORT.md)|1|20|固定 SDK 21处源级对应，仅新10B完整 getter 计数|
|[ORDINARY-RTOS-PROVENANCE](../STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md)|8|13|19处普通函数源级对应中6处新；另2个此前有已证 span 的 controller API callback 锚因独立已证注册槽提升；不虚增17个 caller 或52个局部指令检查|
|合计|**22**|**44**|66处独立目录增量引用，旧引用不增独立数量|

V5 的三个提升分别为普通有线后继请求边界、两个真实 controller API 普通 lock/unlock callback 独立入口；旧锚保留在记录的历史来源而不再计作活跃锚。三个普通调用 veneer 因未独立声明范围，保守留作 anchor。RTOS 新名单中2个 stock 原 caller 在 W134 同地址因既有正常采样路径修改不再相同；单独记录其 stock-only 出处，不声称对应代码逐字节一致。

USB/RTOS 公开源均为固定自报版本 `sdk-zephyr@1612683d4010` 的普通功能语义对应（未拥有可重建的原厂 ELF/map/Kconfig）。源级对应数量40中有角色近似和纯算术参考，不等于40个独立原厂新函数或完整编译源码。V5 只消费既有元数据；官方源链接及测试细节保留于各子目录，本次无新网络访问或硬件测试。

### 已确认的勘误（没有增加任何函数）

RTOS 普通重排语义 `k_work_reschedule_for_queue(queue, delayable_work, timeout)`。之前 USER-STATUS/PROFILE-SAVE 的局部 fixture 变量 queue/work 名反写，参数顺序和157/18750 ticks 观察值没有错误；V5 按 RTOS 已证角色保留勘误记录，不改旧文件、不另计函数。普通 idle 角色原标记正确。18750 ticks 是名义600ms work 请求，157 ticks是名义约5.024ms 请求；真实物理延迟、保存完成、正在运行的旧 callback 是否退出均不能由这些值推断。

## 3. 对实际低延迟/输入正确性的优先结论

1. **普通输入所有权和可靠完成仍是 P0。** 精确 SDK 的普通 HID 回调原本没有 transfer result 或 app report origin，原厂 W154 的真实普通代码局部反例并非遗漏一个可靠完成参数。实际直接按键完成可能错误弹出晚到的运动报告；现有局部回放证明逻辑条件，不证明物理发生率。输入丢失不能包装成低延迟。只有确认同一连接、当前报告身份、真实接纳/完成/取消和单一 owner 后才可评估普通重试或发送优化。
2. **普通恢复与队列仍未完全闭合。** 已确认普通 USB class 启用不是恢复成功：active class 在合法虚拟 suspended 状态仍拒绝普通提交、释放 descriptor；部分普通 app resume/reset/config 回调清 BUSY/source gate，却保留既有 ring 和 source FIFO。实际连接上的 publisher、ready、cancel 顺序未知。不要用 mode2、BUSY=0、SOF marker 或 fixture 代替真实旧传输完成，也不要借 RTOS generic queue/async cancel 假定 app owner 已释放。固定 record queue purge 和源 intrusive pointer FIFO 是不同合同。
3. **原厂 8K 内部 115µs 保持不变。** 正常 HID registration 已证 FS/HS 模板中 report descriptor length 后写入鼠标91/辅助163B，初始0不是运行态缺陷；实际 USB negotiated speed/接口和物理 timing 仍要另证。软件 SOF 回调存在软件/硬件不确定性；真正物理逐帧曝光与 MOTION/相位执行器关系尚未证明。因此没有新的硬件 SensorLock、FrameSync 或实测端到端最低延迟结论。
4. **普通配置完整性不能替代物理应用。** 合法 inactive DPI table 能 RAM readback，但该 route 无独立 save request；后续全局 dirty/save 请求也未证实际 snapshot、保存 worker 或断电结果。辅助状态 marker 消费者未知，不是已证 LED/通知/实际 rate。只有 modes4 的正常真实功能路线已有证据；数学 cap tag 与公开 sensor/model 状态不同，未获准/证实其他模式。命名默认值或模板不代表当前硬件实况。

`gaps.json` 将这16个普通任务缺口和已完成报告关联，避免反复做同一模型。优先基于合法普通同连接的真实接口证据和可核实报告身份，不能靠继续扩大未经验证的路径来冒充低延迟成果。本快照并不生成可刷包。

## 4. 镜像与复现限制

鼠标 CPUAPP 的独立已明文可读原厂文件不在既定本地输入清单；接收器 CPUAPP 已知可读，但普通独立功能归属未知，不能宣称不存在其他功能；接收器 R38 尚无已验证匹配发布 digest 的可读镜像，普通 stock 结果不等于 R38 实机证据。保护、加密/鉴权、签名、私有控制负载、未知特权或其他安全相关内容均不纳入普通覆盖和下一步研究。

运行 `python -B merge_v5.py`：校验固定28项已经完成的本地证据和旧 V4/新 wired lifecycle/USB provenance 三份 manifest，再从元数据确定性合并 **不读取任何原厂固件，不重复原生测试或打开实机**。gaps.json 是本快照已审查的普通证据缺口清单。两次 JSON 输出一致；所有本目录交付文件 SHA-256 校验通过。详见 master.json 的 source_records、semantic_errata 和 declared comparison span union；V4 完好保留。
