"""Configurator 1.68 read-only probe: source assertions.

Manual click only, GET pages 4/8 only, zero writes, no polling.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parent
SRC = (LAB.parent.parent / "h20-driver" / "SensorLockPage.cs").read_text(
    encoding="utf-8-sig")


def main():
    probe = re.search(r"internal int\[\] ProbePage\(int page\) \{(.*?)\n        \}",
                      SRC, re.S).group(1)
    assert "page!=4 && page!=8" in probe
    assert "Diag(page,false,null)" in probe
    assert "true" not in probe.replace("Diag(page,false", "")
    handler = re.search(r"void ProbeR1\(\) \{(.*?)\n        \}",
                        SRC, re.S).group(1)
    assert "dev.ProbePage(page)" in handler
    assert "Diag(" not in handler and "Apply" not in handler
    assert "Timer" not in handler and "while" not in handler
    assert SRC.count("ProbeR1()") == 2  # click delegate + definition
    assert "rProbe.Click+=delegate { ProbeR1(); };" in SRC
    print("PASS probe: pages 4/8 GET only, manual click, no writes, "
          "no polling")


if __name__ == "__main__":
    main()
