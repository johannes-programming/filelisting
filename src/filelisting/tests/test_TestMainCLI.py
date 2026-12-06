from __future__ import annotations

__all__: list[str] = ["TestMainCLI"]

import unittest
from contextlib import redirect_stdout
from importlib import metadata
from io import StringIO
from typing import Self
from unittest.mock import MagicMock, patch

import filelisting.core


class TestMainCLI(unittest.TestCase):
    @patch.object(filelisting.core, "file_list")
    def test_main_lists_files_to_stdout(
        self: Self, /, mock_file_list: MagicMock
    ) -> None:
        exit_code: int
        output: StringIO
        output = StringIO()
        mock_file_list.return_value = ["/tmp/a", "/tmp/b"]

        with redirect_stdout(output):
            exit_code = filelisting.core.main(["path1", "path2"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            output.getvalue().strip().splitlines(), ["/tmp/a", "/tmp/b"]
        )
        mock_file_list.assert_called_once_with("path1", "path2")

    def test_main_help_option(self: Self, /) -> None:
        exit_code: int
        output: StringIO
        output = StringIO()

        with redirect_stdout(output):
            exit_code = filelisting.core.main(["-h"])

        self.assertEqual(exit_code, 0)
        self.assertIn("usage: filelisting", output.getvalue())
        self.assertIn("--help", output.getvalue())
        self.assertIn("--version", output.getvalue())
        self.assertIn("paths", output.getvalue())

    def test_main_version_option(self: Self, /) -> None:
        exit_code: int
        output: StringIO
        output = StringIO()

        with redirect_stdout(output):
            exit_code = filelisting.core.main(["-V"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            output.getvalue().strip(),
            f"filelisting, {metadata.version('filelisting')}",
        )

    @patch.object(filelisting.core, "file_list", return_value=[])
    def test_main_no_paths_is_allowed(
        self: Self, /, mock_file_list: MagicMock
    ) -> None:
        exit_code: int
        output: StringIO
        output = StringIO()

        with redirect_stdout(output):
            exit_code = filelisting.core.main([])

        self.assertEqual(exit_code, 0)
        self.assertEqual(output.getvalue(), "")
        mock_file_list.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
