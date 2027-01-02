# whole-firmware — ORCUS 可读取镜像全量反编译

这是 [DEEPSEEK-STOCK-LAB](../README.md) 中专门用于**全固件**（不是 V5 有限入口）的第二阶段目录。上一阶段的 [REPORT.md](../REPORT.md) 只覆盖普通 236 个入口和 268 个 helper，不能等同于全固件。

## 结果速览

- 所有三份可读取的原厂 0.0.1.9 镜像：鼠标 CPURAD、接收器 CPUAPP、接收器 CPURAD。
- Ghidra 12.2 headless 发现并反编译 **3,231 个函数**，生成 **3,231 个 C 文件**（约 3.07 MB 伪 C）、**111,295 条指令**。
- 鼠标 CPURAD：1,663 函数；接收器 CPUAPP：442 函数；接收器 CPURAD：1,126 函数。
- 236 个 V5 入口、268 个第一轮 helper **全部**包含在最终函数入口中。
- 未解析代码引用：**0**。鼠标和 CPUAPP 没有函数外已反汇编指令；接收器 CPURAD 仅余 5 条（10 B）像内嵌数据被误识别的指令（`0xe0c3200`–`0xe0c320a`），未伪造成函数。
- **鼠标 CPUAPP 的独立可读 stock 镜像缺失**：目标清单的鼠标 role 只有 CPURAD，原厂鼠标安装包内也只有 1 个 CPURAD HEX；因此不能宣称鼠标侧所有 CPUAPP 固件都已反编译。

## 文件

| 文件/目录 | 用途 |
|---|---|
| [`WHOLE-FIRMWARE-REPORT.md`](WHOLE-FIRMWARE-REPORT.md) | 总报告：输入、Ghidra 流程、发现迭代、覆盖、警告和缺失项 |
| [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md) | 3,231 个函数的可浏览索引，C 链接直接打开对应伪代码 |
| [`ALL-FUNCTIONS.tsv`](ALL-FUNCTIONS.tsv) | 统一机器目录（角色、入口、名称、body ranges、thunk、警告、别名、C 路径） |
| [`evidence/whole-summary.json`](evidence/whole-summary.json) | 机器统计、逐块覆盖、复制函数对应数、缺失输入和限制 |
| [`evidence/decompiler-warnings.json`](evidence/decompiler-warnings.json) | Ghidra 警告分类统计 |
| [`evidence/known-entry-coverage.json`](evidence/known-entry-coverage.json) | V5 236 与 helper 268 的最终函数入口覆盖数 |
| [`evidence/input-provenance.json`](evidence/input-provenance.json) | 原厂安装包内 HEX 哈希、53 个 HEX/168 个 ZIP/1,401 个 EXE 的输入盘清和缺失 mouse CPUAPP 的范围证据 |
| `ghidra-output/<role>/functions/` | 每函数一个 Ghidra 伪 C 文件（共 3,231 个） |
| `ghidra-output/<role>/functions.tsv` | Ghidra 原始逐函数导出清单（名称、body ranges、thunk、decompile 状态） |
| `ghidra-output/<role>/coverage-by-block.tsv` | raw 与 boot-copy 块的人工可读覆盖 |
| `ghidra-output/<role>/coverage-summary.txt` | 每镜像单行覆盖统计 |
| `ghidra-output/<role>/unassigned-clusters.tsv` | Ghidra 中不属于任何函数的已反汇编指令簇 |
| `ghidra-output/<role>/unresolved-code-references.tsv` | 未解析的调用/跳转引用（最终三份均只有表头） |
| `ghidra_scripts/` | SeedStock / ExportDecompiled / AuditCoverage / ListUnassigned Java 脚本 |
| [`build_seeds.py`](build_seeds.py)、[`expand_seeds.py`](expand_seeds.py) | 入口种子生成、raw Thumb 指针/未解析调用/prologue/复制对应体扩展 |
| [`summarize.py`](summarize.py) | 统一索引、统计和清理过期 C 文件 |
| [`audit_input_provenance.py`](audit_input_provenance.py) | 只读解析两份原厂安装包并核对可读输入来源边界 |
| [`verify_whole.py`](verify_whole.py) | 全固件交付校验 |
| `inputs/` | 三份 raw `.bin`（由固定 HEX 转换，地址保持原值） |
| `seeds/` | 最终每镜像 seed CSV、copy CSV、扩展报告 |
| `logs/final_*.log` | 三镜像最终 Ghidra 分析与导出日志 |

## 复现顺序

需要 **JDK 25** 和 **Ghidra 12.2**；本次安装于临时目录，未写入 lab。建议设置：

```powershell
$env:JAVA_HOME = '<jdk-25>'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
$ghidra = '<ghidra_12.2_PUBLIC>'
```

1. `python -B build_seeds.py`：生成 raw bin、基础 seed、copy CSV。
2. 用 `SeedStock.java` 作为 `-preScript`、三个导出/审计脚本作为 `-postScript`，对每个镜像做一次 headless 分析（参考 `WHOLE-FIRMWARE-REPORT.md` 第 7 节）。
3. `python -B expand_seeds.py`：加入 raw Thumb 指针、未解析调用、验证过的函数 prologue、复制对应体。
4. 重复第 2、3 步直到 `expand_seeds.py` 不再新增 seed；本次共到 869/121/524 个 seed。
5. `python -B summarize.py` 生成统一索引和统计。
6. `python -B audit_input_provenance.py` 只读解析原厂安装包并生成输入来源证据。
7. `python -B verify_whole.py` 做交付一致性校验。

本目录中的 `inputs`、`seeds`、`ghidra-output` 和日志都是最终可读证据；旧的中间日志已清理。Ghidra 临时工程不放在 lab 中。
