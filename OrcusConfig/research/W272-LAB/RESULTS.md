# W272 离线验证记录

[使用与回退](README.md)

协议 `0x0254`，配置器 1.54。**未实机验证，未在本机完成镜像构建**：仓库 source-only，原厂 `mouse_cpurad.hex` 与 `pair.py` 不在仓库内。

## advance 延迟静态分析

TIMER tick=16MHz，周期 1997 tick=124.8125µs，slew 在 1991/1997/2003 间调整；CPU 320MHz，1 tick=20 周期。戳为 capture 在 16MHz 域执行时刻，ISR 入口延迟已含在戳内。戳→发布：守卫 ready→late 尾约 40 条（含 3 外设读 1 外设写）、hw_advance DMA 编程约 17 条、GPIO/route/发布约 13 条、轮询观察约 4 条，合计约 74 条；周期估算约 150（区间 100–240）=7.5 tick（5–12），另加跨域同步 1–2 tick。模型 ADVANCE=12 在估算上端，属合理非保守最坏；主导不确定项 DSB/外设停顿与抢占，静态无硬上界。

裕量（扣 ADVANCE=12）：名义比较 ≥36、救援+48 为 36、阈值 1984 为 28、封顶档边界（戳 1907）为 1——封顶档是既有最紧点，新改动不引入更紧假设。+32 领先量裕量约 20 且需砍检测裕量，未取；推进前先实测 advance 最大值（发布 store 后再 capture CC5 记录差值最大值，p99.9≤16 tick 再改）。

## 本机已跑的验证

- `test_events272.py`：慢性延迟 ≤150 tick 全 TARGET 128/128 且 motion 相位恒 32；TARGET=1736/delay=190、210 仍锁 64（链长超周期档，如实记录）；极端 spike 同丢一拍不级联；投票 push>36 全失效、150 tick 全保留；边界戳 1907→1920、1908→96、1983→32、1984→96；链长上限 272 tick 算术断言。
- Keystone 独立汇编：`deadline272` 248B（W271 252B，-4B）、`rescue272` 24B、`enqueue272` 116B。
- `python -m py_compile` 全部改动 Python 文件通过。

## 待构建机复核

代码池 first-fit 碎片无 hex 无法验证 alloc；构建时打印 `b.pools` 最大块。历史镜像 W253–W271 应逐字节不变（接线只增 tuple 成员与新分支）。

```powershell
Push-Location ../../research/W272-LAB
python build272.py
python test_events272.py
Pop-Location
Push-Location ../../h20-driver
python build_driver.py --w272
python test_driver.py --w272
powershell -NoProfile -File test_r1_w272.ps1
Pop-Location
```

未实机验证：主机侧 8 kHz、jitter/delta 尾部、阈值 1984 下 phase0 名义发布余量、HW+136/看门狗增量/无运动率。
