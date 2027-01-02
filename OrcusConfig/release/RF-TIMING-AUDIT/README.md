# RF Timing Audit · 严格的主机侧时序记录检查

适用项目：LAMZU ORCUS ZERO / Crystal 8K（仅普通输入报告）。这是独立、纯软件、只读的证据检查工具，不含鼠标或接收器固件，不读取 USB 设备、无线包或系统设置，也不能控制回报率、相位或 SPI。不会自动刷入任何东西。

## 为什么需要

原 R39 `autotin.py` 按“IN 时刻 + 固定 125 µs”判断 ACK 的最后期限。若下一次真实 IN 提前 1 µs，旧事务的 ACK 在下一次 IN 之后才出现仍可能被原检查器认定为通过。本版以**下一次实际观察到的普通运动端点 IN**作为提交关联边界，同时拒绝重复身份、错归 ACK、时钟/时间边界不确定及无下一 IN 的最后一份报告。R39 原文件完全不变。

## 使用

进入本文件夹，在 PowerShell 执行（Python 3，标准库即可）：

```
python -B audit.py sample.csv metadata-example.json
python -B test_audit.py -v
```

sample.csv 为 3 条合成样本 + guard，不足 24,000 个样本，因此第一条应返回 1，且 strict_order_report_count=3。完整测试包括原 R39 的 24,000 条干净数据及一条真实次序错误的合成对照。第二条应返回 0 并显示 OK。

使用自己的**独立解码数据和时间元数据**：

```
python -B audit.py path\trace.csv path\metadata.json
```

退出 0 表示给定日志在其声明的边界内通过；1 表示日志未通过；2 表示文件/元数据/格式错误。所有输入仅被读入，结果 JSON 输出到终端。不会自动选定任何真实设备参数。最多 120,000 行、16 MiB CSV，10 秒捕获相对时间；请按单一试验、单一端口划分。不要把鼠标身份/序列号或其他私人信息放入报告 ID，只需短程唯一标签。

## CSV 与时钟契约

列：`time_us,event,endpoint,token_id,report_id,expected_token_id,clock_id`。可另加可选 `sof_index`（当前实际 SOF 自 0 起编号；首 SOF 前 -1；不是 expected token 的 epoch）。全部时间按单一捕获起点计、单调不减，单位 µs，不允许软件 SOF/端点完成冒充真实总线 IN/ACK：

| event | 实际需观测的时间 | 身份字段 |
|---|---|---|
| sof | 总线 SOF 开始 | endpoint、三个身份字段留空 |
| host_in | 真实运动端点 IN 开始 | endpoint=motion，token_id 唯一 |
| ready | 同一时钟域里该份独立运动报告已就绪 | endpoint=motion，report_id 与 expected_token_id；token_id 空 |
| data_ack | 真实对应 DATA 事务的 ACK 结束 | endpoint=motion，report_id 与实际 token_id；expected_token_id 空 |
| gap | 整体采集缺口 | 所有身份空；拒绝试验 |

仅支持已解码、已匹配的记录，不能从 SOF 推算出 IN 或从完成回调推算 ACK。ready 的 intended token 必须独立记录，不能由 ACK、时间桶或最接近 IN 倒推。允许 ready 在首 SOF 之前。每个已闭合 SOF epoch 正好一个 motion IN；最后一个开放 epoch 必须出现一个**确实观测**且未计分的 guard IN，证明最后报告 ACK 在下一真实 IN 之前。若未捕获这个 guard，即使有结束 SOF 也拒绝；不要补造 guard。guard 不能有待评估 ready/ACK，确保试验已经在完整事务边界截止。

metadata.json 参考本夹合成样例，需要 schema_version=1、clock_basis=common_monotonic_capture_relative、time_unit=us、指定 timestamp_semantics、all_motion_in_observed=true、trace_kind（synthetic 或 declared_decoded_bus）、trial_margin_us（22 / 16 / 12 / 10 之一）、port、clock_id 与 timestamp_uncertainty_us。每行 clock_id 必须一致，时间戳误差上界必须覆盖单个事件的量化、时钟同步和测量误差；两事件的差值按两倍误差保守计算，边界相等或可能重叠一律拒绝。同步不确定、采集缺口、无法独立声明时钟来源时不能使用合格结果。元数据是操作者的声明，程序不能认证声明、硬件或数据来源。示例的误差 0.05 µs 是**合成数据参数**，不是 ORCUS 实测。真实捕获不可照抄该值。

## 判定与边界

必须有至少 24,000 份完整、按序、唯一关联报告（8K 时标称约 3 秒），覆盖全部已闭合 epoch；SOF 间隔在 125±1 µs 内（含误差），每次 ready 在目标 IN 前、ACK 在实际 IN 后且下一实际 IN 前（严格、不重叠）。同时检查 IN 相位稳定性与声明的 lead 余量；相位不做跨 SOF 混叠；误差保守计入。strict_order_report_count 是局部满足事务关联时序的计数，不代表整组通过，只有 passed 才表示本组日志符合约定。最后 guard 不计入。

不会输出伪造的延迟改善、硬件 FPS、曝光相位、真实接收器/USB 端到端延迟、SensorLock/FrameSync 或未来丢轮询概率。不能凭合成 PASS、历史批次末值、鼠标主机软件回报率或本审计直接下结论。若要求真实验证，须单独提供独立可信的实际总线 IN/ACK、同一时钟的 ready 和误差依据，再按此审计检查顺序。原始研究 `research/ARCH-RF-LAB` 保留原厂普通路径核对和旧问题复现。工具修复的是校准假阳性，不是已确认的硬件低延迟提升。

## 文件

audit.py：新检查器；test_audit.py：回归；reference_r39.py：原 R39 检查器的逐字节副本，仅供测试比较；reference_fixtures.py：原 R39 合成生成函数，仅提取函数不执行其测试入口、不写旧结果；sample.csv 与 metadata-example.json 为合成小样例；TESTS.txt 为运行结果；manifest.json 与 SHA256SUMS.txt 用于完整性校验。
