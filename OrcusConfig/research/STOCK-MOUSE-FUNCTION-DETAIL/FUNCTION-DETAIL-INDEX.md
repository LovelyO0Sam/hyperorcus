# 普通鼠标新增功能入口（研究别名）

N：原生虚拟普通回放；S：静态；B：边界。中途anchor不是新函数；跨度不是完整长度。

| 入口 | 地址/等级 | 输入 | 输出 | 未知 |
|---|---|---|---|---|
| effective_DPI_resolver | 0xe06893c / N | profile index, output X/Y pointers | temporary ordinary override else cached selected profile pair; both zero -> default1600 | alternate profile pair flag name unknown |
| ordinary_DPI_preparation | 0xe0689c8 / N | profile index and four output pointers | resolve effective DPI and optional preparation scale | only ordinary default optional flag path replayed; alternate condition semantics unknown |
| ordinary_profile_optional_flag | 0xe06899c / S | profile index | ordinary per-profile flag read | meaning/source not assigned |
| ordinary_DPI_apply | 0xe068c18 / N | active ordinary profile and known mode descriptor | compute effective pair; set software coefficient then ordinary sensor callback | physical callback outcome/generation not proved |
| axis_coefficient_configure | 0xe0730bc / N | ordinary requested X/Y and output pair pointers | mode4 clamp40000 per axis; GCD reduced ratios; residual reset | mode2 static cap not tested as supported current path |
| temporary_DPI_override_set | 0xe068c98 / N | ordinary temporary X/Y pair | store temporary pair and enable then DPI apply | exact user UI mapping name not independently confirmed |
| temporary_DPI_override_clear | 0xe068cb8 / N | ordinary mapped release boundary | disable temporary pair then DPI apply | physical release delivery not observed |
| ordinary_full_profile_apply_prefix | 0xe0708e8 / N | selected profile with stored stage table | refresh selected stage effective pair and apply | test stops after ordinary DPI callback; other apply routes not run |
| ordinary_button_edge_state | 0x23001e20 / S | ordinary button index/edge-related state | uses native per-button record, profile gates, maps ordinary press/release, schedules continuation | exact physical level/pin and debounce time units unknown |
| ordinary_button_continuation_state | 0x23001fe0 / S | ordinary indexed button state and event input | deferred transition handling, mapped press/release/rearm | callback delivery/scheduler and physical time unknown |
| ordinary_button_continuation_schedule | 0x23001c60 / B | ordinary button identifier and native timing result | selects continuation callback or ordinary scheduling branch | opaque helper details and exact user time semantics unknown |
| ordinary_button_signal_wrapper_a | 0x230021c2 / S | ordinary descriptor-derived button id / edge state | known direct button-edge state call boundary | mid-function anchor only; not counted as independent function |
| ordinary_button_signal_wrapper_b | 0x23002292 / S | ordinary button edge state | known direct button-edge state call boundary | mid-function anchor only; not counted as independent function |
