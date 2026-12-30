# W234D：同步配置下的停帧/释放延迟，以及 W233 原顺序寄存器对照

**仅用于机制验证；未刷写、未实机验证，不是 SensorLock 固件。** 有线鼠标专用，schema 仍为 0x022F（W234b/C 兼容）。在 W234C 探针上增加：

> 后续 [W234E](../W234E-GATE-TRAIN-LAB/README.md) 保留本探针全部功能，并新增 op8 `gate-train`（持续周期释放、首帧后暂停）。若尚未刷写 W234D，可直接使用 W234E。

- op1 / op2 的 `flags bit3` / `--sync`：在保持或边沿同步脉冲之前写入公开同步配置；
- op3 的 `flags bit4` / `--w233-order`：严格按 W233 原顺序先写同步表，再由旧 `cfg_apply` 覆盖 `06:53/06:62` 和 `07:42`；
- 所有新路径退出时仍然强制回放原厂配方。

## 为什么要测这些

1. **W234 已有实机结论**（见 [W234 RESULTS](../W234-FRAME-LAB/RESULTS.md)）：`07:40=41` 会使帧更新暂停，`40` 会恢复并重新确定相位；释放后传感器继续自由运行。原厂配置下，本仓库新增基线的 `10 µs` 脉冲在相位 10/50/90 µs 时，释放到首个 `0x07` 边沿都在 **99–109 µs**（`evidence/stock-pulse-r07-w234c.json`）。
2. **公开设计目前只有文档**：[Nuitfanee/PAW3950-PAW3955-Frame-Sync](https://github.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync) 仓库只有两份 README，没有固件实现代码。它把 `07:40=41→40` 描述成“每完成一次生成一帧”，但 W234 的实机证据表明更准确的模型是“41 暂停、40 恢复并重定相位，之后继续自由运行”。持续脉冲能否把自由运行门控成 8K 一拍一帧，必须用实机判断。
3. **W234C 实机结果**：公共同步配置（`06:53/62=03`、`06:6D/6E=8F/70`、`07:42=19`）确实改变了帧行为，但单次脉冲后仍持续出帧；U=20/sf=5 的结果噪声大，不能凭单次 122.65 µs 认定找到稳定 8K 配置。详情见 [W234C README](../W234C-SYNC-LAB/README.md)。
4. **W233 的顺序问题需要一个直接对照**：W233 原版先写同步表、再调用 `cfg_apply`，最终寄存器是“同步表的 `06:6D/6E=8F/70` + FPS 的 `06:53/62=05/05`、`07:42=14`”；W233S 把同步表移到 `cfg_apply` 之后，最终是公开同步值 `03/03`、`8F/70`、`19`。W234D 的 `--w233-order` 能复现前者。

## W234D 新增的寄存器状态

所有情况都从原厂状态开始。只有带 `--sync` 的路径才会写 `00:40 |= 0x80`、`0D:48=FC`；无 `--sync` 的旧 FPS 路径不碰这两项。ORCUS 实机 `00:40` 原本已是 `0x83`，所以按位或后读回仍为 `0x83`。

| 命令 | 最终 `06:53/62` | `06:6D/6E` | `07:42` | 说明 |
|---|---:|---:|---:|---|
| 无 `--sync` | `arg1/arg1` | 原厂 `A8/90` | `arg0` | 旧 FPS 写路径 |
| `--sync` | `03/03` | `8F/70` | `arg0`（默认测试传 `0x19`） | 公共同步配置；对应 W233S 最终状态 |
| `--sync --w233-order` | 先 `03/03`，再被 `arg1` 覆盖 | `8F/70` | 先 `0x19`，再被 `arg0` 覆盖 | 严格复现 W233 原顺序 |

公开设计还给出两组基础配置作为参考（本探针不直接写）：最大 CPI ≤4000 用 A=`03/02/8F/70/14`，4001–40000 用 B=`01/01/78/60/25`；同步配置是 `03/03/8F/70/19`。ORCUS 静止回读为 `01/01/A8/90/25`，与公开 B 表的 `06:6D/6E` 不同。

## 离线验证

`W234d.hex` 由 `build234d.py` 生成；`test234d.py` 在原 W234b/C 全部回归之外新增：

- `op1_sync_hold`：同步配置写入顺序、`07:40=41` 保持期间无帧边沿、退出回放；
- `op2_sync_cfg`：同步配置在脉冲之前、`07:40=40→41→40` 脉冲和退出回放；
- `op3_w233_order`：先写 `06:53/62=03/03`，再写 `05/05`；先写 `07:42=0x19`，再写 `0x14`；`06:6D/6E` 保持 `8F/70`。

**注意**：这些是 Unicorn 对真实 Thumb 的仿真断言，验证的是软件顺序和回放安全性，不是硬件 SensorLock 证据。

## 产物与刷写

| 文件 | SHA-256 |
|---|---|
| [W234D.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W234D-SYNC-HOLD-LAB/W234d.hex>) | `786583742f051579156ed3f4bdb96474a1917cbb58bd96cc156eac11a3175639` |
| [W234D 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W234D-SYNC-HOLD-1.10-CUSTOM-UPDATER/ORCUS-H20-W234D-SYNC-HOLD-MOUSE-ONLY.exe>) | `635ed9ea9e6dd9432ff83ab7effffc6c3caeb676cf661e5c8e38cf1b1a2a5653` |

更新器 manifest 已核对：`packed_sha256` 与 HEX 一致、`stock_layout_equal=true`、`automatic_flash=false`、未上机。保留 W240B/W240/W239/W238/W237/W233/W233S/Previous/Recovery/原厂 1.10；接收器不动。

**刷写前关闭驱动。** 只手动刷鼠标更新器；W234D 只接受有线 target 0，`info` 会显示 `W234b`（因为协议仍是 0x022F），这不是刷错。W240 的驱动不能连接该探针，测试用下方脚本。

## 实机测试命令

在仓库根目录执行。先确认设备：

```powershell
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py info
```

### 1. 同步配置下，41 是否仍停帧、释放后多久出帧

```powershell
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py hold-0740 `
  --bank 0 --reg 0x07 --holds 300,1000 --samples 96 --repeat 3 --interval 0.2 --sync `
  --out OrcusConfig/research/W234D-SYNC-HOLD-LAB/evidence/sync-hold-w234d.json

python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py pulse-0740 `
  --bank 0 --reg 0x07 --phases 10,50,90 --width 10 --samples 64 `
  --repeat 3 --interval 0.2 --sync `
  --out OrcusConfig/research/W234D-SYNC-HOLD-LAB/evidence/sync-pulse-w234d.json
```

对照基线已存在：`evidence/stock-hold-w234c.json`、`evidence/stock-pulse-r07-w234c.json`。

### 2. 三种寄存器状态的周期/相位对照

```powershell
# 公共同步配置（对应 W233S 最终状态）：03/03、8F/70、U=0x19
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py period-0742 `
  --sync --points "0x19,3" --reg 0x17 --samples 255 --repeat 3 --interval 0.2 `
  --out OrcusConfig/research/W234D-SYNC-HOLD-LAB/evidence/sync-public-w233s-r17.json

# W233 原版最终状态：先同步表，再被 cfg_apply 覆盖成 05/05、U=0x14；6D/6E 仍为 8F/70
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py period-0742 `
  --sync --w233-order --points "0x14,5" --reg 0x17 --samples 255 --repeat 3 --interval 0.2 `
  --out OrcusConfig/research/W234D-SYNC-HOLD-LAB/evidence/w233-original-r17.json

# 原厂 8K/FPS 配置：06:53/62=05/05、06:6D/6E=A8/90、U=0x14
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py period-0742 `
  --points "0x14,5" --reg 0x17 --samples 255 --repeat 3 --interval 0.2 `
  --out OrcusConfig/research/W234D-SYNC-HOLD-LAB/evidence/stock-8k-r17.json
```

第二条和第三条主要差在 `06:6D/6E`；第一条和第二条主要差在 `06:53/62` 和 `07:42`。比较三者的周期分布和首边沿延迟，才能判断 W233 原顺序是否值得继续。

### 3. 退出后核对原厂恢复

W234D 每个写入类操作都会强制回放原厂配方；正常结果应回到：

```
00:40=83  0D:48=FC  06:53=01  06:62=01
06:6D=A8  06:6E=90  07:42=25  07:40=40
```

若 `status=5`（bank_restore_fail）或 `6`（replay_fail），不要继续操作；运行：

```powershell
python -B OrcusConfig/research/W234D-SYNC-HOLD-LAB/probe234d.py reinit
```

仍失败就断电/换线重连，必要时刷回 W240B。出现停帧/反向也应立即停止。

## 判读

- **同步模式 hold**：看 `edges_before_release` 是否接近 0。若同步配置下 41 仍能停帧，说明持续 41 门控仍可行；若不能，W233S 的持续脉冲路线需要重新评估。
- **同步模式 pulse**：看不同相位下 `first_edge_after_release_us` 是否稳定。若稳定，说明释放仍重定相位；同时记录后续边沿间隔，得到同步配置的帧周期。
- **周期对照**：如果 W233 原版（05/05、8F/70、20）能回到接近 8K 的稳定周期，而公共同步表（03/03、8F/70、25）不能，说明 `cfg_apply` 的覆盖不能简单视为 bug；反之，如果只有公共同步表给出可门控的时序，W233S 的方向才成立。
- **不要把单次脉冲后仍有多帧当作失败**：41/40 是暂停/恢复并重定相位，不是一次性触发。要证明一拍一帧，需要持续 8K 脉冲或完整 W233/W233S 的实机测试。
- **不要把这些结果称为 SensorLock**：目前没有一报告一帧、零多帧、光学采帧到 USB 传输延迟、模式切换/落地和长期可靠性的完整证据。

## 复现

```powershell
cd OrcusConfig/research/W234D-SYNC-HOLD-LAB
python -B build234d.py
python -B test234d.py
```

测试日志为 `test234d.log`；构建和更新器日志为 `build-updater.log`。
