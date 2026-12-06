# @+leo-ver=5-thin
# @+node:ekr.20220822082042.1: * @file ../unittests/core/test_leoImport.py
"""Tests of leoImport.py"""

from __future__ import annotations
import io
import os
import tempfile
from unittest import mock
from leo.unittests.plugins.test_importers import BaseTestImporter
from leo.core import leoImport
from leo.core import leoGlobals as g

StringIO = io.StringIO


# @+others
# @+node:ekr.20220822082042.2: ** class TestLeoImport(BaseTestImporter)
class TestLeoImport(BaseTestImporter):
    """Test cases for leoImport.py"""

    # @+others
    # @+node:ekr.20220822082042.3: *3* TestLeoImport.test_mind_map_importer
    def test_mind_map_importer(self):
        c = self.c
        target = c.p.insertAfter()
        target.h = 'target'
        from leo.core.leoImport import MindMapImporter

        x = MindMapImporter(c)
        s = self.prep(
            """
            header1, header2, header3
            a1, b1, c1
            a2, b2, c2
        """
        )
        f = StringIO(s)
        x.scan(f, target)

        # #2760: These results ignore way too much.

        # Don't call run_test.
        self.check_outline(
            target,
            (
                (
                    0,
                    '',  # Ignore the top-level headline.
                    '',
                ),
                (1, 'a1', ''),
                (1, 'a2', ''),
            ),
        )

    # @+node:ekr.20221104065722.1: *3* TestLeoImport.test_python_importer_parse_body
    def test_python_importer_parse_body(self):
        c = self.c
        u = c.undoer
        x = c.importCommands
        target = c.p.insertAfter()
        c.selectPosition(target)
        target.h = 'target'

        body_1 = self.prep(
            '''
            import os

            def spam():
                """A docstring"""
                print('a string')

            def eggs():
                pass

            class NewClass:
                def f1(self):
                    pass
        '''
        )
        target.b = body_1
        x.parse_body(target)

        expected_results = (
            (
                0,
                'def spam',
                'import os\n\ndef spam():\n    """A docstring"""\n    print(\'a string\')\n\n',
            ),
            (0, 'def eggs', 'def eggs():\n    pass\n\n'),
            (0, 'class NewClass', 'class NewClass\n    def f1(self):\n        pass\n'),
        )

        # Test undo/redo.
        for _i in range(3):
            self.check_outline(target, expected_results)
            u.undo()
            self.assertEqual(target.b, body_1, msg='undo test')
            self.assertFalse(target.hasChildren(), msg='undo test')
            u.redo()

    # @+node:ekr.20250807095221.1: *3* TestLeoImport.test_rust_importer_parse_body
    def test_rust_importer_parse_body(self):
        c = self.c
        u = c.undoer
        x = c.importCommands
        target = c.p.insertAfter()
        c.selectPosition(target)
        target.h = 'target'

        body_1 = self.prep(
            '''
            @language rust

            fn spam() {
                println!("spam");
            }

            fn eggs() {
                println!("eggs");
            }
        '''
        )
        target.b = body_1
        x.parse_body(target)

        expected_results = (
            (0, 'fn spam', '@language rust\n\nfn spam() {\n    println!("spam");\n}\n\n'),
            (0, 'fn eggs', 'fn eggs() {\n    println!("eggs");\n}\n\n'),
        )

        # Test undo/redo.
        for _i in range(3):
            self.check_outline(target, expected_results)
            u.undo()
            self.assertEqual(target.b, body_1, msg='undo test')
            self.assertFalse(target.hasChildren(), msg='undo test')
            u.redo()

    # @+node:ekr.20230715004610.1: *3* TestLeoImport.slow_test_ric_run
    def slow_test_ric_run(self):
        c = self.c
        u = c.undoer

        # Setup.
        root = c.rootPosition()
        root.deleteAllChildren()
        while root.hasNext():
            root.next().doDelete()
        c.selectPosition(root)
        self.assertEqual(c.lastTopLevel(), root)
        if 1:
            # 0.9 sec to import only leoGlobals.py
            dir_ = g.os_path_finalize_join(g.app.loadDir, 'leoGlobals.py')
        else:
            # 4.1 sec. to import leo/core/*.py.
            dir_ = os.path.normpath(g.app.loadDir)
        self.assertTrue(os.path.exists(dir_), msg=dir_)

        # Run the tests.
        expected_headline = 'imported files'
        for kind in ('@clean', '@file'):
            x = leoImport.RecursiveImportController(
                c,
                dir_=dir_,
                kind=kind,
                recursive=True,
                safe_at_file=True,
                theTypes=['.py'],
                verbose=False,
            )
            x.run(dir_)
            self.assertEqual(c.lastTopLevel().h, expected_headline)
            u.undo()
            self.assertEqual(c.lastTopLevel(), root)
            u.redo()
            self.assertEqual(c.lastTopLevel().h, expected_headline)
            u.undo()
            self.assertEqual(c.lastTopLevel(), root)

    # @+node:ekr.20260322090512.1: *3* TestLeoImport.test_tabbed_python_importer
    def test_tabbed_python_importer(self):
        # See #4542
        c = self.c
        u = c.undoer
        x = c.importCommands
        target = c.p.insertAfter()
        c.selectPosition(target)
        target.h = 'target'

        body_1 = self.prep(
            '''
            #!/usr/bin/python3
            # -*- coding: utf-8 -*-

            def someFunction ():
            \tif (someLongCondition) or \\
            \t\t\t(anotherLongCondition):
            \t\treturn
            \tpass
        '''
        )
        target.b = body_1
        x.parse_body(target)

        expected_results = (
            (
                0,  'def someFunction',  # Ignored
                '#!/usr/bin/python3\n'
                '# -*- coding: utf-8 -*-\n'
                '\n'
                'def someFunction ():\n'
                '\tif (someLongCondition) or \\\n'
                '\t\t\t(anotherLongCondition):\n'
                '\t\treturn\n'
                '\tpass\n'
            ),
        )  # fmt: skip

        # Test undo
        for _i in range(3):
            self.check_outline(target, expected_results)
            u.undo()
            self.assertEqual(target.b, body_1, msg='undo test')
            self.assertFalse(target.hasChildren(), msg='undo test')
            # Test redo
            u.redo()

    # @+node:vv.20260808220000.1: *3* TestLeoImport.test_languageForExtension
    def test_languageForExtension(self):
        """
        #4882: g.app.extra_extension_dict.get(ext, '') used '' as a default,
        which incorrectly short-circuited the fallback to g.app.extension_dict,
        since '' passes the `z not in (None, 'none', 'None')` check.
        """
        c = self.c
        ic = c.importCommands
        # Extensions known only to g.app.extension_dict must still resolve.
        self.assertEqual(ic.languageForExtension('.py'), 'python')
        self.assertEqual(ic.languageForExtension('.cfg'), 'config')
        # Extensions in g.app.extra_extension_dict must still resolve.
        self.assertEqual(ic.languageForExtension('.pod'), 'perl')
        self.assertEqual(ic.languageForExtension('.w'), 'c')
        # A genuinely unknown extension resolves to ''.
        self.assertEqual(ic.languageForExtension('.zzz_no_such_ext'), '')

    # @+node:alpenj.20261206000000.1: *3* TestLeoImport.test_export_commands_write_utf8
    def test_export_commands_write_utf8(self):
        """
        export-headlines, outline-to-noweb and remove-sentinels must write
        the encoding Leo computed for the outline (utf-8 by default), not
        the locale's encoding, which is cp949 or cp1252 on many Windows
        systems.
        """
        c = self.c
        ic = c.importCommands
        text = 'Łukasz ✨'
        p = c.p
        p.h = text
        p.b = f'{text}\n'
        real_open = open

        def locale_open(file, mode='r', *args, **kwargs):
            # Simulate a Windows locale that can't encode the text.
            if 'b' not in mode and not args and 'encoding' not in kwargs:
                kwargs['encoding'] = 'cp1252'
            return real_open(file, mode, *args, **kwargs)

        with tempfile.TemporaryDirectory() as directory:
            headlines = os.path.join(directory, 'headlines.txt')
            noweb = os.path.join(directory, 'outline.nw')
            source = os.path.join(directory, 'source.py')
            with real_open(source, 'w', encoding='utf-8') as f:
                f.write(
                    '# @+leo-ver=5-thin\n'
                    '# @+node:test.20261206000000.1: * @file source.py\n'
                    f'print({text!r})\n'
                    '# @-leo\n'
                )
            with mock.patch.object(leoImport, 'open', locale_open, create=True):
                ic.exportHeadlines(headlines)
                ic.outlineToWeb(noweb, 'noweb')
                ic.removeSentinelsCommand([source])
            stripped = [
                os.path.join(directory, z)
                for z in os.listdir(directory)
                if z.startswith('source.py') and z != 'source.py'
            ]
            self.assertEqual(len(stripped), 1, os.listdir(directory))
            for path in (headlines, noweb, stripped[0]):
                with real_open(path, 'rb') as f:
                    self.assertIn(text, f.read().decode('utf-8'), path)

    # @-others


# @-others
# @-leo
