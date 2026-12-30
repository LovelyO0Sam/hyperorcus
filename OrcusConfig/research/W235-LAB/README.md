# W235 R1 有线鼠标实验

**已实机扫参，尚未达到 SensorLock 判据。** 见 [实测结果](RESULTS.md)。 仅刷鼠标。保留 W234b、Previous、Recovery 和原厂 1.10。未签名实验包有失去枚举或光标停顿的风险，准备备用输入设备。由用户手动运行更新器，接收器保持原样。

## 复现与操作

在本目录使用 Python 3.13。构建入口 build235.py 复用 ../W225-LAB/firmware87.py 的 extended=235，变体见 hw167.py、phase210.py、recipe235.py。运行以下命令可重建 HEX、核对文件一致性、执行 W225 全回归、W235 Thumb 与主机往返测试、条件模型。

```powershell
python -B regression235.py
python -B ../../updater-builder/build_orcus_updater.py --mouse W235.hex --label W235-MOUSE --mouse-label W235-R1-LAB --output ../../release/W235-MOUSE-1.10-CUSTOM-UPDATER --note "W235 R1 鼠标实验固件，协议 0x0230。Bank 7 单次 7B 读，运动门控调节 07:42。默认自动接管，未实机验证，未证明零丢帧。"
```

打包使用随机盐和 IV，重新生成的 EXE 摘要会变化。核对 manifest.json 的 sources[0].packed_sha256 和 HEX，stock_layout_equal 应为 true。

刷后有线 8 kHz 轻移，首次原厂回调后等待至少 3 s 再移动以触发自动接管。使用本实验工具，勿用旧页 8 驱动。先 info 检查协议、页 4/6/8，再保持基值和增益不变扫相位。每点持续匀速移动至少 40 s，默认六点共约 4 分钟。JSON 自动保存至 evidence/。扫完自动 stop，按结果选点，下面的 32 µs 只是默认示例。

```powershell
python -B probe235.py info
python -B probe235.py sweep --points 20,40,60,80,100,120 --seconds 40
python -B probe235.py arm --phase 32 --base 90 --gain 1
python -B probe235.py stop
python -B probe235.py reinit
```

arm 先 stop，等待 250 ms，SET 后读回再接管。stop 取消自动接管，运行时退回原厂回放。reinit 强制恢复 Bank 0 后回放，Bank 0 最多尝试 8 次，失败禁止回放。扫描异常或中断时工具尝试一次 reinit。光标不动、回放失败、持续忙时停止实验，恢复失败请断电重连，仍可枚举时手动刷回 ../../release/W234B-MOUSE-1.10-CUSTOM-UPDATER 或原厂。失去枚举可能无法软件回退。

## 固件和协议

- 仅进入 Bank 7。CC0=32 tick 触发一次 7B 读，CC1=800 tick 在 U 改变时写 C2 U，两者相隔 48 µs。CC2=1997±6 tick，CC5 捕获 END。设定相位指 SOF 到读 END 的目标，死区 ±2 µs，起读更早。正常路径不切 bank。异常走 W225 的 phase 5/6 恢复。
- RX[2] 接受 B7/BF，RX[1] bit3 置位按抬起处理，bit7 为运动。IRQ418 解码原样快照。命中刷新 4 拍活动窗口，Q15 积分加 1，窗口内空读减 1280 并触发 14 拍加速。积分饱和后乘步长做一阶 σ-Δ，最终 U 限 80–105。连续空读从第 5 拍起、抬起或无效门禁清积分和加速，回到基值。首次读后初始化 U。步长 0 禁用调制。
- 65 字节 Feature 与 W234b 相同，GET/SET 为 96/16 hex，magic=7F50h+页号，先检查 A3，再验长度、nonce、magic、op 和 0230h。SET 8 的 q[15:18] 依次为目标 0–124 µs、基值 80–105、步长 0–4，默认 32/90/1。仅停止且自动接管取消后可写，掉电重置。SET 9/10/15 分别停止、接管、回放。
- GET 8 从 q[17] 返回 12 个小端 u32。w0 低到高字节为 watchdog、目标、基值、步长。w1 低字节模式 0 原厂、2 故障、3 接管。w2..6 为有效长度读数、错误、USB busy、活动空读、命中。w7 低半字有符号积分、高半字余数。w8 低三字节为已安排 U、活动剩余、加速剩余。w9 高字节最近有效 END 相位。w10 解码数，w11 第二字节为快照溢出。仅在接管时解释控制器计数，停止后此区复用为原厂快照。
- GET 4 运行时 w2..4 同 busy、空读、命中。GET 5 为 SPIM，GET 6 为模式、读数、错误、最后错误、解码、有效参考、异常跨拍、暂停状态、回调、延迟状态、配置、相位修正。GET 7 保留相位快照。各页独立采样。
- sweep 的 usable 是粗筛，要求有效参考和活动覆盖各至少 80%、末次相位误差 ≤4 µs、运行态且无错误、异常跨拍、watchdog 或溢出。应同时核对各段原始数据。busy 在读 END 中断内采样，反映端点尚占用，受提交、队列和完成中断延迟影响。扫相位只能估计完成边界，不能单独确定 IN 令牌时刻或证明本拍赶上 IN。还需 Raw Input、帧龄独立观测和主观移动验证。
