from __future__ import annotations

__all__: list[str] = [
    "file_generator",
    "file_list",
    "main",
    "parse_args",
    "run",
]

import sys

from filelisting.core import file_generator, file_list, main, parse_args, run

if __name__ == "__main__":
    sys.exit(main())
