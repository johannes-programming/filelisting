from __future__ import annotations

__all__: list[str] = []

import sys

import filelisting.tests


def main() -> int:
    return int(not filelisting.tests.test().wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
