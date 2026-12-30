# Crystal 接收器 CPURAD：新补齐函数的静态反编译

本文只针对固定原厂镜像 `3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3` 的普通功能。伪代码是为了表达已恢复的指令语义；变量名和结构体名是实验性命名，不是原厂符号。每个函数末尾的完整可验证汇编在 [`DISASSEMBLY-RECEIVER.md`](DISASSEMBLY-RECEIVER.md)，机器范围在 [`evidence/recovery.json`](evidence/recovery.json)。

V5 中接收器的 49 个入口只有定位、没有声明跨度。本次 49 个全部形成 CFG 闭合体，并另恢复了 11 个 V5 外部边界中除未跟随目标外的局部静态包装。下文优先展开会影响普通队列、源消息所有权、速率切换和 class 生命周期的函数；其余入口的完整汇编和调用关系已经生成。

## 1. 普通六环的精确布局与基本操作

`0x0e0b2b28`（`ring_init`）、`0x23001bc0`（`ring_push`）、`0x23001c50`（`ring_peek`）、`0x23001c98`（`ring_pop`）和 `0x0e0bcf8a`（`reset_six_rings`）已全部闭合。它们揭示的环形记录布局如下，地址偏移相对单个环的基址：

| 偏移 | 字段 | 原厂写入/读取证据 |
|---:|---|---|
| `+0x00` | full 标志 | init 写 0；push/pop 置位；非零时 push 拒绝 |
| `+0x01` | empty 标志 | init 写 1；push 清 0；pop 按读写索引重算 |
| `+0x02` | 写索引 | 0..capacity-1 |
| `+0x03` | 读索引 | 0..capacity-1 |
| `+0x04` | 容量 | init 写 `0x19`（25） |
| `+0x05` | 入队长度上限检查值 | init 写 `0x19`（25） |
| `+0x0c + 25*i` | 第 i 槽长度字节 | push 写、peek 读 |
| `+0x0e + 25*i` | 第 i 槽数据起始 | push 拷贝、peek 拷贝 |

环总 stride 为 `0x280`，所以六个环覆盖 `6 * 0x280 = 0xf00` 字节。记录头与槽数据之间有 2 字节间隔；代码实际按固定 stride `0x19` 寻址，不能把 `+0x0c` 和 `+0x0e` 合并成 1 字节头。

```c
struct ring {
    u8 full, empty, wr, rd;
    u8 capacity;       // ring_init: 25
    u8 guard5;         // ring_init: 25; push requires len < guard5
    u8 pad[6];
    // Bytes from absolute +0x0c to +0x27f: slot i length lives at
    // +0x0c+25*i and data starts at +0x0e+25*i.
    u8 slot_storage[0x274];
};

void ring_init(unsigned i) {
    struct ring *r = ring_base + i * 0x280;
    *(u32 *)&r->full = 0x00000100; // full=0, empty=1, wr=0, rd=0
    r->capacity = 25;
    r->guard5 = 25;
}

void reset_six_rings(void) {
    for (unsigned i = 0; i < 6; ++i)
        ring_init(i);
}

bool ring_push(unsigned i, const void *src, u8 len) {
    if (src == NULL || len == 0)
        return false;
    struct ring *r = ring_base + i * 0x280;
    critical_enter(0x60);
    if (r->full || len >= r->guard5) {
        critical_exit();
        return false;
    }
    u8 w = r->wr;
    memcpy((u8 *)r + 0x0e + 25 * w, src, len);
    ((u8 *)r)[0x0c + 25 * w] = len;
    w = w + 1;
    if (w >= r->capacity)
        w = 0;
    r->wr = w;
    if (r->rd == w)
        r->full = 1;
    r->empty = 0;
    critical_exit();
    return true;
}

bool ring_peek(unsigned i, void *out) {
    if (out == NULL)
        return false;
    struct ring *r = ring_base + i * 0x280;
    if (r->empty)
        return false;
    u8 rd = r->rd;
    u8 len = ((u8 *)r)[0x0c + 25 * rd];
    ((u8 *)out)[0] = len;                 // movs r4; strb r4,[r0],#2
    memcpy((u8 *)out + 2,
           (u8 *)r + 0x0e + 25 * rd, len);
    return true;
}

bool ring_pop(unsigned i) {
    struct ring *r = ring_base + i * 0x280;
    if (r->empty)
        return false;
    u8 rd = r->rd + 1;
    if (rd >= r->capacity)
        rd = 0;
    r->rd = rd;
    if (r->wr == rd)
        r->empty = 1;
    r->full = 0;
    ((u8 *)r)[0] = 0;                      // 只清 ring +0x00 的 full，不擦 payload
    return true;
}
```

**限定**：上面保留了原厂 guard `len < guard5`、`len != 0` 和固定 25 字节索引步长；没有把普通 8 字节报告之外的任意长度都声称为合法调用。`ring_pop` 只清 ring `+0x00` 的 full 标志，不擦除槽内 payload，这与既有 W 系列关于旧 payload 保留的观察一致。

## 2. 速率辅助函数与速率切换

### 2.1 `0x0e0b2b78`（ordinary service divisor）

完整 TBB 有 8 个入口索引，另外 `>8` 的代码有 `16/32/64` 特判。由实际跳转表和返回块可得：

```c
unsigned ordinary_rate_divisor(u8 code) {
    switch (code) {
    case 1:  return 8;
    case 2:  return 16;
    case 3:  return 0;
    case 4:  return 32;
    case 5:
    case 6:
    case 7:  return 0;
    case 8:  return 64;
    case 16: return 8;
    case 32: return 4;
    case 64: return 2;
    default: return 0;   // 包含 128 和未列出的字面值
    }
}
```

这里 `code=16/32/64/128` 与 V5 已有的 native 结果一致：service divisor 为 `8/4/2/0`，而该 helper 不负责写配置 divider。`0x23001cd4`（`rate_mode_existing`）调用 `0x23003998` 取得该结果后只返回 `divisor != 0`，因此它区分的是“走替代低速环”还是“走普通 8K ring2”。

### 2.2 `0x230029ac`（normal rate apply）

这次从 V5 的“无跨度”补到了 `0x230029ac`–`0x23002b8c`，共 `480 B / 190` 条指令，并恢复一个 8 项 TBB。控制流按 code 分支如下：

| 输入 code | 表/分支目标 | 结构结论 |
|---:|---|---|
| `1` | `0x23002ab8` | 与 code 16 共用周期/分频配置块 |
| `2` | `0x23002a74` | 独立配置块 |
| `3` | 返回 | 无配置写入 |
| `4` | `0x23002a2c` | 独立配置块 |
| `5..7` | 返回 | 无配置写入 |
| `8` | `0x230029e0` | 独立配置块 |
| `16` | `0x23002ab8` | 与 code 1 共用 |
| `32` | `0x23002afa` | 独立配置块 |
| `64` | `0x23002b18` | 独立配置块 |
| `128` | `0x23002b56` | 独立配置块 |
| 其它 | 返回 | 无配置写入 |

这不是“所有 code 都会修改状态”。`3/5/6/7` 直接返回；表外值也在公共出口返回。V5 的 native 已验证 `1/16/32/64/128` 的最终 `(配置 divider, service divisor, 周期二元组)`；本次静态恢复补充了所有 case 边界和小枚举 `1/2/4/8` 的实际去向，但没有把未做 native 回放的 `2/4/8` 结果伪装成已实测。代码还在每个配置块中以 `udiv` 和整数运算产生派生周期值，完整指令顺序见汇编入口 `0x230029ac`。

## 3. 替代低速环、适配器和普通 worker

### 3.1 `0x23001ce2`（alternate_push）

已从无跨度恢复为 `122 B / 41` 条指令。它使用一个 16 项、每项 8 字节的替代环，和一个独立的 16-bit discard 计数。核心伪代码：

```c
void alternate_push(const void *eight_bytes) {
    critical_enter(0x60);
    if (alt_count >= 16) {          // count=16 时，cf 比较采用 f 加一
        alt_discard++;
        alt_wr = (alt_wr + 1) & 15; // 淘汰最旧已写槽
        alt_count--;
    }
    memcpy(alt_ring + 8 * alt_wr, eight_bytes, 8);
    alt_wr = (alt_wr + 1) & 15;
    alt_count++;
    critical_exit();
}
```

### 3.2 `0x23001d5c`（alternate_service）

已从无跨度恢复为 `320 B / 101` 条指令。`0x23003998` 取得 service divisor，`0x230039a0` 是普通 8B 提交边界，`0x23003940` 是后续调度/释放边界。恢复出的结构如下：

```c
void alternate_service(void) {
    unsigned divisor = ordinary_rate_divisor_via_veneer();
    if (divisor == 0) {                    // 8K 或非法 code
        if (alt_count != 0) clear_alt_ring_count_and_indices();
        return;
    }
    if (alt_tick < divisor) { alt_tick++; return; }

    alt_tick = 0;
    if (alt_count == 0 || normal_busy != 0)
        return;

    // 取 alt_rd 指向的 8B，设置 direct 完成标志，提交到普通类
    copy_alt_head_and_set_direct_ownership();
    if (normal_8b_submit(...) == 0) {
        alt_rd = (alt_rd + 1) & 15;
        alt_count--;
        alt_accept_count++;
    } else {
        clear_busy_and_direct_flag();
        alt_reject_count++;
    }
    // 保留未接受的头，失败不弹出 alt_rd
}
```

这说明替代环和 ring2 是两套独立队列：`divisor == 0` 时清替代环计数，但不会重试 ring2；成功路径只推进替代环的读索引。完整寄存器级实现还包含临界区和 tick 初始化细节，见汇编 `0x23001d5c`。

### 3.3 `0x230018bc`（adapter）

已从无跨度恢复为 `256 B / 90` 条指令，包含一个 6 项 TBB。输入类型 `2..7`，其中：

- 类型 `2` 在普通 8K 条件下进入 `0x23001958` 的直通/短段路径；
- 类型 `3/4/6/7` 通过 `0x2300199a` 的 8 字节分片路径，或 `0x230018e2` 的 12 字节分片路径，写入 ring4；
- 类型 `5` 走另一条 8 字节分片路径；
- 任何分片入队失败，adapter 直接返回 `0`，已接受的前序分片不回滚；成功完成至少一次入队后，调用 `0x23003980` 的普通通知并返回 `1`。

类型表的精确 6 个 case target 在 [`evidence/tables.json`](evidence/tables.json) 的 `0x230018d8` 项。恢复出的存在性结论比 V5 的重要：adapter 不是单一 memcpy，而是一个按事件类型分片、带 8/12 字节布局和 ring4 聚合的转发器。

### 3.4 `0x230019bc`（普通 worker）及内嵌的 `0x23001a0c`

worker 原来只有“语义已定位、无跨度”地址；本次恢复为 `0x230019bc`–`0x23001bc0`，`516 B / 184` 条指令，并带一个 5 项 TBB。入口先阻塞在源 FIFO 的 `0x23003960`（veneer 到 `0x0e0bb67c`）。收到消息后读取 `msg[4]` 长度与 `msg[5]` 类型（`2..6`）：

```c
void ordinary_worker(void) {
    for (;;) {
        struct msg *m = source_fifo_get_blocking();
        if (m != NULL) {
            u8 len = m->bytes[4];
            u8 type = m->bytes[5];
            switch (type) {
            case 2:
                if (rate_mode() != 0)
                    alternate_push(m->bytes + 6);
                else {
                    adapter(2, m->bytes + 6, len);
                    notify_after_8k_admission();
                }
                break;
            case 3:
                adapter(3, m->bytes + 6, len);
                break;
            case 4:
                adapter(4, m->bytes + 6, len);
                // 额外的 3/6/7 状态到普通通知/调度边界的分支
                break;
            case 5:
                // 只释放已消费消息，不调用 adapter
                break;
            case 6:
                adapter(6, m->bytes + 6, len);
                break;
            }
            release_source_message(m);       // 0x23003970 -> 0x0e0c27ea
        }

        // 服务 ring2，再服务 ring4；失败/空时回绕到 FIFO 等待
        service_ring2_then_ring4();
    }
}
```

`0x23001a0c` 是 worker 地址区间内的另一条已登记入口。本次恢复确认它不是独立新栈帧：它直接使用 worker 已建立的 `r6/r7/r8` 状态；其完整 `436 B` 体是 worker 的 ring2/ring4 服务段。这也是本实验中唯一有“外层入口实际执行另一登记入口起始地址”的接收器例子。

`0x23001a0c` 的服务过程包含：

- 先读 ring2 头并检查普通 busy 标志；
- 复制普通 8B 报告到 staging buffer，调用 `0x23001e9c`（`submit`）提交；
- 提交失败时走普通 busy/driver 状态处理；成功时清理状态；
- 随后读 ring4 头，按事件的 `msg[6]`/标志分派到 `0x23001b0a`、`0x23001b3c` 或普通完成路径；
- 无论是否有工作，最终回到 worker 的 FIFO 等待入口 `0x230019c8`。

### 3.5 `submit`、`complete_ring` 与 `alternate_service` 的边界

`0x23001e9c`（`submit`）恢复为 `104 B / 41` 条指令：先原子检查并置忙标志，取 8B 载荷调用普通 HID 提交边界 `0x230039a0`；成功清忙并增加接受计数，失败清忙并增加拒绝计数。`0x23001838`（`complete_ring`）恢复为 `132 B / 46` 条指令：根据 direct-completion 标志决定是否调用 ring2 的 pop，再重新提交下一个环头。`0x23001ce2` 的 push 与 `0x23001d5c` 的 service 不共用 ring2 的 busy/head 状态，和 V5 的 native 观察一致。

## 4. 源 FIFO、包装节点和分配器所有权

这组函数全部从“已定位无跨度”补齐；其中 `0x23003960`、`0x23003970` 是 SRAM 内的 8 字节 veneer，而不是空桩：

```asm
23003960: ldr.w pc, [pc, #0]    ; literal at 23003964 = 0x0e0bb67d
23003970: ldr.w pc, [pc, #0]    ; literal at 23003974 = 0x0e0c27eb
```

前面的 `0x23003964/0x23003974` 位于同一 boot-copy 范围，故其真实目标分别是 `0x0e0bb67c`（普通 FIFO get）和 `0x0e0c27ea`（普通 source release shim）。V5 将它们记作“普通 veneer”而没有声明跨度；本次补上了 8 B 的静态范围和目标的直接证据。

### 4.1 FIFO 布局与函数

`0x0e0c2144`（init）的两条 `strd` 写：

```c
struct source_fifo {
    node *head;          // q+0
    node *tail;          // q+4
    wait_list waits;     // q+8; init sets both q+8 and q+12 to q+8
};

void source_fifo_init(struct source_fifo *q) {
    q->head = q->tail = NULL;
    q->waits.next = q->waits.prev = &q->waits;
}
```

`0x0e0c2154` 是包装模式 append 的薄包装：在栈上传入 `wrapper_requested=1`，调用 `0x0e0c205c`。核心 `0x0e0c205c` 已恢复全部临界区、等待者分支和低两位 tag 处理；其正常追加路径等价于：

```c
int source_fifo_append(q, item, wrapper_requested) {
    critical_enter(0x60);
    if (q has a compatible waiter) {
        // direct handoff; scheduler/completion boundary is separate
    }
    if (wrapper_requested) {
        node *w = alloc(8);
        if (!w) { critical_exit(); return -12; }
        w->tag = 1;
        w->item = item;
        item = w;
    }
    link item at tail using the low tag bits;
    if (q was empty) q->head = item;
    q->tail = item;
    critical_exit();
    return 0;
}
```

`0x0e0c212c`（unwrap）恢复为：若 `p == NULL` 返回 `NULL`；若 `p->tag & 3 == 0` 直接返回 `p`；若为包装节点且 `free_wrapper != 0`，释放 `p` 后返回 `p->item`。`0x0e0c27ba`（allocation shim）和 `0x0e0c27ea`（release shim）分别是：

```c
void *source_alloc(pool, flags, payload_size, alloc_fn) {
    if (payload_size + 4 < payload_size) return NULL;
    raw = critical_call(alloc_fn, pool, flags | 4, payload_size + 4);
    if (!raw) return NULL;
    raw->owner_pool = pool;
    return raw + 1;
}

void source_release(void *p) {
    if (!p) return;
    void *raw = (u8 *)p - 4;
    pool = raw->owner_pool;
    lower_release(pool, raw);   // 0x0e0c1f18 boundary
}
```

这补上了 V5 只以 native 观察描述的包装节点生命周期：包装节点在 pop 时由 unwrap 释放，payload 单独由 worker 的 release shim 释放。**仍未证明**底层 allocator 的容量、复用 epoch、并发取消语义；本次只证明了普通软件层实际执行的 tag、size 加 4、owner-pool 存储和顺序。

## 5. USB class 生命周期：已恢复的普通小函数

### 5.1 `0x0e0bf7a6`（register_native）

从无跨度恢复为 `72 B / 30` 条指令。检查顺序可整理为：

```c
int register_native(dev, class_ctx, len, callbacks) {
    ctx = dev->ctx;
    hw = ctx->hw;
    if (is_active(ctx)) return -120;        // 0xffffff88
    if (!callbacks || !callbacks->cb_complete) return -22;
    if (hw->field20 && !callbacks->cb_sof) return -22;
    if (hw->field6  && !callbacks->cb_resume) return -22;
    ctx->callbacks = callbacks;
    ctx->descriptor_lengths = len;
    hw->field10 = len & 0xff;
    hw->field11 = (len >> 8) & 0xff;
    return 0;
}
```

字段名仅按偏移和访问顺序描述，`fieldN` 是未知语义字段。重要的是：该函数要求非零的 `callbacks->cb_complete`，并根据硬件/上下文标志拒绝缺少 SOF 或 resume 回调的注册；它不初始化 descriptor 或 endpoint。

### 5.2 `0x0e0bf740`（class_disable）与 `0x0e0bf762`（class_enable）

`class_disable` 清 active 位并调用已注册的普通 readiness 回调，传入 `r1=0`。`class_enable` 置 active 位、写 `ctx+0x35=1`、以 `r1=1` 调用同一回调，然后在 `ctx` 的字段满足时尾跳到 `0x0e0bba0c` 的调度/通知边界。两者的关键差别是 **disable 不清既有 ring、FIFO 或 busy 状态**；enable 也不清。这个结论在 V5 native 回放中已存在，本次则由完整函数体确认其实现没有隐藏的队列清理调用。

### 5.3 `0x0e0bf842`（class_submit）、`0x0e0bf6aa`（generic_in_complete）

`class_submit` 的完整体展示了普通提交的同意顺序：

```c
int class_submit(dev, payload, len) {
    if (!(class_ctx->flags & ACTIVE)) return -13;   // 0xfffffff3
    ep = selected_endpoint(dev);
    desc = allocate_descriptor(ep, payload, len);    // 0x0e0be668
    if (!desc) return -12;                          // 0xfffffff4
    int status = driver_enqueue(ep, desc);            // 0x0e0bf584
    if (status != 0) {
        descriptor_reject_free(desc);                // 0x0e0b5e40
        return status;
    }
    if (driver_ctx->field18 != 0) return 0;          // 0x0e0bf584 result was 0
    notify_enqueue_or_schedule(...);                 // 0x0e0bba0c
    return 0;
}
```

`generic_in_complete` 的完整控制流中，有两个按 descriptor 的 endpoint 值匹配的分支：

- 第一分支把原 driver completion status 作为参数检查，只有 `status == 0` 才调用对应的完成回调；
- 第二分支在匹配另一个 endpoint 时**不检查 status**，直接调用普通 class 完成回调（`+0x18`，再经 `0x0e0c2940` 到 `0x0e0bd040`）；
- 随后无条件进入 descriptor 最终释放边界 `0x0e0bf5b4`。

因此 V5 的关键限制不是 native fixture 的偶然现象，而是 class 层自身的分支结构：应用完成回调不携带独立的传输结果或报告身份，不能从负 completion status 推出“未发送，可重试”。本次恢复没有改变这个结论，也没有为普通报告添加伪造的 retry/identity 契约。

## 6. 其他已补齐但仍保持边界含义的入口

V5 的 11 个接收器 external boundary 中，静态可读的包装体已经完整解出；它们不改写进入调度器、allocator 或驱动内部的物理/并发边界：

| 入口 | 恢复范围 | 静态结构 |
|---|---:|---|
| `0x0e0b5e40` descriptor_reject_free | 56 B | 释放 descriptor 前后的普通拒绝路径 |
| `0x0e0bb370` followup_post_boundary | 180 B | 对等待者/队列节点的追加与通知 |
| `0x0e0bbaf8` generic post boundary | 92 B | 通用软件 post 包装 |
| `0x0e0bbf00` generic scheduler wait boundary | 68 B | 等待队列前的准备，目标调度行为不在本层 |
| `0x0e0bdaf0` mixed_dispatch_boundary | 50 B | 普通 mixed class 分发前缀 |
| `0x0e0be668` descriptor_allocate | 38 B | 普通 descriptor 分配包装 |
| `0x0e0be918` / `0x0e0be974` | 92 B / 60 B | stack enable/disable 包装 |
| `0x0e0bf584` driver_enqueue | 48 B | 驱动 enqueue 包装 |
| `0x0e0bf5b4` complete_free | 6 B | 普通完成释放尾跳 |
| `0x0e0c1f18` generic lower release boundary | 56 B | allocator 下层释放入口 |

## 7. 复现和未决问题

- 运行 `python -B recover.py` 重新生成所有范围、表、索引和汇编；输出是可比较的确定性 JSON/Markdown。
- 每个地址的 V5 selected span、恢复 span、是否包含 V5 span、新发现表和共享代码关系在 [`evidence/recovery.json`](evidence/recovery.json)。
- 本次为纯静态阅读，没有设备 I/O、没有执行固件、没有生成可刷固件。V5 `gaps.json` 中的真实完成身份、物理速率/相位、真实 USB/RF 交付和 allocator 复用仍不能由静态反编译单独关闭。
