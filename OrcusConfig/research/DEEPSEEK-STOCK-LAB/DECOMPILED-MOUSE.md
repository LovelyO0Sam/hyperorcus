# ORCUS 鼠标 CPURAD：新补齐函数的静态反编译

固定原厂镜像为 `a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed`。地址和字段名仍是实验性索引，不是原厂符号。本文优先记录 V5 之后从“无跨度/只有前缀”补全的部分；所有 176 个鼠标入口的完整汇编见 [`DISASSEMBLY-MOUSE.md`](DISASSEMBLY-MOUSE.md)。

## 1. `0x0e06b18c`：wheel worker 的完整 20 路调度体

V5 只有 `0x0e06b18c`–`0x0e06b1be`（`50 B`）的普通前缀，该前缀在 `0x0e06b1ba` 的 `ldr.w pc,[r2,r3,lsl #2]` 处进入未恢复的间接跳转表。本次恢复为：

- 范围 `0x0e06b18c`–`0x0e06bd88`，`3068 B`；
- `1083` 条 Thumb 指令，`4` 个跳转表；
- 入口主表 `0x0e06b1ba`，`20` 个 case，表在 `0x0e06b1c0`；
- 3 个嵌套子表：`0x0e06b272`（7 项，pointer table）、`0x0e06b5b4`（4 项 TBB）、`0x0e06b83e`（4 项 TBH）。

这说明 V5 的 `wheel_worker` 名称只是该 worker 已证前缀的历史别名；完整函数实际是一个由消息 `[1]` 路由的普通事件/配置 worker。主循环的已恢复结构为：

```c
void ordinary_event_worker_0e06b18c(void) {
    msgq_init_state();
    for (;;) {
        struct event *ev = msgq_get_blocking(-1);            // 0x0e07d494
        if (ordinary_transport_selector() == 1) {            // 0x0e06ffc8
            if (wireless_or_peer_probe() == 7)               // 0x0e088848, boundary
                continue;
        }
        u8 tag = ev->byte[1] - 1;
        if (tag > 19)
            continue;
        dispatch_main_table(tag);   // 0x0e06b1c0, 20 entries
    }
}
```

主表的 case 入口和目标地址全部在 [`evidence/tables.json`](evidence/tables.json)：

| tag | case 入口 | 已恢复结构 |
|---:|---|---|
| 0 | `0x0e06b21a` | 已证普通滚轮增量：按子事件 `0x10/0x11` 对 8-bit pending 加减 1，并原子置 wheel flag |
| 1 | `0x0e06bcee` | 12 字节表记录更新，末段调用 `0x0e07e960` |
| 2 | `0x0e06b196` | 直接回到消息等待循环 |
| 3 | `0x0e06b4c8` | 位图/掩码状态的普通更新 |
| 4 | `0x0e06bbf2` | 传输相关分包和普通 source/radio 边界 |
| 5 | `0x0e06bc82` | 另一条传输相关分包路径 |
| 6 | `0x0e06b266` | 进入 7 项子表 `0x0e06b272` |
| 7 / 14 | `0x0e06b314` | 共享 transport 分支，其后进入 4 项子表或配置路径 |
| 8..11 / 18 | `0x0e06b196` | 直接回到等待循环 |
| 12 | `0x0e06b5a8` | 4 项 TBB `0x0e06b5b4` |
| 13 | `0x0e06b832` | 4 项 TBH `0x0e06b83e` |
| 15 | `0x0e06bae4` | 调用 `0x0e06f084`，成功后组装事件 |
| 16 / 17 | `0x0e06bb36` / `0x0e06bbb2` | 组装并提交不同普通事件 |
| 19 | `0x0e06b6e8` | 读取活动 profile/记录并走配置路径 |

这里保留了 V5 已证的关键细节：case 0 的普通映射增量没有饱和，`pending` 是 8-bit 加减；`tag` 是主表索引，不是原厂符号。**未命名部分**（例如 tag 1/6/12/13/19 的业务含义）不再用 V5 的 `wheel_worker` 名称强行覆盖；它们现在有完整基本块、调用目标和表目标，可以继续按 `DISASSEMBLY-MOUSE.md` 中 `0x0e06b18c` 段逐块分析。

## 2. 两个配置 dispatcher：`0x0e070c70` 与 `0x0e071fe8`

两者在 V5 中均无跨度，本次均闭合：

| 入口 | 恢复范围 | 指令 | 跳转表 |
|---|---:|---:|---|
| `0x0e070c70` Group-1 | `3512 B` | `1265` | 2 个 TBH：`0x0e070c80`（27 项）和 `0x0e070cbe`（30 项） |
| `0x0e071fe8` Group-0 | `1204 B` | `384` | 2 个 TBH：`0x0e071ff6`（30 项）和 `0x0e07203a`（30 项） |

`Group-1` 的体量说明它不只是小的普通命令分发包装，而是一个带两层命令路由的大 handler；`Group-0` 也包含两个 30 项第二级路由。表基址、`cmp` bound、每个 case target 和完整汇编均已保存。V5 的 `Group-1` 别名不能替代具体命令语义：完整的 57 个/60 个表 case target 现在可见，但本次没有把每个配置字段写入伪代码，避免把未做 native 契约验证的字段命名成用户实际功能。

`0x0e071fe8` 在有限扫描时曾被当成“到下一入口即停”的函数，但它的 TBH target 和共享 handler 跨过多个中间登记地址；本次采用 region-wide recovery，并按显式规则把进入另行登记入口或 epilogue 后的尾转移记为边界。因此它的 `1204 B` 是 CFG 闭合体，而不是简单线性扫描到 `0x0e0721a0` 前缀。

## 3. `0x0e07f190` / `0x0e07f212`：motion context、queue 和 thread 启动的重叠入口

V5 将 `motion_context_init` 只记录为前缀 `0x0e07f190`–`0x0e07f1a8`，同时另列 `motion_queue_init` 和 `motion_thread_create`。本次确认三者是同一段代码中的重叠入口：

- `0x0e07f190` 的 CFG 闭合范围到 `0x0e07f2a4`，并包含登记入口 `0x0e07f212` 和 `0x0e07f244` 的起始指令；
- `0x0e07f212` 从父函数中间进入，恢复范围 `0x0e07f212`–`0x0e07f2a4`，并以 `0x0e07f2a4` 的尾转移到 `0x0e07f198`；
- 父函数 `0x0e07f190` 到 `0x0e07f2a4`，共 `384 B / 106` 条指令；子入口 `0x0e07f212` 为 `254 B / 55` 条指令。

恢复出的父函数骨架：

```c
int motion_context_init(ctx) {
    if (!ctx) return 0;
    critical_enter();
    copy_selected_context_fields_to_globals(ctx); // 多个可选字段
    critical_exit();
    call_optional_field_callback(ctx);
    init_two_msgq_objects();                     // 0x0e0855fc 两次
    init_queue_and_timer_state();                // 0x0e07f212 起的代码
    init_thread_entry();                         // 0x0e07f244 起的代码
    if (post_setup_probe() == 0)
        return 0;
    set_normal_state_marker();
    return 1;
}
```

这里的关键不是把子入口误算成三个完全独立函数：它们共享父函数的寄存器保存区和后半段指令。`evidence/recovery.json` 中 `visits_other_catalogue_entries` 明确记录了这个关系；总覆盖字节的 union 也按镜像内去重，避免把一个共享块重复计入。

## 4. 原无跨度 USB/输入节点

### 4.1 `0x0e082086`（usbd_register_class）

恢复为 `144 B / 53` 条指令。静态骨架：

```c
int usbd_register_class(dev, desc, len, callbacks) {
    cfg = find_interface_config(dev, desc, len);      // 0x0e077534
    if (!cfg) return -19;                             // 0xffffffed
    class_lock(dev);
    if (dev->flags70 & 1) { unlock; return -16; }      // 0xfffffff0
    ctx = cfg->ctx4;
    if (class_busy(ctx)) { unlock; return -16; }
    if (ctx->owner && ctx->owner != dev) { unlock; return -16; }
    node = add_normal_class_node(dev, desc, len, callbacks); // 0x0e081d82
    if (!node) { unlock; return -61; }                 // 0xffffffc3
    append_node_to_ctx_list(node);
    set_config_active_bit(ctx);
    unlock;
    return 0;
}
```

它补上了 V5 只能以“attach class to configured software list”描述注册路径的实际检查顺序、已 active 返回值和失败解锁边界。这里的 `flags70`、`ctx4` 等仍是偏移名，不改写为已知结构体字段。

### 4.2 `0x0e08271e`（hid_dev_register）

恢复为 `12 B / 6` 条指令，结构明确：

```c
void hid_dev_register(handle) {
    interface = *(void **)((u8 *)handle + 8);
    fn = *(void **)((u8 *)interface + 8);
    tail_call(fn);    // pop {r4}; bx ip
}
```

它是接口对象第二层函数的尾转发器，不拥有独立堆分配、锁或返回状态。`0x0e082a30`（endpoint 注册）和 `0x0e082c8a`（软件 UDC enable）分别恢复为 `82 B / 31` 条和 `82 B / 33` 条；两者的共同模式是先调用接口 vtable 的 lock/start 或状态检查，成功或失败都通过 vtable unlock 边界返回。

### 4.3 `0x0e0832aa`（Initialize software controller state）

恢复为 `550 B / 184` 条指令。它不是在 V5 中的“未知小包装”，而是初始化软件 controller/endpoint/queue 状态的大函数。完整 CFG 包含：

- 对 ep0/EP 队列对象调用 `0x0e0856b0`、`0x0e085e32`、`0x0e083020`、`0x0e085e42` 等初始化/清空 helper；
- 清除并向对象字段写入固定状态位，设置 endpoint 方向和地址/类型字段；
- 遍历软件 descriptor 列表，逐个调用 `0x0e082872`，失败时提前返回；
- 末尾调用一次 vtable 上的普通状态回调。

这份 184 条指令的完整恢复将 V5 的“初始化状态”升级为有明确初始化顺序、循环边界、失败出口和调用点的完整基本块；字段级语义仍需与 USB controller 对象布局联合确认，本文不把偏移名硬解释成寄存器值。

## 5. `report_build`、`usbd_thread` 和其他前缀扩展

### 5.1 `0x23002a18` report_build

V5 只记录到 `0x23002a30`，本次为 `0x23002a18`–`0x23002c5c`，`580 B / 197` 条指令，并恢复 9 项 TBH `0x23002a2a`（输入类型减去 2 后索引）。其主结构是：

```c
int report_build(u32 report_type, const u8 *src, u32 len) {
    if (report_type - 2 > 8) {
        // 走另一组默认/错误返回路径，不访问越界表
    }
    switch (report_type - 2) {
    case 6: // 0x23002a40: 12B record fragmentation/copy loop
        ...
    default: // 0x23002ab6、0x23002af4、0x23002c16 等
        ...
    }
}
```

9 个 case target 和完整指令序列在机器目录中。V5 的普通报告构建结论（8B 报告、环记录和完成所有权边界）保持不变；本次额外证明它是一个按报告类型分支、内部含 12 字节分片/裁剪循环的完整函数，而不是只有入口处的几项检查。

### 5.2 `0x0e0772dc` usbd_thread

V5 只有角色等级 `role only` 的局部段。本次恢复为 `404 B / 135` 条指令，入口主表 `0x0e077328` 是 8 项 `ldr.w pc` pointer table。`0x0e07835c`（software SOF origin）也从 `0x0e078390` 前缀扩到 `1824 B / 625` 条指令；其完整范围包含另一条 8 项 pointer table 和多个普通事件分支。边界仍保留：这些恢复只还原软件事件分发，不能替代物理 USB SOF、类广播或驱动的真实时序。

### 5.3 其它显著扩展

| 入口 | V5 | 本次完整闭合 | 说明 |
|---|---:|---:|---|
| `0x0e06b18c` wheel_worker | 50 B 前缀 | `3068 B / 1083` 指令 | 20 路主表和 3 个子表 |
| `0x0e07835c` SOF origin | 52 B 前缀 | `1824 B / 625` 指令 | 8 项 pointer table |
| `0x0e06ad60` button start init | 54 B 前缀 | `596 B / 182` 指令 | 初始化序列含多个 boundary |
| `0x0e06d298` resume worker | 8 B 边界 | `528 B / 167` 指令 | 与 `0x0e071fe8`/v5 入口边界交织 |
| `0x0e07f190` motion context | 24 B 前缀 | `384 B / 106` 指令 | 含两个内嵌登记入口 |
| `0x23002cbc` USB consumer | 58 B 前缀 | `96 B / 34` 指令 | 8 项 TBB |

V5 的 `radio_dispatch_boundary` 仍是边界：本次只恢复了它自身的 8 字节 `ldr.w pc` veneer，不跟随它进入 RF 内部；`0x0e06e034` 等辅助完成边界也同样只恢复局部包装，不越过入口所标记的硬件/服务合同。

## 6. 复现和未决问题

- `python -B recover.py` 重新生成所有 236 个入口的恢复范围、表、索引和汇编。
- V5 的 56 个无跨度入口中，鼠标 7 个均已有精确 CFG 范围；其余为接收器 49 个。
- 与 V5 相同的物理限制仍成立：本次没有执行硬件、没有设备 I/O、没有生成固件；不能从完整的静态 CFG 推出真实 USB/RF 交付、真实 sensor 曝光或物理延迟。
