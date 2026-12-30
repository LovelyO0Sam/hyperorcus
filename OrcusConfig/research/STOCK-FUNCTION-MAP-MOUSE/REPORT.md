# ORCUS ZERO 原厂 CPURAD 普通输入功能反编译地图（独立，第一份整合稿）

目标：把已有原厂明文普通输入反编译证据整理成能维护/定位的源级地图，而不是继续堆零散实验。当前针对原厂 0.0.1.9 普通 CPURAD、对照已知 W134。**这不是整个固件的完整逆向还原。**不解析安全/保护/签名/认证/配对/加密/权限/未授权访问、更新器或其他受保护区段，不猜未知硬件，不生成或修改任何固件、不访问设备、不刷机。无线只到已证普通 motion/wheel 提交边界，不展开其协议或安全相关内部。未知普通子路径明确标注。

原厂固定明文 SHA-256 `a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed`；W134 明文比较镜像 SHA-256 `345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620`。`FUNCTION-INDEX.md` 可直接浏览所有入口；`functions.json` 同步包含比较跨度 SHA、地址类型、逐入口证据/输入输出/未知、23条直接调用边，`catalog.py` 为独立可维护定义。地址只作为固定本地普通代码索引，不是补丁或设备操作说明。名称为推定别名，不是原厂 C 符号。

## 1. 覆盖结果和证据等级

| 已知普通子系统 | 入口数 | 目前能还原的主路径 |
|---|---:|---|
| timing | 7 | profile apply/rate、timer事件、motion分频、维护和滚轮节奏 |
| SPI | 4 | 已知 mode4 read、普通 async launch、completion、初始化边界 |
| motion | 15 | raw decode/worker、可选变换、轴缩放/残余、普通提交和无线边界 |
| wheel/buttons | 4 | 普通编码器扫描、映射、worker及初始化 |
| source | 8 | 普通 heap/FIFO、分配/复制/入队/取出/释放 |
| USB | 25 | 普通报告环、提交、descriptor普通软件队列、driver/class/app completion、SOF、普通挂起/恢复 |
| scheduler | 5 | 普通 RTOS 队列和 ready/IRQ 退出调度边界 |
| lifecycle | 8 | 原厂普通停止、关闭、恢复 worker 初始化/边界 |
| settings | 4 | 普通合法 profile 选择/延后 apply 边界 |
| 合计 | **80** | 本轮索引到的普通已知入口，不是全固件函数数 |

67 项 N = 已有原 native CPU/虚拟 RAM 的普通路径回放（外部硬件、真实调度部分有 fixture）；2 项 N+ = 本轮新增纯算术原生回放；4 项 S = 静态源码级事实；7 项 B = 普通已知调用边界，内部未还原。核对20项旧证据 pin、原厂/W134 两份镜像 pin、23条 known direct BL、普通 mode4 descriptor 两个指针（descriptor 是数据，不计入80）。76个所选原厂/W134 局部比较跨度相同，4个所选跨度不同：`spi_launch`、`motion_producer`、`motion_worker`、`motion_queue_init`；不是对全函数或整个固件字节相同的断言，也不代表所有 W134 修改只有4处（W112/W118 private report initializer 等已有优化可能在其他跨度）。未算虚假的全镜像反编译比例。

## 2. 普通主链路（结构已证，非真正原厂源码）

```text
profile_select -> profile_apply_defer -> profile_apply -> rate_set
                                        | mode4 init/reapply
                                        v
                         ordinary mode4 descriptor (data)

native timer IRQ -> motion_selector -> mode4_launch -> async SPI start
                  |                                   |
                  |                                   v
                  |                       ordinary SPI completion IRQ
                  |                                   |
                  |                                   v
                  |                         native motion_producer
                  |                                   |
                  |                         RTOS queue -> motion_worker
                  |                                   |
                  |                         decoded motion_callback
                  |                         / optional signed transforms
                  |                        /                             \
                  |         wired ordinary source_publish       ordinary type8/9 RF dispatch boundary
                  |                |
                  |         source heap/FIFO/consumer
                  |                |
                  |         ordinary report build/ring -> first_submit -> class/descriptor
                  |                                                          |
                  |                                  external ordinary USB service (fixture boundary)
                  |                                                          |
                  |        app completion <- class IN <- driver type6 event <- native descriptor result
                  |
                  +---- maintenance count -> ordinary maintenance
                  +---- wheel_scan -> mapped ordinary event -> wheel/button worker
                                                   | direct button fast path or ordinary source path
```

`report_submit` 并非物理 host receive。所有路径图连接均按已证普通用途和相关调用边，间接 callback / 软件消息 / 返回边不伪装成直接 BL。确切已重新核对的直接边在 JSON 中；普通 RF/USB 外部阶段保持明确边界，不重建协议或安全内容。

## 3. Timing / SPI —— 普通采样入口、节拍和失败策略

基于 W145、W146、W149、W159，`rate_set` 原厂只发现合法 factory profile direct 调用1000/500/250/125。125请求特判 compare115、维护 threshold8；其他已知正常请求按对应周期及整数维护分频。普通 mode4 descriptor 存在时，selector 调 async motion launch，不走 descriptor 缺失的通用 direct report fallback。不能把后者当稳态 W134 的双生产者。伪代码（省去任何硬件配置/资源细节）：

```text
rate_set(ordinary_period_request):
    if request == 0: return
    use existing ordinary timer operation and stock rate selection
    if known request == 125: interval, maintenance_threshold = 115, 8
    else: interval, maintenance_threshold = request, integer_divide(1000,request)
    # profile rate control, NOT independent sample phase control

on_ordinary_timer_event():
    motion_selector()             # increments original report-divider counter
    update_maintenance_count()
    if maintenance_due:
        native_periodic_maintenance()
    scan_wheel_if_original_profile_branch_due()
    original_irq_scheduler_exit()

mode4_motion_selector():
    if original divider says no report: return
    if descriptor has valid ordinary launch callback:
        launch_callback(); return
    else:
        ordinary alternative branch  # steady mode4 reachability excluded by W145 tests

mode4_launch():
    if not ready or async operation is busy: return
    if existing normal status qualifies:
        try existing ordinary asynchronous motion acquisition
        if accepted: clear normal recent failure bookkeeping
        else: update bounded native failure bookkeeping
    else:
        follow existing recovery/reinitialization callback boundary

on_spi_completion():
    recheck relevant ordinary transfer/ready state
    complete native transfer housekeeping
    if current mode descriptor supplies ordinary completion callback:
        callback(raw_motion, actual length)
    clear ordinary completion/busy state; scheduler exit
```

W112 的普通 SPI 优化是在 CS 之前缩两处 acquire loads，108条模拟指令，CS→START 仍67条；没有修改实际 bus 时序。此前 W99 115.184µs 是历史内部软件 callback ordinal，不能当物理曝光、host USB 或当前 W134 的真实周期。W159 288虚拟 timer 事件进一步证实维护及 wheel 同一共享节拍；独立采样控制未找到，所以保持原115。

## 4. Motion —— stock shared sample 与 W134 独立队列、普通数值变换

**Stock 与 W134 必须分开（W113/W134）**：原厂 producer 从普通 raw 六字节样本提取两个状态并复制 X/Y 到共享 sample，普通 queue 保存通知，worker 等通知后使用同一 shared sample；有积压时多份通知可能读到最后一次 sample。原厂八通知队列满后第九次走已有 purge/requeue 策略。W134 把普通 XY/对应状态交接改为独立的八记录逻辑，取消时不把旧 sample 当新报告，保留原 queue full 清旧策略。W134 1/9/17相同输入最终记录可能相同（W157），不能据合法末份报告推出所有历史样本都送出。伪代码分别表达：

```text
stock_motion_producer(raw, length):
    if normal enabled/valid pointer/nonzero length gate fails: return
    decoded = decode_normal_status_and_signed_xy(raw)
    shared_sample = decoded
    if callback exists:
        try queue_notification_nonblocking()
        if refused: existing_purge(); retry_known_notification_path()

stock_worker():
    loop:
        wait_and_get_ordinary_notification()
        if callback exists: callback(shared_sample)

W134_motion_producer/worker:
    enqueue/consume per-record ordinary XY with corresponding local status
    original eight-slot bound and full purge policy still apply
    callback uses stable consumed ordinary payload, not latest shared sample
    no new claims about physical callback/lifecycle ordering
```

`motion_callback` normal path （W134/W146/W149/W158，缺失域保持未知）：

```text
motion_callback(decoded):
    update ordinary sample counters
    if decoded motion-valid:
        x,y = signed16(decoded X,Y)
        if ordinary optional transform flag:
            x,y = history_transform(selected_profile, x,y)
        x,y = axis_scale(x,y)
        # separate signed profile-derived X correction: guard, residual, division by 10
        # coefficient-change resets its carry; exact user-facing feature unknown
        pending_x = signed16_saturate(pending_x + x)
        pending_y = signed16_saturate(pending_y + y)
    if ordinary transport == wired:
        if eligible normal movement or wheel exists:
            payload = ordinary 8-byte record (buttons,wheel,X,Y,aux)
            if source_publish(type3,payload) accepts:
                clear corresponding current pending ordinary data
    elif ordinary transport == wireless:
        submit ordinary motion boundary type9 and wheel boundary type8 as eligible
        clear corresponding ordinary accumulators only at existing success paths
    call original post-status helper based on decoded second status
```

无线这里只证明普通提交 payload 和本地接受/拒绝 stub 的消费行为；不声称内部 RF ACK、实际发送时序、配对或加密机制已还原。`history_transform` 见 signed32 饱和累积及另一 helper 的边界，具体模型/用户开关未知。`post_status_a/b` 只认路径，不给虚假名称。

### 本轮新增原生纯算术还原：`axis_scale`, `signed_divide64`

`axis_scale` 是普通两轴可选比例/有符号残余传递，不是简单截断。源级等价（已证普通正分母/常见系数域，不推广到任意未合法配置的系数）：

```text
scale_one_axis(value, enabled, numerator, denominator, carry):
    if !enabled or denominator == 0:
        return value, unchanged_carry
    wide = signed64(value*numerator + carry)
    q = truncate_toward_zero(wide / denominator)
    if q outside signed16 range:
        return signed16_saturate(q), 0
    return q, wide - q*denominator
```

只执行原厂/W134 两个现有普通算术 helper（虚拟 CPU 和 RAM），每镜像5个 axis case、5个正常 signed64 / positive10 case；两镜像结果相同。无外部硬件或物理 IO。

| 输入/配置（纯模型配置） | 原生输出 X,Y | residual X,Y |
|---|---|---|
| 比例3/2，首个 (1,-1) | (1,-1) | (1,-1) |
| 同配置下一 (1,-1) | (2,-2) | (0,0) |
| X分母0，Y比例3/2，(5,-1) | (5,-1) | (0,-1) |
| disabled，(5,-3) | (5,-3) | (0,0) |
| 双轴×2，(32767,-32768) | (32767,-32768) | (0,0) |

Signed divide64 对 -31/-9/0/9/31 除10 的商 -3/0/0/0/3，余数 -1/-9/0/9/1。由此明确原轴缩放余数跨普通报告保留，缩短路径时不能替换成独立每次 `value*n/d` 或随意清 carry。ratio/enable 字段真正由哪个普通 UI 设置实际写入、除数所有合法域及其 reset/apply generation 仍未知。这个新点没有盲改参数。

## 5. Wheel/buttons —— 独立普通扫描、worker 和多个发送路径

原厂 `wheel_scan` 读取当前普通 encoder 两位状态，匹配前序转换历史，只有检测到已知正常序列才派发对应 mapping；若特定 profile 分支启用，还使用历史/等待计数控制映射。具体替代模式名、物理去抖时间没有实测，不把 profile 字节猜成具体UI参数。`button_wheel_map` 接收已映射的普通按钮/滚轮事件，可更新常规按钮状态、提交 direct 报告或向 wheel worker 排队。`wheel_worker` 消耗普通十字节结构，在已证普通方向事件路径处理正负 wheel 并经普通 wired/wireless 边界发布。映射表其他动作和上游物理 button 扫描/去抖未完整还原。

```text
wheel_scan():
    state = existing ordinary encoder observation
    if ordinary state changed:
        append to native transition history
        if original direction/mode rules qualify:
            dispatch ordinary mapped direction event

ordinary_mapped_input(event):
    if ordinary button-state transition:
        update original button state
        use native direct press or source/report path according to original branch
    if ordinary wheel-direction action:
        enqueue original ordinary wheel event for worker

wheel_worker():
    wait for ordinary mapped event
    apply signed ordinary wheel action or existing mapped button action
    use proven ordinary transport branch; preserve original success/retention rule
```

W145 原 native TCB priority （数值低=高优先级）：wheel/button2、motion6、macro6（macro内部不展开）、USB source consumer9；USB driver -8、shutdown worker5、普通 profile/control与resume10。已证初始调度 lock=0 和 ordinary ready-list 选择/请求切换；真实 CPU preemption 及频率未测。W138/139 的强制 timer fallback→重复报告反例原厂正常 mode4 稳态未达到；后继 wheel 交错是否实际发生须独立真实输入时间轴，勿将模型当真实故障率。

## 6. 普通 wired 数据所有权：source heap/FIFO → report ring → USB 软件完成

原厂 source path (`source_publish`,`source_alloc`,`forward_copy`,`source_enqueue`): 普通源 type/length/payload 拷贝到新分配的私有记录，再加入 native intrusive FIFO，分配失败返回未接收。W151 在真实普通原指令/虚拟堆中自然达到254份8字节记录，255拒绝；peek 不出队、get 转移源 node 所有权、free 后可复用。不外推到物理每轮或其他堆。W158 固定8字节 copy 参考节省15条虚拟指令（非8增加3），没有部署。

原普通 USB consumer 获取 source node，按 type2（普通按钮状态）/type3（普通 movement）转换，最后释放源 node，再尝试 pending 环头，实际 ring 容量25。普通 8B motion report 格式在已有 type3 路径为按钮状态、带符号 wheel、LE signed16 X/Y、普通附加字段；W149/154实际验证 signed wheel 和 XY。不能猜其他 report IDs/用途。

```text
usb_consumer():
    loop:
        m = wait_and_get_owned_source_node()
        report_build(m.type,m.payload)        # known ordinary report branches
        source_free(m)
        first_submit_if_possible()

first_submit_if_possible():
    if ordinary idle and ring_nonempty:
        head = ring_peek()
        attempt original ordinary submit(head)
        if ordinary rejection: original head remains, idle restored
        # no proven independent ready wake for rejected final report

ordinary USB submit(report):
    copy original report to stable ordinary buffer
    prepare normal class/descriptor
    enqueue software endpoint if accepted (physical service is external)

on ordinary driver type6 completion:
    route descriptor and status through native ordinary class IN dispatch
    application callback receives class and buffer (not a proved origin cookie)
    if original busy and report ring nonempty:
        pop current ring head       # actual original behavior, not ideal contract
    attempt next ring entry using original branch
```

W154 实际 native software chain 证实 direct press 完成和 queued motion 同时存在时可能误消费后继 report；现有完成字段中无已证可区分 direct/queued 同值报告的 owner。W149 已证普通满环 merge 的 signed wheel 不保留新 wheel 数量；W150 单纯合并数值不能解决源释放/溢出/有序交付。W151/152 证实首份或末份拒绝后不存在**当前已知**不依赖新输入/完成的普通唤醒；W153/155 的重试或统一 ring 设计未能闭合安全明确 owner/取消和源队列语义。原码还原为实际 observed behavior，不给错误逻辑加伪造修复。USB class `software SOF` 在普通 mouse callback 上为空（W152/W159）；不把它当发送 ready event 或真正硬件采样控制。

## 7. 普通 lifecycle/profile/sleep-recovery（只还原已证部分）

W146 原 native 初始化和普通 shutdown/reapply 可直接核验。顺序：停止普通 timer → 执行原 SPI stop helper → descriptor 清理及最终 teardown → 标识原 ordinary ready/busy 清理 → 正常 reapply 恢复模式/清理交接队列。已完成 queued record 原始 shutdown 不必立即丢弃；虚拟 replay 显示优先级6的 ready motion worker 可在低优先级10的普通 resume 之前执行，但物理报告归属没有测量。真实迟到 SPI/USB completion 在新 epoch 到达的顺序未知。

```text
shutdown_work():
    stop original normal timer before descriptor clear
    request existing normal SPI stop
    clear/finish original ordinary descriptor and busy/ready state
    final_teardown()

resume_worker():
    # known normal boundary: re-enter mode4 configuration and handoff cleanup
    # true platform wake sequence / physical owner resolution remain unresolved

select_ordinary_profile(valid_index):
    selected_index = valid_index
    schedule_deferred_profile_apply()
    # original current/actually-applied distinction not encoded in known callback
```

原 profile index 在实际 deferred apply 前即更新；异步旧采样可在新 index 下消费（W146 普通合法 ordering）。这不直接证明错缩放，因为实际 sensor config generation/原厂预期归属仍未知。W134正常 stop/reapply 所有权、真实 wake 时间、所有运行模式处理都不能由有限回放外推。

## 8. 接下来应补的普通未知（优先顺序）

1. **纯普通数值配置来源**：axis_scale numerator、denominator、enable、残余 reset 与实际已应用配置 generation 的合法写入者；`history_transform` 普通算术子函数和用户UI名称。先以原厂合法 DPI/XY配置及已知普通模式文档对应，绝不猜寄存器。
2. **普通物理按钮与编码器来源**：映射前普通 debounce/事件的真实选择/休眠恢复稳定性、encoder profile 分支含义、macro是否普通路径（只做常规用户输入，不展开特殊/受保护功能）。目前只定位 normal scan/worker/map。
3. **普通 USB 真实 owner/ready/cancel 合同**：同一连接/已应用配置 generation 的 source/endpoint descriptor life、真正 ready 与 terminal 独立事件及 retry/队深；需要正常数据证据而不是未知字段。原 W151–160 的障碍已并入本图。
4. **实时调度边界和普通多模式**：普通 capture→worker→admission 的同版同轮软件时间轴；active idle/wake 和带宽压力下普通 maintenance/wheel cadence；其他普通 descriptor 及已证合法 mode transition。现有工作只明确 mode4 常态，不能声称所有模式已还原。
5. **无线普通传输边界**：上层 signed XY/wheel offer 到普通 transport outcome 的同轮证据；安全/配对/密钥/加密、受保护内容、未授权资源不在本索引范围，不作推测或绕过。

## 9. 复现

- `python -B verify_mouse.py`：固定原厂和 W134 明文镜像 SHA、20个旧证据 pin，读取80个有限已知普通入口跨度、23条明确静态 direct BL、mode4 普通 callback slot关系；两镜像各10个新增纯 CPU 算术样例。只输出 JSON。
- `python -B index_markdown.py`：从 `functions.json` 输出可读目录。
- `functions.json` 为本轮确定性输出，`FUNCTION-INDEX.md` 为渲染结果。两次运行须完全一致。无新增可刷文件、原始文件修改、设备访问、保护绕过或刷机。
