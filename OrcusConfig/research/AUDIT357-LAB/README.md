# AUDIT357 — cfg_set8 畸形配置字 Unicorn 扫描（纯测试）

20000 组随机请求字节 14–18 / armed 状态 / 已存 legacy
半字 / legacy_save 结果，对真实 W293 `cfg_set8` 与独立
模型比对：接受集（phase<125、adaptive⇒gate、
period 80–105、gain≤4、legacy 标志合法）、成功才原子
提交 HW+124/HW+160、任何拒绝零状态变更。4952 组
接受，全部一致。

教训：Unicorn 改写已执行过的代码不失效 JIT 缓存，
桩必须用 Arm.stub 钩子而非 mem_write 覆盖（本测试
初版因此在第 70 例误报）。固件不变，池 33B/8B。
