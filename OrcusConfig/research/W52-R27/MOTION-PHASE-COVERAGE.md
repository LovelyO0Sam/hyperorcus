# Conditional observability, not a sensor measurement
A hypothetical independent active-low rectangular pulse, period 62.5 us, sampled at actual W46 offsets 56/74/84/91/106 us with phase stepped by 0.1 us, is sufficient to show why a three-level vote cannot be advertised as universal optical locking. W46 accepts pre91 low / post106 high and window 100 (U26), 110 (center), 111 (U24). The premise deliberately excludes the real gate response, surface-dependent pulse generation, and exposure timing, which are not measured.

|Hypothetical low width (us)|Center phases /625|Directional phases /625|
|---:|---:|---:|
|4|0|40|
|8|10|70|
|12|50|70|
|16|90|60|
|24|80|70|
|32|0|150|
|40|0|100|
|50|0|0|

In this limited pulse family center may be unreachable, and one sign may be unobservable. With the four-pulse attempt cap and center-only replenishment, failure to converge is expected for those inputs. It would be unsafe to increase the correction budget or reverse its sign solely from this hypothetical model. Replacing the observation with a documented per-exposure event or a verified counter and calibration of its phase transfer is the actual prerequisite for claiming optical lock. Do not apply V3 GPIO or register mappings without ORCUS-specific evidence.
