# @+leo-ver=5-thin
# @+node:ekr.20210901170451.1: * @file ../unittests/core/test_leoApp.py
"""Tests of leoApp.py"""

from __future__ import annotations
import os
import subprocess
import sys
import tempfile
from leo.core import leoGlobals as g
from leo.core.leoTest2 import LeoUnitTest


# @+others
# @+node:ekr.20210901170531.1: ** class TestApp(LeoUnitTest)
class TestApp(LeoUnitTest):
    """Test cases for leoApp.py"""

    # @+others
    # @+node:ekr.20210901140645.11: *3* TestApp.test_official_g_app_directories
    def test_official_g_app_directories(self):
        ivars = ('extensionsDir', 'globalConfigDir', 'loadDir', 'testDir')
        for ivar in ivars:
            assert hasattr(g.app, ivar), 'missing g.app directory: %s' % ivar
            val = getattr(g.app, ivar)
            assert val is not None, 'null g.app directory: %s' % ivar
            assert g.os_path_exists(g.os_path_abspath(val)), (
                'non-existent g.app directory: %s' % ivar
            )
        assert hasattr(g.app, 'homeDir')  # May well be None.

    # @+node:ekr.20210901140645.12: *3* TestApp.test_official_g_app_ivars
    def test_official_g_app_ivars(self):
        ivars = (
            # Global managers.
            'config',
            # 'externalFilesController',
            'loadManager',
            'pluginsController',
            'recentFilesManager',
            # Official ivars.
            'gui',
            'initing',
            'killed',
            'quitting',
            'leoID',
            'log',
            'logIsLocked',
            'logWaiting',
            'nodeIndices',
            'windowList',
            # Less-official and might be removed...
            'batchMode',
            # 'debugSwitch',
            'disableSave',
            'hookError',
            'hookFunction',
            'numberOfUntitledWindows',
            'realMenuNameDict',
            # 'searchDict',
            'scriptDict',
        )
        for ivar in ivars:
            self.assertTrue(hasattr(g.app, ivar))

    # @+node:ekr.20210909194336.2: *3* TestApp.test_consistency_of_leoApp_tables
    def test_consistency_of_leoApp_tables(self):
        delims_d = g.app.language_delims_dict
        lang_d = g.app.language_extension_dict
        ext_d = g.app.extension_dict
        for lang in lang_d:
            ext = lang_d.get(lang)
            assert lang in delims_d, lang
            assert ext in ext_d, ext
        for ext in ext_d:
            lang = ext_d.get(ext)
            assert lang in lang_d, lang

    # @+node:ekr.20210909194336.4: *3* TestApp.test_rfm_writeRecentFilesFileHelper
    def test_rfm_writeRecentFilesFileHelper(self):
        fn = 'ффф.leo'
        g.app.recentFilesManager.writeRecentFilesFileHelper(fn)
        assert g.os_path_exists(fn), fn
        os.remove(fn)
        assert not g.os_path_exists(fn), fn

    # @+node:ekr.20230617065356.1: *3* TestApp.test_LM_scanOptions
    def test_LM_scanOptions(self):
        bad_table = (
            '-h',
            '--help',
            '--gui',
            '--gui=xxx',
            '--listen-to-log=',
            '--screen-shot',
            '--screen-shot=',
            '--screen-shot-',
            '--screen-shot=xyzzy',
            '--script=xyzzy.py',
            '--trace',
            '--trace-',
            'trace=',
            '--trace=xxx',
            '--trace-binding',
            '--trace-binding-',
            '--trace-binding=',
            '--window-',
            'window=',
            '--window-size',
            '--window-size=',
            '--window-size=100',
            '--window-spot',
            '--window-spot=',
            '--window-spot=50',
            '--yyy',
        )
        good_table = (
            '-b',
            '--black-sentinels',
            '--diff',
            '--fail-fast',
            '--fullscreen',
            '--gui=console',
            '--gui=curses',
            '--gui=null',
            '--gui=qt',
            '--gui=text',
            '--ipython',  # Obsolete, but does not cause a crash.
            '--listen-to-log',
            '--maximized',
            '--minimized',
            '--no-plugins',
            '--no-splash',
            '--quit',
            '--script-window',
            '--select=whatever',
            '--silent',
            '--theme=whatever',
            '--trace-binding=whatever',
            '--trace-setting=whatever',
            '--trace=coloring',
            '-v',
            '--verbose',
            '--version',
            '--window-size=100x200',
            '--window-spot=50x60',
        )
        scan = g.app.loadManager.scanOptions

        # Careful. Restore sys.argv and sys.stdout.
        old_argv = sys.argv
        old_stdout = sys.stdout
        try:
            sys.stdout = open(os.devnull, 'w')
            for option in good_table:
                sys.argv = ['leo', option]
                scan(None, False)
            for option in bad_table:
                with self.assertRaises(SystemExit, msg=option):
                    sys.argv = ['leo', option]
                    scan(None, False)
        finally:
            sys.argv = old_argv
            sys.stdout = old_stdout

    # @+node:mike.20261207022900.1: *3* TestApp.test_LM_quit_option
    def test_LM_quit_option(self) -> None:
        repo_root = g.os_path_abspath(g.os_path_join(g.app.loadDir, '..', '..'))
        with tempfile.TemporaryDirectory() as tmpdir:
            env = os.environ.copy()
            env['HOME'] = tmpdir
            env['USERPROFILE'] = tmpdir
            env.setdefault('USER', 'test_user')
            existing_pypath = env.get('PYTHONPATH', '')
            env['PYTHONPATH'] = (
                f"{repo_root}{os.pathsep}{existing_pypath}" if existing_pypath else repo_root
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    '-m',
                    'leo.core.runLeo',
                    '--gui=null',
                    '--no-splash',
                    '--trace=startup',
                    '--quit',
                ],
                capture_output=True,
                cwd=repo_root,
                env=env,
                text=True,
                timeout=30,
            )
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, msg=output)
        self.assertNotIn('Traceback', output)
        self.assertNotIn('Can not create workbook', output)
        self.assertIn('--quit', output)

    # @-others


# @-others
# @-leo
