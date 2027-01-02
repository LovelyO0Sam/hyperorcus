"""Reuse the W266 stock, queue, transport and SPI fixtures for W267."""
import sys
import build267
sys.path.append(str(build267.LAB.parent / "W266-LAB"))
from fixture266 import *
B = build267
