# W205 有线鼠标回退

仅适用于 37B0:0042。接收器无需刷写。可在发布目录运行 `python.exe Tools/w167_diag.py stop` 暂停至下次启动，或运行 `python.exe Tools/w167_diag.py reinit --yes` 重放配置。

本版基于 W204（已验证自动开启正常），修复了 mode 2 中断风暴与 0x10 重试。若更新失败或鼠标无法使用：先结束所有残留升级器进程、鼠标断电重插，再用本目录的 STOCK-mouse.exe（原厂 0.0.1.9）或 ORCUS-H20-W204-MOUSE-ONLY.exe 重刷恢复。刷写过程中保持 USB 连接。
