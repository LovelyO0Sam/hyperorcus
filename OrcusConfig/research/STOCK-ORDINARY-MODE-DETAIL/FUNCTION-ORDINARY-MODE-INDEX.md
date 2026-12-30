# 普通 Mode 补充索引（静态边界）

| 普通证据条目 | scoped 范围 [start,end) | 结论 | 级别 |
|---|---|---|---|
| ordinary_initializer_select_prefix | e0728c4..e0728f0 | 1/2只写内部 tag；4进入原厂描述符路径；非1/2/4不安装 | S |
| ordinary_rebind_select_prefix | e072a20..e072a4c | 只有4安装现有普通描述符并走既有 callback | S/先前 mode4 N |
| ordinary_report_descriptor_gate | e072a7c..e072ab0 | 运行态 descriptor/callback 决定 launch，非内部 cap tag | S/先前 mode4 N |
| ordinary_axis_cap_tag_select | e0730bc..e0730da | 已知内部 tag=2→数学30000 cap，对照普通40000 cap | S/先前 mode4 N |
| ordinary_sensor_model_GET | e07181c..e07182e | 用户既有 ordinary model GET 读运行态字段，与内部 tag 不同 | S/此前合法GET依据 |

S=原厂/W134相同 scoped 静态反汇编；prior N=之前仅合法 mode4 普通数据路径验证，本轮未重跑。不存在 mode1/2/3 native replay 或其它完整普通模式证据；未追未知初始化参数、物理资源或服务。
