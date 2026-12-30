# ORCUS / Crystal 1.10 官方固件全量反编译与 0.0.1.9 对比报告

## 1. 结论

本报告分析 `D:\Orcus\1.10` 中两份官方安装器携带的**全部可读取固件镜像**，并与 [`whole-firmware`](../whole-firmware/README.md) 中已验证的 0.0.1.9 基线比较。过程只读取安装器；没有运行安装器、刷机、连接设备或执行固件。

1.10 可读取镜像仍为三个，Ghidra 逐函数导出 **3,231 个函数对象、3,231 份伪 C、111,046 条指令**。其中鼠标 CPURAD 为本次全新分析；接收器 CPUAPP 与 0.0.1.9 逐字节相同，接收器 CPURAD 只差一个位于函数体外的数据字节，因此这两个角色的最终伪 C 输出树复用了基线中更完整、已验证的分析结果，并保留了本次 fresh-run 的审计证据。

相对 0.0.1.9，可证实的实质变化集中在鼠标 CPURAD：

- **新增 CPUAPP 程序区校验与条件写补丁路径**。新代码可识别 `0x0E030000–0x0E037F00` 中的两种 16 字节签名，按签名选择 CRC-32 期望值，并可在 `0x0E0349C0` 写入 16 字节、在 `0x0E037F00` 写入 96 字节，同时维护 `0x0E1FF7F0` 的 16 字节 magic/计数记录。启动初始化路径新增一次对该检查函数的调用。
- **关机路径删除了两个状态写**。旧函数 `0x0E06D538` 把对象偏移 `+0x44` 和 `+0x20044` 写成 1；新函数 `0x0E06D56C` 保留相邻调用顺序，但不再执行这两条 store。
- 其他已核对差异主要来自编译布局变化，包括旧 helper 被内联、旧内联块被外提、栈偏移和全局地址重定位。它们不应直接计为功能新增。
- 接收器 CPUAPP **没有内容变化**；接收器 CPURAD **没有指令变化**，唯一字节差异是 `0x0E0B3100` 数据字 `0x36000901 → 0x36000A01`，即其中一个版本/状态字节 `0x09 → 0x0a`。该字在函数 `0x0E0B2EC4` 的 `case 0x81` 中复制到响应缓冲区，疑似协议版本常量，但本次没有设备侧验证，不能据此判定具体协议字段含义。

**最重要的输入缺口没有消失**：1.10 鼠标安装器仍只有一个 `1.hex`，即鼠标 CPURAD。新 CPURAD 会访问、校验乃至修改 CPUAPP 区域，并不等于安装包提供了 CPUAPP 二进制。因此仍不能声称“鼠标双核的全部固件都已反编译”。

## 2. 1.10 安装器与输入来源

### 2.1 官方文件

| 包 | 官方文件 | 字节 | SHA-256 |
|---|---|---:|---|
| 鼠标 | `LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 37B0 0043 1 20261207_14_16_16.exe` | 1,254,400 | `a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f` |
| 接收器 | `LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 37B0 0037 2 20261207_14_17_42.exe` | 1,143,808 | `5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f` |

两者都是 .NET PE 更新器，不是 0.0.1.9 使用的 SFX 自解压安装器。固件位于 PE 的 RCDATA 资源 `HSTXVI01`，外面还有更新器自身的加密/压缩层。为确认容器格式，本次用 ILSpy 反编译了更新器代码；只读解析，从未执行 EXE。

### 2.2 提取层级

实际解析出的层次为：

```text
PE RCDATA HSTXVI01
  → XVIH host blob
  → HSZ1 包装内的 raw DEFLATE
  → XVIZ 包装的 ZIP
  → 每个固件成员的 XVI1 容器
  → Intel HEX
```

各层使用 AES-256-CBC 与 HMAC-SHA256；本次两份安装器、三层固件共 3 个 `XVI1` 成员的 HMAC 均通过验证。更新器的 `XviCrypto.XviProtect` 用两个 32 字节常量异或得到主密钥；1.10 ZIP 密码由 `XVI.meta`/salt 派生。salt、派生密码、各层明文/密文哈希和 MAC 均保存在 [`evidence/extraction.json`](evidence/extraction.json)，提取实现见 [`extract_v110.py`](extract_v110.py)。鼠标包内 ZIP 成员为 `Config.ini / logo.ico / 1.hex / XVI.meta`，接收器为 `Config.ini / logo.ico / 1.hex / 2.hex / XVI.meta`。

配置进一步确认成员角色：鼠标的 `FWFile=1.hex`、`FWFile2` 为空；接收器的 `FWFile=1.hex`、`FWFile2=2.hex`。原始元数据保存在 [`inputs/metadata`](inputs/metadata)。

### 2.3 三份可读镜像

| 角色 | 包内成员 | 地址范围 | HEX SHA-256 | raw 字节 |
|---|---|---|---|---:|
| 鼠标 CPURAD | 鼠标 `1.hex` | `0x0E067000–0x0E091F94` | `1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244` | 176,020 |
| 接收器 CPUAPP | 接收器 `1.hex` | `0x0E03A800–0x0E045044` | `d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1` | 43,076 |
| 接收器 CPURAD | 接收器 `2.hex` | `0x0E0B1000–0x0E0C7D84` | `c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a` | 93,572 |

可读 HEX 与 raw bin 保存在 [`inputs`](inputs)。`verify_v110.py` 会重新解析 HEX，核对地址、长度、SHA-256，并确认 raw 与 HEX 数据逐字节一致。

### 2.4 鼠标 CPUAPP 缺口

除安装包配置只声明一个固件外，本次还做了两项补充检查：

- 递归扫描 `D:\code\ViperV4Pro-OpenConfig` 与 `D:\Orcus` 下共 **500 个 `.hex`**，按 Intel HEX 记录、扩展线性/段地址和长度展开；没有任何文件覆盖 `0x0E030000`。
- 对两个目录下 `.bin/.exe/.dll/.hex` 搜索鼠标 CPUAPP 的平台资料向量特征 `SP = 0x2F002B40`（小端字节 `40 2B 00 2F`），没有命中。

平台资料将 `0x0E030000` 标为**应用核 CPUAPP 程序区**，并记录鼠标 CPUAPP 的向量栈指针为 `0x2F002B40`，见 [`33-swd-and-boot-selector.md`](../../HY41-FRAME-LAB/refs/hyperdrako/plan/33-swd-and-boot-selector.md)、[`56-processor-model.md`](../../HY41-FRAME-LAB/refs/hyperdrako/plan/56-processor-model.md)、[`64-hardware-capability-map.md`](../../HY41-FRAME-LAB/refs/hyperdrako/plan/64-hardware-capability-map.md)。这些文档是次要平台证据，不是原厂 1.10 release note。上述盘清只证明本机可读输入中没有鼠标 CPUAPP，不证明设备物理上没有该程序，也不能替代对受保护区域的读取。

## 3. Ghidra 流程与可重复性

### 3.1 工具与函数发现

- Ghidra **12.2_PUBLIC**，portable **JDK 25.0.5.1+2**；处理器语言 `ARM:LE:32:v8-m`，原始二进制用 `BinaryLoader` 按真实基址导入。
- 鼠标 CPURAD 由 `prepare_v110.py` 生成初始向量/reset seed；`expand_v110.py` 从 raw Thumb 指针、未解析直接调用、函数 prologue、boot-copy 对应体补充入口。最终 seed **575** 个。`expand_mouse_iter4.log` 显示扩展已收敛；最终函数外反汇编字节 0，未归属指令簇 0。
- 初轮 raw 指针扫描曾把代码区 switch 指针表项误当作函数入口，导致若干 case 标签被拆成伪函数、个别反编译失败。已移除这些指针表 seed，并修正两个函数前缀边界、补入一个 leaf 入口，然后重跑。最终 575 seeds 全部创建成功，1,663 个函数全部反编译成功。
- 接收器 CPUAPP/CPURAD 使用 `import_legacy_unchanged_seeds.py` 核对代码同一性后导入旧 seed；这只针对接收器，鼠标没有使用旧 seed。
- 导出脚本逐函数调用 Ghidra Decompiler，输出到 `ghidra-output/<role>/functions/*.c`，同时写 `functions.tsv`、块覆盖、未解析引用和未归属簇清单。脚本在 [`ghidra_scripts`](ghidra_scripts)。

### 3.2 boot-copy

| 角色 | flash 源 | 运行时目的 | 大小 |
|---|---|---|---|
| 鼠标 CPURAD | `0x0E08A660` | `0x23001C58` | `0x4D88` |
| 鼠标 CPURAD | `0x0E08F3E8` | `0x230069E0` | `0x2B98` |
| 接收器 CPURAD | `0x0E0C3ABC` | `0x230017A0` | `0x2240` |
| 接收器 CPURAD | `0x0E0C5CFC` | `0x230039E0` | `0x2080` |

鼠标的两个复制源比 0.0.1.9 各后移 `0xF0`，目的地址和复制大小不变。接收器 CPUAPP 没有已证明的 boot-copy，只分析 raw 映像。

### 3.3 接收器复用决策与 fresh-run 审计

接收器 CPUAPP 与 0.0.1.9 的 raw 逐字节相同；接收器 CPURAD 唯一变化 `0x0E0B3101` 位于所有旧函数体之外，全部指令字节相同。因此代码语义不需要重新估计。

本次仍对两者做了 fresh Ghidra 分析并保存日志：

- CPUAPP fresh-run：442 函数、11,957 指令、31,442 指令字节，函数入口集合和旧基线相同。
- CPURAD fresh-run：同样发现 1,126 个函数入口，但两个 RAM 副本函数未被重新挂回完整 switch 函数体：`0x23002B8C` 从旧分析的 1,042 body bytes 降为 332，`0x23002360` 从 324 降为 20。对应 flash 源函数 `0x0E0C4EA8`、`0x0E0C467C` 的 1,042/324 body bytes 仍完整。fresh-run 因而只有 31,547 指令、81,780 指令字节。

为避免把一次自动分析的局部退步当成固件变化，最终交付的 `ghidra-output/receiver_cpuapp` 与 `ghidra-output/receiver_cpurad` **逐文件复用 0.0.1.9 已验证输出**；fresh 的汇总和函数 TSV 留在 [`evidence/fresh-receiver-run.json`](evidence/fresh-receiver-run.json)、[`fresh-receiver_cpuapp-functions.tsv`](evidence/fresh-receiver_cpuapp-functions.tsv)、[`fresh-receiver_cpurad-functions.tsv`](evidence/fresh-receiver_cpurad-functions.tsv)。最终 `verify_v110.py` 断言最终接收器输出树与基线逐文件相同。日志命名也区分了最终鼠标、接收器 fresh-run 和接收器复用的基线运行。

这不会把接收器伪 C 冒充成本次新生成文件；它是**同一代码、同一工具、已验证完整基线分析**的明确复用。鼠标则是 1.10 的全新分析。

## 4. 覆盖、产物与质量

### 4.1 最终产物统计

| 镜像 | 函数对象 | Thunk | 指令 | 指令字节 | 函数外指令字节 | C 文件 | C 字节 | 警告文件/行 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mouse_cpurad | 1,663 | 132 | 67,139 | 171,958 | 0 | 1,663 | 1,752,377 | 362 / 889 |
| receiver_cpuapp | 442 | 10 | 11,957 | 31,442 | 0 | 442 | 382,905 | 46 / 109 |
| receiver_cpurad | 1,126 | 94 | 31,950 | 82,794 | 10 | 1,126 | 937,568 | 209 / 331 |
| **合计** | **3,231** | **236** | **111,046** | **286,194** | **10** | **3,231** | **3,072,850** | **617 / 1,329** |

最终函数索引在 [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md)，机器目录在 [`ALL-FUNCTIONS.tsv`](ALL-FUNCTIONS.tsv)，统计在 [`evidence/v110-summary.json`](evidence/v110-summary.json)。3,231 个函数的 `decompile_ok` 都为 true，未解析代码引用为 0。

接收器 CPURAD 剩余 5 条/10 字节函数外指令位于 `0x0E0C3200–0x0E0C320A`，与旧基线相同，形态是数据/字面量被线性反汇编误识别，未提升为函数。

这里统计的是 **Ghidra FunctionManager 的函数对象**。Thunk、1–2 字节对象、RTOS/复制对应体以及数据误识别的低层对象都计入函数数；1,663 对 1,663 不代表独立高级功能数不变。

### 4.2 各块覆盖

| 镜像/块 | 块大小 | 函数体字节 | 指令字节 | 函数外/其它字节 |
|---|---:|---:|---:|---:|
| 鼠标 CPURAD raw | 176,020 | 150,348 | 150,346 | 25,672 |
| 鼠标 BOOTCOPY `0x23001C58` | 19,848 | 16,958 | 16,958 | 2,890 |
| 鼠标 BOOTCOPY `0x230069E0` | 11,160 | 4,656 | 4,654 | 6,504 |
| 接收器 CPUAPP raw | 43,076 | 31,442 | 31,442 | 11,634 |
| 接收器 CPURAD raw | 93,572 | 74,492 | 74,502 | 19,070 |
| 接收器 BOOTCOPY `0x230017A0` | 8,768 | 7,598 | 7,598 | 1,170 |
| 接收器 BOOTCOPY `0x230039E0` | 8,320 | 694 | 694 | 7,626 |

raw flash 中归属函数的指令字节比例为鼠标 150,346/176,020 = **85.414%**、接收器 CPUAPP 31,442/43,076 = **72.992%**、接收器 CPURAD 74,502/93,572 = **79.620%**。“其它字节”包含向量、字面量/指针表、字符串、数据表、对齐/空洞及未分类字节，不是剩余未反编译函数的同义词。每块数据见各角色 `coverage-by-block.tsv`。

### 4.3 Ghidra 警告

617 个 C 文件含至少一条 Ghidra 警告，共 1,329 条；完整分类见 [`evidence/decompiler-warnings.json`](evidence/decompiler-warnings.json)。

| 警告类别 | 条数 |
|---|---:|
| Could not recover switch/jump table | 402 |
| Treating indirect jump as call | 402 |
| Globals overlap smaller symbols | 149 |
| Removing unreachable block | 135 |
| Do-nothing infinite loop block | 82 |
| Bad instruction data in control flow | 69 |
| Bad instruction truncation | 68 |
| Does not return | 15 |
| Restarted to delay deadcode elimination for space: stack | 4 |
| Type propagation algorithm not settling | 2 |
| Possible PIC construction | 1 |

这些警告说明部分 switch 未完全恢复、少数对象含反汇编边界异常或类型不稳定。**“每函数有 C 文件”不等于“每函数都是无警告、可重新编译的源码”**；伪 C 必须连同警告和原始 body ranges 使用。它们也不是原厂源代码。

## 5. 相对 0.0.1.9 的变化

### 5.1 输入层差异总表

| 镜像 | 与 0.0.1.9 的关系 | 函数/指令/指令字节（旧 → 新） |
|---|---|---|
| 鼠标 CPURAD | raw 175,780 → 176,020 B（+240 B）；结束地址 `0x0E091EA4 → 0x0E091F94`；大量代码重排 | 1663 → 1663；67388 → 67139；172770 → 171958 |
| 接收器 CPUAPP | raw 逐字节相同，`binary_identical=true` | 442 → 442；11957 → 11957；31442 → 31442 |
| 接收器 CPURAD | 长度相同，仅 1 个数据字节不同 | 1126 → 1126；31950 → 31950；82794 → 82794 |

鼠标 HEX 从 494,603 增至 495,249 字节；raw SHA-256 从 `bd05f978…` 变为 `403cce67…`。机器证据见 [`evidence/version-diff.json`](evidence/version-diff.json)。

### 5.2 新增 CPUAPP 校验、条件写补丁与记录更新

这是 1.10 最明确的新增代码路径。**以下八个常量在旧鼠标 raw 中出现 0 次，在新 raw 中都出现**，且位于新代码引用或字面量池中：

`0xEDB88320`、`0x0E030000`、`0x0E037F00`、`0x0E0349C0`、`0x0E1FF7F0`、`0x43505546`、`0x9C10236C`、`0x3B43CFB5`。

相关函数对象及其关系（其中五个为新增入口，`0x0E08480A`、`0x0E088668`、`0x0E06E704` 是既有辅助函数）：

| 地址 | 作用（由伪 C 和机器指令得出） |
|---|---|
| `0x0E06C350` | CRC-32：对 `0x0E030000` 到 `0x0E037F00`（长 `0x7F00`）计算；初值 `0xFFFFFFFF`、反射多项式 `0xEDB88320`、结果取反。 |
| `0x0E06C394` | 写入并验证的封装。通过对象 `0x0E088F78` 的 vtable 槽调用 `0x0E08480A`，然后调用 `0x0E080396` 读回比较。 |
| `0x0E08480A` | 检查偏移 `<0x200000`、长度范围和 16 字节对齐，调用 `0x0E088668` 复制到 `0x0E000000 + offset`，再执行 `DataMemoryBarrier`。 |
| `0x0E088668` | 字节复制循环，供上述封装写入使用。它在旧镜像中也存在，不是新入口。 |
| `0x0E06C3C4` | 检查与补丁编排：检查对象、比较签名、按签名计算/选择 CRC、写记录、条件写两个目标并更新状态。 |
| `0x0E080382` | 比较/写入前的内存或 cache 准备辅助函数；伪 C 中有块状态与缓存范围处理，具体硬件语义未命名。 |
| `0x0E080396` | 先调用 `0x0E080382`，再调用比较函数 `0x0E0886C6`；返回 true 表示指定长度字节相等。 |
| `0x0E06E704` | 记录写入成功后调用的小函数，向某全局对象 `+0x600` 写入常量；业务语义未确认。 |

`0x0E06C3C4` 的控制流可按以下顺序理解。这里的“相等”以 `0x0E080396` 返回 true 为准，与 Ghidra 伪 C 的条件方向一致：

1. 先用 `FUN_0E08540A(0x0E088F78)` 检查对象/状态；失败写状态 4 并返回。
2. 把 `0x0E0349C0` 的 16 字节与签名 **A**（`0x0E089F63`，16 B）和签名 **B**（`0x0E089F73`，16 B）比较。
3. 对签名 **A**：若尚未处于最终组合，计算整段 `0x0E030000–0x0E037F00` CRC，期望 **`0x3B43CFB5`**。对签名 **B**：先看 `0x0E037F00` 的 96 字节是否已等于目标块；若已等于则状态 2，否则 CRC 期望 **`0x9C10236C`**。
4. CRC 匹配后更新 `0x0E1FF7F0` 的 16 字节记录；随后通过 `0x0E06C394` 检查/写入目标块，最终检查/写入的常量为：
   - `0x0E0349C0` ← `0x0E089F63` 的 16 字节（即签名 A）；
   - `0x0E037F00` ← `0x0E089F83` 的 96 字节。
   两条写入路径都先读回比较，只在内容不等时调用写封装；写后再次验证。
5. 最终状态值写到 `0x2300E1BB`；静态伪 C 中可见 1–5。它们的具体业务命名没有证据，不把它们强解释为“成功/失败/升级完成”。

记录区 `0x0E1FF7F0` 的解释来自读写指令：先读前两个 32 位字；若 magic 不等于 **`0x43505546`**（小端 ASCII `"FPUC"`，即反序的 `"CPUF"`），则重置 magic 和计数；计数小于 3 才加一，另外两个字填 `-1/-1`，再通过同一写封装写入并回读。计数已达到 3 时走状态 5。Ghidra 只证明这段地址语料上的读写逻辑，未证明其掉电保持或真实烧写介质。

主调用证据不依赖函数名推测：旧初始化函数 `0x0E06E840` 与新 `0x0E06E864` 的归一化指令序列只在后者中间多出一条 `bl`；其调用目标解析为 `0x0E06C3C4`。旧函数没有这个调用，新函数有，因此该路径并非只存在于未被调用的游离代码。

所写 96 字节块 `0x0E089F83` 从目标地址 `0x0E037F00` 按 Thumb 线性解码，能看到修改 `BASEPRI`、`ISB`、对 `0x5F99C000` 和 `0xE000E100` 周边寄存器的访问，最后以分支到 `0x0E034BA0` 收尾。这说明它至少包含一段低层可执行代码样式，但块中混有字面量/对齐字，且没有设备执行验证；因此只能称为“可解码为 Thumb 的补丁块”，不能据此证明它已完成的功能或可运行性。类似地，0.0.1.9 之前的分析没有该记录/CRC/写入链。

**证据分级：**

- 代码事实：地址、长度、常量、比较、CRC、写入、记录更新、新增调用，均有 Ghidra C 与原始字面量支持。
- 次要平台证据：`0x0E030000` 是应用核 CPUAPP 程序区、鼠标 CPUAPP 向量栈为 `0x2F002B40`，来自独立平台研究文档。
- 合理推断：这是启动阶段识别 CPUAPP 版本/状态、对其打补丁并记录尝试次数的路径。原厂没有提供 1.10 release note 或符号表，不能断言其正式功能名、是否只针对某个硬件批次、是否修复了某个具体漏洞或性能问题。
- 未证明：该路径在所有设备/所有 CPUAPP 版本上的执行条件，以及补丁的最终硬件效果。

相关伪 C：[`0x0E06C350`](ghidra-output/mouse_cpurad/functions/0x0e06c350.c)、[`0x0E06C394`](ghidra-output/mouse_cpurad/functions/0x0e06c394.c)、[`0x0E06C3C4`](ghidra-output/mouse_cpurad/functions/0x0e06c3c4.c)、[`0x0E080382`](ghidra-output/mouse_cpurad/functions/0x0e080382.c)、[`0x0E080396`](ghidra-output/mouse_cpurad/functions/0x0e080396.c)、[`0x0E06E864`](ghidra-output/mouse_cpurad/functions/0x0e06e864.c)。机器摘要见 [`version-diff.json`](evidence/version-diff.json)。

### 5.3 关机路径删除两个标志写

旧 [`0x0E06D538`](../whole-firmware/ghidra-output/mouse_cpurad/functions/0x0e06d538.c) 在调用 `FUN_0e06d9e4()` 之后执行：

```c
iVar4 = DAT_0e06d66c;
*(undefined4 *)(DAT_0e06d66c + 0x44) = 1;
*(undefined4 *)(iVar4 + 0x20044) = 1;
```

新 [`0x0E06D56C`](ghidra-output/mouse_cpurad/functions/0x0e06d56c.c) 保留外围的基优先级恢复、SPI/状态调用及之后的函数序列，却没有这两条写。机器指令差是删除一个 `movs r3,#1`、两条 store 和相关地址加载；不是由于新 C 没显示。新鼠标全部伪 C 中不再出现向 `+0x20044` 的写入。

V5 目录中的既有分析将该旧入口列为 `shutdown_entry`、生命周期子系统；本报告只以此定位路径，不把它当成原厂命名。两处字段削减的实际作用未由硬件或运行时验证，不能确定是 bugfix、状态修正还是其他重构。

### 5.4 高置信函数映射与编译布局变化

为区分真实改动和重编译造成的边界变化，`compare_v110.py` 在非 thunk 的 raw-flash 普通函数上做单调映射：比较归一化前 8 条指令签名，结合完整指令序列相似度 ≥0.85 的唯一候选，以及唯一完全相同的归一化序列；取保持新地址顺序的最长单调子集。该映射只是**高置信证据工具**，不是完整二进制 diff。

- 旧普通函数 1,409，新普通函数 1,411。
- 高置信单调 anchor **1,266**；其中完整归一化指令序列完全相同 **1,255**，不同 **11**。
- 旧、新未入映射分别 **143、145**。这个缺口包括新函数、内联/外提造成的边界变化、函数重排、Ghidra 数据/指针伪对象；不能把未映射 143/145 全算作新增功能。
- 映射表：[`evidence/mouse-1.09-to-1.10-functions.tsv`](evidence/mouse-1.09-to-1.10-functions.tsv)。

11 个归一化序列不同的 anchor 及逐项结论：

| 旧地址 → 新地址 | 核对结论 |
|---|---|
| `0x0E06AFE4 → 0x0E06AFB4` | 归一化 C 实质相同即可对应；主要差别是函数边界/地址名。 |
| `0x0E06D538 → 0x0E06D56C` | 真实删除两条状态 store，见 5.3。 |
| `0x0E06E840 → 0x0E06E864` | 真实新增一次调用 `0x0E06C3C4`，见 5.2。 |
| `0x0E071FE8 → 0x0E072010` | C 逻辑一致，差在 switch case 标签/地址名。 |
| `0x0E072D64 → 0x0E072D8C` | 两个旧 helper（`0x0E06A0A4`、`0x0E06A0DC`）的检查/调用逻辑被内联到新 motion callback 尾部；这是代码搬运，不是新增独立功能。 |
| `0x0E0736B8 → 0x0E0736E0` | 栈/全局地址重定位，控制流与调用相同。 |
| `0x0E0737F4 → 0x0E07381C` | 旧 wrapper `0x0E073588` 的内联；原来对 `FUN_0e07dba0(...,0x493e,0)` 的调用展开到新函数中。 |
| `0x0E075650 → 0x0E075678` | 栈偏移/对象边界变化，且旧函数有 bad-instruction/vector 低层警告；不确认高级语义变化。 |
| `0x0E08C980 → 0x0E08CA70` | 旧函数中部分内联块被外提为 `0x0E08BE8C`、`0x0E08CA4C`，新 `FUN_0e08ca70` 调用新 helper。 |
| `0x0E09004E → 0x0E09013E` | 带 bad-instruction 警告及向量内在函数的低层对象，变量/重叠符号恢复不同；不能可靠断言功能变化。 |
| `0x0E091C18 → 0x0E091D08` | C 归一化后一致，差别为栈偏移/地址重定位。 |

因此，除 5.2 与 5.3 外，本次没有足够证据把其余差异列为确定的原厂功能新增。也不能反过来说“函数数仍为 1,663，所以其余没有变化”：鼠标 raw 增长 240 B、整体布局移动、多个函数体确实重排。报告的结论限于可证实的调用、常量和控制流变化。

## 6. 限制与未决项

1. **鼠标 CPUAPP 仍缺失**。这是输入边界，不是 Ghidra 失败；新增 CPURAD 代码不能替代它的二进制。
2. **无运行时/硬件验证**。没有安装、刷机、USB/RF、调试探针或设备内存读写；`0x0E037F00` 补丁块的执行、`0x0E1FF7F0` 记录的持久化和补丁实际效果都未实测。
3. **伪 C 非源码**。617 个文件有警告，间接跳转/switch 可能不完整，部分低层对象具有数据误识别和向量内在函数恢复伪影。1 字节/2 字节对象不应被理解为 1 字节高级函数。
4. **版本对应是单向高置信映射**。只覆盖 1,266 个 anchor；未映射函数不能全部归类为相同、删除或新增。新路径函数本身、内联/外提边界对象自然不在普通单调映射内。
5. **未提供厂商发布说明、符号或调试信息**。函数用途按静态证据命名/描述，没有把这些名称当成官方 API。

## 7. 复现与文件索引

主入口见 [`README.md`](README.md)。脚本均位于本目录：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\DEEPSEEK-STOCK-LAB\v1.10

python -B extract_v110.py
python -B prepare_v110.py
python -B import_legacy_unchanged_seeds.py

# 鼠标 Ghidra 全量运行：SeedStock -> auto-analysis -> 导出/覆盖审计
# 再迭代 seed；本次最终 575 个鼠标 seed。
python -B expand_v110.py --roles mouse_cpurad

python -B summarize_v110.py
python -B compare_v110.py
python -B verify_v110.py
```

本次使用的鼠标 headless 调用可按以下模板重现。`$tools`/`$proj` 只是本次临时工具和临时工程位置；首次运行前应备份现有 `ghidra-output`，因为导出会覆盖同名 C 和 TSV。

```powershell
$tools = Join-Path $env:TEMP 'orcus-ghidra'
$env:JAVA_HOME = Join-Path $tools 'jdk-25.0.5.1+2'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
$gh = Join-Path $tools 'ghidra_12.2_PUBLIC'
$here = (Get-Location).Path
$proj = Join-Path $env:TEMP 'orcus-ghidra-project-v110-manual'

& "$gh\support\analyzeHeadless.bat" $proj mouse_cpurad `
  -import "$here\inputs\mouse_cpurad.bin" `
  -loader-baseAddr 0x0e067000 `
  -processor 'ARM:LE:32:v8-m' `
  -scriptPath "$here\ghidra_scripts" `
  -preScript SeedStock.java "$here\seeds\mouse_cpurad.seeds.csv" "$here\seeds\mouse_cpurad.copies.csv" `
  -postScript ExportDecompiled.java "$here\ghidra-output\mouse_cpurad" `
  -postScript AuditCoverage.java "$here\ghidra-output\mouse_cpurad" `
  -postScript ListUnassigned.java "$here\ghidra-output\mouse_cpurad\unassigned-clusters.tsv"
```

运行后用 `expand_v110.py --roles mouse_cpurad` 检查是否需要补 seed；若新增入口，用扩展后的 seed 对全新临时工程重跑。接收器的 fresh-run 可用同样模板替换角色和输入；其交付树仍按 3.3 的复用决策核验。

本次 Ghidra 工具安装在临时目录 `%TEMP%\orcus-ghidra`（Ghidra 12.2_PUBLIC 与 JDK 25），没有把二进制工具复制进 lab。最后一次成功鼠标运行对应 [`logs/final_mouse_cpurad.log`](logs/final_mouse_cpurad.log)。接收器 fresh-run 日志为 [`fresh_receiver_cpuapp.log`](logs/fresh_receiver_cpuapp.log)、[`fresh_receiver_cpurad.log`](logs/fresh_receiver_cpurad.log)；最终输出来自基线的两份运行日志分别复制为 [`reused_baseline_receiver_cpuapp.log`](logs/reused_baseline_receiver_cpuapp.log)、[`reused_baseline_receiver_cpurad.log`](logs/reused_baseline_receiver_cpurad.log)。

`extract_v110.py` 依赖 Python 的 `pefile`、`cryptography` 和本仓库的 HEX 读取器；提取/比较脚本还使用 `capstone`。`extract_v110.py` 默认只读 `D:\Orcus\1.10`，写入仅限本目录的 `inputs` 和 `evidence`，不会安装或运行 EXE。重跑 Ghidra 会覆盖本目录输出，应先备份；接收器的最终交付树在重跑普通自动分析后可能退化为 3.3 所述的较少覆盖，需要再按同一决策恢复或提供更完整 seed。

关键交付：

- [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md)：3,231 个函数的浏览索引，链接到每函数伪 C。
- [`ALL-FUNCTIONS.tsv`](ALL-FUNCTIONS.tsv)：角色、入口、名称、body ranges、thunk、警告、C 路径的统一机器目录。
- [`evidence/extraction.json`](evidence/extraction.json)：安装器、加密层、成员、哈希和角色来源。
- [`evidence/v110-summary.json`](evidence/v110-summary.json)：最终统计、逐块覆盖、缺失输入和限制。
- [`evidence/version-diff.json`](evidence/version-diff.json)：逐镜像字节/函数差异、新增路径常量与写入、映射统计。
- [`evidence/mouse-1.09-to-1.10-functions.tsv`](evidence/mouse-1.09-to-1.10-functions.tsv)：1,266 个鼠标函数 anchor 的新旧地址与相似度/相等标志。
- [`VERIFY.txt`](VERIFY.txt)、[`SHA256SUMS.txt`](SHA256SUMS.txt)：最终验证摘要与递归文件哈希清单。

原始 HEX、旧 `whole-firmware` 结果、旧 V5 和其他研究目录均未修改；新增派生输出只写入本 `v1.10` 目录。
