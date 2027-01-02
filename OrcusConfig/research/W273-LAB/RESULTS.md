# W273 离线验证记录

[使用与回退](README.md)

协议 `0x0255`，配置器 1.55。**未实机验证，未镜像构建**（source-only 无原厂 hex/pair.py）。

- `test_events273.py`（poll-accurate 端点状态机）：单次大 push 时 W272 产生 1 票偏移投票，W273 为 0（总票 38→37，少一票换无污染）；慢性大 push 两版均无偏移票；干净流 38 票。合并循环饱和/lift 丢弃等价断言通过。
- Keystone 汇编：`deadline273` 252B、`rescue273` 24B、`enqueue273` 60B、`merge273` 52B；`edge264` 默认/钳制模式 376B 不变，carryover 模式 392B（+16B）。
- py_compile 全部改动文件通过。池 alloc 需构建机打印 `b.pools` 最大块确认；生产者拆分正是为碎片容忍。历史镜像 W253–W272 应逐字节不变。

```powershell
Push-Location ../../research/W273-LAB; python build273.py; python test_events273.py; Pop-Location
Push-Location ../../h20-driver; python build_driver.py --w273; python test_driver.py --w273
powershell -NoProfile -File test_r1_w273.ps1; Pop-Location
```
