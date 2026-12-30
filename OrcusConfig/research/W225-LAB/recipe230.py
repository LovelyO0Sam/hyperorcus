"""W230: W229 plus a no-07:40-write control mode in the B slot."""
from pathlib import Path


def build():
    import firmware87
    return firmware87.build(extended=230)


if __name__ == '__main__':
    builder, image = build()
    builder.write(Path(__file__).with_name('W230.hex'))
