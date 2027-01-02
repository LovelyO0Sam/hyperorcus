"""Regression suite against the W255 image including factory and RF paths."""
from fixture255 import B
import test253, test_progress253, test_recovery253

if __name__ == '__main__':
    for suite in (test253, test_progress253, test_recovery253):
        suite.main(B)
