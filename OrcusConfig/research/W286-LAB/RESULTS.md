# W286 results (offline only)

Not flashed or measured on hardware; receiver forwarding of
the idle probe remains unverified. Not a zero-bug claim.

- `W286.hex` SHA256:
  `b911f3218a6a21795fd12e38313f73c10592b6687297d9a98080b46b3bc2c6f0`
- Protocol/schema `0x0261`, configurator 1.70, pools 38B/8B.
- Root cause: gate is config-word bit15 (HW+125 bit7);
  W282–W284 shift 16 was already correct. W285 shift 24
  tested the HW+124 watchdog counter bit7, so its probe
  fired in gate/adaptive modes (counter <128) and was
  suppressed in continuous mode (counter >=128). Its test
  wrote the config one byte low and masked both.
- Unicorn (real layout, counter 0/1/127/128/200/255):
  continuous probes, gate-only and gate+adaptive do not,
  for every counter value; default-off, motion, lift and
  depth>=1 untouched; W285 contrast reproduced; merge
  barrier inherited.
- Historical rebuilds byte-identical W253–W285.
- Driver source synced (schema 0x261/W286; idle checkbox
  disabled on W285 schema 0x260, APPLY there clears bit4);
  not compiled on Windows here.
