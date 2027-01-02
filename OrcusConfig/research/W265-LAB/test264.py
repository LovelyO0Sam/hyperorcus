"""Regression suite against the W264 image including factory and RF paths."""
from fixture265 import B
import test253, test_progress253, test_recovery253

if __name__ == '__main__':
    for suite in (test253, test_progress253, test_recovery253):
        suite.main(B)
