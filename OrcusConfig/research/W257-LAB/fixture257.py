"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build257
sys.path.append(str(build257.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build257
