# W229 诊断脚本

- `audit_relay.py`：核对 stock/R43 与 R45 CPURAD 的 target 2 中继代码逐字节相同，并验证 `0x0E0B3130` 处的 `q[4]` 扫描/裁剪是原生实现，不是模拟器假设。
- `verify_driver_wireless.py`：加载编译后的 `h20-driver/OrcusH20Config-W229.exe`，调用其 `DiagRequest`，把实际 65 字节请求送入中继裁剪模型和真实 W229 Thumb 固件，验证有线/无线页 8 回读。
- `probe_page8.py` / `probe_raw.py`：只读探测有线页 8 与接收器中继原始响应；不会发送 SET。`probe_page8` 默认读取两个传输；每连接一台目标设备时运行。当前如果鼠标只接 USB 有线，接收器中继会因没有无线链路而返回 A4/超时，不能据此判断协议不支持。
- `read_live_driver.ps1`：通过编译后的驱动只读当前有线鼠标。当前实机读到 W227、模式 0、8000 Hz；没有写设备。

运行（从仓库根目录）：

```powershell
python -B OrcusConfig/research/W229-LAB/audit_relay.py
python -B OrcusConfig/research/W229-LAB/verify_driver_wireless.py
python -B OrcusConfig/research/W225-LAB/test_wireless_cfg.py
```

这些脚本不刷写。实际无线验证需要鼠标与接收器建立无线链路，并运行 W229 固件与驱动 1.14；当前只完成了模型、真实 Thumb 和编译后主机代码的离线回放。
