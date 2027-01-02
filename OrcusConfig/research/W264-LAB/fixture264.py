"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build264
sys.path.append(str(build264.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build264
