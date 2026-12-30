# W53 upstream and hardware evidence
Checked at 09:08 UTC+8, 2026-12-27.
- Qiye V4 main 0e6755004a741f1e99e2afa79c5744ff5e336b67 (unchanged).
- Qiye V3 main a9a24e48fd6953bcd3ecd6a2b017312a11182c02: latest diff renames the sensor as Focus Pro 35K/stock baseline; not a new phase-capture implementation.
- qimosakuyu V3 main 93a6f7ed17fb177e60e2b2134d048ff30aaf9f48 (unchanged).
No new verified CPURAD resource lease is established by the nRF52840 reference. Factory package provides CPURAD executable only; IPC endpoint names and static address constants are insufficient to establish an authorized system controller query or grant. Keep hardware capture model isolated; no guessing system service opcodes, no permission writes, no new route in deployable firmware. Need board-authorized readback and valid per-frame edge semantics before enabling.

## Full source reference reviewed
OpenV3 v1.20.00 repository README and OpenV3Pro/openv3_stage3.c at a9a24e48: nRF52840 uses a dedicated edge-captured CC4 and a software CC5 after original burst returns. It is wireless-only; the published implementation permits stale timestamps to vote before its six-report idle threshold. Our proposed fresh-edge contract rejects duplicate/stale samples immediately while preserving restore debt. This is a reference-algorithm experiment, not confirmation of a physical route. Source: https://github.com/Qiye-Theideamaker/ViperV3Pro-OpenConfig/blob/a9a24e48fd6953bcd3ecd6a2b017312a11182c02/OpenV3Pro/openv3_stage3.c
Nordic architecture docs identify secure-domain firmware as the global-resource partitioning authority, and describe IPC access to services, not a generic application-side grant operation. https://github.com/nrfconnect/sdk-nrf/blob/main/doc/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_cpu.rst

## Factory SDK and documented read-only service boundary (new)
The original mouse HEX contains Zephyr OS v4.1.99-1612683d4010 and NCS v3.1.0-6c6e5b32496e, plus ipc-1-3, ipc-3-12 and ipc_to_sysctrl. No IronSide SE or PERIPHCONF version string was found in that application image. NCS 3.1 migration documentation identifies IronSide SE v22.2.0+14 as the reference binary; this is not proof of the installed enclave. Nordic ABI notes introduce the PERIPHCONF service in IronSide SE v23.3.0+26, including read access to registers managed by UICR.PERIPHCONF. Thus the official read-only interface is a concrete lead, but the factory SDK baseline predates it, and neither installed enclave version nor authorization is known. Do not send a service request based on assumptions. A documented compatible installed version and explicit board authorization are prerequisites. No security-domain change or attempted service call was performed.
- https://github.com/nrfconnect/sdk-nrf/blob/main/doc/nrf/releases_and_maturity/migration/migration_guide_3.1.rst
- https://github.com/nrfconnect/sdk-nrf/blob/main/doc/nrf/releases_and_maturity/abi_compatibility.rst
