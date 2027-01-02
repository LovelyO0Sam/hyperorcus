# W274 离线验证记录

[使用与回退](README.md)

协议 `0x0256`，配置器 1.56。**未实机验证，未镜像构建**（source-only）。

- `test_events274.py`（投票环抽象模型，静止/移动交替 6 轮）：漂移 +3%/+5%/+9%/−5% 时中心偏离最优 >1U 的拍数 W273 为 348/408/498/408，W274 为 10/20/35/20；无漂移时两版一致（keep-center 无副作用）。模型为抽象环（净分门槛简化），量级结论而非逐拍等价。
- Keystone：`deadline274` 264B、`rescue274` 24B、`enqueue274` 60B、`merge274` 52B；edge264 默认 376B、carryover 392B、+keep_center 388B（旧模式字节不变）。
- py_compile 通过。池 alloc 构建机确认 `b.pools` 最大块；历史镜像 W253–W273 应逐字节不变。

```powershell
Push-Location ../../research/W274-LAB; python build274.py; python test_events274.py; Pop-Location
Push-Location ../../h20-driver; python build_driver.py --w274; python test_driver.py --w274
powershell -NoProfile -File test_r1_w274.ps1; Pop-Location
```
