# Exact SDK provenance

Original image self-identifies as Zephyr `v4.1.99-1612683d4010` and NCS `v3.1.0-6c6e5b32496e`
(strings at `0x0E08A2F0` and nearby in the stock CPURAD HEX).

| Local file | Source |
|---|---|
| `nrf54h20.dtsi`, `nrf54h20_cpurad.dtsi`, `nordic-owner-id-nrf54h20.h`, `west.yml` | `https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/...` |
| `zephyr_west.yml` | pins `hal_nordic` to `2f5d4e5868ab573eac932fa4bc142565073c3c04` |
| `abi_compatibility.rst`, `ug_nrf54h20_ironside.rst`, `ug_nrf54h20_architecture_ipc.rst`, `ironside_ipc_service.h` | `https://raw.githubusercontent.com/nrfconnect/sdk-nrf/v3.1.0/...` |
| `nrfx_gppi_dppi_ppib.c`, `nrfx_gpiote.c`, `nrfx_grtc.c`, `nrfx_spim.c`, `nrf_grtc.h`, `nrfx_interconnect_apb.h`, `nrfx_interconnect_apb_haltium_*.h`, `nrfx_interconnect_ipct_haltium_global.h`, `nrf54h20_peripherals.h`, `nrf54h20_application_peripherals.h` | `https://raw.githubusercontent.com/nrfconnect/sdk-hal_nordic/2f5d4e5868ab573eac932fa4bc142565073c3c04/...` |

All files are Nordic open-source text/reference sources; no vendor firmware binary is included.
