# W101 real-machine stack margin result, 2026-12-27 21:19 UTC+8
Release EXE SHA256 7c71dbf87ebcf3ef2d95b2a1d7d776c24a58aa433980ae3afe35a458c6d890c4
CPURAD HEX SHA256 ec7ecdb4433a648d14e4d2dcd123a5dab0b3b3658dc35860b2b2e3c178437f60
22 release/recovery files verified. 448 injected CPU register native cases, 72 native start cases matched original stack and MMIO writes, 64 actual callback model cases, 80 aggregate entries, 32 invalid/2 lifecycle/509 fallback, 416 ring, 5 rates, 96 recipe/18 ABI, 124 root and host selftest passed. CPU limit values were simulated in offline tests, not claimed hardware.
OEM W101 BOUNDED STACK WIRED PASS / Update Finished / 100%, normal 37B0:0042 and 37B0:0036, exact nonce schema 0x0101 baseline default off. Only wired mouse updated.
One authorized bounded passive observation 21:19:24.008 to 21:19:26.095 (host elapsed ~2.087s), Observe exit0. Independent status 21:19:26.160 exit0:
remaining=0; samples=1024; valid=1024; invalid=0
MSP=1816..1984 bytes (n=1024), last=1984 bytes
PSP=unobserved, context_mask=0x01 (Handler mode)
Raw live101.log/final101.log. This is after original 32B SPI prologue in sampled native entry contexts; static original MSP setup region 2048B is consistent, not directly measured from the data. No further ARM, no activity remaining. No receiver update. Unknown deeper/nested stack usage, other operating modes and exact worst-case; no optical proof. W100's 40B modeled extra stack appears small relative to observed wired entry min1816, but this alone does NOT prove every context or safe release. Prefer guarded/no-extra-stack instrumentation and reject unproven cases.
