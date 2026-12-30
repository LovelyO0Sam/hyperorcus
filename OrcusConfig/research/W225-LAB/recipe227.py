"""W227 calibrated-reference experiment. Same page 8 layout as W226."""
from pathlib import Path

def build():
    import firmware
    import firmware87
    return firmware87.build(extended=227)

if __name__ == '__main__':
    b, image = build()
    b.write(Path(__file__).with_name('W227.hex'))
