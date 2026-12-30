"""Feed frames from the compiled W229 driver into the real W229 firmware."""
from pathlib import Path
import subprocess, sys

HERE = Path(__file__).resolve().parent
DRIVER = HERE.parents[1] / 'h20-driver' / (sys.argv[1] if len(sys.argv) > 1 else 'OrcusH20Config-W229.exe')
LAB = HERE.parent / 'W225-LAB'
sys.path.insert(0, str(LAB))
from test227 import Arm, S, init_hw, call, struct
from test_wireless_cfg import relay, read_words
import recipe229
import recipe230


def packets():
    script = r"""
$ErrorActionPreference='Stop'
$asm=[Reflection.Assembly]::LoadFile($env:DRIVER)
$m=$asm.GetType('OrcusH20Config.OrcusDevice').GetMethod('DiagRequest')
foreach($v in @(
  @(0,8,$true,[byte[]]@(0x42,0x28),0x12345678,$false),
  @(2,8,$true,[byte[]]@(0x42,0x28),0x12345678,$true),
  @(2,8,$false,$null,0x12345678,$false)
)) {
  $q=$m.Invoke($null,$v)
  [BitConverter]::ToString($q).Replace('-','')
}
"""
    out = subprocess.check_output(['powershell', '-NoProfile', '-Command', script],
                                  cwd=DRIVER.parent,
                                  env={**__import__('os').environ, 'DRIVER': str(DRIVER)},
                                  text=True).splitlines()
    return [bytes.fromhex(x) for x in out]


def main():
    wired, radio, get = packets()
    assert len(wired) == 65 and wired[4] == 8 and wired[15:17] == bytes([0x42, 0x28])
    assert len(radio) == 65 and radio[4] == 16 and radio[3] == 2 and radio[15:17] == bytes([0x42, 0x28])
    assert get[4] == 8 and get[6] == 0x96
    b, im = (recipe230.build() if 'W230' in DRIVER.name else recipe229.build())
    # Wired target 0: real firmware sees the classic 8-byte envelope.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, wired[1:])
        assert r[0] == 0xa0
        w = read_words(m)
        assert (w[0] & 0xff, (w[0] >> 8) & 0xff) == (0x42, 0x28)
    # Wireless target 2: the receiver trim model forwards q[15..16] only with
    # the new 16-byte declaration.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        r = call(m, relay(radio[1:]))
        assert r[0] == 0xa0
        w = read_words(m)
        assert (w[0] & 0xff, (w[0] >> 8) & 0xff) == (0x42, 0x28)
    print(f"PASS {DRIVER.name} frames -> relay model -> real {'W230' if 'W230' in DRIVER.name else 'W229'} wired/relay SET and GET")


if __name__ == '__main__':
    main()
