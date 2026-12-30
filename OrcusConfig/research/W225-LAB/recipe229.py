"""W229: W228 A/B pulse control plus a receiver-safe page-8 SET envelope."""
from pathlib import Path


def build():
    import firmware87
    return firmware87.build(extended=229)


if __name__ == '__main__':
    builder, image = build()
    builder.write(Path(__file__).with_name('W229.hex'))
