"""Configurator 1.67 preset cards: source assertions + table model.

Presets are fill-only (APPLY writes), schema-gated like the old
single preset, force the idle probe off, and keep the takeover
switch and advanced fields untouched.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parent
SRC = (LAB.parent.parent / "h20-driver" / "SensorLockPage.cs").read_text(
    encoding="utf-8-sig")


def table():
    m = re.search(r"R1PresetTable=new int\[\]\[\]\{(.*?)\};", SRC, re.S)
    assert m, "preset table not found"
    rows = [tuple(int(x) for x in r.split(","))
            for r in re.findall(r"new int\[\]\{([\d,]+)\}", m.group(1))]
    assert len(rows) == 4, rows
    return rows


def main():
    rows = table()
    # gate, adaptive, phase, period U, gain, run threshold
    assert rows[0][:2] == (0, 0)          # continuous steady
    assert rows[1][:2] == (1, 1)          # adaptive recommended
    assert rows[2][:2] == (1, 0)          # gate default lead
    assert rows[3][:2] == (1, 0)          # gate conservative lead
    assert rows[3][3] < rows[2][3]        # earlier release = more lead
    for gate, adaptive, phase, u, gain, run in rows:
        assert not adaptive or gate       # adaptive implies gate
        assert 0 <= phase <= 124
        assert 80 <= u <= 92              # effective lead range
        assert 0 <= gain <= 4
        assert run in range(8, 249, 8)
    print("PASS preset table: 4 cards, ranges valid, adaptive=>gate")

    fill = re.search(r"void FillR1Preset\(int which\) \{(.*?)\n        \}",
                     SRC, re.S).group(1)
    assert "st.Cfg.Schema<0x241" in fill          # schema gate kept
    assert "rIdle.Checked=false" in fill          # probe forced off
    assert "Apply" not in fill and "Write" not in fill  # fill-only
    assert "rEnable" not in fill                  # takeover untouched
    for name in ("rPresetCont", "rPresetGate", "rPresetSafe"):
        assert name in SRC
    assert SRC.count("FillR1Preset(") == 5        # 4 buttons + def
    print("PASS fill-only: schema gate, idle off, no write, "
          "takeover untouched")


if __name__ == "__main__":
    main()
