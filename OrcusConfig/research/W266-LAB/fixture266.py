"""Reuse the W264 stock, queue, transport and SPI fixtures."""
import sys
import build266
sys.path.append(str(build266.LAB.parent / "W264-LAB"))
from fixture264 import *
B = build266
