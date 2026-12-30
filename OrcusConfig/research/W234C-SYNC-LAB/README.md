# W234C：公开 PAW3950/PAW3955 同步配置与 07:40 帧触发探针

**已做过实机机制测试，但不是 SensorLock 固件。** 有线鼠标专用，schema 仍为 0x022F（W234b 兼容）。基于 W234b 探针复制，仅增加 op 3 的 `flags bit3` / `--sync` 路径；正常 op3 路径不变，退出仍强制回放原厂配方。

## 目的

公开独立设计 [Nuitfanee/PAW3950-PAW3955-Frame-Sync](https://github.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync) 和 XBAB 的 [SensorLock 文章](https://xbabtech.com/blog/sensorlock/) 都围绕帧时机控制：该设计文档称 PAW3955 可用 `07:40.bit0` 的 `0→1→0` 帧控制脉冲，配合同步配置和定时读取，按 USB SOF/RF 时隙安排出帧；并警告模式切换、Bank 7 独占和误写 `00:40` 会导致停帧/反向。**注意：该公开仓库目前只有 README 文档，没有可直接验证的固件/主机实现代码，因此“一脉冲一帧”仍是待实机验证的设计主张，不是已验证结论。**

W240/W240B 的 R1 是 Bank 7 单次 7B 读 + 动态 U 的另一种实现，并没有采用这套 `07:40` 逐帧触发和同步配置。W234C 先在不改 R1 热路径的 W234b 探针上做最小验证。

**补充发现**：W233 的 `sync_enter` 数据表原本就已经包含这套公开同步配置（`0D:48=FC`、`06:53/62=03`、`06:6D/6E=8F/70`、`07:42=19`、`07:40=40`）和 stock 帧脉冲/读取硬件序列；W235+ R1 把这整张表/序列替换成了 7B 读 + 动态 U。W234C 先把这套公开配置单独拿出来做单脉冲测试；完整 W233 帧触发路线还需要 W233/W233S 的持续脉冲实验，单脉冲结果不能替代。详情见 [SensorLock 公开资料与差距分析](../SENSORLOCK-REF-LAB/README.md) 第 7 节。

**顺序注意**：W233 的 `sync_enter` 在写同步表后还会调用旧 `cfg_apply`，后者会重新写 `06:53/06:62/07:42`；因此两种最终状态不同：W233 原版最终是 `06:53/62=05/05`、`06:6D/6E=8F/70`、`07:42=14`（8K 预设），而 W233S/公开同步表是 `03/03`、`8F/70`、`19`。哪种状态才是正确的帧控制配置，需要 W234D 的对照实验，不能仅凭覆盖关系判定谁对谁错。

## 新增的 --sync 配置

在 `period-0742 --sync` 的短时 HID 操作中，探针按公开设计的顺序写：

1. Bank 0：`00:40 = 原值 | 0x80`（AWAKE）。
2. `0D:48 = FC`（关闭 MotionSync）。
3. Bank 6：`06:53=03`、`06:62=03`、`06:6D=8F`、`06:6E=70`。
4. Bank 7：`07:40=40`、`07:42=19`，然后 `07:40=41 → 40` 一次帧触发。

退出时走 W234b 原有的回放路径（`0x0E07F348`），并恢复 SPIM/GPIO/TIMER130/原厂状态。新增代码只在这条 `--sync` 分支内；普通 `period-0742` 和其他 W234b op 行为不变。

**注意**：`06:6D/6E` 在 ORCUS 原厂配置中的读数是 `A8/90`（W234 实机），而公开设计的 base B 表是 `78/60`、sync 是 `8F/70`。本探针先按公开 sync 值测试，是否适用于 ORCUS 的 PAW3955 变体需要实测；如果不适用，结果可能仍是自由运行或异常。不要在没有读数的情况下把公开值当成 ORCUS 的最终配置。

## 2026-12-30 实机结果（W234C，schema 0x022F）

设备为 ORCUS H20 8K，有线，未运行驱动；`--sync` 与同 U/sf 的对照出现明确不同的帧行为，证明设备已运行 W234C 路径（schema 相同，`info` 本身不能区分 W234b/W234C）。所有测试结束都走原厂回放；回读为 `00:40=83`、`0D:48=FC`、`06:53=01`、`06:62=01`、`06:6D=A8`、`06:6E=90`、`07:42=25`、`07:40=40`。

| 实验 | 寄存器 | 结果 |
|---|---|---|
| 对照 no-sync，U=25、sf=3 | 0x07 | changes=24，median=105 µs，fit=114.21 µs（单次） |
| `--sync`，U=25、sf=3 | 0x07 | changes=43，median=50 µs，fit=57.85 µs（单次） |
| 对照 no-sync，U=20、sf=5，3 次 | 0x07 | changes=18–20，median=132–150 µs，fit=141.18–149.28 µs |
| 对照 no-sync，U=20、sf=5，3 次 | 0x17 | changes=42–43，median=130–144 µs，fit=143.88–155.89 µs |
| `--sync`，U=20、sf=5，3 次 | 0x07 | changes=36–39，median=86–123 µs，fit=85.10–104.88 µs |
| `--sync`，U=20、sf=5，3 次 | 0x17 | changes=68–72，median=83–102 µs，fit=87.49–94.57 µs |
| `--sync` 周期扫描，U=20、sf=5 单次 | 0x07 | changes=23，median=94 µs，fit=122.65 µs（与重复结果差异大） |

原始 JSON 在 `evidence/`：`stock-19-3.json`、`sync-19-3.json`、`sync-period-sweep.json`、`stock-period-sweep.json`、`sync-8k-repeat.json`、`stock-8k-repeat.json`、`sync-8k-r17-repeat.json`、`stock-8k-r17-repeat.json`、`restore-6-53.json`。

**关键结论：**

1. 公共同步配置确实改变了帧行为，但**没有让单次 `07:40=41→40` 变成“一次性只出一帧”**。单次脉冲后 `0x07/0x17` 仍持续变化，周期约 50–100 µs（随配置和 U/sf 变化）。
2. W234 早期实机结论仍成立：`07:40=41` 会暂停帧更新、`40` 恢复并重定相位；释放后是先等一段重启延迟、再自由运行（原厂配置下本仓库新增基线测得释放→首个 `0x07` 边沿 99–109 µs）。因此“单次脉冲后还有多个边沿”本身不能判为失败，必须用持续脉冲/保持实验判断能否门控成一拍一帧。
3. U=20、sf=5 的“同步”结果噪声很大，不能凭单次 122.65 µs 认定找到 ORCUS 的稳定 8K 同步配置；`--sync` 在 U=25、sf=3 甚至更快（约 50 µs），更接近 20 kfps 的传感器自由运行，而不是 8K。
4. 因此下一步不是直接对 W233S 下结论，而是用 W234D 测“同步配置下的 41 保持/释放延迟”并与 W233 原版混合寄存器状态做对照。详见 [W234D README](../W234D-SYNC-HOLD-LAB/README.md)。

## 产物与刷写

| 文件 | SHA-256 |
|---|---|
| [W234C.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W234C-SYNC-LAB/W234c.hex>) | `7ed1bc35326c9699f9656be202b1dbc5f6f3a0db87a7f0b9df8198c5f1fef515` |
| [W234C 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W234C-SYNC-1.10-CUSTOM-UPDATER/ORCUS-H20-W234C-SYNC-LAB-MOUSE-ONLY.exe>) | `dca49e3e5ebd2feceaa2ab84137984ac157e55a555cf0242ca85303c8a6cb25d` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`；已实机进行机制测试。保留 W240B/W240/W239/W238/W237/Previous/Recovery/原厂 1.10；接收器不动。

刷完后 **先接 USB 线**（探针只接受有线 target 0），用原 W240B 驱动不能连接它是正常的，请使用下面的 `probe234c.py`。

## 操作

仓库根目录执行：

```powershell
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py info

# 对照：原厂配置，U=0x19、slow_fast=3
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py period-0742 `
  --points "0x19,3" --samples 128 --repeat 1 `
  --out OrcusConfig/research/W234C-SYNC-LAB/evidence/stock-19-3.json

# 公开同步配置 + 单次 07:40 帧触发
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py period-0742 --sync `
  --points "0x19,3" --samples 128 --repeat 1 `
  --out OrcusConfig/research/W234C-SYNC-LAB/evidence/sync-19-3.json

# 退出后核对原厂配置是否已恢复
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py scan --bank 0 --reg 0x40 --samples 8
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py scan --bank 6 --reg 0x6D --samples 8 --allow-bank1
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py scan --bank 6 --reg 0x6E --samples 8 --allow-bank1
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py scan --bank 7 --reg 0x42 --samples 8 --allow-bank1
python -B OrcusConfig/research/W234C-SYNC-LAB/probe234c.py scan --bank 13 --reg 0x48 --samples 8 --allow-bank1
```

**判读修正**：`period-0742` 的 `timestamps` 是目标寄存器（默认 Bank 0 `0x07`）的变化时间戳（µs）。W234 已证明 `07:40` 是停/启控制且释放会重定相位；单次脉冲后传感器会继续自由运行，所以**不能再用“changes 是否减少”判断同步配置是否成功**。W234C 的价值是确认公开配置可写、会改变帧率、并且退出回放能恢复原厂配置。真正的门控/相位能力由 W234D 的 `hold-0740 --sync`、`pulse-0740 --sync` 和周期对照来判断。若出现停帧/反向，立即停止实验、断电重连并刷回 W240B。

## 安全

- 仅 `--sync` 会写 00:40/0D:48/06:6D/06:6E/06:53/06:62/07:40/07:42；op3 退出强制回放原厂配方。若 `status=6`（replay_fail）或 `5`（bank_restore_fail），不要继续；运行 `probe234c.py reinit`，仍失败则断电/换线重连，必要时刷回 W240B。
- 探针操作期间会短时接管 SPI，桌面操作/鼠标可能冻结；需有线并准备备用输入。
- 这是机制探针，不是最终 SensorLock；验证通过后才进入主固件的帧触发实现。

## 复现与测试

```powershell
cd OrcusConfig/research/W234C-SYNC-LAB
python -B build234c.py       # W234c.hex sha256 7ed1bc35...
python -B test234c.py        # 原 W234b 全回归 + 新增 op3 --sync 配置/写顺序测试
```

`test234c.py` 通过（原 W234b 测试全部通过，并新增 `op3_sync_cfg` 断言：00:40|0x80、0D:48=FC、06:53/62/6D/6E、07:42=19、07:40 的 40→41→40 顺序）。
