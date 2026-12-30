"""W228 pulse control experiment. Flag bit 0 suppresses 07:40 bit 0."""
from pathlib import Path

def build():
    import firmware
    import firmware87
    return firmware87.build(extended=228)

if __name__ == '__main__':
    b, image = build()
    b.write(Path(__file__).with_name('W228.hex'))
