# W112 mouse-only hot path optimization (offline candidate)

Original project: Qiye-Theideamaker/ViperV4Pro-OpenConfig; non-commercial research only.
Target: ORCUS ZERO H20 wired application USB 37B0:0042, original update mode 37B0:0043. No receiver update.

Based on known W108. Three exactly bounded changes:
1. Ordinary SPI launch before CS: inline two acquire loads without relaxing memory ordering. Successful 6B dispatch-to-return instruction count 112 -> 108. CS-low to START unchanged at 67 instructions, exact path and native writes retained.
2. Ordinary mouse USB 16B type-3 record: four aligned stores initialize the private local stack record instead of the original 15 byte-store loop. The only extra initialized byte is the private type byte immediately overwritten by the same stock instruction. Record-init 70 -> 6 Thumb instructions; 64 instructions removed on every tested type-3 producer invocation. No USB descriptor/buffer ownership, report length, queue policy or timing settings altered.
3. Passive W108 GET response schema now 0x0112 (one changed immediate byte). The bundled Read112.exe checks the nonce and schema; it is read-only, wired-only. Other GET fields and invalid-slot accounting are unchanged.

Offline evidence: 320 SPI launches (35 accepted), 96 motion/IRQ sequences, 36 foreground/IRQ interleavings; 48 private record init cases, 2304 queue producer cases, 8 unaffected control routes, 32 USB alloc/enqueue failure/retry/disconnect/reconnect lifecycles; 96 stock sensor recipe traces, 47 calibration, 7 CS, 112 recovery, W108 diagnostic regression and 124 existing unit tests. Host fixtures passed and rejected three legacy W108 schema responses. See JSON and log files.

Release image SHA-256: 59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e. The code has 19 actual changed bytes relative to W108 (including 1 schema byte) and no new MMIO/IRQ/sensor commands. Two optimizations affect different call paths; don't add counts or convert to a guaranteed physical latency.
No hardware/optical validation, no verified exposure lock or SensorLock. The original launcher/updater binary, supported device IDs, record map, stock recovery workflow and receiver remain unchanged. Use only after owner/integration checks; no auto-flash performed. Validate SHA256SUMS.txt. The recovery folder contains known W108 and manufacturer stock updaters. No guarantee of hardware rescue without a working official update path.
