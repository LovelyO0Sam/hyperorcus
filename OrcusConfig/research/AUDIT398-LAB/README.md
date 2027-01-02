# AUDIT398 — hw_arm_a 门/故障码精确差分（纯测试）

8000 组有效基线环境随机变异 0..3 字段，模型按序
走检查表：magic/mode/ready/orient→故障 1；busy、
描述符指针、SPIM 配置字、TIMER 字、SPIM+0x188、
DPPIC+0x500→mismatch 故障码 0x17..0x38 且违规
值存 HW+100；DPPIC grant≠3→故障 3；sync_enter
rc≠1→故障=rc；成功故障 0x10、rc1。DPPIC grant
用写钩子模拟。全部一致。固件不变，池 33B/8B。
