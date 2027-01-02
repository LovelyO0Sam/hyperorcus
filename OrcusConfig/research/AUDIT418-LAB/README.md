# AUDIT418 — DMA 描述符不变量/写序（纯测试）

W293 上 phase 0..7 × adaptive × 前 phase 字节
{0,1,5,255} × publish 图样穷举 256 例，Unicorn
写钩子记录全部内存写，与模型有序序列逐项一致：
描述符（ptr,len,len）在 CS 拉高前提交、CS 在
subscribe/publish 前、phase 字节在 publish 后、
timer 写最后且仅 phase>=5、白名单外无写、
ptr 4 对齐且 ptr+len<=BUF+35、adaptive 仅
收缩 phase 2/3。固件不变，池 33B/8B。
