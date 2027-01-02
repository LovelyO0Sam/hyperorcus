"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build262
sys.path.append(str(build262.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build262
