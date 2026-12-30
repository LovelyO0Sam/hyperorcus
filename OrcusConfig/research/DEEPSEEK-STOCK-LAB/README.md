# DEEPSEEK-STOCK-LAB

独立的 ORCUS / Crystal 原厂固件静态反编译实验室，覆盖 0.0.1.9 与 1.10。输入和旧研究只读；本目录的研究阶段不会修改 `STOCK-FUNCTION-MAP-MASTER-V5`、旧报告、输入 HEX 或设备。

> **范围更正（重要）**：本页表格和第一轮 `REPORT.md` 描述的是 V5 的 236 个普通入口及 268 个直接 helper，**不是整个固件**。全量可读镜像分析结果单独放在 [`whole-firmware`](whole-firmware/README.md)，总报告为 [`whole-firmware/WHOLE-FIRMWARE-REPORT.md`](whole-firmware/WHOLE-FIRMWARE-REPORT.md)：3 份可读镜像、3,231 个 Ghidra 函数已生成逐函数 C；鼠标 CPUAPP 因缺少独立可读镜像仍未覆盖。

## 快速入口

| 文件 | 用途 |
|---|---|
| [`REPORT.md`](REPORT.md) | 总报告：方法、236 条入口的恢复口径、相对 V5 的增量、7 条 V5 跨度复核和未决限制 |
| [`FUNCTION-INDEX.md`](FUNCTION-INDEX.md) | 全部 236 个入口的地址、别名、V5 类型、恢复跨度、指令数、跳转表和共享关系 |
| [`DECOMPILED-RECEIVER.md`](DECOMPILED-RECEIVER.md) | 接收器重点函数的 C 风格伪代码：ring、速率、替代环、worker、source FIFO、分配器、USB class |
| [`DECOMPILED-MOUSE.md`](DECOMPILED-MOUSE.md) | 鼠标重点函数的 C 风格伪代码：完整 20 路事件 worker、Group-0/1 dispatcher、motion 重叠入口、USB helper |
| [`SUPPLEMENTAL-HELPERS.md`](SUPPLEMENTAL-HELPERS.md) | V5 之外直接调用 helper 的代表性反编译（队列、调度、atomic、位查询等） |
| [`HELPER-CANDIDATES.md`](HELPER-CANDIDATES.md) | 268 个一级直接调用 helper 候选的索引 |
| [`DISASSEMBLY-MOUSE.md`](DISASSEMBLY-MOUSE.md) | 176 个鼠标入口根的可验证完整汇编 |
| [`DISASSEMBLY-RECEIVER.md`](DISASSEMBLY-RECEIVER.md) | 60 个接收器入口根的可验证完整汇编 |
| [`stocklab.py`](stocklab.py) | 只读镜像装载、严格 HEX 解析、Capstone Armv8-M Thumb CFG/跳转表恢复 |
| [`recover.py`](recover.py) | 确定性生成所有证据、索引和汇编 |
| [`discover_helpers.py`](discover_helpers.py) | 从 236 个入口的直接 BL 目标中生成 helper 候选目录 |
| [`evidence/recovery.json`](evidence/recovery.json) | 完整机器目录，含每个入口的地址集合、调用、返回、尾转移、字面量、表、V5 关系和共享关系 |
| [`evidence/summary.json`](evidence/summary.json) | 计数、并集、表统计、V5 跨度复核摘要 |
| [`evidence/tables.json`](evidence/tables.json) | 21 个 TBB/TBH/pointer table 的逐 case 目标 |
| [`evidence/helper-candidates.json`](evidence/helper-candidates.json) | 268 个一级 helper 候选（鼠标 205、接收器 63）的地址、范围、指令、表和调用关系 |
| [`evidence/v5-span-audit.json`](evidence/v5-span-audit.json) | V5 局部 interval 越过本次 CFG 闭合体的 7 个案例 |
| [`verify_all.py`](verify_all.py) | 哈希、计数、确定性和不变量复跑 |
| [`test_stocklab.py`](test_stocklab.py) | 针对关键函数、表和边界的单元测试 |
| [`VERIFY.txt`](VERIFY.txt) | 最近一次验证的确定性摘要 |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | 除自身外交付文件的 SHA-256 清单 |
| [`whole-firmware/WHOLE-FIRMWARE-REPORT.md`](whole-firmware/WHOLE-FIRMWARE-REPORT.md) | 第二阶段的**全可读镜像**反编译报告与 3,231 个函数结果 |
| [`whole-firmware/README.md`](whole-firmware/README.md) | 全固件 Ghidra 阶段入口、脚本、覆盖和限制 |
| [`v1.10/REPORT.md`](v1.10/REPORT.md) | 1.10 官方固件全量反编译与 0.0.1.9 对比：输入、Ghidra 统计、CPUAPP 校验/补丁路径、限制 |
| [`v1.10/README.md`](v1.10/README.md) | 1.10 阶段入口、文件表、fresh-run 复用说明和复现命令 |

## 复跑

在 PowerShell 中：

```powershell
python -B recover.py
python -B discover_helpers.py
python -B test_stocklab.py
python -B verify_all.py
```

不需要设备、网络、刷机或 USB。依赖只有 Python 3.13、已安装的 `capstone`，以及仓库中固定哈希的两份原厂 HEX。

## 第一阶段普通入口结果（不是全固件）

V5 的 236 个普通入口/边界中，原 56 个无跨度地址全部得到闭合 CFG 范围，原 155 个有限前缀/块中 107 个扩展到闭合，21 个外部边界补到了可读静态包装；共恢复 12,693 条指令、21 个跳转表。另册索引了 236 之外、由普通入口直接调用发现的 268 个 helper 候选（6,999 条指令），并人工反编译了其中 11 个边界清楚者。这些数字是控制流恢复，不是整个固件的完整反编译百分比。

## 第二阶段全可读镜像结果

对鼠标 CPURAD、接收器 CPUAPP、接收器 CPURAD 三份可读 stock 镜像：Ghidra 12.2 发现并反编译 **3,231 个函数**（鼠标 1,663、接收器 CPUAPP 442、接收器 CPURAD 1,126），写出 **3,231 个 C 文件**、111,295 条指令；V5 的 236 个入口和第一轮 268 个 helper 全部在这些函数入口中。目标清单和两份原厂安装包都确认注册 stock 只有这三个镜像角色；全仓输入盘清（53 个 HEX、168 个 ZIP、1,401 个 EXE）也未发现鼠标 CPUAPP 输入，详见 [`whole-firmware/evidence/input-provenance.json`](whole-firmware/evidence/input-provenance.json)。鼠标 CPUAPP 独立镜像缺失，因此仍不能称为“整颗双核设备的所有固件”。

## 第三阶段 1.10 官方固件与版本对比

1.10 的两份官方安装器仍是 .NET PE，但固件容器改为 `HSTXVI01 → XVIH → HSZ1/raw DEFLATE → XVIZ ZIP → XVI1 → HEX`；全部 HMAC 验证通过，安装器未运行。提取出的可读角色仍为 3 个：鼠标 CPURAD、接收器 CPUAPP、接收器 CPURAD。鼠标安装包仍只有 CPURAD，没有独立 CPUAPP 镜像。

Ghidra 12.2 最终输出 **3,231 个函数对象、3,231 份伪 C、111,046 条指令**（鼠标 1,663、CPUAPP 442、接收器 CPURAD 1,126）。鼠标由本次全新分析；接收器与 0.0.1.9 仅相差 0 个和 1 个函数体外数据字节，因此最终接收器输出树复用已验证基线，fresh-run 审计差异单独保留。

可证实的更新集中在鼠标 CPURAD：新增 `0x0E06C350`/`0x0E06C394`/`0x0E06C3C4` 等组成的 CPUAPP 区域签名/CRC 校验、条件写入和 16 字节记录更新路径；启动初始化新增对 `0x0E06C3C4` 的调用；关机路径删除对象 `+0x44` 与 `+0x20044` 的两条状态写。接收器 CPUAPP 逐字节未变，接收器 CPURAD 仅 `0x0E0B3100` 数据版本字从 `0x36000901` 变为 `0x36000A01`，无指令变化。完整证据、函数映射和未决项见 [`v1.10/REPORT.md`](v1.10/REPORT.md)。
