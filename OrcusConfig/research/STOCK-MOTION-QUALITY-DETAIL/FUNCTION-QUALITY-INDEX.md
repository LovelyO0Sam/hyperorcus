# 普通运动质量函数增量目录

N+ 纯native虚拟算术回放，S 静态，局部比较跨度非完整长度。

| 功能别名 | 地址/等级 | 输入 | 输出 |
|---|---|---|---|
| optional_gain_transform | 0xe06886c / N+ | current signed input and ordinary curve state | signed gain/normalization with carry and clamp, no motion history average |
| periodic_speed_estimator | 0xe06875c / N+ | ordinary signed accumulated XY, normalization and nominal interval | integer magnitude then optional Q16 IIR of speed, gain lookup |
| curve_interpolate | 0xe08006a / N+ | speed and ordinary points/slopes | Q16 gain interpolation/clamp/round, not synthetic displacement |
| unsigned_divide64 | 0xe0682a8 / S | ordinary nonzero denominator math path | used by speed estimate, not standalone full ABI audited |
| ordinary_button_delay_profile_cache | 0xe06c108 / S | selected ordinary profile | copy six ordinary delay/state bytes to cached config |
| ordinary_button_delay_getter_a | 0xe06c150 / S | cached ordinary parameter | return byte from ordinary button timing cache |
| ordinary_button_delay_getter_b | 0xe06c15c / S | cached ordinary parameter | return byte from ordinary button timing cache |
| ordinary_button_delay_getter_c | 0xe06c168 / S | cached ordinary parameter | return byte from ordinary button timing cache |
