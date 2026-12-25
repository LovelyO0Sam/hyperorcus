# EGG EL1/OP1 与 XBAB XA25 固件封装 · 第一阶段只读分析

日期：2026-12-24 · 范围：公开获得的官方升级器/固件包/网页脚本 + 本地静态分析 + 离线内存实验
**本轮没有**：连接/刷写任何真实设备、发送 HID 命令、运行任何 updater 可执行文件、修改 `OrcusConfig` 源码、
提取设备密钥、绕过验签、把厂商固件复制进项目仓库。所有新增文件都在 `D:\code\xa25`。

## 0. 接入基线核对

- 主仓库 `D:\code\ViperV4Pro-OpenConfig`，`git rev-parse HEAD` = `0e6755004a741f1e99e2afa79c5744ff5e336b67`，分支 `main`。
- `git status --short`：` M README.md`、`?? OrcusConfig/` —— 与描述一致；未执行 `git reset` / `git clean`。
- 研究文档 `OrcusConfig/SOFTWARE_SYNC_RESEARCH.md`（121 行）已通读，其结论仅作线索。
- 环境：`OrcusConfig\bin\env\Scripts\python.exe`（pefile 2024.8.26）、`D:\SuperLamzu\.venv\Scripts\python.exe`
  （capstone 5.0.7 / unicorn 2.1.4）。本机无 objdump/binwalk/strings，反汇编由 capstone 线性反汇编 + 机器码模式交叉验证。

## 1. 结论表（一页内）

| 对象 | 表面封装 | 是否真正加密 | 公开资料能否取得明文 | 证据等级 | 下一步 |
|---|---|---|---|---|---|
| EGG EL1 Updater 1.03 `FWFILE/143` | PE 自定义资源 `FWFILE`，66,560 B，65×1024 B 页 | **是（密码学封装）**：29–32 页逐包不同的不可压缩密文 + 32–35 页「版本固定 1KB 随机样页」；PC 端仅 memcpy 与累加和 | **不能**：PC 端无解密/解压/验签，无算法/密钥/IV/种子，无其它明文副本或未加密下载路径 | **确定**：PC 调用链与导入表/常量扫描；**强推断**：设备侧密钥（无厂商明文声明） | 分类 **C**：停止解密路线；若仍要压证，见 §6 只读步骤 |
| EGG OP1 8k v2 Updater 1.13 `FWFILE/140` | 同上，资源 ID 不同 | 同上 | 同上 | 同上（与 EL1 同代同代码，仅资源 ID `0x8c` 与内容不同） | 分类 **C** |
| EGG 其余 `FWFILE` 资源 133/135/137/142/143 及公开旧版 v1.04 的 133/135/137/140/142 | 同一容器，同尺寸；133/135/137 在三个 updater 中逐字节相同 | 同一加密封装 | 不能；公开多版本比较反而证实「同版本 ID 在不同 updater 中密文完全不同」 | 确定（9 个本地 + 5 个公开旧版载荷交叉比较） | 无 |
| XBAB XA25 v2.02 `xa25v0202.fw` | 20,680 B，纯高熵、8 字节对齐封装 | **是（加密 + 签名 + manifest，设备端）**：整包统计与均匀随机不可区分，无任何明文头/边界 | **不能；确定不可行**：网页只 fetch 原字节并按 8 字节块转发，无客户端解密/密钥派生 | **确定**：脚本源码 + 设备端错误码 3/4/5 明文声明 | 分类 **C**：公开资料不可行 |

**分类**：整体 **C**。两个对象都不满足 A（无本地解包路径）、不满足 B（缺的不是「一条可由公开文档补全的信息」，而是设备内密钥/验签信任根，且明确在禁止范围内）、不落到 D（证据足以判定不可行）。
**对前人结论的独立复核**：「高熵 ⇒ 不可解」这个推理方式**不成立**，已推翻：EGG 载荷整体熵 7.94–7.96 但其中 50%+ 是重复的 1KB 样页，
1024B 窗熵仅约 7.80、χ² 数千，完全不是「均匀随机密文」；真正支持「不可解」的是下面的调用链/常量/无密钥证据，不是熵值。

## 2. EGG EL1 1.03 / OP1 8k v2 1.13 详细证据

### 2.1 文件、资源 ID 与哈希

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `Endgame Gear EL1 Firmware Updater 1.03.exe` | 2,500,608 | `8dfdb2ffaf6b792cb693ed624b2bb6269fac092210171ab9b7f95856b1f8235b` |
| `Endgame Gear OP1 8k v2 Firmware Updater 1.13.exe` | 2,501,632 | `2c83e3529f481bece57f830acf5d0809a34e2ceb2693c820201af33389696a03` |
| `Endgame Gear EL1 Configuration Tool v1.01.exe` | 1,831,936 | （见 `pe_resources.out`） |
| `Endgame Gear OP1 8k v2 Configuration Tool v1.07.exe` | 1,836,032 | （见 `pe_resources.out`） |
| 公开旧版 `Endgame.Gear.OP1.8k.v2.Firmware.Updater.v1.04.exe`（官方 GitHub Release `Firmware_1.04`） | 2,427,904 | `0fd2016ff89e0ee4bce0d7eedc9b90ca696189090a15ce09ace4570fe8380f9f` |

- 32 位 x86（`Machine 0x014c`），`ImageBase 0x00400000`，EL1 `EntryPoint 0x00140c70`，OP1 `0x00140e90`。
- 资源类型 `FWFILE`，语言 `2052 (0x0804)`。每个 updater 6 块，各 **66,560 B = 0x10400 = 65×1024**：
  EL1 1.03 / OP1 1.13 的 ID 为 `133,135,137,140,142,143`；公开旧版 v1.04 只有 5 块（无 143）。
- EL1 1.03 六块 SHA-256 前 16：`09ba52978e0b72a4 / 4fb2c174736683e6 / 9cf31ca802ae2864 / 0e3e299558d94aec / 8dbf143e1363159d / 5d6c46cbcc91fb55`；
  OP1 1.13 后三块：`fe381f83e9546b0a / 89a7fffc96d5bcfd / 1a43d81e2583121d`；前三块与 EL1 **逐字节相同**。
  公开 v1.04 的 140/142 = `41d5397ec84c4f16 / b09b0ac000845c7c`，其余三块与前两个 updater 相同。
- 资源 RVA（EL1 1.03）：`0x001e32a8 / 0x001f36a8 / 0x00203aa8 / 0x00213ea8 / 0x002242a8 / 0x002346a8`（资源 ID 升序，间隔 0x10400）。
- 版本信息：`FileVersion 1.0.3.0` / `1.1.3.0`；PDB 路径
  `G:\project\K26\K26 firmware update V0.12_package_k40_1.04\Release\...pdb`（两个 updater 同工程）。
  版本显示用 `divss xmm0, [0x5a41d8]`（EL1）/ `[0x5a4200]`（OP1），常量均为 **float 100.0**；
  结合 `Mouse firmware current version %.2f` 与 `Update Succeed, current firmware version is V%.2f`，
  资源 ID 133/135/137/140/142/143 对应 `V1.33 … V1.43` 的固件版本编号（**强推断**）。
- 两个配置工具的资源类型表**不含 FWFILE**（只有 `AFX_DIALOG_LAYOUT,1,2,3,5,6,12,14,16,24,240`）。

### 2.2 载荷真实结构（不是「一整块均匀密文」）

对 9 个 66,560 B 块 + 公开旧版 5 块做的离线检查（`fw_structure.py` / `fw_xor_probe.py` / `fw_decrypt_probe.py` / `fw_keystream_test.py`）：

- 无文件头/魔数/长度字段/版本清单/签名边界：无 gzip/zlib/LZMA/xz/zstd/LZ4/zip/7z/PE/ELF 魔数；
  前 4K 每个偏移尝试 raw-deflate 解压 **0 次成功**；可打印串最长 9–12 字节，属随机偶然。
- **1024 字节对齐后**：`distinct=31`（或 33/34），最常见页重复 **35 次**（或 33/32 次），
  重复区间 EL1_140 = 页 29..63（偏移 `0x7400..0x10000`），OP1_140 = 页 31..63（`0x7c00..0x10000`），
  EL1_143 = 页 32..63。其余 29–32 页 + 最后一页（页 64，偏移 `0x10000..0x10400`）各不相同。
- 重复页记作 `B`。`B` **只由资源 ID 决定**，在 EL1 1.03 / OP1 1.13 / 公开 v1.04 三个 updater 中一致：
  ID 133→`a6632c2e25048b95`、135→`fe2e7a5c092065af`、137→`a744b0294fe58e52`、
  140→`cefe77fb6c23f0d4`、142→`ec43b18e4646be39`、143→`e0cac456c1071191`（SHA-256 前 16，均为 `B^0xFF` 形式见脚本）。
  `B` 本身是 1024 B 均匀随机样页：熵 7.7959、χ² 263.5（期望 255±22.6）、64 个 16B 块全不同、zlib 后 1035 B、16 位累加和恒为 `0x0088`（ID 140）。
  → 它更像「空白/擦除区加密后的固定样页」或「随机填充」，**不是**可用的密钥流。
- 「自包含加扰密钥」假设已穷举证伪：以 `B`（及 `B^0xFF`）为周期 1024 的 XOR pad，遍历 **1024 个相位**；
  另试 ADD/SUB pad；对首 16,384 B 解密后 zlib 比始终 ≈ **1.0007**、零字节率 ≈ 0.008–0.011、熵 ≈ 7.99，
  **没有任何相位产生可压缩/固件样明文**。故 B 不是包内自带的解密掩码。
- 「逐页复用密钥流（many-time pad）」假设已证伪：若页间密钥流相同，则 `page_i ^ page_j = P_i ^ P_j` 应出现大量相同字节。
  实测 30–32 个唯一页两两 XOR 的相等字节率均值 **0.00396**（随机期望 0.00391）、零字节均值 4.1（期望 4.0）、
  列众数均值 1.89（≈随机）；`B` 与各唯一页相等率 ≈ 0.002–0.0068。无页内/页间密钥流复用。
- 同版本 ID 跨 updater 比较（如 `v104_140 ^ OP1_140`）：`0x7c00..0x10000` 共 33,792 B 完全相同（共同的 `B` 区），
  其余 ~31 KB 每页约 1015–1024/1024 字节不同，XOR 熵 4.9175。即使同一版本 ID，密文区也逐包不同。
- 16B 对齐块重复数 1984/4160 完全可由「35 页重复 B」解释（34×64=2176 个额外重复），唯一页内部**无**重复密文块 → 非 ECB。
- 32 位累加字节和（PC 端计算并发给设备）：`EL1_143 = 0x00816a1c`，`OP1_140 = 0x008223b2`，`EL1_140 = 0x00818052`。
  这是**普通累加和，不是 MAC/签名**。

**结论**：`FWFILE` = 固定 65×1024 B 的加密页容器；无压缩/容器头；无签名/清单边界；
高熵只覆盖约一半数据，另一半是重复的随机样页。整体不是压缩，也不是「高熵=加密」这种简单判断能定性的东西。

### 2.3 x86 静态反汇编：完整调用链（EL1 1.03 地址；OP1 1.13 对应地址 +0xE0 左右）

导入表（关键项）：`HID.DLL! HidD_SetFeature / HidD_GetFeature / HidP_GetCaps / HidD_GetAttributes / HidD_GetPreparsedData`；
`KERNEL32.dll! FindResourceW / SizeofResource / LoadResource / LockResource / HidD_* / CreateFileW / GetPrivateProfileStringW` 等。
`ADVAPI32.dll` 只有注册表函数（RegOpenKeyExW 等），**无 Crypt*/bcrypt/crypt32**。

1. `0x4045c5  call 0x404330` —— 主升级流程 `0x404520` 调用资源加载函数。
2. `0x404330–0x404516`（资源加载，**唯一** `FWFILE` 引用，字符串 `0x5a3ca0` = UTF-16 `"FWFILE"`，仅此一处 push 引用）：
   - `0x404339 push 0x5a3ca0` / `0x40433e push 0x8f` (=143) / `0x404343 push 0` / `0x404347 call [0x5702a8]` → `FindResourceW(NULL, 143, L"FWFILE")`。
     OP1 1.13 在 `0x404419/0x40441e/0x404427` 用 `push 0x8c` (=140)，公开 v1.04 在 `0x404339/0x40433e/0x404347` 也是 `0x8c` (=140)。
   - `0x40435a call [0x57029c]` → `SizeofResource`；`0x404364 shr ecx,0xa` → `[edi+0x25c] = 66560>>10 = 65`（页数）；
     `0x404371 sub esi,ecx<<10` → 余数 0。
   - `0x404378 call [0x5702a4]` → `LoadResource`；`0x404387 call [0x5702a0]` → `LockResource`；指针存 `[edi+0x25a7c]`。
   - `0x4043a3–0x40443f`：对每页 `memset(edi+idx*1024+0x260, 0, 0x400)`（`call 0x542de0`），
     然后 `0x4043d0–0x404434` **逐字节 memcpy 1024 次**（4 路展开）从 `[edi+0x25a7c]` 到 `[edi+idx*1024+0x260]`。
     **无解密、无解压、无验签**。
   - `0x4044b0–0x4044ea`：对 65 页全部字节做 32 位累加和 → `[edi+0x25a60]`。
3. `0x4049a0–0x404d98`（发送流程）：
   - `0x4049e0 mov bl, byte ptr [edi+0x25c]`（65）；`0x404a0b mov ecx,[edi+0x25a60]`（累加和）；
     `0x404a3e mov dword ptr [ebp-0x4a4],0x3a0` → 报告头 `A0 03`（start）；
     `0x404a52` 写页数、`0x404a16..0x404a58` 写 4 字节累加和；`0x404a5e call 0x401e30`，`edx=0x411`（1041 B Feature Report）。
   - `0x404b6b–0x404c41` 页循环：`ecx = (idx<<10)|0x260|edi`（页缓冲指针），`eax=(idx+0x34)&0xffff`（页索引 0x34..0x74）；
     `0x404baa call 0x402a90` 与 `0x404bef call 0x402bf0` 各发送一次该 1024 B 页；每页 `Sleep(0x5a)`。
   - `0x402a90`：`rep movsd (ecx=0x100)` 原样复制 1024 B 到报告缓冲，报告头 `0x6a0` = `A0 06`，
     SSE `paddw` 求 16 位累加和填入头，再 `HidD_SetFeature(..., 0x411)`；
     `0x402bf0` 同样 `rep movsd`，报告头 `0x7a0` = `A0 07`，亦带 16 位累加和。**两条路径均为原始字节搬运**。
   - `0x404c67 mov word ptr [ebp-0x50],0x8a1` = `A1 08`（complete），`0x404cc1` 起 `HidD_GetFeature` 读回 4 字节，
     `0x404d12 cmp ecx,[edi+0x25a60]` 与设备回传的累加和比对（失败提示 `get all check sum error`）。
   - `0x404d85 mov dword ptr [ebp-0x50],0x9a1` = `A1 09`（复位/查询）。
   - `0x401e30` = `HidD_SetFeature` 重试封装（`0x401e4d`/`0x401e98` 调用 `[0x5701c8]`），
     `0x401ed0` = `HidD_GetFeature` 重试封装（`[0x5701c4]`）。
4. 设备枚举：正常模式 PID `0x1988`（`0x404605/0x404630 mov edx,0x1988; call 0x401bc0`），
   bootloader PID `0x1987`（`0x404861/0x40488e/0x4048d0`）；进入 bootloader 的报文头 `0x3aa1` = `A1 3A`（`0x4047d3`）。
   与 OpenMouse 记录的 EL1 `VID 0x3367 / PID 0x1988` 一致。
5. 状态/错误字符串（`0x1a24a0..0x1a2794`）：
   `FWFILE`, `Loading firmware file failed`, `Read firmware file failed`, `Mouse firmware current version %.2f`,
   `send bldr request failed`, `Open bldr device request failed`, `send bldr start request failed`,
   `send firmware block data...`, `send block data request failed`, `get all check sum error`,
   `send bldr complete request failed`, `Update Succeed, current firmware version is V%.2f`, `Update failed, try again`。
   **无 decrypt/encrypt/signature/verify 类提示**；校验只有累加和。

### 2.4 PC 端不含算法、密钥、IV、种子、明文副本或未加密下载路径

- 全 4 个 PE 扫描 AES S-box / inv-S-box / SHA-256 K / SHA-1 K / MD5 T / CRC32 表 / TEA delta `0x9E3779B9` /
  ChaCha/Salsa sigma / ASN.1 SHA-256 DigestInfo / P-256 p / LZMA props：**全部未命中**
  （唯一命中的 `00000000 ffffffff` 属 MFC 库常见常量，与升级路径无关）。
- 导入表无 `bcrypt.dll`/`crypt32.dll`/`BCrypt*`/`Crypt*`；`ADVAPI32` 只有注册表函数。
- PE 内 `http` 只出现 1–2 次，均为 manifest 的 `http://schemas.microsoft.com/SMI/2005/WindowsSettings`；
  `.bin`/`.hex`/`.ini`/`.fw` 字面量 0 次；无下载/OTA 代码路径。
- 资源全表扫描：除 6 个 `FWFILE` 外仅位图（`/3/*`，BITMAPINFOHEADER 头 `28 00 00 00`，熵 2–3）、
  对话框/字符串/版本/manifest。两个配置工具**没有** `FWFILE` 资源。无调试资源、无 DFU/OTA 包、无同一固件明文副本。
- 官方公开仓库核查：`api.github.com/users/EndgameGear/repos` 返回 11 个公开仓库；
  `OP1-8k-v2` 树只有 `README.md`（changelog 到 V1.04），`Firmware_1.04` release 附件为
  配置工具 v1.00 与 **固件更新器 v1.04**（已下载静态分析）；`OP1w-4k-v2` 只有一个配置工具 EXE；
  EL1 无对应官方仓库。公开旧版更新器 v1.04 的 5 块 `FWFILE` 结构、B 样页与新版完全同构，仍是密文。
- 公开第三方逆向资料（`Janlhin/Endgame_Gear_Web_Configurator`）只描述**配置协议**
  （`0xA1` 64B 命令 / `0xA0` 1041B 报告 / 1024B blob @ 偏移 16 / usage page `0xFF01`），
  与本次反汇编的 1041B 报告结构互相印证，但**没有**任何固件加密格式或密钥说明。

### 2.5 证据分级（EGG）

- **确定**：PC 端只做 `FindResourceW→SizeofResource→LoadResource→LockResource→memcpy(65×1024)→累加和→HidD_SetFeature`；
  无 crypto 导入/常量/密钥；无其它明文资源或下载路径；载荷无压缩/容器头；B 是自包含的随机样页而非解密掩码；
  无页间/包间密钥流复用。
- **强推断**：29–32 个唯一页是设备端才能解开的密文（逐包不同、不可压缩、无重复块、无掩码结构，
  且处理全部发生在 bootloader PID `0x1987`）；资源 ID 对应 `V1.xx` 版本号；B 是空白 flash 区的密文样页。
  **未确定**：具体算法、密钥长度、nonce 派生、是否有签名 —— 不猜测、不命名算法。
- **仅线索**：整体熵 7.94–7.96、无 ASCII 字符串、PDB 路径中的 `K26`/`package_k40_1.04` 工程名。

## 3. XBAB XA25 v2.02 详细证据

### 3.1 网页脚本（本地副本 = 线上当前版本）

- 线上 `https://ctrl.xbabtech.com/` 返回 HTML SHA-256 `10c7c5034bd7b44f36c837103f087c31ec04e97db577f05b33ec95199c1ac4ed`，
  其内联 `script1` 与本地 `D:\code\xa25\scripts\script1.js`（58,113 B，SHA-256
  `d0748b78e2500a743a3da80eb9af51ec836319a9d0a3adf8d062a48ee7581e0e`）**逐字节一致**；
  `script0.js` 亦一致；`settings.js` 与本地 `index.html` 一致。本地副本可信。
- 页面属性 `data-latest-firmware-bcd="0x0202"`、`data-latest-firmware-file="xa25v0202.fw"`，changelog v2.00/2.01/2.02。
- 关键函数（minified 名）：
  - `h(e,t)`：`let n=new Uint8Array(12); setUint32(0,e,LE); t && n.set(t.subarray(0,8),4)` → 12 B Feature Report = 4 B 命令 + 8 B 数据。
  - `m(e,t,n)`：`await e.sendFeatureReport(0,t)`, 可选 `receiveFeatureReport(0)` 取 12 B。`g()` 只截取前 12 B。`Wn(e)=m(on,h(e),!1)` 发命令。
  - `sa()`：`fetch(new URL(Rt,location.href),{cache:"no-store"})` → `new Uint8Array(await e.arrayBuffer())`，**原样返回**。
  - `oa(e,t)`（升级主流程）：校验 `byteLength`：`>0`、`>=128`、`<=32880`（bootloader app slot）、`%8==0`，
    然后 `async function(){...Wn(40)...}` 让正常模式设备重启进 bootloader；
    `m(on,h(41),!1)` 开始；
    `for(let n=0;n<e.length;n+=8){let a=e.subarray(n,n+8); await m(on,h(42,a),!1)}` —— **每 8 字节原样送命令 42**；
    `sendFeatureReport(0,h(43))` 触发编程/校验；
    之后轮询 `p(g(await receiveFeatureReport(0)))` 取状态码，交给 `zn(e)` 映射错误。
  - `zn(e)` 的 code 1..7：
    `3: "the package could not be decrypted. The device only accepts encrypted firmware packages."`、
    `4: "the signature check failed. The device only accepts signed firmware packages."`、
    `5: "the manifest does not match this device, or its security version is older than the one already installed."`、
    `6: "the packaged application image is invalid."`、`7: "the device could not verify the flashed image."`。
- 全文统计：`crypto.subtle` 0、`decrypt` 1、`encrypt` 1、`importKey`/`deriveKey`/`AES`/`RSA`/`ECDSA`/`SHA` 0、
  `Uint8Array` 14、`fetch` 3、`sendFeatureReport` 3；无长 hex/base64 常量，无公钥/私钥/对称密钥引用，无解包/解压缩代码。
  唯一 `decrypt`/`encrypt`/`signature`/`manifest` 字样都在上述错误提示文本里。
- → **网页只 fetch 原始 `.fw` 并按 8 字节块交给 bootloader；PC 端无解密、无密钥派生、无验签**（确定）。

### 3.2 `.fw` 包结构

- `D:\code\xa25\xa25v0202.fw`，20,680 B (`0x50c8`)，SHA-256
  `78776743b65ed59d48d98cba93f719195de57e69302ab1294d743a250904eaab`（与题给一致），
  重新从 `https://ctrl.xbabtech.com/xa25v0202.fw` 下载得到同一哈希。
- 全局熵 **7.99148**，χ² **243.72**（均匀期望 255±22.6，落在 0.5σ 内）；256 B 窗 χ² 204–312、512 B 窗 219–311，
  各窗口无统计边界；首 64 B `79 13 4e c6 a8 18 54 fb ...`，尾 64 B `... fd c2 5c dc 8c db 8c 2f`，均无魔数/长度/版本字段。
- 16B 对齐块 **1292/1292 全不同**；任意偏移 8B 子串重复 **0 次**（20,673 个窗口）；
  滞后 1..16384 的相等字节率 0.0031–0.0049（随机期望 0.0039）；8 个「列」（`d[c::8]`）熵 7.913–7.942、χ² 200–301，无列偏置。
- 长度 `20680 = 2585×8`，满足网页 `%8==0`；但 `%16=8`、`%32=8`、`%64=8`，**不是** 16 字节分组密文的整数倍，
  说明存在 8 字节对齐的额外字段（nonce/tag/长度之类），**无法从单个包确定**是哪一种，不猜测。
- zlib/bz2/lzma 压缩比 ≈ 1.00（不可压缩）；无 deflate 解压入口；可打印串最长 9 B。
- → 整包与均匀随机不可区分：**没有可识别头、版本清单、签名/密文边界、公钥或密钥引用**；
  manifest/signature 只在设备端错误码中被提及，属加密包内部（不可见）。

### 3.3 多版本比较尝试

- `https://ctrl.xbabtech.com/xa25v0200.fw` 与 `.../xa25v0201.fw` 均返回 **200 text/html、88,029 B**（SPA fallback，
  与控制页同哈希），不是固件包；线上页面脚本与 changelog 也只引用 `xa25v0202.fw`。
  → 公开可得的 XA25 固件包**只有 v2.02 一个**，无法做跨版本结构差分。
  （EGG 侧则用「同 ID 跨 updater / 跨设备」的 14 个载荷做了等价的多包比较。）
- 厂商公开博客/文档关于 SensorLock 只给功能与版本说明，不给机制、寄存器或封装格式；公开搜索未发现任何
  XA25 `.fw` 封装格式规范、打包工具或密钥材料。

### 3.4 证据分级（XA25）

- **确定（厂商设备端明文声明 + 源码）**：包是加密且签名的，设备端做解密、验签、manifest/安全版本检查；网页无解密。
- **确定（统计）**：整包无明文结构，无压缩特征，无边界，无多版本可比。
- **未确定且不得猜测**：加密算法、密钥存放位置、签名方案、manifest 字段布局。

## 4. 分类判定

| 对象 | 分类 | 理由 |
|---|---|---|
| EGG EL1 1.03 / OP1 8k v2 1.13 `FWFILE` | **C** | 取得明文必须依赖设备内密钥/调试口或攻击 bootloader 安全校验；公开升级器、公开旧版更新器、配置工具、官方仓库与公开文档均无解包路径、无算法/密钥、无明文副本、无未加密下载。 |
| XBAB XA25 v2.02 `.fw` | **C** | 明确「公开资料不可行」：设备端解密 + 验签 + manifest + 安全版本回退，网页只转发原字节；单包全随机、无边界、无密钥引用、无其它公开版本。 |

**停止解密路线。** 按约定，若结论为 C 则回到 ORCUS β7 的开发；但在用户确认本阶段结论之前，
本轮**不改** `OrcusConfig` 任何源码、不刷写、不做真实设备配置。

## 5. §6 最小只读验证步骤（仅当用户想进一步「压证」，不改变 C 判定）

1. 对 `0x404330`/`0x404410`/`0x402a90`/`0x402bf0` 做控制流图级复核（已用 capstone 线性反汇编 + 机器码模式交叉验证，可再以另一反汇编器确认无隐藏分支）。
2. 若厂商/MCU 供应商将来公开发布 bootloader SDK 或固件打包工具，检查其是否公开给出**算法与公开常量**；
   注意：设备内密钥本身属于禁止范围，即使文档出现也不能用于提取/猜测密钥。
3. 若出现第二个公开 XA25 版本，重复 §3.2 的统计与 8 字节列分析，确认是否存在不变的明文头/nonce 边界。
4. 用 unicorn 在内存中仿真 `0x404330` 的 memcpy 与累加和路径，验证「输出 == 资源原字节、累加和 == 已算值」，
   纯内存、不接触设备（当前已有等效的离线字节级复现：`fw_xor_probe.py` / `fw_keystream_test.py` 的页级校验）。

## 6. 本轮生成的文件（均在 `D:\code\xa25`，未进项目仓库）

分析脚本：`pe_resources.py`, `extract_fwfile.py`, `fw_structure.py`, `fw_xor_probe.py`, `fw_decrypt_probe.py`,
`fw_keystream_test.py`, `disasm_updater.py`, `dis_range.py`, `find_fwfile_xrefs.py`, `xrefs.py`,
`crypto_constants.py`, `xa25_script_probe.py`, `xa25_live_compare.py`, `xa25_fw_structure.py`。
输出：`pe_resources.out`, `fw_structure.out`, `fw_xor_probe.out`, `fw_decrypt_probe.out`, `fw_keystream_test.out`,
`disasm_EL1.out`, `disasm_OP1.out`, `ctx.txt`, `egg_send.txt`, `fwfile_xrefs_EL1.out`, `crypto_constants.out`,
`xa25_script_probe.out`, `egg_fw/`（本地提取的 FWFILE 块）, `pub_*.fw`, `gh_*.json`,
`OP1_8k_v2_Firmware_Updater_v1.04.exe`（官方公开旧版，仅本地只读分析）。
