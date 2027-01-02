"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build260
sys.path.append(str(build260.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build260
