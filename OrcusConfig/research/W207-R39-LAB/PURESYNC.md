# PureSync 与 ORCUS W86/R36 对照

上游 [shaiuxx/WLMouse-Beast-X-V2-PureSync](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/tree/14ae0b6806671271c35418093a5432686d6583fe)。仅做离线静态检查和 ORCUS 原厂指令重放。没有运行上游应用，没有向设备写命令。

## 触发与观测

[主机配置](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/blob/14ae0b6806671271c35418093a5432686d6583fe/puresync-app/src/protocol/hidTransport.js#L639-L678) 的 Locked 路径传递模式 2、页 07、寄存器 40、A 值 41、B 值 40，默认提前量 60 µs，可被调用者覆盖。Raw 走另一条运动处理分支，未发现 36×36 像素传输协议。不能从应用名称判断曝光。

[鼠标 HEX](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/blob/14ae0b6806671271c35418093a5432686d6583fe/firmware/puresync/WL_BEAST_X_V2_8K_Mouse_54LM20_PureSync.hex) 的 Thumb 指令中存在两类不同路径。以下均为 WLMouse 地址。

- 0x3F308 的配置路径在 07/40 打开后配置 06/53 与 06/54。
- 0x3FC06 的模式 2 路径计算候选时刻。0x3FC54 捕获计时器，捕获值加 5 个计时单位超过第二时刻则放弃。0x3FC72 取状态偏移 8、9 调用 0x3FDA8。0x3FC94 检查比较事件，模式 2 在 0x3FCD0 取偏移 10 作为第二个值，再调用同一例程。0x3FE24 组装寄存器号置高位和数据的两字节 DMA 事务。该机制支持定时门控这一解释，未证明每次成功写入都生成一次曝光，也未证明 MOTION 每帧翻转。

## ORCUS 匹配范围

在本目录执行 python puresync_compare.py。可追加上游鼠标 HEX 本地路径以核对五段指令指纹。puresync_profiles.json 保存三种模拟读取返回值下各 32 组分派结果。三种分组一致。每组扫描中有 20 条路径写入所查寄存器，其中 6 条使用 06/53=03 和 06/54=0E。五条同时写 07/42=28，一条写 14。相同的前两个参数无法唯一确定周期。未把第三方提前量或寄存器值写入 ORCUS。

## 验证顺序

1. 先在共同采样时钟下记录光学曝光、P0.08、SPI 片选和数据。分别统计静止、运动及两次读取间多个曝光的情况。一次读取后才重新出现的边沿不能直接当作曝光计数。
2. 若有隔离测试硬件，再比较固定模式下的无门控基线与门控时刻阶跃。独立检查曝光相位是否随阶跃平移、每周期曝光数和漏帧。先确认第二次写失败时可退出门控及恢复运动读取。
3. [接收器协议](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/blob/14ae0b6806671271c35418093a5432686d6583fe/puresync-app/src/protocol/hidCodec.js#L995-L1078) 分别报告主机 IN 相位、余量与端点忙延后次数。R36 当前只有 SOF 软件参考。应先用 USB 总线记录区分主机 IN、端点就绪与发送完成，按微帧配对。端点忙计数单独不能证明错过主机轮询。没有独立 IN 观测时不改变 R36 目标。
