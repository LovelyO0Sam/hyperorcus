# ORCUS 0.0.1.9 可读取固件全量 Ghidra 反编译报告

> 更正：上一轮交付的 [REPORT.md](../REPORT.md) 只覆盖 V5 的 236 个普通入口及其直接 helper，**不是整个固件**。本目录是在同一 lab 内重新做全量镜像分析；旧文件保留作为第一轮普通功能研究，不能代替本报告。

## 1. 结论

对 `bin/source/firmware/ORCUS` 中**所有可读取的原厂 0.0.1.9 镜像**完成 Ghidra 12.2 headless 全量函数发现和反编译：

| 可读取镜像 | 固定 SHA-256 | 发现并反编译的函数 | Thunk | 指令数 | 指令字节 | raw 镜像指令覆盖率 | 未解代码引用 | 未归属函数的已反汇编指令 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ORCUS 鼠标 CPURAD | `a79c4593…4ad7ed` | **1,663** | 134 | 67,388 | 172,770 | **85.338%** | 0 | 0 |
| Crystal 接收器 CPUAPP | `d4745dbd…3cf1` | **442** | 10 | 11,957 | 31,442 | **73.026%** | 0 | 0 |
| Crystal 接收器 CPURAD | `3c78ed55…4d3` | **1,126** | 94 | 31,950 | 82,794 | **79.627%** | 0 | 5（10 B，一段数据误识别） |
| **合计** | 三镜像 | **3,231** | **238** | **111,295** | **287,006** | — | **0** | **5** |

说明：

- 这里的“指令字节”来自 Ghidra 反汇编覆盖，包含 raw flash 和已记录 boot-copy 到 SRAM 的块，不把未反汇编的向量表、字面量/指针表、字符串、数据表、对齐/空洞当作代码。
- “raw 镜像指令覆盖率” = raw flash 块中 Ghidra 归入函数的指令字节 / HEX 定义字节：`149,998 / 175,770`、`31,442 / 43,056`、`74,502 / 93,564`。剩余部分不是“未反编译函数”的同义词，包含真实数据和未分类字节。
- 3,231 个函数全部得到 `decompileCompleted=true` 的 C 输出，每函数一个文件，共 **3,074,162 字符/字节**的 Ghidra 伪 C；0 个导出失败。
- 238 个 thunk 和 267 对复制源/运行时副本也计入 3,231；本报告不把复制副本冒充独立功能。V5 的 236 个入口和第一轮的 268 个 helper 候选，**全部**出现在最终 Ghidra 函数入口中（236/236、268/268）。
- 没有把“所有可读镜像已分析”宣称为“整颗双核设备所有二进制已完成”：目标清单声明平台为双核，但注册的鼠标 stock 镜像只有一份 CPURAD，原厂鼠标安装包内也只有这一份固件；本机可读取输入中没有独立的鼠标 CPUAPP 镜像。接收器 R38 是修改版实验产物而不是 stock，其精确明文也不在输入中。输入缺口和来源边界在本报告第 2.1、6 节明确记录。

## 2. 实际读取的输入

| 角色 | 文件 | 地址区间 | HEX 文件 | 定义字节 | 官方 SHA-256 |
|---|---|---|---:|---:|---|
| mouse_cpurad | `DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex` | `0x0e067000`–`0x0e091ea4` | 494,603 B | 175,770 | `a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed` |
| receiver_cpuapp | `DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex` | `0x0e03a800`–`0x0e045044` | 121,267 B | 43,056 | `d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1` |
| receiver_cpurad | `DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex` | `0x0e0b1000`–`0x0e0c7d84` | 263,337 B | 93,564 | `3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3` |

boot-copy 由 V5 与第一轮既有模型固定：

- 鼠标：`0x0e08a570 -> 0x23001c58`（`0x4d88 B`）、`0x0e08f2f8 -> 0x230069e0`（`0x2b98 B`）。
- 接收器 CPURAD：`0x0e0c3abc -> 0x230017a0`（`0x2240 B`）、`0x0e0c5cfc -> 0x230039e0`（`0x2080 B`）。
- 接收器 CPUAPP：无可证明的 boot-copy；只分析 HEX 中的 raw 映像。

原始 HEX 哈希和定义字节在 [`inputs`](inputs) 的 raw `*.bin` 生成前由严格 Intel HEX 读取器校验；raw bin 只是按 `base..end` 复制，未定义的 10/20/8 字节空洞以 `0xFF` 填充，不解释为指令。

### 2.1 可读输入的盘清与边界

- **注册 stock 集**：`bin/source/ORCUS/target.py` 声明平台为 `54H20, dual core (CPUAPP + CPURAD)`，但 `IMAGES` 只有 3 个 role：`mouse`（文件实际是 CPURAD）、`receiver_cpuapp`、`receiver_cpurad`。鼠标 role 只有 1 个镜像，鼠标 CPUAPP 的注册条目为 **0**。
- **原厂安装包**：`bin/stock` 的两份工厂安装包按 SFX 容器只读解析，未运行安装器。鼠标包的 `XVI.zip` 内只有 **1 个 `.hex`**——即鼠标 CPURAD；接收器包内有 **2 个 `.hex`**——CPUAPP 和 CPURAD。3 个包内 HEX 的 SHA-256 全部与注册 stock 一致，且没有鼠标 CPUAPP 固件成员。
- **其他 HEX**：`OrcusConfig` 下共 53 个 `.hex`（40 个不同 SHA-256）；其中 3 个是注册 stock 输入，1 个 `CRYSTAL_8K_CPUAPP_STOCK_0.0.1.9.hex` 与接收器 CPUAPP stock 逐字节相同，49 个不在 stock 哈希集合中。`build/orcus/super` 中的 11 个鼠标/接收器 CPURAD 实验 HEX 均由对应 `ORCUS_0.0.1.9_ZERO-*.json` 明确记录 `stock_sha256` 和非零 `changed_bytes`（例如 beta10 鼠标 7,727 B、beta10 receiver CPURAD preview 618 B）；它们是改造版，不属于本报告的原厂 stock 统计。其余 38 个 HEX 位于 release/research，包含别的设备的参考镜像与本仓库修改/实验版，也不作为 stock 输入。
- **容器扫描**：168 个 `.zip` 中只有 4 个 `.hex/.bin` 成员，且均无 CPUAPP 命名；1,401 个 `.exe` 的固件文件名标记扫描中，鼠标 CPURAD 426、接收器 CPUAPP 206、接收器 CPURAD 284、**鼠标 CPUAPP 0**。这些是可读输入的存在性检查，不证明设备物理上没有或外部没有 CPUAPP，也不分析受保护/不可读区域。
- 完整逐项结果见 [`evidence/input-provenance.json`](evidence/input-provenance.json)，复现脚本为 [`audit_input_provenance.py`](audit_input_provenance.py)。

## 3. 工具和流程

### 3.1 Ghidra 全量分析

- 工具：**Ghidra 12.2_PUBLIC 20261016**，使用 portable JDK 25；Ghidra 的 ARM 处理器语言为 **`ARM:LE:32:v8-m`**。
- 导入：原始 HEX 转换为 raw binary；`BinaryLoader` + `-loader-baseAddr` 保留真实地址。原始 `.bin`、seed 文件、脚本和 Ghidra 日志都在本目录。
- SRAM 复制：`SeedStock.java` 在 auto-analysis 之前按固定 boot-copy 建初始化的执行块并复制字节；每个镜像仍然只有一个独立程序。
- 入口 seed：向量表中的 Thumb handler、三个镜像的 reset 入口、V5 的 236 个入口、第一轮的 268 个 helper 候选，以及后面迭代补充的入口。
- 分析器：Ghidra 默认分析流水线（ARM disassembler、call/function start、reference、switch、decompiler switch analysis、stack 等）；随后用 `ExportDecompiled.java` 对 `FunctionManager` 中所有函数逐函数调用 `DecompInterface`（`decompile` 风格、120 s/函数）导出 C。

### 3.2 函数发现不是只信自动分析：五轮入口扩展与收敛

初始只给向量、reset、V5 236 和第一轮 helper 时，Ghidra 就找到了 1,120 个鼠标函数、268 个 CPUAPP 函数、644 个接收器 CPURAD 函数。随后发现还有四类入口缺失，逐轮补齐：

1. **raw Thumb 指针**：扫描 raw 镜像中指向可执行映射区间、且不在当前任何函数体中的奇数 Thumb 指针。第一轮新增 323/113/249 个入口候选；后续又补出对应复制源和个别指针。
2. **直接调用未解析**：从 `unresolved-code-references.tsv` 中取 `UNCONDITIONAL_CALL` 目标，补为入口。
3. **未归属代码中经反汇编确认的函数 prologue**：对 Ghidra 已反汇编但不在函数里的指令簇、以及未解码字节中符合 Thumb `push {...lr}`/`push.w {...lr}` 且附近有合法返回/控制流的地址，逐个核对后加入 seed。
4. **boot-copy 源和运行时目标的双向 entry**：对每个已有的 RAM 函数入口，映射到 flash 复制源；对每个 flash 复制源函数入口映射回 RAM 目标。这样复制源和实际执行的 SRAM 副本都能被 Ghidra 单独呈现，不把“复制源未执行”误当成“镜像里不存在”。
5. **最终审计迭代**：每轮重跑 `SeedStock -> analysis -> ExportDecompiled -> AuditCoverage -> ListUnassigned`，再用 `expand_seeds.py` 扫描。最终 seed 总数为：鼠标 **869**、接收器 CPUAPP **121**、接收器 CPURAD **524**，合计 **1,514**。剩余 1,717 个函数由 Ghidra 从这些 seed 的调用、引用和函数分析自行发现。

最终 `expand_seeds.py` 收敛：没有新的 raw Thumb 指针、未解析直接调用或复制对应入口。

### 3.3 最终审计结果

- 鼠标：`instructions=67,388`，`instruction_bytes_outside_functions=0`，`unresolved_code_references=0`，`ListUnassigned=0`。
- 接收器 CPUAPP：`instructions=11,957`，函数外指令 `0`，未解引用 `0`，`ListUnassigned=0`。
- 接收器 CPURAD：`instructions=31,950`，函数外指令仅 **10 B / 5 条**（`0xe0c3200`–`0xe0c320a`），未解引用 `0`。这段字节以 `ldr`、`lsrs` 和 `udf #0xf3` 开头，紧接在已反编译的小函数 `0xe0c30a0` 后，形态是内嵌数据/字面量被误识别，不像合法 Thumb 函数；没有把它伪造成函数。
- 鼠标 16 个、接收器 0 个未归属字节中的 `push`-like 序列，逐项检查后是 jump table/literal 数据或与复制源对应的数据值（例如 `0xe06b1f0` 在 `wheel_worker` 的字面量/跳转表区，`0xe07a31c…` 是重复指令样式数据，`0xe08a538` 是数据区）；没有被冒充成函数。
- `unresolved-code-references.tsv` 三份均为 0 行数据。残留的“无函数指令”只有上述接收器 5 条数据误识别。

## 4. 全固件函数和覆盖明细

### 4.1 各镜像函数数

| 镜像 | 函数 | Thunk | C 文件 | C 字节 | 带警告的 C 文件 | 警告行 |
|---|---:|---:|---:|---:|---:|---:|
| mouse_cpurad | 1,663 | 134 | 1,663 | 1,753,689 | 332 | 737 |
| receiver_cpuapp | 442 | 10 | 442 | 382,905 | 46 | 109 |
| receiver_cpurad | 1,126 | 94 | 1,126 | 937,568 | 209 | 331 |
| **合计** | **3,231** | **238** | **3,231** | **3,074,162** | **587** | **1,177** |

每函数 C 片段保存在 `ghidra-output/<role>/functions/<entry>.c`；完整函数表在 [`ALL-FUNCTIONS.tsv`](ALL-FUNCTIONS.tsv) 和 [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md)。`functions.tsv` 还包含每个函数的多段 body range、递归 thunk 标志、decompile 结果和错误信息（所有函数 error 为空）。

### 4.2 各内存块覆盖

`coverage-by-block.tsv` 的 `other_bytes` 是 Ghidra 函数体/指令之外的 raw 字节，不等于全部都是数据，但至少不是本次声明的已反编译函数代码。

| 镜像/块 | 大小 | 函数体字节 | 指令字节 | `other_bytes` |
|---|---:|---:|---:|---:|
| mouse raw `0x0e067000`–`0x0e091ea4` | 175,780 | 150,000 | 149,998 | 25,780 |
| mouse copy `0x23001c58` | 19,848 | 18,046 | 18,046 | 1,802 |
| mouse copy `0x230069e0` | 11,160 | 4,728 | 4,726 | 6,432 |
| receiver CPUAPP raw | 43,076 | 31,442 | 31,442 | 11,634 |
| receiver CPURAD raw | 93,572 | 74,492 | 74,502 | 19,070 |
| receiver CPURAD copy `0x230017a0` | 8,768 | 7,598 | 7,598 | 1,170 |
| receiver CPURAD copy `0x230039e0` | 8,320 | 694 | 694 | 7,626 |

注：Ghidra 的 body range 可能比指令字节多几字节（含节对齐/填充），所以“函数体字节”和“指令字节”可能差 1–10 B。

### 4.3 已知入口的全覆盖核对

- V5 `master.json` 的 **176/176 鼠标入口**、**60/60 接收器 CPURAD 入口**都是最终 Ghidra 函数入口，见 [`evidence/known-entry-coverage.json`](evidence/known-entry-coverage.json)。
- 第一轮发现并单独建册的 **205/205 鼠标 helper**、**63/63 接收器 CPURAD helper**同样全部是最终函数入口。
- 因此“236 + 268 = 504 个已知普通/直接 helper 根”全都进入这次全量 C 导出；另外 Ghidra 在这一基础上发现并反编译了约 **2,727 个**其余函数/ thunk/复制对应体。

## 5. Ghidra 反编译质量与警告

3,231 个函数都生成了 C，但 **587 个 C 文件（18.2%）至少含一条 Ghidra 警告**，共 1,177 条。主要类别如下（完整分类在 [`evidence/decompiler-warnings.json`](evidence/decompiler-warnings.json)）：

| 警告类别 | 条数 |
|---|---:|
| Could not recover switch/jump table | 380 |
| Treating indirect jump as call | 380 |
| Globals overlap smaller symbols | 154 |
| Do-nothing infinite loop block | 82 |
| Bad instruction data in control flow | 71 |
| Bad instruction truncation | 71 |
| Removing unreachable block | 21 |
| 函数不返回标记 | 15 |
| Type propagation not settling | 2 |
| Possible PIC construction | 1 |

这些警告意味着：

- 某些函数含未完全恢复的间接跳转/switch，Ghidra 用保守的间接调用/跳转处理；C 仍是 Ghidra 的伪代码，不是原厂源代码。
- 少数函数含“bad instruction / truncating control flow / unreachable block”标记；相关原件是数据、对齐或反汇编边界异常，应当以 `functions.tsv` 的 body ranges 和日志复核。
- 因此「每函数有 C 文件」不等于「每函数达到可无警告重新编译的 C 质量」。本次的目标是**全固件范围的反汇编和 Ghidra 伪代码导出**，不是证明编译器级等价。

## 6. 仍然缺失、无法由本次静态工作证明的部分

1. **鼠标 CPUAPP**：目标清单声明平台为双核，但其注册的鼠标镜像只有 CPURAD；原厂鼠标安装包内也只有一份 CPURAD HEX。仓库内 `ORCUS_0.0.1.9_ZERO-*.json` 和 `STOCK-IMAGE-COVERAGE` 同样记录 `separate_mouse_cpuapp_in_package: false`。本机可读取输入中没有独立的鼠标 CPUAPP 镜像，无法对它反编译；仅凭这些文件也不能判断运行时是否使用 CPUAPP。除非提供鼠标 CPUAPP 的独立明文镜像，否则不能声称“鼠标侧所有 CPUAPP 固件已完成”。
2. **接收器 R38 等实验变体**：R38 是 W88/R38 实验衍生版（CPUAPP 保持 stock、CPURAD 被修改），其 manifest 记录的 CPURAD 明文 SHA-256 为 `690af5fe…`，不在本机可读 HEX 中；本报告锁定的是原厂 stock 0.0.1.9（`3c78ed55…`），不把 R38 等修改版纳入 stock 统计，也不对其精确字节作反编译声明。
3. **不可达/无任意引用的叶函数**：Ghidra、向量/调用/指针扩展和 prologue 审计已经把“可证明的代码入口”补齐，且没有未解分支/调用；但在没有符号表/链接 map 的 raw 固件中，无法数学证明未分类数据里绝对不存在一个既不调用、也不被引用、且不匹配任何已知 prologue 模式的死代码片段。报告只声称所有被证实为代码的区段均已归属函数并导出 C。
4. **物理行为未测**：本次没有设备 I/O、USB/RF 实测、刷机、实际延迟或时序测量。Ghidra C 输出不替代 sensor/USB/RF 行为证据。

## 7. 复现

在 `whole-firmware` 目录：

```powershell
# 1) 生成 raw binary 和 base seeds（需要仓库的固定 HEX）
python -B build_seeds.py

# 2) 用 Ghidra 12.2 + JDK 25 逐镜像分析、导入复制块、过滤 seed、导出 C
#    （Ghidra 路径可按本机设置；headless 命令见 logs/final_*.log 与 run 记录）
python -B expand_seeds.py
python -B summarize.py
python -B audit_input_provenance.py
```

Ghidra 使用的三个正式 headless 调用（每镜像一份）为：

```text
analyzeHeadless <project_dir> <role> -process <role>.bin \
  -scriptPath ghidra_scripts \
  -postScript ExportDecompiled.java <role-output-dir> \
  -postScript AuditCoverage.java <role-output-dir> \
  -postScript ListUnassigned.java <role-output-dir>/unassigned-clusters.tsv
```

脚本源码：`ghidra_scripts/SeedStock.java`（首轮导入 seed 和 boot-copy）、`ExportDecompiled.java`、`AuditCoverage.java`、`ListUnassigned.java`。种子生成/扩展脚本为 [`build_seeds.py`](build_seeds.py) 与 [`expand_seeds.py`](expand_seeds.py)；汇总为 [`summarize.py`](summarize.py)；输入盘清/安装包哈希审计为 [`audit_input_provenance.py`](audit_input_provenance.py)。

所有派生文件及 C 文件均在本目录；原 HEX、旧 V5、旧研究目录未修改。
