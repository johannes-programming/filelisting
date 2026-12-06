from __future__ import annotations

__all__: list[str] = [
    "file_generator",
    "file_list",
    "main",
    "parse_args",
    "run",
]

import argparse
import logging
import os
from importlib import metadata
from typing import TYPE_CHECKING, Any

import expandpath

if TYPE_CHECKING:
    from collections import abc


def file_generator(*paths: Any) -> abc.Generator[str, None, None]:
    "This generator yields the files under the given path."
    dnames: Any
    file: Any
    fname: Any
    fnames: Any
    path: str
    raw_path: Any
    root: Any
    for raw_path in paths:
        path = expandpath.expandpath(str(raw_path))
        if os.path.isfile(path):
            yield path
            continue
        for root, dnames, fnames in os.walk(path):
            for fname in fnames:
                file = os.path.join(root, fname)
                yield file


def file_list(*paths: Any) -> list[str]:
    "This function returns a list of the files under the given path."
    return list(file_generator(*paths))


def main(args: abc.Iterable[str] | None = None) -> int:
    space: argparse.Namespace
    try:
        space = parse_args(args)
        run(*space.paths)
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
    parser: argparse.ArgumentParser
    version: str
    parser = argparse.ArgumentParser(
        add_help=False,
        fromfile_prefix_chars="@",
        prog="filelisting",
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
        "paths",
        nargs="*",
    )
    return parser.parse_args(args)


def run(*paths: str) -> None:
    "This command lists files under given paths."
    f: str
    for f in file_list(*paths):
        print(f)
