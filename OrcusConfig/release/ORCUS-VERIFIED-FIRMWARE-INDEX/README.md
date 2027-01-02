# ORCUS ZERO：现有已验证固件和恢复文件索引

**这不是新固件，不需要重新刷已经正常使用的 W134。** 本文件夹不复制或修改原升级器。鼠标和接收器分开，保持当前接收器不动，除非确认其实际版本和必要性。

## 先核对文件

双击本目录 Verify-Known-Firmware.cmd，只做本地 SHA256 和完整文件清单核验，不探测设备，不打开或运行升级器。Windows 需要已安装 Python。也可运行：

    python -I -B verify_known_firmware.py

本次重新验证结果：150 个发行文件 + 9 份固定 SHA 清单 + 11 份历史证据文件，全部通过。PASS 是已知文件身份一致，不是厂商签名、硬件兼容、实际延迟或绝对不变砖的保证。

## 当前应使用哪一份？

| 用途 | 真实文件位置（均在 OrcusConfig 的 release 下） | SHA256 |
|---|---|---|
| 鼠标 W134，推荐保留 | W134-FIFO-WIRED/ORCUS-H20-W134-FIFO-MOUSE.exe | 351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745 |
| 鼠标回退 W131 | W134-RECOVERY/ORCUS-H20-W131-PEEK16-MOUSE.exe | 4d02efd9e9410393be0d37ae2f849d13fcbdb2c389dd75f3c549f2751707308d |
| 鼠标原厂恢复 | W134-RECOVERY/STOCK-mouse.exe | bb2116c25eef415b22a2e9c5104b26c71b52c637d8933ae74a3f81c4a525059c |
| 接收器 R31，历史实验版本 | W81-R31-DIAGNOSTIC/CRYSTAL-8K-R31-RECEIVER-ONLY.exe | 5abde64a6af6bd92716e4c372974ed29f858d2e4ad10ab5c8c141f0fd0c8cf21 |
| 上述接收器的历史回退 R30 | W81-R31-RECOVERY/CRYSTAL-8K-R30-RECEIVER-ONLY.exe | 96235dd2ea65ccbcbc5a6e7e840b44e67c0e2809b2b91e9bc2a03f67636099d4 |
| 接收器原厂恢复 | W81-R31-RECOVERY/STOCK-receiver.exe | 7df3f49778a5bc0a0290b6686222636931570a3a5c85e0bfd246d40ff10f8a93 |

完整鼠标文件位置：
D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W134-FIFO-WIRED\ORCUS-H20-W134-FIFO-MOUSE.exe

完整鼠标恢复目录：
D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W134-RECOVERY

### 真实验证边界

- 最近确认可用的鼠标版本 W134：2026-12-28 09:18（UTC+8）历史实机升级 PASS、100%，随后读回 schema 0x0134，profile 1、8000 Hz、3200 DPI X/Y、sensor 4。普通输入自测历史记录与旧文件哈希已复核。未重新访问设备。
- W131 是已经实机确认的前版鼠标回退。当前 release 生成时的 hardware_tested=false 是当时快照；保留原 manifest，不改记录。
- R31 有旧 W81/R31 实机 accepted/诊断日志，且 release 和恢复文件完整匹配。**现在接收器已装版本未知，W134+R31 配套此次没有重新实测，所以不要仅因本索引刷接收器。** R38 仍为 hardware_tested=false/model_only 实验版本，不列作可用稳定配套。
- 鼠标 app / bootloader USB ID 37B0:0042 / 0043；接收器 37B0:0036 / 0037。勿混用，不启动不需要的升级器。只有确需升级或恢复、目标及电源状态和对应文件确认后，才按原受支持的一次正常用户操作；厂商恢复程序可能启动即刷写。没有自动刷入。
- 没有宣称新版本、真正 SensorLock/FrameSync 或物理延迟改善。明确旧固件范围优于将未验证软件同步参考包装成可刷版本。

本索引不会替你选择或执行升级器。详细验证报告位于 research/ORCUS-USABLE-FIRMWARE-RELEASE/REPORT.md。
