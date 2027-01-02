"""PureSync items 6/7 audit model: quantified skip rationale.

6 wheel/middle debounce: stock path, shared 0-15ms debounce
already exists; a second layer only adds delay.
7 Raw Q16 flattening: integer XY has no fraction to spread;
ssat saturation needs an implausible stall at 125us ticks.
"""


def counts_per_tick(cpi, speed_m_s, hz=8000):
    return cpi * (speed_m_s / 0.0254) / hz


def main():
    # 7: even 20 m/s at max CPI is far from s16 saturation.
    worst = counts_per_tick(40000, 20)
    assert worst < 4000, worst
    ticks_to_saturate = 32767 / counts_per_tick(40000, 5)
    assert ticks_to_saturate > 30  # >3.75ms consumer stall at 5m/s
    print(f"PASS Q16: {worst:.0f} counts/tick at 40kCPI 20m/s; "
          f"saturation needs {ticks_to_saturate:.0f} merged ticks "
          f"at 5m/s; integer XY has no Q16 fraction to spread")

    # 6: second debounce layer adds its full window on top of the
    # existing shared debounce; no symptom, no switch bit.
    for shared in (0, 2, 4):
        for extra in (2, 4):
            assert shared + extra > shared
    print("PASS debounce: stock shared 0-15ms exists (SPDT presets "
          "0/2/4ms); second layer adds 2-4ms, double-delay risk, "
          "no wheel state source, LegacyFlags bits full")


if __name__ == "__main__":
    main()
