"""Reuse the W268 stock, queue, transport and SPI fixtures for W269."""
import sys
import build269
sys.path.append(str(build269.LAB.parent / "W268-LAB"))
from fixture268 import *
B = build269
