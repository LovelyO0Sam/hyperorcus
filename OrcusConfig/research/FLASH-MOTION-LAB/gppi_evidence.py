"""Extract ORCUS 0.0.1.9 CPURAD GPPI/IPCT records and derive legal DPPI routes.

Evidence grades (same convention as HyperDrako):
  V = read directly from the stock HEX or a pinned SDK file
  D = documented vendor/Nordic architecture
  H = inference with the reason stated
  U = unknown until an authorized live read/measurement

No device I/O and no security-register access.
"""
from __future__ import annotations
import json
import struct
from pathlib import Path
from hexmap import Image

HERE = Path(__file__).resolve().parent
SDK = HERE / 'sdk'
EVIDENCE = HERE / 'evidence'

# nrfx_interconnect_apb_t has 6 words (24 bytes); IPCT records here have 4 words (16 bytes).
RECORDS = {
    'DPPIC130': (0xE089DA4, 24),  # main global APB
    'DPPIC132': (0xE089DBC, 24),  # GRTC / QDEC / TDM / PDM APB
    'DPPIC134': (0xE089DD4, 24),  # TIMER132/133 / PWM131 / SPI132/133 APB
    'DPPIC020': (0xE089DEC, 24),  # radio core local APB
    'IPCT130': (0xE089E04, 16),   # global<->local bridge
    'IPCT020': (0xE089E14, 16),   # radio core local IPCT
}

# E2 live read-only snapshot (2026-12-25, one authorized query, beta10-compatible
# experimental image; recorded in PHASE_EDGE_NEXT.md section 7). Used only as a
# cross-check of the software allocation bitmaps, never as proof of SPU grants.
E2_LIVE_MASKS = {
    'DPPIC130': 0xFB,
    'DPPIC132': 0x0D,
    'DPPIC134': 0x09,
    'GRTC_FREE': 0x6080,
    'P0_08_PIN_META': 0x0000,
    'GPIO_DIR': 0xBC,
    'PIN_CNF8': 0x0C,
}


def decode_records(im: Image) -> dict:
    out = {}
    for name, (addr, size_bytes) in RECORDS.items():
        words = struct.unpack('<%dI' % (size_bytes // 4), im.bytes_at(addr, size_bytes))
        dppic, alloc_ptr, pub, sub = words[:4]
        ppib = words[4] if len(words) > 4 else 0
        span = words[5] if len(words) > 5 else None
        out[name] = {
            'rom_addr': hex(addr),
            'dppic': hex(dppic),
            'alloc_mask_ram': hex(alloc_ptr),
            'dppi_pub_channels_mask': hex(pub),
            'dppi_sub_channels_mask': hex(sub),
            'ppib': hex(ppib) if ppib else None,
            'size': hex(span) if span is not None else None,
        }
    return out


def derive_routes(rec: dict) -> dict:
    """Apply nrfx_gppi_dppi_ppib.c local_connection_create() rules (SDK 2f5d4e58)."""
    pub130 = int(rec['DPPIC130']['dppi_pub_channels_mask'], 16)
    sub130 = int(rec['DPPIC130']['dppi_sub_channels_mask'], 16)
    sub132 = int(rec['DPPIC132']['dppi_sub_channels_mask'], 16)
    sub134 = int(rec['DPPIC134']['dppi_sub_channels_mask'], 16)
    pub132 = int(rec['DPPIC132']['dppi_pub_channels_mask'], 16)
    pub020 = int(rec['DPPIC020']['dppi_pub_channels_mask'], 16)
    sub020 = int(rec['DPPIC020']['dppi_sub_channels_mask'], 16)
    ipct130_pub = int(rec['IPCT130']['dppi_pub_channels_mask'], 16)
    ipct130_sub = int(rec['IPCT130']['dppi_sub_channels_mask'], 16)
    # GPIOTE130 and GRTC are two non-main APBs in Global domain; channel must be
    # identical on DPPIC130 (main), DPPIC132 (sink), and in the software masks.
    mask_grtc = pub130 & sub130 & pub130 & sub132 & E2_LIVE_MASKS['DPPIC130'] & E2_LIVE_MASKS['DPPIC132']
    mask_timer132 = pub130 & sub130 & pub130 & sub134 & E2_LIVE_MASKS['DPPIC130'] & E2_LIVE_MASKS['DPPIC134']
    return {
        'GPIOTE130_to_GRTC': {
            'channel_mask': hex(mask_grtc),
            'channels': [i for i in range(8) if mask_grtc & (1 << i)],
            'derivation': 'DPPIC130.pub & DPPIC130.sub & DPPIC132.sub & live_alloc_mask130 & live_alloc_mask132',
            'same_channel_on_all_dppics': True,
            'main_apb_dppic130_required': True,
            'ppib_direction_set_by_secure_domain': True,
            'grade': 'V+D+H',
        },
        'GPIOTE130_to_TIMER132': {
            'channel_mask': hex(mask_timer132),
            'channels': [i for i in range(8) if mask_timer132 & (1 << i)],
            'competes_with_GRTC_route': True,
            'grade': 'V+D+H',
        },
        'GPIOTE130_to_RADIOCORE_via_IPCT': {
            'dppic020_mask': hex(pub020 & sub020),
            'ipct130_pub': hex(ipct130_pub),
            'ipct130_sub': hex(ipct130_sub),
            'uicr_ipcmap_links': 'UNKNOWN',
            'grade': 'U',
            'note': 'IPCT130/IPCT020 records exist and pub/sub masks are broad, but the actual '
                    'UICR.IPCMAP channel links and SPU_FEATURE_IPCT_CH ownership are not readable '
                    'from the CPURAD image. Do not assume DK channel 0/2 links apply.',
        },
        'SPIM130_END_to_GRTC_DPPI': {
            'possible': False,
            'reason': 'no DPPIC133 record and no aligned literal 0x5F9A1000 in stock CPURAD image; '
                      'SPIM130 is on APB133 while GRTC is on APB132',
            'grade': 'V+D',
        },
    }


def main():
    im = Image()
    rec = decode_records(im)
    routes = derive_routes(rec)
    data = {
        'stock_sha256': im.sha256,
        'sdk': {
            'sdk-zephyr': '1612683d4010 (Zephyr v4.1.99-1612683d4010, NCS v3.1.0-6c6e5b32496e)',
            'sdk-hal_nordic': '2f5d4e5868ab573eac932fa4bc142565073c3c04',
            'nrfx_gppi_dppi_ppib.c': 'sdk/nrfx_gppi_dppi_ppib.c',
            'nrfx_interconnect_apb.h': 'sdk/nrfx_interconnect_apb.h',
        },
        'records': rec,
        'dppic133_literal_hits': [hex(a) for a in im.find_u32(0x5F9A1000)],
        'e2_live_cross_check': E2_LIVE_MASKS,
        'derived_routes': routes,
        'hyperdrako_comparison': {
            'source': 'D:/code/hyperdrako/out/analysis/chain_sync_static.md section 1',
            'DPPIC130': {'pub': '0x3F', 'sub': '0x05'},
            'DPPIC132': {'pub': '0x05', 'sub': '0x08'},
            'DPPIC134': {'pub': '0x05', 'sub': '0x08'},
            'DPPIC020': {'pub': '0x3F', 'sub': '0x3F'},
            'note': 'ORCUS DPPIC130 pub/sub are 0xFF/0xFF, wider than HyperDrako DK; '
                    'board masks are not portable between devices.',
        },
        'limits': [
            'GPPI record masks are compiled from devicetree, not a read of UICR.PERIPHCONF/SPU.',
            'E2 live masks are software allocator bitmaps from one earlier read-only probe.',
            'No SPU grant, PPIB bridge direction, or electrical capture is proven here.',
        ],
    }
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / 'gppi_routes.json').write_text(json.dumps(data, indent=2), encoding='utf8')
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
