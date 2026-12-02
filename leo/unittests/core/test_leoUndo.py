# @+leo-ver=5-thin
# @+node:ekr.20210906141410.1: * @file ../unittests/core/test_leoUndo.py
"""Tests of leoUndo.py"""

from __future__ import annotations
from typing import TYPE_CHECKING
from leo.core import leoGlobals as g
from leo.core.leoTest2 import LeoUnitTest

if TYPE_CHECKING:
    from leo.core.leoNodes import Position


# @+others
# @+node:ekr.20210906141410.2: ** class TestUndo (LeoUnitTest)
class TestUndo(LeoUnitTest):
    # @+others
    # @+node:ekr.20210906141410.9: *3* TestUndo.runTest
    def runTest(self, before, after, i, j, func):
        """TestUndo.runTest."""
        c = self.c
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper
        # Restore section references.
        before = before.replace('> >', '>>').replace('< <', '<<')
        after = after.replace('> >', '>>').replace('< <', '<<')
        # Check indices.
        self.assertTrue(0 <= i <= len(before), msg=f"i: {i} len(before): {len(before)}")
        self.assertTrue(0 <= j <= len(before), msg=f"j: {j} len(before): {len(before)}")
        # Set the text and selection range.
        p.b = before
        self.assertEqual(p.b, w.getAllText())
        w.setSelectionRange(i, j, insert=i)
        # Test.
        self.assertNotEqual(before, after)
        func()
        result = p.b
        self.assertEqual(result, after, msg='before undo1')
        for _i in range(3):
            u.undo()
            result = w.getAllText()
            self.assertEqual(result, before, msg='after undo1')
            u.redo()
            result = w.getAllText()
            self.assertEqual(result, after, msg='after redo1')

    # @+node:ekr.20210906172626.2: *3* TestUndo.test_addComments
    def test_addComments(self):
        c = self.c
        before = self.prep(
            """
            @language python

            def addCommentTest():
                if 1:
                    a = 2
                    b = 3
                pass
            """
        )
        after = self.prep(
            """
            @language python

            def addCommentTest():
                # if 1:
                #     a = 2
                #     b = 3
                pass
        """
        )
        i = before.find('if 1')
        j = before.find('b = 3')
        func = c.addComments
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20261014103254.4: *3* TestUndo.test_bead_sharing
    def test_bead_sharing(self):
        c = self.c
        p = c.p
        u = c.undoer

        before = tuple(v for v in c.all_unique_nodes())
        with c.undoer as u:
            u.set_command_name('two inserts')
            first = u.insert_node(p)
            second = u.insert_node(first)
        after = tuple(v for v in c.all_unique_nodes())

        for _i in range(3):
            assert len(u.beads) == 1
            assert first.v in after
            assert second.v in after
            assert tuple(c.all_unique_nodes()) == after
            u.undo()
            assert len(u.beads) == 1
            assert tuple(c.all_unique_nodes()) == before
            u.redo()

    # @+node:ekr.20210906172626.3: *3* TestUndo.test_convertAllBlanks
    def test_convertAllBlanks(self):
        c = self.c
        before = self.prep(
            """
            @tabwidth -4

            line 1
                line 2
                  line 3
            line4
        """
        )
        after = self.prep(
            """
            @tabwidth -4

            line 1
            TABline 2
            TAB  line 3
            line4
        """
        ).replace('TAB', '\t')
        i, j = 13, len(before)
        func = c.convertAllBlanks
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20210906172626.4: *3* TestUndo.test_convertAllTabs
    def test_convertAllTabs(self):
        c = self.c
        before = self.prep(
            """
            @tabwidth -4

            line 1
            TABline 2
            TAB  line 3
            line4
        """
        ).replace('TAB', '\t')
        after = self.prep(
            """
            @tabwidth -4

            line 1
                line 2
                  line 3
            line4
        """
        ).replace('TAB', '\t')
        i, j = 13, 45
        func = c.convertAllTabs
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20210906172626.5: *3* TestUndo.test_convertBlanks
    def test_convertBlanks(self):
        c = self.c
        before = self.prep(
            """
            @tabwidth -4

            line 1
                line 2
                  line 3
            line4
        """
        )
        after = self.prep(
            """
            @tabwidth -4

            line 1
            TABline 2
            TAB  line 3
            line4
        """
        ).replace('TAB', '\t')
        i, j = 13, 51
        func = c.convertBlanks
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20210906172626.6: *3* TestUndo.test_convertTabs
    def test_convertTabs(self):
        c = self.c
        before = self.prep(
            """
            @tabwidth -4

            line 1
            TABline 2
            TAB  line 3
            line4
        """
        ).replace('TAB', '\t')
        after = self.prep(
            """
            @tabwidth -4

            line 1
                line 2
                  line 3
            line4
        """
        ).replace('TAB', '\t')
        i, j = 13, 45
        func = c.convertTabs
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20261014103254.34: *3* TestUndo.test_copy_marked
    def test_copy_marked(self):
        c = self.c
        p = c.p
        u = c.undoer

        before = c.hiddenRootNode.children[:]
        child = p.insertAsLastChild()
        child.setMarked()
        after = c.hiddenRootNode.children[:]

        for _i in range(3):
            assert c.p == p, c.p.h
            assert c.hiddenRootNode.children == after
            u.undo()
            assert c.p == p, c.p.h
            assert c.hiddenRootNode.children == before
            u.redo()

    # @+node:ekr.20261118102844.1: *3* TestUndo.test_cutText
    def test_cutText(self):

        from leo.core.leoGui import LeoKeyEvent

        c = self.c
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper
        before = 'abcdef'
        after = 'aef'

        # select and cut 'bcd'
        p.b = before
        w.setSelectionRange(1, 4, insert=1)
        c.frame.cutText(event=LeoKeyEvent(c, w=w))

        for _i in range(3):
            w_s = w.getAllText()
            w_sel = w.getSelectionRange()
            assert p.b == after, repr(p.b)
            assert w_s == after, repr(w_s)
            assert w_sel == (1, 1), repr(w_sel)
            u.undo()
            w_s = w.getAllText()
            w_sel = w.getSelectionRange()
            assert p.b == before, repr(p.b)
            assert w_s == before, repr(w_s)
            assert w_sel == (1, 4), repr(w_sel)
            u.redo()

    # @+node:ekr.20210906172626.7: *3* TestUndo.test_dedentBody
    def test_dedentBody(self):
        c = self.c
        before = self.prep(
            """
            line 1
                line 2
                line 3
            line 4
        """
        )
        after = self.prep(
            """
            line 1
            line 2
            line 3
            line 4
        """
        )
        i = before.find('line 2')
        j = before.find('3')
        func = c.dedentBody
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20261014103254.17: *3* TestUndo.test_delete_root
    def test_delete_root(self):
        c = self.c
        u = c.undoer
        root = c.rootPosition()

        # Setup.
        root_v = root.v
        assert root.h == 'root'
        next = root.next()
        next_h = next.h
        next_v = next.v

        # Delete.
        c.deleteOutline()

        for _i in range(3):
            root = c.rootPosition()
            assert root.h == next_h
            assert root.v == next_v
            u.undo()
            root = c.rootPosition()
            assert root.h == 'root'
            assert root.v == root_v
            u.redo()

    # @+node:ekr.20210906172626.8: *3* TestUndo.test_deleteComments
    def test_deleteComments(self):
        c = self.c
        before = self.prep(
            """
            @language python

            def deleteCommentTest():

            #     if 1:
            #         a = 2
            #         b = 3

                pass
        """
        )
        after = self.prep("""
            @language python

            def deleteCommentTest():

                if 1:
                    a = 2
                    b = 3

                pass
        """)
        i = before.find('if 1')
        j = before.find('b = 3')
        func = c.deleteComments
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20210906172626.9: *3* TestUndo.test_deleteComments 2
    def test_deleteComments_2(self):
        c = self.c
        before = self.prep(
            """
            @language python

            def deleteCommentTest():

            #     if 1:
            #         a = 2
            #         b = 3

                # if 1:
                    # a = 2
                    # b = 3

                pass
        """
        )
        after = self.prep(
            """
            @language python

            def deleteCommentTest():

                if 1:
                    a = 2
                    b = 3

                if 1:
                    a = 2
                    b = 3

                pass
        """
        )
        i = before.find('if 1')
        j = before.find('# b = 3')
        func = c.deleteComments
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20210906172626.16: *3* TestUndo.test_edit_headline
    def test_edit_headline(self):
        # Brian Theado.
        c = self.c
        p = c.p
        u = c.undoer
        node1 = p.insertAsLastChild()
        node2 = node1.insertAfter()
        node3 = node2.insertAfter()
        node1.h = 'node 1'
        node2.h = 'node 2'
        node3.h = 'node 3'
        self.assertEqual([p.h for p in p.subtree()], ['node 1', 'node 2', 'node 3'])
        # Select 'node 1' and modify the headline as if a user did it
        u.clearUndoState()
        node1 = p.copy().moveToFirstChild()
        c.selectPosition(node1)
        c.editHeadline()
        w = c.frame.tree.headline_wrapper(node1)
        w.insert(0, 'changed - ')
        c.endEditing()
        self.assertEqual([p.h for p in p.subtree()], ['changed - node 1', 'node 2', 'node 3'])
        # Move the selection and undo the headline change
        c.selectPosition(node1.copy().moveToNext())
        for _i in range(3):
            u.undo()
            # The undo should restore the 'node 1' headline string
            self.assertEqual([p.h for p in p.subtree()], ['node 1', 'node 2', 'node 3'])
            # The undo should select the edited headline.
            self.assertEqual(c.p, node1)
            u.redo()

    # @+node:ekr.20210906172626.10: *3* TestUndo.test_extract_test
    def test_extract_test(self):
        c = self.c
        before = self.prep(
            """
            before
                < < section > >
                sec line 1
                    sec line 2 indented
            sec line 3
            after
        """
        )
        after = self.prep(
            """
            before
                < < section > >
            after
        """
        )
        i = before.find('< <')
        j = before.find('line 3')
        func = c.extract
        self.runTest(before, after, i, j, func)

    # @+node:swot.20261026120000.1: *3* TestUndo.test_extract_blank_line
    def test_extract_blank_line(self):
        """extract should do nothing when the selected text is blank."""
        c, p, w = self.c, self.c.p, self.c.frame.body.wrapper
        # A blank line and a line containing only whitespace.
        for before in ('before\n\nafter\n', 'before\n   \nafter\n'):
            with self.subTest(before=repr(before)):
                p.b = before
                self.assertEqual(p.b, w.getAllText())
                # Select the second line, which is blank.
                i = before.find('\n') + 1
                w.setSelectionRange(i, i, insert=i)
                children = p.numberOfChildren()
                # Run the command. It should do nothing.
                c.extract()
                # The body text should not change.
                self.assertEqual(p.b, before, msg='extract: blank line')
                self.assertEqual(w.getAllText(), before, msg='extract: blank line')
                # No node (with an empty headline) should have been created.
                self.assertEqual(p.numberOfChildren(), children, msg='extract: blank line')

    # @+node:ekr.20261103072930.1: *3* TestUndo.test_headline_expansion
    def test_headline_expansion(self):

        from leo.core.leoGui import LeoKeyEvent

        c = self.c
        p = c.p
        u = c.undoer
        x = c.abbrevCommands

        # Setup.
        x.abbrevs = {}
        definition = 'det;;=<details><summary><|Title|></summary></details>'
        x.addAbbrevHelper(definition)
        i = definition.find(';=')
        contents = definition[:i]
        expected = definition[i + 2 :]
        assert contents.strip()
        assert expected.strip()

        # Setup.
        c.editHeadline()
        w = c.headline_wrapper(p)
        p.h = contents
        w.setAllText(contents)
        w.setInsertPoint(len(contents))
        event = LeoKeyEvent(c, char=';', binding=';', w=w)
        self.assertTrue(x.expandAbbrev(event=event, stroke=None))

        # Check the headline wrapper.
        w2 = c.headline_wrapper(p)
        assert w2 is not None

        # The headline becomes official when the editor closes.
        c.endEditing()
        for _i in range(3):
            w_text = w2.getAllText()
            assert w_text == expected, (repr(w_text), repr(expected))
            assert p.h == expected, (p.h, expected)
            self.assertEqual(p.h, expected)
            u.undo()
            w_text = w2.getAllText()
            assert w_text == contents, (repr(w_text), repr(contents))
            assert p.h == contents, (p.h, contents)
            u.redo()

    # @+node:ekr.20210906172626.14: *3* TestUndo.test_line_to_headline
    def test_line_to_headline(self):
        c = self.c
        before = self.prep(
            """
            before
            headline
            after
        """
        )
        after = self.prep(
            """
            before
            after
        """
        )
        i, j = 10, 10
        func = c.line_to_headline
        self.runTest(before, after, i, j, func)

    # @+node:ekr.20250625044932.1: *3* TestUndo.test_multiple_moves
    def test_multiple_moves(self):
        # Test a group of moves.
        c = self.c
        p = c.p
        u = c.undoer
        p1 = p.insertAfter()
        p1.h = 'p1'
        p2 = p1.insertAfter()
        p2.h = 'p2'
        p3 = p2.insertAfter()
        p3.h = 'p3'
        p4 = p3.insertAfter()
        p4.h = 'p4'
        u.clearUndoState()
        # Do moves that invalidate nodes.
        c.selectPosition(p2)
        c.moveOutlineRight()  # Invalidates p2, p3, p4
        # Re-establish p3 and p4.
        p3 = p1.next()
        assert p3.h == 'p3', p3.h
        p4 = p3.next()
        assert p4.h == 'p4', p4.h
        c.selectPosition(p3)
        c.moveOutlineDown()
        # Undo and redo thrice.
        for _i in range(3):
            u.undo()
            u.redo()

    # @+node:ekr.20261014103254.21: *3* TestUndo.test_paste_retaining_clones
    def test_paste_retaining_clones(self):
        c = self.c
        p = c.p
        u = c.undoer

        assert c.p.h == 'root'
        hidden_root = c.hiddenRootNode
        child = p.insertAsLastChild()
        child.h, child.b = 'child', 'child body'
        c.copyOutline()

        before_children = c.hiddenRootNode.children[:]
        pasted = c.pasteOutlineRetainingClones()
        assert pasted == c.p
        pasted_v = pasted.v
        after_children = c.hiddenRootNode.children[:]

        # g.printObj(before_children, tag='before')
        # g.printObj(after_children, tag='after')
        for _i in range(3):
            assert c.p.h == 'root'
            assert len(hidden_root.children) == 3
            assert hidden_root.children[0] == hidden_root.children[1]
            u.undo()
            assert c.p.h == 'root'
            assert len(hidden_root.children) == 2
            u.redo()

    # @+node:ekr.20261014103254.21: *3* TestUndo.test_paste_retaining_clones
    def test_paste_retaining_clones(self):
        c = self.c
        p = c.p
        u = c.undoer

        assert c.p.h == 'root'
        hidden_root = c.hiddenRootNode
        child = p.insertAsLastChild()
        child.h, child.b = 'child', 'child body'
        c.copyOutline()

        before_children = c.hiddenRootNode.children[:]
        pasted = c.pasteOutlineRetainingClones()
        assert pasted == c.p
        pasted_v = pasted.v
        after_children = c.hiddenRootNode.children[:]

        # g.printObj(before_children, tag='before')
        # g.printObj(after_children, tag='after')
        for _i in range(3):
            assert c.p.h == 'root'
            assert len(hidden_root.children) == 3
            assert hidden_root.children[0] == hidden_root.children[1]
            u.undo()
            assert c.p.h == 'root'
            assert len(hidden_root.children) == 2
            u.redo()

    # @+node:ekr.20261118103021.1: *3* TestUndo.test_pasteText
    def test_pasteText(self):

        from leo.core.leoGui import LeoKeyEvent

        c = self.c
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper
        before = 'abcdef'
        after = 'aXYZef'

        # Init the clipboard.
        g.app.gui.replaceClipboardWith('XYZ')

        # select and paste.
        p.b = before
        w.setSelectionRange(1, 4, insert=1)
        c.frame.pasteText(event=LeoKeyEvent(c, w=w))

        for _i in range(3):
            w_s = w.getAllText()
            w_sel = w.getSelectionRange()
            assert p.b == after, repr(p.b)
            assert w_s == after, repr(w_s)
            assert w_sel == (4, 4), repr(w_sel)
            u.undo()
            w_s = w.getAllText()
            w_sel = w.getSelectionRange()
            assert p.b == before, repr(p.b)
            assert w_s == before, repr(w_s)
            assert w_sel == (1, 4), repr(w_sel)
            u.redo()

    # @+node:ekr.20261014103254.7: *3* TestUndo.test_selection_range
    def test_selection_range(self):
        c = self.c
        p = c.p
        u = c.undoer
        p.b = 'before'
        w = c.frame.body.wrapper

        for use_vnode_setter in (True, False):
            # Setup.
            w.setSelectionRange(1, 3, insert=1)

            # Test.
            with u.change_node(p, 'edit'):
                if use_vnode_setter:
                    p.v.b = 'after'
                else:
                    p.b = 'after'
                w.setSelectionRange(2, 4, insert=4)

            for _i in range(3):
                assert p.v.b == 'after', repr(p.b)
                w_ins = w.getInsertPoint()
                w_sel = w.getSelectionRange()
                assert w_ins == 4, repr(w_ins)
                assert w_sel == (2, 4), repr(w_sel)
                u.undo()
                assert p.v.b == 'before', repr(p.b)
                w_ins = w.getInsertPoint()
                w_sel = w.getSelectionRange()
                assert w_ins == 1, repr(w_ins)
                assert w_sel == (1, 3), repr(w_sel)
                u.redo()

    # @+node:ekr.20261014103254.33: *3* TestUndo.test_sort_children
    def test_sort_children(self):
        c = self.c
        p = c.p
        u = c.undoer

        # Setup.
        first = p.insertAsLastChild()
        first.h = 'Z'
        second = first.insertAfter()
        second.h = 'A'

        # c.sortChildren calls c.sortSiblings, which handles undo.
        old_children = p.v.children[:]
        c.sortChildren()
        new_children = p.v.children[:]

        for _i in range(3):
            assert p.v.children == new_children
            assert p.v.children != old_children
            u.undo()
            assert p.v.children == old_children
            assert p.v.children != new_children
            u.redo()

    # @+node:ekr.20261118090710.1: *3* TestUndo.test_sort_siblings
    def test_sort_siblings(self):
        c = self.c
        p = c.p
        u = c.undoer

        # Setup.
        first = p.insertAsLastChild()
        first.h = 'Z'
        second = first.insertAfter()
        second.h = 'A'

        # self.dump_headlines(c)
        old_p = p.copy()
        c.p = p = p.firstChild()
        assert p.h == 'Z', p.h
        new_p = c.sortSiblings()
        assert old_p != new_p
        # self.dump_headlines(c)

        for _i in range(3):
            p = old_p
            child = p.firstChild()
            assert child.h == 'A', child.h
            u.undo()
            child = p.firstChild()
            assert child.h == 'Z', child.h
            u.redo()

    # @+node:ekr.20261115084008.1: *3* TestUndo.test_u_change_headline
    def test_u_change_headline(self):
        # Cover u.restore_node with a changed headline.
        c = self.c
        p = c.p
        u = c.undoer

        old_h = p.h
        new_h = 'new_headline'

        def change_headline() -> None:
            with u.change_node(p, g.my_name()):
                c.p.h = new_h

        change_headline()

        for _i in range(3):
            assert p.h == new_h
            u.undo()
            assert p.h == old_h
            u.redo()

    # @+node:ekr.20261115065006.1: *3* TestUndo.test_u_change_outline
    def test_u_change_outline(self):
        c = self.c
        p = c.p
        u = c.undoer

        old_p = p.copy()
        old_h = p.h

        def delete_node() -> None:
            c.deleteOutline()

        def insert_node() -> None:
            c.insertHeadline()

        # These tests are just coverage tests.

        # Test 1:
        delete_node()
        for _i in range(3):
            u.undo()
            u.redo()

        # Test 2:
        insert_node()
        for _i in range(3):
            u.undo()
            u.redo()

    # @+node:ekr.20261115013308.1: *3* TestUndo.test_u_change_recent_files
    def test_u_change_recent_files(self):
        c = self.c
        menu = c.frame.menu
        rf = g.app.recentFilesManager
        u = c.undoer

        g.app.windowList = [g.NullObject()]

        def change_recent_files() -> None:
            # Like rf.clearRecentFiles.
            with u.change_recent_files():
                recentFilesMenu = menu.getMenu('Recent Files')
                menu.deleteRecentFilesMenuItems(recentFilesMenu)
                rf.recentFiles = ['test file']
                # for frame in g.app.windowList:
                #     rf.createRecentFilesMenuItems(frame.c)

        change_recent_files()

        for _i in range(3):
            u.undo()
            u.redo()

    # @+node:ekr.20261115010623.1: *3* TestUndo.test_u_clearAndWarn
    def test_u_clearAndWarn(self):
        c = self.c
        u = c.undoer
        u.clearAndWarn(g.my_name())

    # @+node:ekr.20261014103254.20: *3* TestUndo.test_u_clone_node
    def test_u_clone_node(self):
        c = self.c
        p = c.p
        u = c.undoer
        p.b = 'before'
        v = p.v

        def test() -> None:
            with u.change_node(p, 'my-command'):
                p.v.b = 'after'
                clone = u.clone_node(p)
                assert clone.v == v
                clone.setMarked()  # For coverage testing.

        c.redraw_count = 0  # Required.

        test()

        n = 1
        for i in range(3):
            assert c.redraw_count == n, f"1: {i=} {c.redraw_count=}"
            assert len(u.beads) == 1
            assert p.b == 'after'
            assert c.p.isCloned()
            u.undo()
            n += 1
            assert c.redraw_count == n, f"2: {i=} {c.redraw_count=}"
            assert len(u.beads) == 1
            assert p.b == 'before'
            assert not c.p.isCloned()
            u.redo()
            n += 1

    # @+node:ekr.20261115011130.1: *3* TestUndo.test_u_cutStack
    def test_u_cutStack(self):
        c = self.c
        p = c.p
        u = c.undoer

        def dump_beads(beads: list[str], tag: str) -> None:
            g.printObj([id(z) for z in beads], tag=tag)

        # Give cutStack something to cut.
        u.max_undo_stack_size = 2
        all_beads = []
        for _i in range(4):
            c.insertHeadline()
            all_beads.append(u.beads[-1])

        # dump_beads(all_beads, 'all_beads')
        u.cutStack()
        # dump_beads(u.beads, 'u.beads')

        # u.cutStack must cut the *bottom* of the stack.
        assert u.beads == all_beads[2:]

    # @+node:ekr.20261115090134.1: *3* TestUndo.test_u_delete_node_case_old_back
    def test_u_delete_node_case_old_back(self):
        # Test the old_back clause of the delete_node_undoer function.
        c = self.c
        p = c.p
        u = c.undoer

        # Move to c.p.next().
        old_p = p.next()
        old_h = old_p.h
        assert old_p.back()

        def delete() -> None:
            with u:
                u.set_command_name(g.my_name())
                u.delete_node(old_p)

        delete()

        for _i in range(3):
            new_h = c.p.h
            assert new_h != old_h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261115090134.2: *3* TestUndo.test_u_delete_node_case_old_parent
    def test_u_delete_node_case_old_parent(self):
        # Test the `old_parent` clause of the delete_node_undoer function.
        c = self.c
        p = c.p
        u = c.undoer

        old_h = f"child of {c.p.h}"
        old_p = p.insertAsLastChild()
        old_p.h = old_h

        def delete_child() -> None:
            with u:
                u.set_command_name(g.my_name())
                u.delete_node(old_p)

        delete_child()

        for _i in range(3):
            new_h = c.p.h
            assert new_h != old_h
            assert c.p.h == new_h, new_p.h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261114085127.1: *3* TestUndo.test_u_delete_node_case_root
    def test_u_delete_node_case_root(self):
        # Test the `else` clause of the delete_node_undoer function.
        c = self.c
        p = c.p
        u = c.undoer

        old_p = p.copy()
        old_h = p.h
        assert not p.back()

        def delete_root() -> None:
            with u:
                u.set_command_name(g.my_name())
                u.delete_node(old_p)

        delete_root()

        for _i in range(3):
            new_h = c.p.h
            assert new_h != old_h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261114073916.1: *3* TestUndo.test_u_insert_node
    def test_u_insert_node(self):
        c = self.c
        p = c.p
        u = c.undoer

        old_p = p.copy()
        old_h = p.h
        inserted_h = 'Test node'
        added_h = 'Clone of test node'

        def insert_as_first_child() -> Position:
            with u:
                u.set_command_name(g.my_name())
                new_p = u.insert_node(c.p, as_child=True, index=0)
                new_p.h = inserted_h
                u.redraw_and_edit(new_p)
                new_p.h = added_h
                return new_p

        new_p = insert_as_first_child()

        for _i in range(3):
            assert new_p.h == added_h, new_p.h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261114081317.1: *3* TestUndo.test_u_insert_node_after
    def test_u_insert_node_after(self):
        c = self.c
        p = c.p
        u = c.undoer

        old_p = p.copy()
        old_h = p.h
        inserted_h = 'Test node'
        added_h = 'Clone of test node'

        after_p = self.root_p.insertAfter()
        after_p.h = 'after node'

        def insert_after() -> Position:
            with u:
                u.set_command_name(g.my_name())
                new_p = u.insert_node(c.p, before=True)
                new_p.h = inserted_h
                u.redraw_and_edit(new_p)
                new_p.h = added_h
                return new_p

        new_p = insert_after()

        for _i in range(3):
            assert new_p.h == added_h, new_p.h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261115070542.1: *3* TestUndo.test_u_insert_node_no_kwargs
    def test_u_insert_node_no_kwargs(self):
        c = self.c
        p = c.p
        u = c.undoer

        old_p = p.copy()
        old_h = p.h
        inserted_h = 'Test node'
        added_h = 'Added node'

        # To cover the desired code, p must have children and must be expanded.
        child = p.insertAsLastChild()
        child.h = 'child of root'
        p.expand()
        c.redraw(p)

        def insert_no_kwargs() -> Position:
            with u:
                u.set_command_name(g.my_name())
                new_p = u.insert_node(c.p)
                new_p.h = inserted_h
                u.redraw_and_edit(new_p)
                new_p.h = added_h
                return new_p

        new_p = insert_no_kwargs()

        for _i in range(3):
            assert new_p.h == added_h, new_p.h
            u.undo()
            assert c.p.h == old_h, c.p.h
            u.redo()

    # @+node:ekr.20261114080738.1: *3* TestUndo.test_u_redraw_and_edit
    def test_u_redraw_and_edit(self):
        c = self.c
        p = c.p
        u = c.undoer

        old_h = c.p.h
        new_h = 'changed node'

        def redraw_and_edit() -> None:
            with u:
                u.set_command_name('test_u_redraw_and_edit')
                p.h = new_h
                u.redraw_and_edit(p)

        redraw_and_edit()

        for _i in range(3):
            assert c.p.h == new_h, c.p.h
            u.undo()
            u.redo()

    # @+node:ekr.20261114090239.1: *3* TestUndo.test_u_type_text
    def test_u_type_text(self):
        c = self.c
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper

        old_ins = w.getInsertPoint()
        old_sel = w.getSelectionRange()
        old_text = w.getAllText()

        new_text = 'New text'
        assert new_text != old_text
        new_ins = len(new_text)
        assert new_ins != old_ins
        new_sel = (0, len(new_text))
        assert new_sel != old_sel
        # g.trace(f"{old_ins=} {new_ins=} {old_sel=} {new_sel=}")

        def test_type_text() -> None:
            w.setAllText(new_text)
            w.setSelectionRange(*new_sel, insert=new_ins)
            p.v.b = new_text
            c.clearChanged()  # To cover a call to c.setChanged()
            p.v.setMarked()  # To cover a call to p.setMarked()
            u.type_text(p, oldIns=old_ins, oldSel=old_sel, oldText=old_text, w=w)

        test_type_text()

        for _i in range(3):
            assert w.getAllText() == new_text, w.getAllText()  # Test 1
            assert w.getInsertPoint() == new_ins, w.getInsertPoint()  # Test 1.
            assert w.getSelectionRange() == new_sel, w.getSelectionRange()  # Test 1.
            u.undo()
            assert w.getAllText() == old_text, w.getAllText()
            assert w.getInsertPoint() == old_ins, w.getInsertPoint()  # Test 2.
            assert w.getSelectionRange() == old_sel, w.getSelectionRange()  # Test 2.
            u.redo()

    # @+node:ekr.20261114100249.1: *3* TestUndo.test_u_type_text_with_merge
    def test_u_type_text_with_merge(self):
        c = self.c
        ec = c.editCommands
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper

        # Setup.
        old_text = 'original text'
        old_ins = len(old_text)
        old_sel = (old_ins, old_ins)

        def merge_beads() -> None:
            # Rename to avoid changing outer vars.
            oldIns = old_ins
            oldSel = old_sel
            oldText = old_text
            p.b = old_text
            w.setAllText(p.b)

            # Delete one character.
            w.setInsertPoint(oldIns)
            ec.backwardDeleteCharacter()
            assert w.getAllText() == 'original tex'
            u.type_text(p, oldIns=oldIns, oldSel=oldSel, oldText=oldText, w=w)
            assert len(u.beads) == 1

            # Insert three characters.
            oldIns -= 1
            oldSel = (oldIns, oldIns)
            p.b = oldText = w.getAllText() + 'XXX'
            w.setAllText(p.b)
            u.type_text(p, oldIns=oldIns, oldSel=oldSel, oldText=oldText, w=w)
            assert len(u.beads) == 1

        merge_beads()

        for _i in range(3):
            assert len(u.beads) == 1
            u.undo()
            assert len(u.beads) == 1
            u.redo()

    # @-others


# @-others
# @-leo
