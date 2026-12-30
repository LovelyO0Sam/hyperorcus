# DEEPSEEK-STOCK-LAB：在 V5 的 236 个入口上补齐静态反编译

> **范围更正（重要）**：本报告是第一阶段“V5 的 236 个普通入口 + 268 个直接 helper”的研究，**不是整个固件的反编译**。后续全可读镜像的 Ghidra 全量函数发现与逐函数 C 输出见 [`whole-firmware/WHOLE-FIRMWARE-REPORT.md`](whole-firmware/WHOLE-FIRMWARE-REPORT.md)：3 个可读镜像、3,231 个函数、111,295 条指令；鼠标 CPUAPP 由于缺少独立可读 stock 输入仍未覆盖。

日期：2026-12-28。输入是 `OrcusConfig/bin/source/firmware/ORCUS` 的两份 0.0.1.9 原厂可读 CPURAD Intel HEX。实验室不修改原镜像、不修改 V5 或任何旧研究目录，不访问设备，不生成可刷固件。

## 1. 结论摘要

V5 的 236 个条目不是 236 个完整函数：其中 56 个只有定位、没有声明跨度，155 个只是有限前缀/块，21 个是外部边界，只有 4 个被 V5 标成平凡完整函数。本次从这 236 个原入口根出发，做了静态、离线的 Thumb/Thumb-2 递归下降恢复：

| 项目 | V5 快照 | 本次 `DEEPSEEK-STOCK-LAB` |
|---|---:|---:|
| 普通入口或边界 | 236 | 236（未增删 V5 条目） |
| 有固定镜像字节可解析 | V5 口径另计 | **236/236** |
| 有可审计的恢复跨度 | 180（另 56 个无跨度） | **236/236** |
| 控制流闭合的可达体 | 4 个平凡函数 | **236 个入口根** |
| 相对 V5 新增/扩展范围 | — | **184 个**：56 个新增跨度 + 107 个前缀扩展 + 21 个边界静态扩展 |
| 与 V5 原跨度等价 | — | 52 个（48 个 bounded + 4 个平凡） |
| 恢复的跳转表 | V5 未逐表登记 | **21 个**：12 TBB、6 TBH、3 pointer table |
| 恢复指令 | 仅已声明片段 | **12,693 条 / 33,072 B 指令字节** |
| 鼠标恢复 footprint 并集 | V5 声明 13,102 B | **30,274 B**（`175,770 B` 定义字节的 17.224% 参考值） |
| 接收器恢复 footprint 并集 | V5 未声明（0） | **5,706 B**（`93,564 B` 定义字节的 6.098% 参考值） |
| 两镜像恢复 footprint 相加 | — | **35,980 B**（两镜像地址空间独立，不能跨镜像合并） |
| V5 之外的一级直接调用 helper（另册） | — | **268 个**（鼠标 205、接收器 63）；全部 CFG 闭合，6,999 条指令；未并入 236 普通入口计数 |

**这不是整个固件的反编译完成率。** 百分比分母是 HEX 的定义字节（含数据、表、对齐），不是已知函数总字节；恢复 footprint 还包含 PC 相对字面量和跳转表数据。V5 自身也明确保留“全固件函数总数未知、完整反编译百分比未知”。本次比较只表示相对于 V5 已声明的普通入口证据，更多入口体第一次具有闭合、可检查的控制流范围。

`python -B verify_all.py` 会同时校验上述口径、V5 哈希、所有新生成 JSON/Markdown 的稳定性及边界不变量。

## 2. 输入与边界

### 2.1 固定的原厂镜像

| 角色 | 文件 | SHA-256 | 定义字节 |
|---|---|---|---:|
| 鼠标 CPURAD | `DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex` | `a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed` | 175,770 |
| 接收器 CPURAD | `DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex` | `3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3` | 93,564 |

另读取了 V5 的 `master.json`，固定 SHA-256 为 `e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0`。本次不读取接收器 CPUAPP，不把历史 R38 或 W134 镜像冒充原厂 0.0.1.9 stock；V5 的 R38 镜像未找到问题仍在。

### 2.2 复制到 SRAM 的可读代码

- 鼠标只使用 V5 已列的两段 boot-copy：`0x0e08a570 -> 0x23001c58`（`0x4d88 B`）和 `0x0e08f2f8 -> 0x230069e0`（`0x2b98 B`）。
- 接收器沿用既有研究固定的两段 boot-copy：`0x0e0c3abc -> 0x230017a0`（`0x2240 B`）和 `0x0e0c5cfc -> 0x230039e0`（`0x2080 B`）。

接收器地址 `0x23003960` 和 `0x23003970` 曾只被 V5 记为“普通 veneer”，没有跨度。本次在第一个复制范围中找到它们：分别是 4 字节 `ldr.w pc,[pc,#0]` 加一个 32-bit Thumb 字面量，目标为 `0x0e0bb67c`（普通 FIFO get）和 `0x0e0c27ea`（普通源释放 shim），各 8 B。`0x23003960`/`0x23003970` 的副本源地址是 `0x0e0c5c7c`/`0x0e0c5c8c`。

## 3. 方法与判定规则

核心实现见 [`stocklab.py`](stocklab.py)，生成器见 [`recover.py`](recover.py)。

1. 严格解析 Intel HEX 的记录、地址扩展、校验和、EOF、重叠和定义字节；绝对不把未定义填充当作代码。
2. 只接受固定 SHA-256 的两个镜像和固定 V5 `master.json`。
3. Thumb/Thumb-2 使用 Capstone 的 `ARM + THUMB + MCLASS + little-endian` 模式；MCLASS 是恢复 `mrs/mrs basepri` 等普通 Armv8-M 指令所必需，缺少它会把它们误报为解码失败。
4. 从每个入口根递归遍历：`BL/BLX` 是调用并继续 fallthrough；直接跳转/条件跳转/`CBZ/CBNZ` 按目标继续；`BX LR`、`POP {...,PC}` 等是返回；`POP {...,LR}; B target` 等 epilogue 尾转移记为出口；`TBB/TBH` 和 `ldr.w pc,[base,index,lsl #2]` 由前置 `cmp/bhi` 和表基址恢复全部 case；`ldr.w pc` veneer 读取字面量并解析目标。
5. 通常以相邻 V5 入口作为扫描上限，避免把普通尾调用误吸收到 caller。仅当某个入口无法在相邻入口边界内闭合时，才在所属镜像/复制区间内做扩展搜索；扩展时对“分支到另一登记入口”或 epilogue 尾转移停止，不静默吞并 callee。
6. `footprint_end` 只包含已恢复可达指令和实际被引用的 PC 字面量/跳转表字节；`search_limit` 是算法扫描上限，`limit` 字段不等同于函数长度。
7. 数据表和字面量也纳入跨度，但没有为未访问的不可达代码、填充或未知全局数据编造指令。`cfg_closed_body` 只表示**这套明确停止规则下的入口可达控制流闭合**，不等于编译器符号边界证明，更不等于每一字段的业务名都已确定。

### 3.1 为什么保留“4 个扩展搜索入口”

`0x0e071fe8`、`0x0e07f190`、`0x0e07f212`（鼠标）和 `0x230019bc`（接收器）不能只在下一个 V5 入口处截断。其中：

- `0x0e07f190` 实际执行到 `0x0e07f212` 和 `0x0e07f244` 的登记入口起始字节；
- `0x230019bc` 实际执行到 `0x23001a0c`（worker 内嵌的服务段）；
- `0x0e071fe8` 的二级 30 项 handler 与若干共享尾块跨过中间 V5 地址。

这些关系被独立记录在 `visits_other_catalogue_entries`，并把身体标记为共享，而不是把重叠字节重复算成互不相干的完整函数。

## 4. 相对 V5 的增量

### 4.1 56 个原“无跨度”入口全部闭合

- 鼠标：7 个（`0x0e070c70`、`0x0e071fe8`、`0x0e082086`、`0x0e08271e`、`0x0e082a30`、`0x0e082c8a`、`0x0e0832aa`）。
- 接收器：49 个（含全部 ring、rate、source FIFO、worker、class enable/disable/submit/complete、adapter、alternate ring、普通 RAM 入口等）。

它们的原 V5 目录项保持不动；本次只在独立目录中为其补充范围、指令、调用、字面量、表和状态。详细行号级结果见 [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md) 与 [`evidence/recovery.json`](evidence/recovery.json)。

### 4.2 107 个 bounded 前缀扩展到 CFG 闭合，21 个外部边界补到静态包装

最有信息量的增量包括：

| 入口 | V5 声明/类型 | 本次范围 | 指令 | 表 |
|---|---:|---:|---:|---:|
| `0x0e06b18c` wheel_worker | 50 B 前缀 | 3068 B | 1083 | 4 |
| `0x230019bc` 接收器 worker | 无跨度 | 516 B | 184 | 1 |
| `0x230029ac` normal_rate_apply | 无跨度 | 480 B | 190 | 1 |
| `0x0e07835c` SOF origin | 52 B 前缀 | 1824 B | 625 | 1 |
| `0x0e07f190` motion context | 24 B 前缀 | 384 B | 106 | 0 |
| `0x23002a18` report_build | 24 B 前缀（RAM 入口） | 580 B | 197 | 1 |
| `0x0e0832aa` controller init | 无跨度 | 550 B | 184 | 0 |

`0x23002a18` 等 SRAM 入口的 V5 selected intervals 使用复制源地址（例如 `0x0e08b330`），而不是虚拟地址。本次先通过 boot-copy 映射到同一地址空间再比较，避免把“flash 地址 > RAM 地址”的荒谬差值当作增量。

### 4.3 恢复的 21 个跳转表

- TBB：12 个；TBH：6 个；`ldr.w pc` 32-bit pointer table：3 个。
- 全部表含 owner 入口、指令地址、index register、bound、表区间、case index/target 和原始 offset/pointer 值，保存在 [`evidence/tables.json`](evidence/tables.json)。
- 代表性大表：`wheel_worker` 主表 20 项 + 嵌套 7/4/4 项；Group-0 两个 30 项 TBH；Group-1 27/30 项 TBH；`report_build` 9 项 TBH；接收器 `worker` 5 项 TBB、`adapter` 6 项 TBB、`normal_rate_apply` 8 项 TBB。

表恢复不是猜测“看起来像若干 case”：每个表都要求真实 `cmp/bhi` bound 和可读表字节，随后所有 case target 都进入递归工作队列；缺 bound、越界或解码失败会进入 `unresolved`，不会静默当完成。

### 4.4 236 之外的直接调用 helper：单独建册，不混计数

从 236 个入口的直接 `BL/BLX` 目标中，排除 V5 已登记地址及已包含在入口执行体内的地址，得到 268 个一级 helper 候选（鼠标 205、接收器 63）。268 个都有固定字节并形成 CFG 闭合体，共 6,999 条指令。它们单独保存在 [`evidence/helper-candidates.json`](evidence/helper-candidates.json) 与 [`HELPER-CANDIDATES.md`](HELPER-CANDIDATES.md)，没有被并入“普通入口 236”的统计。

原因是这些调用目标中既有普通队列、内存、RTOS、驱动包装，也可能有未知硬件/无线电服务；直接调用关系不足以自动证明它们都属于 V5 的普通用户功能范围。因此本次只对其中边界清楚的 11 个 helper（含 2 个常量返回 helper）做人工反编译示例，见 [`SUPPLEMENTAL-HELPERS.md`](SUPPLEMENTAL-HELPERS.md)。

## 5. V5 局部跨度的 7 处边界复核

V5 的 `selected_source_intervals` 是证据片段，不是函数符号长度。按 CFG 闭合比较后，有 7 条鼠标 V5 interval 越过了本次闭合 footprint；其他 229 个条目的 V5 selected interval 均被本次恢复范围包含（无 V5 interval 的 56 个无跨度项另计）。

| V5 入口 | V5 interval 比闭合 footprint 多出 | 边界原因 |
|---|---:|---|
| `0x0e0728c4` ordinary_mode_initializer_selection_prefix | 66 B | 越过 `0x0e0729b0` 的 PC 字面量池，进入未登记的下一 helper（`0x0e0729ac` 起），不是该入口可达路径 |
| `0x0e0824a6` usbd_hid_sof | 2 B | 覆盖下一登记入口 `0x0e0824b4` 的 `bx lr` |
| `0x0e0824ec` usbd_hid_request | 10 B | 覆盖下一登记入口 `0x0e082582` 的开头 |
| `0x0e082718` hid_submit | 10 B | 覆盖下一登记入口 `0x0e08271e`（`hid_dev_register`）的开头 |
| `0x0e08289e` endpoint dequeue wrapper | 8 B | 覆盖下一未登记 helper `0x0e0828a6` 的开头 |
| `0x0e085e8c` source_free | 4 B | 覆盖下一未登记 helper `0x0e085e9a` 的开头 |
| `0x23004ea8` class callback veneer | 4 B | 覆盖下一未登记 helper `0x23004eac` 的开头 |

这说明 V5 的局部跨度在后续合并时确实跨过了一些相邻指令/helper；本次没有改写 V5，而是在 [`evidence/v5-span-audit.json`](evidence/v5-span-audit.json) 中把这些越界逐条保留为边界复核证据。**不把它们算作新增函数，也不把 V5 原证据判为无意义**：它们仍可证明旧研究在该局部字节上的语义，只是不能直接当作独立函数长度。

## 6. 新恢复的语义要点

完整伪代码分在 [`DECOMPILED-RECEIVER.md`](DECOMPILED-RECEIVER.md) 和 [`DECOMPILED-MOUSE.md`](DECOMPILED-MOUSE.md)；这里列对原 V5 结论最有影响的部分。

### 6.1 接收器 ring / source / worker

- 六个 ring 的 header 偏移、25-slot 固定 stride、`ring_init` 写入 `0x100` 与 `0x1919`、push guard `len < 25`、peek 的 `len` + `data+2` 输出和 pop 只清 ring `+0x00` full 标志的真实实现已经还原。
- source FIFO 的三个 64 位初始化写入和低两位包装 tag 结构已还原；allocator shim 的真实顺序是“size+4 + owner pool 头 + payload+4”，release shim 先从 `ptr-4` 取 allocator 再调 lower boundary。包装节点和 payload 由不同阶段释放，不能混成一个 free。
- `0x23003960`/`0x23003970` 是从 SRAM 字面量跳转的 8 B veneer，真实目标已解析。
- worker 的完整 `msg[5]` 2..6 分支恢复：type 2 按 `rate_mode()` 选择替代环或 8K ring；type 3/4/6 进入 adapter；type 5 只释放消息；之后服务 ring2/ring4。原 V5 的普通报告所有权说明被完整调用序列支持，而不是被推翻。
- `normal_rate_apply` 的完整 case 表和 `rate_divisor` 小枚举映射恢复：code 3/5/6/7 等无效字面值无配置写入；code 128 的 service divisor 为 0；code 1 与 16 共享配置块。物理速率仍需另测。
- `class_submit` 的 active 检查和 drive 拒绝路径、`generic_in_complete` 中第一分支 status-gated / 第二分支非 status-gated 的差异、以及 enable/disable 不清既有环/队列，都由完整函数体直接确认。

### 6.2 鼠标 wheel worker 与配置 dispatcher

- `wheel_worker` 的完整 20 路主表不再是未知间接跳转：case 0 仍是已证普通滚轮 `±1` 8-bit 更新与 flag；其它 case 包含配置记录、传输分包、子表分发、profile 读取和提交路径。没有把未经验证的 tag 业务含义硬命名。
- `Group-0` / `Group-1` 两个配置 dispatcher 从无跨度变为完整闭合体，分别恢复两个 TBH（30+30 与 27+30 项）。目前只确定命令分发目标、边界和共享 handler；没有伪装成所有配置字段的用户语义。
- `motion_context_init` 和两个内嵌入口的代码重叠关系首次明确记录，足以解释为什么“按下一个入口截断”会错误；`motion_queue_init` 是父函数后半段的登记入口，不应被重复计成完全独立 ABI 函数。
- 原无跨度 USB 节点 `usbd_register_class`、`hid_dev_register`、endpoint 注册、UDC enable 和 controller init 恢复；controller init 的完整 184 条指令含初始化循环、失败返回和 vtable 回调，不再只是“软件控制器状态”占位描述。

## 7. 仍未证明与不越界的事项

1. **静态 CFG 不等于物理执行。** 本次没有运行真实硬件、没有 USB/RF 输入输出、没有测试实际滚轮、DPI 或延迟；V5 gaps 中“真实同连接完成身份”“真实曝光-帧关系”“物理速率/延迟”“真实 R38 精确镜像”等仍开放。
2. **不是所有外部调用都被纳入普通功能图。** 本次已为 268 个一级直接调用 helper 建立可复跑目录和 CFG 范围，但只对其中 11 个编写人工说明/伪代码；其余 helper 还需逐个做 RTOS、驱动、外设、无线电或安全归属审查，不能自动都称为普通用户功能。`0x0e088808` 只恢复其 8 B veneer，不跟随。
3. **不是所有命名都已确定。** 伪代码中的字段名、错误码、tag 含义和 helper 名均为实验性结构描述；所有地址仍以固定镜像为准。尤其 `wheel_worker` 的 20 个 case 中有多条仅按观察到的记录/传输/子表结构分类，没有全部 native fixture 证明。
4. **没有改写 V5 或旧研究。** 本次没有修改 `STOCK-FUNCTION-MAP-MASTER-V5`、旧报告、原镜像或任何构建产物；所有生成物都在本目录。

## 8. 目录导航与复现

- [`README.md`](README.md)：本实验室入口和文件用途。
- [`stocklab.py`](stocklab.py)、[`recover.py`](recover.py)、[`discover_helpers.py`](discover_helpers.py)：镜像解析、CFG/表恢复、生成器和 236 之外的直接调用 helper 目录。
- [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md)：236 个入口的恢复范围、增量、共享关系。
- [`DISASSEMBLY-MOUSE.md`](DISASSEMBLY-MOUSE.md)、[`DISASSEMBLY-RECEIVER.md`](DISASSEMBLY-RECEIVER.md)：全部入口根的可验证汇编，带真实分支/调用标签和表 case 标签。
- [`DECOMPILED-RECEIVER.md`](DECOMPILED-RECEIVER.md)、[`DECOMPILED-MOUSE.md`](DECOMPILED-MOUSE.md)：重点函数的 C 风格伪代码。
- [`SUPPLEMENTAL-HELPERS.md`](SUPPLEMENTAL-HELPERS.md)、[`HELPER-CANDIDATES.md`](HELPER-CANDIDATES.md)：V5 之外的 268 个直接调用 helper 候选及代表性反编译。
- [`evidence/recovery.json`](evidence/recovery.json)：完整机器目录；[`evidence/summary.json`](evidence/summary.json)：统计摘要；[`evidence/tables.json`](evidence/tables.json)：21 个表；[`evidence/v5-span-audit.json`](evidence/v5-span-audit.json)：7 条 V5 边界复核。
- [`evidence/helper-candidates.json`](evidence/helper-candidates.json)：268 个一级 helper 候选的范围、调用和表。
- [`verify_all.py`](verify_all.py)、[`test_stocklab.py`](test_stocklab.py)：验证与单元测试。

```powershell
# 在 research\DEEPSEEK-STOCK-LAB 目录
python -B recover.py
python -B discover_helpers.py
python -B test_stocklab.py
python -B verify_all.py
```

运行不需要设备、网络或刷机；只需要 Python 3、已安装的 `capstone` 和两个固定 HEX。
