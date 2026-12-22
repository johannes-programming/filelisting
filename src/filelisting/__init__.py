"""..."""

from __future__ import annotations

__all__: list[str] = [
    "file_list",
    "main",
    "parse_args",
    "run",
]

import argparse
import glob
import logging
import os
import sys
from importlib import metadata
from typing import TYPE_CHECKING, Any

from open_arg import open_arg

if TYPE_CHECKING:
    import io
    from collections import abc


def iter_files(
    *args: str,
) -> abc.Iterator[tuple[tuple[int, int], str]]:
    """..."""
    arg: str
    file: str
    stat: os.stat_result
    for arg in args:
        for file in glob.glob(arg, recursive=True):
            stat = os.stat(file)
            if stat.st_ino == 0:
                raise ValueError(f"Cannot identify file {file!r}!")
            yield (stat.st_dev, stat.st_ino), file


def file_list(
    *include: str,
    exclude: abc.Iterable[str] = (),
) -> list[str]:
    """This generator yields the files under the given path."""
    ans: dict[tuple[int, int], str]
    file: str
    key: tuple[int, int]
    ans = dict()
    for key, file in iter_files(*include):
        ans[key] = file
    for key, file in iter_files(*exclude):
        ans.pop(key, None)
    return list(sorted(ans.values()))


def main(args: abc.Iterable[str] | None = None) -> int:
    """..."""
    include: abc.Iterable[str]
    kwargs: dict[str, Any]
    space: argparse.Namespace
    try:
        space = parse_args(args)
        kwargs = vars(space)
        include = kwargs.pop("include")
        run(*include, **kwargs)
    except SystemExit as exit:
        if isinstance(exit.code, int):
            return int(exit.code)
        else:
            return int(exit.code is not None)
    except BaseException as exc:
        logging.exception(exc)
        return 1
    else:
        return 0


def parse_args(args: abc.Iterable[str] | None = None) -> argparse.Namespace:
    """..."""
    parser: argparse.ArgumentParser
    version: str
    parser = argparse.ArgumentParser(
        add_help=False,
        description="List files.",
        fromfile_prefix_chars="@",
        prog="filelisting",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
    )
    parser.add_argument(
        "--outfile",
        default="-",
    )
    parser.add_argument(
        "-h",
        "--help",
        action="help",
        help="Print this message and return.",
    )
    version = "%(prog)s, " + metadata.version("filelisting")
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        help="Print version and return.",
        version=version,
    )
    parser.add_argument(
        "include",
        nargs="*",
    )
    return parser.parse_args(args)


def run(
    *include: str,
    exclude: abc.Iterable[str] = (),
    outfile: str = "-",
) -> None:
    """..."""
    file: str
    stream: io.TextIOWrapper
    with open_arg(outfile, mode="w") as stream:
        for file in file_list(*include, exclude=exclude):
            print(file, file=stream)


if __name__ == "__main__":
    sys.exit(main())
