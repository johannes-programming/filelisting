from __future__ import annotations

__all__: list[str] = ["file_generator", "file_list", "main"]

import os
from typing import TYPE_CHECKING, Any

import click
import expandpath
import preparse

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


@preparse.PreParser().click()
@click.command(add_help_option=False)
@click.help_option("-h", "--help")
@click.version_option(None, "-V", "--version")
@click.argument("paths", nargs=-1)
def main(paths: abc.Iterable[str]) -> None:
    "This command lists files under given paths."
    f: str
    for f in file_list(*paths):
        click.echo(f)


if __name__ == "__main__":
    main()
