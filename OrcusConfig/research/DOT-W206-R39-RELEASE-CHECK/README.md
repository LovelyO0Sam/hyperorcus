# W206/R39 恢复索引（只读，不是新固件）

请先确认目标设备和发行包身份，勿双击任何文件来“验证”。在本目录运行 `C:\Users\root\AppData\Local\Programs\Python\Python313\python.exe -B verify_release.py`。只读文件和哈希，不使用 USB、不调用升级器。运行 `-B test_release.py` 执行检查用例。无需安装额外依赖。

## 已确认的发布问题及替代位置

以下路径均相对 OrcusConfig 的 **release/**：
- W206 的 Recovery/README.md 第 5 行指向同目录 W205，但发布脚本只复制 W204。真实 W205 位于 **W205-R38-EXPERIMENTAL/Mouse/ORCUS-H20-W205-MOUSE-ONLY.exe**。用户报告实机正常的是 W204，不自动把 W205 当作已实测。
- W205、W206 的主 README 第 24 行均称 W202 在本包 Recovery，实际只在 **W204-R38-EXPERIMENTAL/Recovery/ORCUS-H20-W202-MOUSE-ONLY.exe**。这不是建议降回 W202。
- 已报告验证的鼠标回退版本 W204 在 **W206-R38-EXPERIMENTAL/Recovery/ORCUS-H20-W204-MOUSE-ONLY.exe**，与 W204 自身发布包逐字节相同。W204 的用户记录仅证明相关设备/配置在该次运行中正常；原始发布清单 hardware_tested=false 未追记，不单独证明光学曝光锁定。
- R39 的 R38 回退位于 **R39-CRCOK-RECEIVER-EXPERIMENTAL/Recovery/CRYSTAL-8K-R38-RECEIVER-ONLY.exe**，与 W166-R38 包内同名更新程序、配套 HEX 分别相同。不能按相近文件名替换，也没有验证 W206+R39 配对或回退一定成功。
- W206/Recovery 内的 STOCK-mouse.exe、STOCK-receiver.exe 和 R39/Recovery 的 STOCK-receiver.exe 有清单哈希，但不是 bin/stock 下厂商原始 EXE 的相同字节，不能称为完全相同的原始安装包。这个差异本身不说明内含镜像不同。两份厂商基线安装包（相对 **OrcusConfig/**）：
  - bin/stock/LAMZU ORCUS H20 8K Mouse 00.00.01.09 Fac 37B0 0042 1 20261018_15_45_21.exe
  - bin/stock/LAMZU Crystal 8K Receiver 00.00.01.09 Fac 37B0 0036 2 20261018_15_45_21.exe

鼠标目标 37B0:0042，接收器目标 37B0:0036；不要互换。设备保持稳定时不用重刷。升级器显示 fail 或设备超时时，先用单个已知设备做只读版本/状态核对，保留日志；超时和计数器外观都不能单独识别具体固件，不能靠多次刷新来排除。回退前确认稳定供电、正确的目标设备、更新器未在写入，并使用厂商支持的恢复流程；若不能正常枚举，不自行强制刷入。此审计未执行设备读写、更新或恢复。

## 如何读结果

四个校验列表与脚本内固定摘要对比；核对每个文件（含清单）、文件集合、manifest 内的 sha256 映射、两个原厂安装包的基线哈希、回退副本与来源。哈希说明与此快照一致，不证明厂商签名、兼容性或刷写安全。只要三处文档引用尚未修正，正常输出会同时显示 byte_integrity=PASS 和 documented_local_recovery=INCOMPLETE。用 --strict-local-recovery 时，这种情况退出 2；文件本身变更/缺失则退出 1。没有更新或覆盖原有发布文件。
