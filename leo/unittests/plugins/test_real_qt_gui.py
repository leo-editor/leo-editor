# @+leo-ver=5-thin
# @+node:ekr.20261127191851.1: * @file ../unittests/plugins/test_real_qt_gui.py
from __future__ import annotations

from leo.core.leoTest2 import create_app, LeoUnitTest
from leo.core import leoGlobals as g

# Individual unit tests may import any of these.

# from PyQt6 import QtCore, QtGui, QtWidgets
# from PyQt6.QtCore import Qt


# @+others
# @+node:ekr.20261127201202.1: ** class TestRealQtGui
class TestRealQtGui(LeoUnitTest):
    """Test cases that actually use the Qt Gui."""

    @classmethod
    def setUpClass(cls: Any) -> None:
        create_app(gui_name='qt')

    # @+others
    # @+node:ekr.20261127192442.1: *3* TestRealQtGui.test_qt_tree
    def test_qt_tree(self):

        from PyQt6 import QtGui, QtWidgets

        def trace(s: str) -> None:
            print()
            print(f"test_qt_tree: {s}")

        c = self.c
        p = c.p

        # self.dump_headlines(c)

        # Make sure we are dealing with Qt widgets.
        body = c.frame.body
        assert body.__class__.__name__ == 'LeoQtBody'
        assert body.wrapper.__class__.__name__ == 'QTextEditWrapper'

        tree = c.frame.tree
        assert tree.__class__.__name__ == 'LeoQtTree'
        assert tree.treeWidget.__class__.__name__ == 'LeoQTreeWidget'

        # Part 1: init.

        # self.create_test_outline()  # Optional.
        tree.initAfterLoad()
        c.redraw()

        # Part 2: test qt_tree.py.

        tree.editLabel(p)  # Fully covered.
        e = tree.endEditLabel()  # Fully covered.
        assert e.__class__.__name__ == 'QLineEdit'

        # Test code in onItemEntered and onItemClicked.
        mods = g.app.gui.qtApp.keyboardModifiers()
        assert mods.__class__.__name__ == 'KeyboardModifier'

        isCtrl = bool(mods & mods.ControlModifier)
        isShift = bool(mods & mods.ShiftModifier)

        # Test code in make_composite_icon.
        height, width = 200, 100
        pix = QtGui.QImage(width, height, QtGui.QImage.Format.Format_ARGB32_Premultiplied)
        assert pix.__class__.__name__ == 'QImage'

    # @-others


# @-others

# @-leo
