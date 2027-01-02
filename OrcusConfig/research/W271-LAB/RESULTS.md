# W271 离线验证记录

[使用与回退](README.md)

协议 `0x0253`，配置器 1.53。**未实机验证，未在本机完成镜像构建**：仓库 source-only，原厂 `mouse_cpurad.hex` 与 `pair.py` 均不在仓库内，完整镜像构建与 Unicorn 全套跑不了，需在有原厂 hex 的机器上复核。

## 本机已跑的验证

- `test_events271.py`（纯逻辑模型，扩展 W270 模型并记录 motion 触发相位）：
  - 慢性延迟 ≤150 tick、TARGET∈{1448,1628,1736} 时 128/128 读且拍序连续，motion 相位恒 32；TARGET=1628/delay=210 仍 128/128，TARGET=1736/delay=210 锁 64（链长超周期档，如实记录）。
  - 极端 spike（晚地址 +440/600/900 tick）：W270 与 W271 同丢恰好一拍（motion 发布截止本身被错过）、之后拍序连续不级联；区别在辅助相位落点（W270 下一周期 1920，W271 下一周期 96）与投票失效。
  - 投票 push 分布：delay=150 时 push 恒 19 tick、256 票全保留；delay=180 push 恒 49、全失效；delay=210 push 43–122、384 票全失效（慢性大延迟下投票冻结、TARGET 停种子，优于推偏）。
  - 深度2队列 6 拍 consumer stall：丢弃版位移 1950/2000，合并版 2000/2000，事件数相同。
- Keystone 独立汇编：`deadline271` 252 字节（W270 守卫 220，+32）、`rescue271` 24 字节、`enqueue271` 116 字节（W267 生产者 56，+60）、`edge264` 非对称钳制与 W270 同尺寸 376 字节；`recipe264.install` 默认 clamp 生成的调度指令与改动前一致（旧版接线只增 tuple 成员）。
- `python -m py_compile` 全部改动 Python 文件通过。

## 待构建机复核（池空间风险）

`deadline271` +32 字节、`enqueue271` +60 字节，代码池 first-fit 碎片化且本机无 hex 无法验证 alloc；构建时打印 `b.pools` 每块大小、以最大块为准。若 alloc 失败，取舍顺序：先拆分 merge271 尾块为独立小块，其次去掉投票失效（约 10 字节，代价是慢性大延迟投票污染回归），最后才考虑缩减救援逻辑。历史镜像 W253–W270 应逐字节不变。

## 复核（有原厂 hex 的机器）

```powershell
Push-Location ../../research/W271-LAB
python build271.py
python test_events271.py
Pop-Location
Push-Location ../../h20-driver
python build_driver.py --w271
python test_driver.py --w271
powershell -NoProfile -File test_r1_w271.ps1
Pop-Location
```

未实机验证：主机侧 8 kHz、jitter/delta 尾部、合并 delta 手感、投票冻结阈值、HW+136 合并计数与 INPUTLAB 间隙的相关性、看门狗计数增量、无运动率。
