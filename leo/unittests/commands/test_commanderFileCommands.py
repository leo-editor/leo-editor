# @+leo-ver=5-thin
# @+node:ekr.20230710105542.1: * @file ../unittests/commands/test_commanderFileCommands.py
"""Tests of leo.commands.leoConvertCommands."""

from __future__ import annotations
import os
import sys
import tempfile
from unittest import mock

from leo.core import leoGlobals as g
from leo.core.leoTest2 import LeoUnitTest


# @+others
# @+node:ekr.20230710105810.1: ** class TestCommanderFileCommands (LeoUnitTest)
class TestCommanderFileCommands(LeoUnitTest):
    # @+others
    # @+node:ekr.20230710105853.1: *3* TestCommanderFileCommands.test_refresh_from_disk
    def test_refresh_from_disk(self):
        c = self.c
        at = c.atFileCommands
        p = c.p

        # Define data.
        raw_contents = '"""Test File"""\n'
        altered_raw_contents = '"""Test File (changed)"""\n'

        # Create a writable directory.
        directory = tempfile.gettempdir()

        # Run the tests.
        for kind in ('clean', 'file'):
            file_name = f"{directory}{os.sep}test_at_{kind}.py"
            p.h = f"@{kind} {file_name}"
            for pass_number, contents in (
                (0, raw_contents),
                (1, altered_raw_contents),
            ):
                p.b = contents
                msg = f"{pass_number}, {kind}"
                # Create the file (with sentinels for @file).
                if kind == 'file':
                    at.writeOneAtFileNode(p)
                    file_contents = ''.join(at.outputList)
                else:
                    file_contents = contents
                with open(file_name, 'w') as f:
                    f.write(file_contents)
                with open(file_name, 'r') as f:
                    contents2 = f.read()
                self.assertEqual(contents2, file_contents, msg=msg)
                c.refreshFromDisk(p)
                self.assertEqual(p.b, contents, msg=msg)
            # Remove the file.
            self.assertTrue(os.path.exists(file_name), msg=file_name)
            os.remove(file_name)
            self.assertFalse(os.path.exists(file_name), msg=file_name)

    # @+node:mike.20261207031200.1: *3* TestCommanderFileCommands.test_open_theme_file
    def test_open_theme_file(self) -> None:
        c = self.c
        old_cwd = os.getcwd()
        theme_path = g.finalize_join(tempfile.gettempdir(), 'my themes', 'BreezeDark2Theme.leo')
        expected_leo_dir = g.finalize_join(g.app.loadDir, '..', '..')
        expected_run_leo = g.finalize_join(g.app.loadDir, 'runLeo.py')

        try:
            with (
                mock.patch.object(g.app.gui, 'runOpenFileDialog', return_value=theme_path),
                mock.patch('subprocess.Popen') as mock_popen,
            ):
                c.open_theme_file({'c': c})
                mock_popen.assert_called_once_with(
                    [sys.executable, expected_run_leo, theme_path],
                    cwd=expected_leo_dir,
                )
                mock_proc = mock_popen.return_value
                mock_proc.communicate.assert_not_called()
                mock_proc.wait.assert_not_called()
                self.assertEqual(os.getcwd(), old_cwd)

            with (
                mock.patch.object(g.app.gui, 'runOpenFileDialog', return_value=''),
                mock.patch('subprocess.Popen') as mock_popen,
            ):
                c.open_theme_file({'c': c})
                mock_popen.assert_not_called()
        finally:
            os.chdir(old_cwd)

    # @-others


# @-others
# @-leo
