"""Offline Unicorn replay of the stock SPIM130 / TIMER130 / GRTC initialization.

Purpose: establish which START/END DPPI registers the stock CPURAD image touches,
and which GRTC compare/capture channels the stock allocator owns. All peripheral
addresses are synthetic Unicorn pages; no device I/O, no patching, no flashing.
"""
from __future__ import annotations
import json
from pathlib import Path
from hexmap import Image
from arm_replay import ArmReplay

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / 'evidence'

SPIM130 = 0x5F9A5000
TIMER130 = 0x5F9A2000
GRTC = 0x5F99C000
GPIO0 = 0x5F938000
GPIOTE130 = 0x5F934000
DPPIC130 = 0x5F922000
DPPIC132 = 0x5F991000
DPPIC134 = 0x5F9B1000
DPPIC020 = 0x53022000
IPCT130 = 0x5F921000
IPCT020 = 0x53024000

MMIO = [(a, 0x1000) for a in (SPIM130, TIMER130, GRTC, GPIO0, GPIOTE130,
                             DPPIC130, DPPIC132, DPPIC134, DPPIC020, IPCT130, IPCT020,
                             0xE000E000)]  # NVIC synthetic page


def setup_spi(c: ArmReplay):
    c.put32(0x23006D04, SPIM130)
    for a in (0xE08042A, 0xE06D76C, 0xE080412, 0xE080442, 0xE075828, 0xE0757E4,
              0xE075858, 0xE075398, 0xE07D750, 0xE087D88, 0xE07EEB4):
        c.stub(a, 0)
    conf = 0x23022100
    c.put32(0x2300D390, conf)
    c.put32(conf + 0x47, 0xE07EEE1)
    c.put32(0x2300DF70, 0x0E072D64 | 1)
    c.put32(0x2300DE70, 0x2300B808)
    c.put32(0x2300DE70 + 32, 0)


def replay_spim_init(im: Image):
    c = ArmReplay(im, MMIO)
    setup_spi(c)
    writes = c.read_mmio_writes(SPIM130, SPIM130 + 0xFFF)
    assert c.run(0xE06D820) == 1
    return [(hex(a - SPIM130), hex(v)) for a, sz, v in writes if sz == 4]


def replay_timer_init(im: Image):
    c = ArmReplay(im, MMIO)
    setup_spi(c)
    writes = c.read_mmio_writes(TIMER130, TIMER130 + 0xFFF)
    # Stock NVIC enable routine; map the NVIC page used by the image.
    nvic = im.u32(0xE06DDFC) & ~0xFFF
    try:
        c.uc.mem_map(nvic, 0x1000)
    except Exception:
        pass
    if im.contains(0xE06DE00):
        c.put32(im.u32(0xE06DE00), 1)
    assert c.run(0xE06DD7C) == 1
    return [(hex(a - TIMER130), hex(v)) for a, sz, v in writes if sz == 4]


def replay_grtc_init(im: Image):
    c = ArmReplay(im, MMIO)
    c.put32(0x23006BE8, 0)
    writes = c.read_mmio_writes(GRTC, GRTC + 0xFFF)
    assert c.run(0xE07B078) == 0x0BAD0000
    offsets = [a - GRTC for a, sz, v in writes if sz == 4]
    ccs = sorted((o - 0x100) // 4 for o in offsets if 0x100 <= o < 0x140)
    return {
        'status': '0x0BAD0000',
        'event_clear_ccs': ccs,
        'event_clear_mask': hex(sum(1 << cc for cc in ccs)),
        'grtc_writes': [(hex(a - GRTC), hex(v)) for a, sz, v in writes if sz == 4],
    }


def main():
    im = Image()
    spim = replay_spim_init(im)
    timer = replay_timer_init(im)
    grtc = replay_grtc_init(im)
    # Stock SPIM init must not configure any DPPI SUBSCRIBE (0x80..0xDF) or
    # PUBLISH (0x180..0x1DF) register.
    spim_offs = [int(o, 16) for o, _ in spim]
    dppi_writes = [o for o in spim_offs if (0x80 <= o < 0x100) or (0x180 <= o < 0x200)]
    assert not dppi_writes, dppi_writes
    assert ('0x304', '0x4') in spim     # SPIM INTENSET = END
    assert ('0x500', '0x7') in spim     # SPIM ENABLE
    assert ('0x52c', '0x2') in spim     # PRESCALER = 2 (8 MHz from 16 MHz)
    assert ('0x188', '0x80000003') not in spim
    assert ('0x80', '0x80000003') not in spim
    data = {
        'stock_sha256': im.sha256,
        'spim130_init_writes': spim,
        'spim130_dppi_subscribe_or_publish_writes': dppi_writes,
        'spim130_interpretation': {
            'INTENSET_END': '0x304 <- 0x4 (SPIM_INTENSET_END bit 2)',
            'irq': 421,
            'dtd_source': 'sdk/nrf54h20.dtsi spi130: spi@9a5000',
            'conclusion': 'SPIM130 END is a CPU interrupt timestamp point (software read of GRTC '
                          'SYSCOUNTER in IRQ), NOT a DPPI event feeding GRTC on CPURAD.',
        },
        'timer130_init_writes': timer,
        'grtc_init': grtc,
        'grtc_interpretation': {
            'allowed_cc_bits': '0xE080 -> CC7, CC13, CC14, CC15 initially; E2 live 0x6080 '
                               '(CC15 taken by stock runtime) leaves CC7/13/14.',
            'event_clear_base': 'GRTC + 0x100 + 4*cc (EVENTS_COMPARE[cc])',
            'cc_pair_base': 'GRTC + 0x520 + 16*cc (CCL/CCH)',
            'subscribe_capture_base': 'GRTC + 0x80 + 4*cc (SUBSCRIBE_CAPTURE[cc])',
            'grade': 'V+D+H',
        },
        'synthetic_mmio_only': True,
        'physical_io': False,
    }
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / 'spi_grtc.json').write_text(json.dumps(data, indent=2), encoding='utf8')
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
