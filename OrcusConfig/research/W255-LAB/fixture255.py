"""Reuse the W253 stock, queue, transport and SPI fixtures."""
import sys
import build255
sys.path.append(str(build255.LAB.parent/'W253-LAB'))
from fixture253 import *
B=build255
