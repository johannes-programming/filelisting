"""..."""

from __future__ import annotations

__all__: list[str] = [
    "TestFileList",
    "TestMain",
    "TestParseArgs",
    "TestRun",
]

import contextlib
import io
import os
import tempfile
import unittest
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING, Final, Self

from filelisting import file_list, main, parse_args, run

if TYPE_CHECKING:
    import argparse

EXAMPLES: Final[Path] = Path(__file__).resolve().parent / "examples"


def paths(*names: str) -> list[str]:
    """..."""
    return sorted(os.path.normpath(name) for name in names)


class TestFileList(unittest.TestCase):
    """..."""

    def setUp(self: Self, /) -> None:
        """..."""
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(EXAMPLES)

    def test_no_patterns(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list(), [])

    def test_unmatched_pattern(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("*.missing"), [])

    def test_literal_file(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("root.txt"), ["root.txt"])

    def test_nonrecursive_pattern(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("*.txt"), ["root.txt"])

    def test_multiple_patterns_sorted(self: Self, /) -> None:
        """..."""
        self.assertEqual(
            file_list("root.txt", "*.log", "alpha/*.txt"),
            paths("root.txt", "root.log", "alpha/a.txt"),
        )

    def test_recursive_pattern(self: Self, /) -> None:
        """..."""
        expected: list[str]
        expected = paths(
            "alpha/a.txt",
            "alpha/deep/nested.txt",
            "beta/b.txt",
            "other/empty.txt",
            "root.txt",
        )
        self.assertEqual(file_list("**/*.txt"), expected)

    def test_recursive_all_entries(self: Self, /) -> None:
        """..."""
        expected: list[str]
        expected = paths(
            "alpha",
            "alpha/a.log",
            "alpha/a.txt",
            "alpha/deep",
            "alpha/deep/nested.txt",
            "beta",
            "beta/b.txt",
            "beta/with space.json",
            "other",
            "other/README",
            "other/empty.txt",
            "root.log",
            "root.txt",
        )
        self.assertEqual(file_list("**/*"), expected)

    def test_duplicate_matches(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("*.txt", "root.txt", "*.txt"), ["root.txt"])

    def test_same_file_last_spelling_wins(self: Self, /) -> None:
        """..."""
        alias: str
        alias = os.path.join(".", "root.txt")
        self.assertEqual(file_list("root.txt", alias), [alias])

    def test_exclude_exact_file(self: Self, /) -> None:
        """..."""
        self.assertEqual(
            file_list("*.txt", "*.log", exclude=["root.log"]),
            ["root.txt"],
        )

    def test_exclude_multiple_patterns(self: Self, /) -> None:
        """..."""
        self.assertEqual(
            file_list("**/*.txt", exclude=["alpha/**/*.txt", "beta/*"]),
            paths("other/empty.txt", "root.txt"),
        )

    def test_exclude_generator(self: Self, /) -> None:
        """..."""
        self.assertEqual(
            file_list("*.txt", "*.log", exclude=iter(["*.log"])),
            ["root.txt"],
        )

    def test_exclude_same_file_by_alias(self: Self, /) -> None:
        """..."""
        alias: str
        alias = os.path.join(".", "root.txt")
        self.assertEqual(file_list("root.txt", exclude=[alias]), [])

    def test_exclude_unmatched_pattern(self: Self, /) -> None:
        """..."""
        self.assertEqual(
            file_list("root.txt", exclude=["*.missing"]),
            ["root.txt"],
        )

    def test_exclude_all(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("**/*.txt", exclude=["**/*.txt"]), [])

    def test_special_names(self: Self, /) -> None:
        """..."""
        name: str
        for name in (
            ".hidden.txt",
            "beta/with space.json",
            "other/README",
            "other/empty.txt",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    file_list(os.path.normpath(name)),
                    paths(name),
                )

    def test_directories_are_included(self: Self, /) -> None:
        """..."""
        self.assertEqual(file_list("alpha", "beta"), ["alpha", "beta"])


class TestParseArgs(unittest.TestCase):
    """..."""

    def setUp(self: Self, /) -> None:
        """..."""
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(EXAMPLES)

    def test_defaults(self: Self, /) -> None:
        """..."""
        args: argparse.Namespace
        args = parse_args([])
        self.assertEqual(args.include, [])
        self.assertEqual(args.exclude, [])
        self.assertEqual(args.outfile, "-")

    def test_options_and_includes(self: Self, /) -> None:
        """..."""
        args: argparse.Namespace
        arguments: list[str]
        arguments = [
            "--exclude",
            "alpha/*",
            "--exclude",
            "*.log",
            "--outfile",
            "output.txt",
            "**/*.txt",
            "beta/with space.json",
        ]
        args = parse_args(arguments)
        self.assertEqual(args.include, ["**/*.txt", "beta/with space.json"])
        self.assertEqual(args.exclude, ["alpha/*", "*.log"])
        self.assertEqual(args.outfile, "output.txt")

    def test_argument_file(self: Self, /) -> None:
        """..."""
        argfile: Path
        args: argparse.Namespace
        directory: str
        with tempfile.TemporaryDirectory() as directory:
            argfile = Path(directory) / "args.txt"
            argfile.write_text(
                "--exclude\n*.log\n**/*.txt\nbeta/with space.json\n",
                encoding="utf-8",
            )
            args = parse_args([f"@{argfile}"])
        self.assertEqual(args.include, ["**/*.txt", "beta/with space.json"])
        self.assertEqual(args.exclude, ["*.log"])
        self.assertEqual(args.outfile, "-")


class TestRun(unittest.TestCase):
    """..."""

    def setUp(self: Self, /) -> None:
        """..."""
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(EXAMPLES)

    def test_stdout(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            run("*.txt", "*.log")
            self.assertEqual(stream.getvalue(), "root.log\nroot.txt\n")

    def test_empty_stdout(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            run("*.missing")
            self.assertEqual(stream.getvalue(), "")

    def test_output_file(self: Self, /) -> None:
        """..."""
        directory: str
        outfile: Path
        with tempfile.TemporaryDirectory() as directory:
            outfile = Path(directory) / "output.txt"
            outfile.write_text("old content", encoding="utf-8")
            run("**/*.txt", exclude=["alpha/**/*.txt"], outfile=str(outfile))
            self.assertEqual(
                outfile.read_text(encoding="utf-8"),
                "\n".join(paths("beta/b.txt", "other/empty.txt", "root.txt"))
                + "\n",
            )


class TestMain(unittest.TestCase):
    """..."""

    def setUp(self: Self, /) -> None:
        """..."""
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(EXAMPLES)

    def test_success(self: Self, /) -> None:
        """..."""
        status: int
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            status = main(["--exclude", "*.log", "*.txt", "*.log"])
            self.assertEqual(status, 0)
            self.assertEqual(stream.getvalue(), "root.txt\n")

    def test_no_arguments(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(main([]), 0)
            self.assertEqual(stream.getvalue(), "")

    def test_help(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(main(["--help"]), 0)
            self.assertIn("usage: filelisting", stream.getvalue())

    def test_version(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(main(["--version"]), 0)
            self.assertEqual(
                stream.getvalue(),
                f"filelisting, {metadata.version('filelisting')}\n",
            )

    def test_invalid_argument(self: Self, /) -> None:
        """..."""
        stream: io.StringIO
        with contextlib.redirect_stderr(io.StringIO()) as stream:
            self.assertEqual(main(["--unknown-option"]), 2)
            self.assertIn("--unknown-option", stream.getvalue())

    def test_output_error(self: Self, /) -> None:
        """..."""
        directory: str
        outfile: Path
        with tempfile.TemporaryDirectory() as directory:
            outfile = Path(directory) / "missing" / "output.txt"
            with self.assertLogs(level="ERROR"):
                self.assertEqual(
                    main(["--outfile", str(outfile), "root.txt"]),
                    1,
                )


if __name__ == "__main__":
    unittest.main()
