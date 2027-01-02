"""Read-only W254 page 8 sampling. No SET or arm."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent / 'W253-LAB'))
import probe253 as probe

SCHEMA = 0x0242

if __name__ == '__main__':
    probe.main(SCHEMA)
