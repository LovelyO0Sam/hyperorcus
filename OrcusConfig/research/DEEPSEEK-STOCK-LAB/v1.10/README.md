# v1.10 — ORCUS / Crystal 1.10 官方固件反编译

本目录是 [DEEPSEEK-STOCK-LAB](../README.md) 的 1.10 阶段，与 0.0.1.9 的全量基线 [`whole-firmware`](../whole-firmware/README.md) 对照。输入来自 `D:\Orcus\1.10` 的两份官方安装器；安装器只读解析，从未运行。

## 结果速览

- 提取出 3 份官方固件：鼠标 CPURAD、接收器 CPUAPP、接收器 CPURAD。鼠标安装包仍**只有 CPURAD**，没有独立 CPUAPP 镜像。
- Ghidra 12.2 对 1.10 可读镜像导出 **3,231 个函数对象、3,231 份伪 C、111,046 条指令、286,194 指令字节**；函数外反汇编 10 字节（接收器 CPURAD 的 5 条数据形态指令），未解析代码引用 0。
- 接收器 CPUAPP 与 0.0.1.9 **逐字节相同**；接收器 CPURAD 只差函数体外 1 个数据字节：`0x0E0B3101` 的 `0x09 → 0x0a`，对应 `0x0E0B3100` 字从 `0x36000901 → 0x36000A01`。没有接收器指令变化。
- 鼠标 CPURAD 是本次全新分析：raw 增长 240 B 至 176,020 B，1,663 个函数对象；确认新增 CPUAPP 校验/条件写补丁路径，并删除关机路径的两条状态写。完整证据见 [`REPORT.md`](REPORT.md)。

## 1.10 的主要新发现

鼠标 CPURAD 新增的链由 `0x0E06C350`（CRC-32）、`0x0E06C394`（写入并验证）、`0x0E06C3C4`（检查与编排）、`0x0E080382`、`0x0E080396` 组成。初始化函数从旧 `0x0E06E840` 对应到新 `0x0E06E864`，后者新增一次对 `0x0E06C3C4` 的调用。

静态代码识别 `0x0E030000–0x0E037F00` 中的两种 16 字节签名，按签名选择 CRC-32 期望值，并可在 CRC 匹配后写：

- `0x0E0349C0` ← `0x0E089F63` 的 16 字节；
- `0x0E037F00` ← `0x0E089F83` 的 96 字节；
- `0x0E1FF7F0` ← 16 字节记录（magic `0x43505546`、计数上限 3、另两字 `-1/-1`），写后验证。

状态写到 `0x2300E1BB`。平台资料将 `0x0E030000–0x0E037F00` 标为应用核 CPUAPP 程序区；因此该路径可合理描述为**启动时的 CPUAPP 识别、条件补丁及尝试计数记录**。原厂未提供 1.10 发布说明或符号，不能把该功能名、补丁效果或修复目的当成已证明事实，也没有硬件执行验证。

关机路径中，旧 `0x0E06D538` 把对象 `+0x44` 和 `+0x20044` 写成 1，新 `0x0E06D56C` 删除这两条写并保留相邻调用序列。其业务后果未验证。

## 输入与缺口

| 镜像 | 包内成员 | raw 字节 | HEX SHA-256 |
|---|---|---:|---|
| mouse_cpurad | 鼠标 `1.hex` | 176,020 | `1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244` |
| receiver_cpuapp | 接收器 `1.hex` | 43,076 | `d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1` |
| receiver_cpurad | 接收器 `2.hex` | 93,572 | `c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a` |

安装器是 .NET PE，固件在 RCDATA `HSTXVI01`；解析层为 `XVIH → HSZ1/raw DEFLATE → XVIZ ZIP → XVI1 → Intel HEX`。全部 HMAC 验证通过；密码派生、salt、哈希和成员清单在 [`evidence/extraction.json`](evidence/extraction.json)。

**鼠标 CPUAPP 仍不可读，也未反编译。** 1.10 鼠标安装包和配置只声明一个 CPURAD，另对全仓 500 个 `.hex` 的地址覆盖扫描及鼠标 CPUAPP 向量特征扫描均未找到该二进制。新增 CPURAD 会校验/写 CPUAPP 区域，但不能替代 CPUAPP 输入；因此本目录只覆盖当前可读的三个 stock 角色，不宣称鼠标双核全部程序已完成。

## 文件

| 文件/目录 | 用途 |
|---|---|
| [`REPORT.md`](REPORT.md) | 完整中文报告：输入、提取、Ghidra 流程、fresh-run 复用决策、覆盖/警告、逐项更新、证据分级和限制 |
| [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md) | 3,231 个函数的浏览索引；每个入口链接到对应伪 C |
| [`ALL-FUNCTIONS.tsv`](ALL-FUNCTIONS.tsv) | 角色、入口、名称、body ranges、thunk、警告、C 路径的统一机器目录 |
| [`evidence/v110-summary.json`](evidence/v110-summary.json) | 最终统计、逐块覆盖、缺失输入和限制 |
| [`evidence/version-diff.json`](evidence/version-diff.json) | 逐镜像字节/函数差异、新增路径常量/写入、函数映射统计 |
| [`evidence/mouse-1.09-to-1.10-functions.tsv`](evidence/mouse-1.09-to-1.10-functions.tsv) | 1,266 个高置信鼠标函数映射（1,255 个归一化指令序列相同、11 个不同） |
| [`evidence/extraction.json`](evidence/extraction.json) | 官方安装器、加密/压缩层和输入哈希证据 |
| [`evidence/decompiler-warnings.json`](evidence/decompiler-warnings.json) | Ghidra 警告分类统计 |
| [`ghidra-output`](ghidra-output) | 三个角色的每函数伪 C、`functions.tsv`、coverage 审计和未归属/未解析清单 |
| [`ghidra_scripts`](ghidra_scripts) | SeedStock / ExportDecompiled / AuditCoverage / ListUnassigned |
| [`inputs`](inputs) | 三份 HEX、随之生成的 raw bin 和安装包元数据快照 |
| [`seeds`](seeds) | 最终鼠标 575 seeds、接收器导入 seeds 和 boot-copy 清单 |
| [`logs`](logs) | 提取、迭代、最终鼠标、接收器 fresh-run 和复用基线运行日志 |
| [`VERIFY.txt`](VERIFY.txt) | 验证摘要 |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | 本目录交付文件的递归 SHA-256 清单 |

## 反编译产物与复用说明

最终输出统计为：

| 角色 | 函数 | Thunk | 指令 | 指令字节 | 函数外字节 | C 文件 | 警告文件/行 |
|---|---:|---:|---:|---:|---:|---:|---:|
| mouse_cpurad | 1,663 | 132 | 67,139 | 171,958 | 0 | 1,663 | 362 / 889 |
| receiver_cpuapp | 442 | 10 | 11,957 | 31,442 | 0 | 442 | 46 / 109 |
| receiver_cpurad | 1,126 | 94 | 31,950 | 82,794 | 10 | 1,126 | 209 / 331 |

鼠标由本次全新 Ghidra 分析生成。接收器代码与基线相同，最终 `ghidra-output/receiver_*` **逐文件复用 0.0.1.9 已验证输出**：fresh-run 的 CPUAPP 入口/覆盖一致，但接收器 CPURAD 有两个 RAM 副本函数（`0x23002B8C`、`0x23002360`）未重新挂回完整 switch 体，导致自动分析局部覆盖下降；它们的 flash 源函数仍完整。为避免把分析波动当成固件变化，复用了更完整的基线树。fresh-run 汇总/TSV 在 `evidence/fresh-receiver-*`，不是最终交付伪 C 的来源。

这些是 Ghidra 函数对象而非原厂高级功能计数；617 个 C 文件含警告，伪 C 不是源码。函数映射只覆盖 1,266 个高置信 anchor，未映射的 143/145 个不代表全部新增或删除。

## 复现

工具：Python 3、`pefile`、`cryptography`、`capstone`；Ghidra **12.2_PUBLIC** 和 **JDK 25**（本次安装在 `%TEMP%`，未纳入 lab 交付）。

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\DEEPSEEK-STOCK-LAB\v1.10

python -B extract_v110.py       # 只读 D:\Orcus\1.10；写入 inputs/、evidence/
python -B prepare_v110.py       # 校验 raw、生成基础 seeds 和 copies
python -B import_legacy_unchanged_seeds.py

# Ghidra：SeedStock -> auto-analysis -> 导出/审计；expand_v110.py 迭代补 seeds。
# 最后一次成功鼠标日志为 logs/final_mouse_cpurad.log；本次最终 575 个鼠标 seed。
python -B expand_v110.py --roles mouse_cpurad

python -B summarize_v110.py
python -B compare_v110.py
python -B verify_v110.py
```

`extract_v110.py` 自己实现更新器容器格式，不需要执行安装器。分析流程见 [`REPORT.md`](REPORT.md) 第 3 节；可直接改用的 `analyzeHeadless` 调用模板见第 7 节。日志记录了实际脚本参数和结果，但没有保存完整命令行。重跑 Ghidra 会覆盖输出，接收器还可能遇到上面的自动分析退化，必须保留/恢复已验证基线树后再运行 `verify_v110.py`。

日志角色：

- `final_mouse_cpurad.log`：1.10 鼠标最终 fresh 分析（由最终迭代日志定名）。
- `fresh_receiver_*.log`：接收器代码的本次 fresh-run，只用于比对/审计。
- `reused_baseline_receiver_*.log`：最终接收器输出所对应的 0.0.1.9 基线运行日志副本。
- `initial_*`、`iter2_*`、`iter3_*`、`expand_*.log`：入口发现和收敛的中间审计，不是最终 C 输出日志。

所有原始 HEX、旧 `whole-firmware` 结果、旧 V5 和既有研究目录均只读未改；新增交付只在本目录。
