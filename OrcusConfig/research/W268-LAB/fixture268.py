"""Reuse the W267 stock, queue, transport and SPI fixtures for W268."""
import sys
import build268
sys.path.append(str(build268.LAB.parent / "W267-LAB"))
from fixture267 import *
B = build268
