# XBAB XA25 公开与测试包：继续尝试静态提取的结果

日期：2026-12-26。范围：只读下载公开/测试站页面和 `.fw`，本机离线结构分析。
**没有访问或刷写鼠标、没有运行 WebHID、没有联系厂商、没有尝试绕过设备端解密/签名。**

## 1. 新发现的两个测试站

用户提供并确认可访问：

- 新测试站：<https://94eb6ed5.xbabctrl.pages.dev/>  
  `data-latest-firmware-bcd="0x0303"`、`data-latest-firmware-file="xa25v0303.fw"`。  
  页面更新记录最高为 **v3.03**，写明支持 PAW3950 与 PAW3955、1 DPI 步进、独立抬升/落下距离、减少放置时的 SensorLock spinout。  
  页面 94,869 B，SHA-256 `68163feb25ec74d0b0b5c55316803a98c74cdc693a6239b1309cb95e9cd5a736`。
- 旧测试站：<https://7951a246.xbabctrl.pages.dev/>  
  页面仍写 `data-latest-firmware-bcd="0x1699"`、`data-latest-firmware-file="xa25v1699.fw"`，更新记录最高只列到 v2.01。  
  页面 87,404 B，SHA-256 `83302d50b5d7cac9b831d6eb8b2e82c33cccca92bb77348ba015febccb862419`。  
  `0x1699` 是测试站的版本标签，不应直接等同于正式 v2.01；本报告称其为“旧测试站 0x1699 包”。

两个站点的固件都可下载成字节文件，**但下载得到的是设备接受的加密包，不是可反汇编的明文应用**。

| 包 | 来源 | 字节数 | SHA-256 | 熵 (bit/byte) | 256 桶 χ² |
|---|---|---:|---|---:|---:|
| 旧测试站 `xa25v1699.fw` | 7951a246 测试站 | 20,864 | `e386bec93b5d8590fb3be9ece09467671b566558fa2971ccf7eff6a8ae243754` | 7.99025 | 280.52 |
| 正式 v2.02 | ctrl.xbabtech.com | 20,680 | `78776743b65ed59d48d98cba93f719195de57e69302ab1294d743a250904eaab` | 7.99148 | 243.72 |
| 新测试站 `xa25v0303.fw` | 94eb6ed5 测试站 | 22,904 | `cc76278275f189d7eea91acc3a5adb958b51a3e19a6c3b53b1db0c1fc4e44a3e` | 7.99149 | 269.61 |

本机保存位置（不在固件发布物中）：`D:\code\xa25\test_sites\xa25v1699.fw`、`D:\code\xa25\beta_v303\pub_xa25v0303.fw`；正式 v2.02 仍在 `D:\code\xa25\pub_xa25v0202.fw`。未把这些厂商固件复制进 ORCUS 发布包。

## 2. 对三个包的进一步静态检查

新增可复现工具：[xa25_public_package_audit.py](xa25_public_package_audit.py)，结果：[xa25-public-package-audit-20261226.json](measurements/xa25-public-package-audit-20261226.json)。

测试内容与观察：

1. **高熵分布覆盖整个包。** 512 B 滑动窗口的熵接近 8；没有可识别明文头、版本字段、ASCII 路径或固件结构边界。三个包都是明显不同的、近似均匀的密文/封装数据。
2. **8 B 对齐检查。** 所有长度都是 8 的倍数（网站要求），但不全是 16 的倍数：旧包 `mod 16 = 0`，v2.02 与 v3.03 `mod 16 = 8`。因此不能简单当作标准 16 B 分组密文（也可能有 8 B 对齐的 nonce/tag/头部）。
3. **块重复检查。** 三个包内，16 B 对齐块均没有重复；8 B 对齐块也无重复。没有 ECB 式重复块，也没有明显的空白区或明文尾部。
4. **常见压缩排除。** 对前 128 个偏移尝试 raw-deflate、zlib/gzip（包括 31/47 wbits），没有输出超过 64 B 的可解压流。bz2、lzma 直接解压也失败。高熵不能仅用普通压缩解释，至少不是无封装的常见压缩文件。
5. **多版本差分。** 这是本次新增、此前只有单一 v2.02 时无法做的工作：

   | 对比 | 同偏移相等字节比例 | 同偏移 XOR 后零字节比例 | XOR 后熵 | 最长公共子串 |
   |---|---:|---:|---:|---:|
   | 旧测试 vs v2.02 | 0.00387 | 0.00387 | 7.9902 | 4 B |
   | 旧测试 vs v3.03 | 0.00398 | 0.00398 | 7.9914 | 3 B |
   | v2.02 vs v3.03 | 0.00305 | 0.00305 | 7.9905 | 4 B |

   随机字节相等的期望约为 0.00391，XOR 后熵仍约为 7.99。**三个包没有暴露可重用的密钥流、共享明文头或大量相同代码段。** 即使 v2.02 与 v3.03 功能同源且可能共享一部分原厂代码，密文也没有提供可利用的字节关系；若包内另做了压缩，这个差分更不能单独证明密钥是否不同，但已经不存在“拿两个版本异或出明文”的捷径。

这些检查是结构性的，不是密码学证明，不能据此宣称已经确定算法或安全强度。

## 3. v3.03/旧测试站网页是否泄露了解包路径或密钥？

重新检查两个测试站内联脚本（旧约 58 KiB、新约 63 KiB）：

- 两者都有 `sendFeatureReport`/`receiveFeatureReport` 的固件更新流程：重启进 bootloader（命令 40），开始（41），按 8 B 块发送（42），最后触发编程（43）。
- 错误文本同样明确提到设备端解密、签名、manifest/安全版本和镜像校验。
- 没有 `WebAssembly`、额外 WASM/Worker 解密模块、`.map`/source map，也没有长 base64/hex 固件密钥常量。
- v3.03 页面额外出现了 PAW3950/PAW3955 双支持、1 DPI/LOD 和设置迁移等 UI/功能，但固件传输层仍是原样字节转发；没有看到在浏览器端解密、验签或生成可读镜像的代码。

所以，网页/测试站这个面向用户的入口没有提供能静态解包的合法路径。静态“全部尝试”仍然停在同一个设备端信任边界：**固件包是加密 + 签名的，解包需要设备内材料。**

## 4. 为什么不能像 ORCUS/Viper 那样直接反汇编

此前能够对 ORCUS、Viper 做反汇编，是因为官方镜像以明文 Intel HEX 提供，或升级器里的应用块可解析。XA25 的公开/测试更新器没有携带明文：

- 不是把 `.fw` 改扩展名的问题；
- 不是缺少一个公开的压缩工具；
- 不是“高熵就是加密”的统计猜测，而是页面错误信息明确说明设备`only accepts encrypted firmware packages`、`only accepts signed firmware packages`，并由 bootloader/manifest 校验；
- 在拿到设备解密后的应用镜像之前，对 20–23 KB 均匀密文做 Capstone/Ghidra 反汇编只会得到随机的无效 ARM 指令，不能获得 SensorLock 控制逻辑。

若继续沿反编译路线，现实可行的入口只有：

1. 合法地从 XA25 设备导出**已解密**的应用区（例如有权使用该硬件的调试/恢复接口）；或
2. 厂商/作者提供明文固件或打包资料；或
3. 作者公开分享实现细节——tekkusai 已公开表示愿意向请求者分享 SensorLock 实现且不收版税（<https://x.com/tekkusai/status/2135788918519837009>）。这是目前比密码破解更现实的路线。

没有任何证据支持继续尝试绕过 bootloader 的签名/密钥隔离。本报告没有这么做。

## 5. 本轮复现

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig
D:\SuperLamzu\.venv\Scripts\python.exe -B xa25_public_package_audit.py `
  --output measurements\xa25-public-package-audit-20261226.json
```

下载命令（只读、公开站点）：

```powershell
curl.exe -sS -L --max-time 45 -A "Mozilla/5.0" "https://7951a246.xbabctrl.pages.dev/" -o D:\code\xa25\test_sites\7951a246_index.html
curl.exe -sS -L --max-time 60 -A "Mozilla/5.0" "https://7951a246.xbabctrl.pages.dev/xa25v1699.fw" -o D:\code\xa25\test_sites\xa25v1699.fw
curl.exe -sS -L --max-time 45 -A "Mozilla/5.0" "https://94eb6ed5.xbabctrl.pages.dev/" -o D:\code\xa25\test_sites\94eb6ed5_index.html
curl.exe -sS -L --max-time 60 -A "Mozilla/5.0" "https://94eb6ed5.xbabctrl.pages.dev/xa25v0303.fw" -o D:\code\xa25\beta_v303\pub_xa25v0303.fw
```

本轮结论：**两个测试站都能拿到 `.fw` 包（20,864 B 与 22,904 B），但两者都是高熵、设备端解密/签名的封装；没有获得可反汇编明文，也没有新的 SensorLock 实现证据。** 相比上一轮，新增了三个版本的交叉差分和 v3.03 测试站脚本核查，结论仍是当前公开材料无法完成反编译；下一有效路径是明文镜像或直接向作者索取 SensorLock 实现资料。

## 6. 升级器搜寻（用户要求“想办法找到升级器”）

进一步查过官方产品页、支持页、GitHub 组织、公开搜索/归档及本机后，**XBAB 没有发布可作为独立 EXE 安装的 XA25 升级器**。官方产品页 [xbabtech.com](https://xbabtech.com/) 的 Configuration 项明确写的是 **“Browser control panel (WebHID)”**、“nothing to install”；支持页也只有 Discord/邮件联系方式，没有下载列表。GitHub 的 XBAB-Tech 组织只有 `MousePlotter` 和 `MousePlotter-Live` 两个仓库，没有升级器或固件源码。

因此，**XBAB Ctrl 网页本身就是官方升级器**：它内联 WebHID 逻辑，按 `data-latest-firmware-file` 下载 `xa25vXXXX.fw`，再用命令 40/41/42/43 送进 bootloader。我们已下载/保存这一页（测试站页面及 `D:\Downloads\Chrome\XBABCtrl.html`），并静态检查过其脚本；没有密钥、浏览器端解密、签名工具或独立升级器入口。所谓 “Download this page” 只是生成不含固件的离线 HTML，不是离线刷写包。

### 找到的 Nuvoton 官方工具（不是 XA25 升级器）

M483 是 Nuvoton 芯片。公开的 [OpenNuvoton/M480BSP](https://github.com/OpenNuvoton/M480BSP) 中有官方安全启动/安全 ISP 示例工具，我下载到本机 `D:\code\xa25\nuvoton` 做了静态识别：

| 文件 | 大小 | SHA-256 | 用途 |
|---|---:|---|---|
| `SecureBootMaker.exe` | 83,968 B | `e5e0e2eae96a3ee1404a3243cdee3ec3ba1178acd64d8cac2975d60d6e12b3da` | Nuvoton 示例的 ECDSA/SHA-256 安全启动镜像生成器，不含解密器 |
| `SecureISPTool.exe` | 1,092,096 B | `ae9c5f30720e236fa781f650db4301fd216bda5fc56b4e46f3407b43f22af65f` | 与 BSP `SampleCode/SecureBoot_LD/SecureISP` 示例配套的 Windows 工具 |

它们**不是 XBAB 的升级器，也没有发现 XBAB 密钥或 XA25 固件**：

- Nuvoton 的 SecureISP 示例 `CMD_PACKET_T` 是 64 B、带 CRC16/CRC32 的命令包；XBAB 网页更新流程是 12 B Feature Report、4 B 命令号 + 8 B 数据，协议不同。
- Nuvoton BSP 的 SecureBoot 示例公开的是示例密钥和带 `_SBoot.hex` 输出的签名流程；XBAB 的 `.fw` 是 20–23 KB 近似均匀的加密封装，不能按该示例的明文/签名格式套用。
- 不要把 `SecureISPTool.exe` 当作 XA25 的刷写工具；它只面向该 BSP 示例。真实的 XA25 使用的是 XBAB 自有设备端验证流程，公共 Nuvoton 工具不包含它的密钥材料。

结论：**公开渠道没有找到 XA25 的原生 EXE 升级器；官方只有 WebHID 升级页。** 能检查的官方页面、测试页脚本与 Nuvoton 公共参考工具都已覆盖，仍没有拿回一个会在 PC 端解密 XA25 `.fw` 的程序。如果存在泄露/私有的原生升级器或内部测试工具，需要拿到具体文件或下载链接后才能继续静态分析；拿不到时，升级器路线与之前的加密包路线一样停在设备端密钥边界。
