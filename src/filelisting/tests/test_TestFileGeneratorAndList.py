from __future__ import annotations

__all__: list[str] = ["TestFileGeneratorAndList"]

import os
import tempfile
import unittest
from typing import TYPE_CHECKING, Any, Self
from unittest.mock import patch

import filelisting.core

if TYPE_CHECKING:
    import io
    from collections import abc


class TestFileGeneratorAndList(unittest.TestCase):
    def test_file_generator_walks_directory_tree(self: Self, /) -> None:
        fh: io.TextIOWrapper
        file_a: str
        file_b: str
        files: abc.Iterable[str]
        subdir: str
        tmpdir: str
        with tempfile.TemporaryDirectory() as tmpdir:
            subdir = os.path.join(tmpdir, "sub")
            os.makedirs(subdir)

            file_a = os.path.join(tmpdir, "a.txt")
            file_b = os.path.join(subdir, "b.txt")

            with open(file_a, "w", encoding="utf-8") as fh:
                fh.write("A")
            with open(file_b, "w", encoding="utf-8") as fh:
                fh.write("B")

            files = sorted(filelisting.core.file_generator(tmpdir))
            self.assertEqual(sorted(files), sorted([file_a, file_b]))

    def test_file_generator_accepts_single_file_path(self: Self, /) -> None:
        fh: io.TextIOWrapper
        file_path: str
        files: list[str]
        tmpdir: str
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = os.path.join(tmpdir, "single.txt")
            with open(file_path, "w", encoding="utf-8") as fh:
                fh.write("X")

            files = list(filelisting.core.file_generator(file_path))
            self.assertEqual(files, [file_path])

    def test_file_generator_expands_user_and_env(self: Self, /) -> None:
        env_dir: str
        environ_dict: dict[str, Any]
        fh: io.TextIOWrapper
        file_path: str
        tmpdir: str
        with tempfile.TemporaryDirectory() as tmpdir:
            env_dir = os.path.join(tmpdir, "envdir")
            environ_dict = {
                "HOME": tmpdir,
                "USERPROFILE": tmpdir,
                "MY_TEST_DIR": env_dir,
                "MY_TEST_SUBDIR": "envdir",
            }
            os.makedirs(env_dir)

            file_path = os.path.join(env_dir, "file.txt")
            with open(file_path, "w", encoding="utf-8") as fh:
                fh.write("env")

            with patch.dict(os.environ, environ_dict):
                self._test_file_generator_expands_user_and_env(
                    file_path=file_path,
                )

    def _test_file_generator_expands_user_and_env(
        self: Self,
        /,
        *,
        file_path: str,
    ) -> None:
        files: list[str]
        given: str
        for given in (
            "$MY_TEST_DIR",
            os.path.join("~", "envdir"),
            os.path.join("~", "$MY_TEST_SUBDIR"),
        ):
            with self.subTest(given=given):
                files = list(filelisting.core.file_generator(given))
                self.assertEqual(files, [file_path])

    def test_file_list_wraps_file_generator(self: Self, /) -> None:
        mock_gen: Any
        result: list[str]
        with patch.object(filelisting.core, "file_generator") as mock_gen:
            mock_gen.return_value = iter(["a", "b", "c"])
            result = filelisting.core.file_list("x", "y")
            self.assertEqual(result, ["a", "b", "c"])
            mock_gen.assert_called_once_with("x", "y")


if __name__ == "__main__":
    unittest.main()
