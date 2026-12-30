# 236 个 V5 入口之外的共享 helper 候选与代表函数反编译

这一页是为了继续补 V5 目录之外的缺失反编译，同时不改变 V5 的“普通函数入口”计数。

从 236 个入口根执行到的直接 `BL/BLX` 目标中，排除 V5 已登记地址、排除已经属于某个入口执行体内部的地址后，本次得到 **268 个一级 helper 候选**（鼠标 205、接收器 63）。它们的地址、调用者、调用点、范围、指令、表和 CFG 闭合状态在 [`evidence/helper-candidates.json`](evidence/helper-candidates.json)，全表在 [`HELPER-CANDIDATES.md`](HELPER-CANDIDATES.md)。

**这不是“268 个新增普通用户功能”的宣称。** 这些 helper 中既有普通队列、内存、调度包装，也可能有驱动、外设、RTOS 或 RF/安全相关服务。它们只由“普通调用者直接调用”被发现，尚不能全部自动纳入 V5 的普通范围；所以不与 236 合并统计。下面只挑出边界清楚、可以人工核对语义的 11 个（含 2 个常量返回 helper）做反编译示例。所有一级 helper 满足：

- 268 / 268 在当前镜像或固定 boot-copy 中有固定字节；
- 268 / 268 在相同递归停止规则下 CFG 闭合；
- 合计 6,999 条指令；
- 鼠标 helper footprint 并集 15,808 B，接收器 4,154 B（各自镜像内并集，不与 V5 的 236 相加成“新覆盖百分比”）。

## 1. 鼠标 helper

### 1.1 `0x0e069b00`：10 项表的位查询 helper

范围 `32 B / 11` 条指令，0 个调用，调用者包括两个按钮 alternate wrapper（`0x0e06a104`/`0x0e06a224`）：

```c
uint32_t mapped_bit_get(unsigned index, unsigned bit) {
    if (index > 9)
        trap();                       // UDF 路径；不是合法调用域
    struct entry *const *table = mapped_entry_table;
    struct entry *e = table[index];
    return (*(u32 *)((u8 *)e + 0x0c) >> bit) & 1;
}
```

实际入参域是 `0..9`，表项在 `+0x0c` 的 32-bit 字段中按位返回。该 helper 说明 V5 中按钮 wrapper 的这些调用不是未知“映射魔法”，而是共享表项位查询；表项内各 bit 的最终用户含义仍未在该函数内命名。

### 1.2 `0x0e087d88`：5 条指令的原子存储循环

范围 `14 B / 5` 条指令，被 16 个普通入口调用（报告/事件发布路径）：

```c
void atomic_store_word(volatile uint32_t *p, uint32_t value) {
    uint32_t status;
    do {
        (void)ldaex(p);
        status = stlex(value, p);
    } while (status != 0);
    // 返回时 r0 仍是传入指针；函数没有 C 语义上的返回状态
}
```

这里应特别注意：它没有把 `ldaex` 的旧值搬回 `r0`，因此不是 `atomic_exchange` 返回旧值。它的返回值寄存器只是调用者传入的指针；调用者不消费返回值。该函数没有内存序以外的调度/回调。

### 1.3 `0x0e0682f0`：wide-divide 算术核心

范围 `668 B / 242` 条指令，无调用、无跳转表，调用者包括 `signed_divide64`/`unsigned_divide64`。完整 CFG 已恢复；它包含 `clz`、`udiv`、`mls`、`rsb`、分段移位和余数修正，形态是编译器风格的 64 位除法核心，而不是设备 I/O。

本次将其列入 helper 目录，但不写逐位算法伪代码以免把未做 ABI 全输入证明的商/余数寄存器对误命名。V5 已有针对两入口的小值 native 回放；该 helper 的完整范围补齐了被调用的算术实现边界。下一步可用纯寄存器模型对随机多字输入比较，但本次没有执行真实硬件或固件。

### 1.4 `0x0e07dc50` 与 `0x0e07e31c`：RTOS work/timeout 公共包装

`0x0e07dc50` 为 `88 B / 34` 条指令，`0x0e07e31c` 为 `72 B / 23` 条指令。两者共同被多个线程创建/初始化路径调用（如 `0x0e06ad60`、`0x0e06c174`）：

```c
// 只表达已恢复的调用顺序，不把 RTOS 具体 work 状态字段硬命名
int work_start_common(work, args...) {
    copy_stack_arguments_to_local_call_frame();
    submit_initial_work_or_timeout(0x0e07dbd0);
    if (timeout_is_immediate_or_special(...)) {
        // 立即分支
        ...
    } else {
        submit_existing_timeout(0x0e07e670);
    }
    return result;
}

int work_cancel_common(work) {
    critical_enter();
    if (work->flags & 4) {
        unlink_work_timeout(0x0e085c28);
        work->flags &= ~4;
        remove_from_ready_or_queue(0x0e07dcfc);
        tail_call(0x0e07e098);        // 统一退出/调度边界
    } else {
        critical_exit();
        return something;
    }
}
```

`0x0e07dc50` 的两个 64-bit timeout 参数与 `-1` 比较、`0x0e07e670` 的 timeout 插入、`0x0e07e31c` 的 bit2 清除/解链和 `0x0e07e098` 统一尾转移均已从完整 CFG 解出。它们补上 V5 中只在调用者处出现的 RTOS helper 边界，但真实 tick、优先级和调度结果仍不是由这些静态函数本身证明的。

## 2. 接收器 helper

### 2.1 `0x0e0be7f0`：endpoint selector 位域 getter

范围 `10 B / 3` 条指令，调用者为 `class_submit` 和 `generic_in_complete`：

```c
unsigned endpoint_selector(struct class_ctx *ctx) {
    return (*(u8 *)((u8 *)ctx + 0x70) >> 5) & 3;
}
```

它无调用、无写内存、无分支，是这次把普通完成路径从“有 class 抽象”推进到具体 endpoint 匹配条件的关键小函数。字段 `+0x70` 的其他 bit 由其他 helper/调用者使用；本次不把它们全部命名。

### 2.2 `0x0e0bc028`：临界区退出与可能的调度尾转移

范围 `36 B / 12` 条指令：

```c
void critical_exit_maybe_schedule(uint32_t restore_basepri) {
    if (restore_basepri == 0 && get_ipsr() == 0) {
        struct scheduler_state *s = scheduler_global;
        if (s->field14 != s->field8)
            tail_call(0x0e0bbc58);     // 让出/调度边界
    }
    msr_basepri(restore_basepri);
    isb();
}
```

`0x0e0bbc58` 是调度器边界，本次没有把它继续展开；函数本体的分支、IPSR 检查、比较和 BASE-PRI 恢复全部闭合。它说明 source FIFO 的临界区退出可能在普通线程上下文触发一次尾调度，但实际调度结果/并发顺序仍需实时执行证据。

### 2.3 `0x0e0c23e6`：临界区包装

范围 `30 B / 9` 条指令，调用 `0x0e0bbc8c`：

```c
void critical_region_call(callback_or_state) {
    uint32_t old = get_basepri();
    set_basepri_max(0x60);
    isb();
    call_0e0bbc8c();
    set_basepri(old);
    isb();
}
```

它被 `0x0e0bbe...`/FIFO append 等路径用于进入临界区，完整恢复确认了 `basepri_max=0x60`、`isb` 和恢复顺序。这是 RTOS 原语的语义参考，不是普通 USB 完成的结果。

### 2.4 `0x0e0bbaec`：通知/发布尾包装

范围 `12 B / 3` 条指令：

```c
void notification_wrapper(void *context) {
    // mov r1, r0; ldr r0, =global_sink; tail to 0x0e0bba98
    tail_call(0x0e0bba98, global_sink, context);
}
```

它把单个参数搬到 `r1`，从常量池加载 `r0=0x23006a50`，再尾转移至 `0x0e0bba98`。这补上了 ordinary_life_queue/consumer 处的通知跳板；通知对象的真实等待者和调度消费仍未由这个三指令包装证明。

### 2.5 简短常量和错误返回 helper

- `0x0e0859ec`：`mvn r0,#0x57; bx lr`，恒返回 `0xffffffa8`（`-88`）。
- `0x0e0c236c`：同样恒返回 `-88`。

两者都是普通入口直接调用的 6 B helper；它们是“当前编译配置下固定拒绝/未支持的返回 stub”这一事实现象，不能据此推断设备一定缺少该功能。把它们列入 helper 目录是为了避免把直接调用目标误认为未知数据或未解码函数。

## 3. 复现与边界

```powershell
python -B discover_helpers.py
python -B verify_all.py
```

所有 helper 的机器结果只有 `evidence/helper-candidates.json` 与 `HELPER-CANDIDATES.md`；它们明确标记为 V5 之外的直接调用 helper，不并入 236 个 V5 普通入口数。要扩大到“全部普通 helper 的功能图”，仍需先对每个候选的调用者、外设访问、RTOS/驱动/无线电归属做范围审查；本次没有为了凑数把硬件/RF/安全 helper 自动宣称成普通用户功能。
