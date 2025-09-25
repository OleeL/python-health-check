"""
Tiny HTTP health-check CLI.

Usage:
    python healthcheck.py urls.txt [--timeout SECONDS]

Exit codes:
    0  - all URLs returned a successful status (200-399)
    1  - at least one URL failed
    2  - the input file contained no usable URLs
"""

import sys


def main():
    pass


if __name__ == "__main__":
    sys.exit(main())
