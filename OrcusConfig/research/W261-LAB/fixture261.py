"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build261
sys.path.append(str(build261.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build261
