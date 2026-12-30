# W236 R1 运动门控与单拍空读确认

**已完成有线运动对比，未达到 SensorLock 判据。** 见 [实测结果](RESULTS.md)。 W235 实测在 20 µs 和 40 µs 调节量长期触底。W236 用位移决定是否接受鉴相信号，仍按 W225 路径解码原始 7 B，微动和负位移不会因门控而被过滤。

## 运行和回退

仅由用户有线手动运行 ../../release/W236-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W236-R1-LAB-MOUSE-ONLY.exe，不改接收器。未签名实验固件可能导致停顿或无法枚举，准备备用输入设备。保留 W235、W234b、Previous、Recovery 和原厂 1.10。刷后以 8 kHz 轻移，首次回调后等 3 s 再移动，检查自动接管、协议 0x0231 和 mode 3。

在本目录运行。扫参每点至少 40 s，先默认参数持续贴垫画圈，再按相同速度做对照。工具在 stop 后等待 250 ms，SET 回读后 arm，扫完 stop，原始 JSON 自动存 evidence/。只有 0x13、0x17 且 mode 0 的写前忙允许有限重试。

```powershell
python -B probe236.py info
python -B probe236.py sweep --wait-motion 20 --points 20 --base 90 --gain 1 --run-min 40
python -B probe236.py sweep --wait-motion 20 --points 20 --base 90 --gain 1 --run-min 64
python -B analyze236.py
python -B compare236.py
```

arm 仅设参并接管，stop 取消接管并在运行态回放原厂。异常时终止测试，工具遇到扫描异常会尝试一次 reinit。光标不动或持续忙可用 python -B probe236.py reinit 强制恢复 Bank 0 后回放，最多 8 次 Bank 0 尝试，失败禁止回放。恢复失败请断电重连，仍可枚举时手动刷回 W235 或原厂。失去枚举可能无法软件回退。重启后恢复自动接管。

## 判据和协议

- 每拍 Bank 7 单次 7 B，RX[2] 通过 B7/BF 门禁，RX[1] bit3 清零时检查 bit7。运动命中且至少一轴绝对值 ≥2 counts 记为强位移。连续第 8 拍起每拍积分 +1。空读第一拍保持 U，若此前至少 N 拍强位移、下一拍仍为强位移，积分 −1280，启动 14 拍加速。未达门槛重新计数。连续两拍空读、抬起、门禁无效、零位移或微动清调节量，回到基值。Q15 σ-Δ 调制限 80–105，只有 U 改变才安排 C2 U。时序和接管框架沿用 W235。
- 65 B Feature，GET/SET 为 96/16 hex，magic=7F50h+页号，先判 A3，再查长度、nonce、magic、op 和 0231h。SET 8 的 q[15:18] 为读 END 目标 0–124 µs、U 基值 80–105、门槛与增益合并字节。低 3 位为增益 0–4，高 5 位左移 3 位后的值为 N，0 代表默认 40，支持 8 到 248，间隔 8。默认 20/90/1/40。仅停止且自动接管取消后可写。SET 9/10/15 分别停止、接管、回放。
- GET 8 返回 q[17:] 的 12 个小端 u32。w0 从低字节起为 watchdog、相位、基值、合并字节。w1 低字节是模式。w2..6 为读取、错误、USB busy、活动空读、命中。w7 为积分和余数，w8 四字节为已安排 U、强位移连续拍数、加速剩余、空读长度（255 表示弱运动）。w9 最高字节为最近参考相位，w10 解码，w11 第二字节为快照溢出。
- GET 6 的 w3 为 bit7 命中且位移非零数，w10 为满足调节判据的单拍空读数，w11 为至少连续两拍空读的段数。w5 有效参考，w6 异常跨拍，w8 回调。复用旧诊断存储，页 4、7 不再保留旧相位修正计数与合并时间戳。页 4 的 w2..4 仍为 busy、活动空读、命中。仅 mode 3 解释调节计数，各页采样相差一次 HID 往返。
- 活动空读仍计运动后的前 4 拍，命中率按 hit/(hit+miss)，切勿改用 qualified 代替 miss。按 5 s 分段对比活动覆盖、非零密度、长空读、积分触底和 busy，结合独立 Raw Input。busy 只能指示端点占用。即使位移持续也不能用 bit7 唯一识别帧边沿或多帧累积。

## 复现

Python 3.13，使用 W225 工具链及用户原厂镜像。regression236.py 包含重建、W225/W235 回归、W236 固件与主机往返、条件模型。单独构建可用 python -B build236.py。主要代码在 ../W225-LAB/recipe236.py、hw167.py、phase210.py，页 8 验证复用 recipe235.py。打包时输出至新目录，随机盐和 IV 会改变 EXE 摘要。

```powershell
python -B regression236.py
python -B ../../updater-builder/build_orcus_updater.py --mouse W236.hex --label W236-MOUSE --mouse-label W236-R1-LAB --output ../../release/W236-rebuild --note "W236 仅鼠标实验，未实机验证"
```
参数 --wait-motion 20 表示最多等待 20 s，连续两个约 0.35 s 采样间隔非零位移覆盖均达到 50% 后开始正式计时。等待超时退出接管，默认 0 不等待。compare236.py 分别统计完整窗口和通过粗筛的分段。
