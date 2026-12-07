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
    # @+node:ekr.20261201053858.1: *3* TestRealQtGui.test_attributes
    def test_attributes(self) -> None:

        # Test the actual changed attributes in the four main qt files:
        # qt_gui.py, qt_frame.py, qt_test.py, and qt_tree.py.

        # This test has no effect on coverage!

        # This Leonine script created the test data.
        if 0:
            g.cls()
            import re

            pat = re.compile(r'Q[\w]+\.(\w+\.)+\w+')
            h = '--- changed qt files'  # Contained clones of the four qt files.
            root = g.findTopLevelNode(c, h)
            assert root
            found = set()
            for p in root.subtree():
                for s in g.splitLines(p.b):
                    for m in re.finditer(pat, s):
                        found.add(m.group(0))
            for s in list(sorted(list(found))):
                print(s)

        from PyQt6 import Qsci, QtCore, QtGui, QtWidgets
        from PyQt6.QtCore import Qt

        fails = 0
        try:
            QAbstractItemView = QtWidgets.QAbstractItemView
            QAbstractItemView.SelectionBehavior.SelectItems
            QAbstractItemView.SelectionMode.SingleSelection

            QImage = QtGui.QImage
            QImage.Format.Format_RGB32

            Qt.CheckState.Checked
            Qt.CheckState.Unchecked
            Qt.ContextMenuPolicy.ActionsContextMenu
            Qt.ContextMenuPolicy.CustomContextMenu
            Qt.DropAction.IgnoreAction
            Qt.FocusReason.TabFocusReason
            Qt.ItemFlag.ItemIsEditable
            Qt.Key.Key_Down
            Qt.Key.Key_Enter
            Qt.Key.Key_Return
            Qt.Key.Key_Tab
            Qt.Key.Key_Up
            Qt.KeyboardModifier.AltModifier
            Qt.KeyboardModifier.ControlModifier
            Qt.KeyboardModifier.NoModifier
            Qt.MouseButton.MiddleButton
            Qt.Orientation.Horizontal
            Qt.Orientation.Vertical
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
            Qt.WindowState.WindowMaximized
            Qt.WindowState.WindowMinimized
            Qt.WindowType.Popup
            Qt.WindowType.WindowStaysOnTopHint
            QtCore.QEvent.Type
            QtCore.QMetaObject.connectSlotsByName
            QtCore.QTimer.singleShot
            QtGui.QFont.Style
            QtGui.QFont.Weight
            QtGui.QFont.Weight.Medium
            QtGui.QImage.Format.Format_ARGB32_Premultiplied
            QtGui.QPixmap.fromImage
            QtGui.QTextCursor.MoveMode
            QtGui.QTextCursor.MoveOperation
            QtGui.QTextCursor.MoveOperation.End
            QtGui.QTextOption.WrapMode
            QtGui.QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere
            QtWidgets.QAbstractItemDelegate.EndEditHint.NoHint
            QtWidgets.QApplication.focusWidget
            QtWidgets.QApplication.processEvents
            QtWidgets.QApplication.setAttribute
            QtWidgets.QApplication.setDesktopSettingsAware
            QtWidgets.QApplication.translate
            QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToContents
            QtWidgets.QComboBox.focusInEvent
            QtWidgets.QDateTimeEdit.Section.MinuteSection  # Only in docstrings.
            QtWidgets.QDateTimeEdit.stepBy
            QtWidgets.QDialog.DialogCode.Accepted
            QtWidgets.QDialogButtonBox.StandardButton
            QtWidgets.QFontDialog.getFont
            QtWidgets.QFrame.Shadow
            QtWidgets.QFrame.Shadow.Plain
            QtWidgets.QFrame.Shape
            QtWidgets.QFrame.Shape.NoFrame
            QtWidgets.QFrame.eventFilter
            QtWidgets.QListWidget.keyPressEvent
            QtWidgets.QMainWindow.setWindowTitle
            QtWidgets.QMenu.__init__
            QtWidgets.QMessageBox.ButtonRole
            QtWidgets.QMessageBox.ButtonRole.YesRole
            QtWidgets.QMessageBox.Icon.Information
            QtWidgets.QMessageBox.Icon.Information.Warning
            QtWidgets.QMessageBox.Icon.Warning
            QtWidgets.QSizePolicy.Policy
            QtWidgets.QSizePolicy.Policy.Minimum
            QtWidgets.QStyleFactory.keys
            QtWidgets.QTabBar.mouseReleaseEvent
            QtWidgets.QTextBrowser.paintEvent
            QtWidgets.QTextBrowser.setFocus
            QtWidgets.QTextEdit.mouseReleaseEvent
            QtWidgets.QWidget.paintEvent
            QtWidgets.QWidget.update
        except AttributeError as e:
            g.trace(repr(e))
            fails += 1
        assert fails == 0, fails

    # @+node:ekr.20261129151249.1: *3* TestRealQtGui.test_LeoQListWidget_keyPressEvent
    def test_LeoQListWidget_keyPressEvent(self) -> None:

        from PyQt6 import Qsci
        from PyQt6.QtCore import QEvent, Qt
        from PyQt6.QtGui import QKeyEvent
        from leo.plugins.qt_text import LeoQTextBrowser

        c = self.c
        key_event = QKeyEvent(
            QEvent.Type.KeyPress,
            Qt.Key.Key_A,
            Qt.KeyboardModifier.NoModifier,
            "a",
        )
        list_widget = LeoQTextBrowser.LeoQListWidget(c)
        list_widget.keyPressEvent(key_event)

    # @+node:ekr.20261130055303.1: *3* TestRealQtGui.test_mouse_release_event
    def test_mouse_release_event(self) -> None:

        from PyQt6.QtCore import QEvent, QPointF, Qt
        from PyQt6.QtGui import QMouseEvent
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtWidgets import QTextBrowser

        app = g.app.gui.qtApp
        c = self.c

        # @+others
        # @+node:ekr.20261130055816.1: *4* make_mouse_release_event
        def make_mouse_release_event(
            pos: QPointF | None = None,
            global_pos: QPointF | None = None,
            button: Qt.MouseButton = Qt.MouseButton.LeftButton,
            remaining_buttons: Qt.MouseButton = Qt.MouseButton.NoButton,
            modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier,
        ) -> QMouseEvent:
            local_pos = pos if pos is not None else QPointF(20.0, 15.0)
            screen_pos = global_pos if global_pos is not None else local_pos
            return QMouseEvent(
                QEvent.Type.MouseButtonRelease,
                local_pos,
                local_pos,
                screen_pos,
                button,
                remaining_buttons,
                modifiers,
            )

        # @-others

        c = self.c
        w = c.frame.body.wrapper.widget
        # w.setPlainText("Clickable or selectable text in QTextBrowser")

        pt = QPointF(20.0, 15.0)
        global_pt = QPointF(w.viewport().mapToGlobal(pt.toPoint()))

        release_event = make_mouse_release_event(
            pos=pt,
            global_pos=global_pt,
            button=Qt.MouseButton.LeftButton,
            remaining_buttons=Qt.MouseButton.NoButton,
        )
        assert release_event.type() == QEvent.Type.MouseButtonRelease
        assert release_event.button() == Qt.MouseButton.LeftButton
        assert release_event.buttons() == Qt.MouseButton.NoButton

        app.sendEvent(w.viewport(), release_event)
        app.processEvents()

    # @+node:ekr.20261129145951.1: *3* TestRealQtGui.test_QScintillaWrapper
    def test_QScintillaWrapper(self) -> None:
        from PyQt6 import Qsci
        from leo.plugins.qt_text import QScintillaWrapper

        c = self.c
        w = Qsci.QsciScintilla(None)
        QScintillaWrapper(w, c)

    # @+node:ekr.20261130153727.1: *3* TestRealQtGui.test_qt_frame
    def test_qt_frame(self) -> None:

        from PyQt6 import QtCore, QtWidgets

        c = self.c
        dw = c.frame.top
        assert dw.__class__.__name__ == 'DynamicWindow'

        event = QtCore.QEvent(QtCore.QEvent.Type.KeyPress)
        frame = QtWidgets.QFrame()
        grid = QtWidgets.QGridLayout()
        rect = QtCore.QRect()
        splitter = QtWidgets.QSplitter()
        widget = QtWidgets.QWidget()

        # Cover DynamicWindow methods.
        dw.closeEvent(event=event)
        for dw.use_gutter in (True, False):
            dw.createBodyPane(parent=None)
        dw.create_find_buttons(grid=grid, parent=None, max_row2=2, row=3)
        dw.createFrame(parent=None, name='test')
        dw.createLogPane(parent=None)
        dw.createMainSplitter(parent=None)
        dw.createMiniBuffer(parent=None)
        dw.createOutlinePane(parent=None)
        dw.createSpellTab(parent=None)
        dw.createStackedWidget(parent=None, name='test')
        dw.createTabWidget(parent=None, name='test')
        for dw.useScintilla in (True, False):
            dw.createText(parent=None, name='test')
        dw.createTreeWidget(parent=None, name='test')
        dw.vr_parent_frame = splitter
        dw.insert_vr_frame(vr_frame=frame)
        dw.packLabel(w=widget, n=0)
        dw.set_icon_bar_orientation(c)
        # dw.setGeometry(rect=rect)
        dw.set_widget_size_policy(widget=widget)
        for orientation in ('h', 'v'):
            dw.setSplitDirection(
                main_splitter=splitter,
                secondary_splitter=splitter,
                orientation=orientation,
            )

    # @+node:ekr.20261130100710.1: *3* TestRealQtGui.test_qt_gui
    def test_qt_gui(self):

        c = self.c
        c.active_stylesheet = ''
        gui = g.app.gui
        assert gui.__class__.__name__ == 'LeoQtGui'

        wrapper = c.frame.body.wrapper
        widget = wrapper.widget

        # Cover changed methods.
        gui.alert(c, message='test')
        gui.createFrame(parent=None, name='test')
        gui.createSplashScreen()
        gui.createTabWidget(parent=None, name='test')
        gui.getFontFromParams(family=None, size=12, slant='normal', weight='normal')
        assert g.isTextWidget(widget)
        assert g.isTextWrapper(wrapper)
        gui.setSizePolicy(widget)

        # Cover changed dialogs.
        gui.runAboutLeoDialog(
            c,
            version='6.9.0',
            theCopyright='copyright',
            url='https://leo-editor.github.io/leo-editor/',
            email='edreamleo@gmail.com',
        )
        gui.runAskDateTimeDialog(c, title='')
        gui.runAskOkCancelNumberDialog(c, title='', message='')
        gui.runAskOkCancelStringDialog(c, title='', message='')
        gui.runAskOkDialog(c, title='', message='')
        gui.runAskYesNoCancelDialog(c, title='', message='')
        gui.runAskYesNoDialog(c, title='')

        # Cover a special case.
        gui.DialogWithCheckBox(controller=gui, checked=True, tip=None)

    # @+node:ekr.20261129020343.1: *3* TestRealQtGui.test_qt_text
    def test_qt_text(self) -> None:

        from PyQt6 import Qsci
        from PyQt6.QtCore import Qt
        from leo.plugins.qt_text import LeoLineTextWidget, LeoQTextBrowser

        c = self.c

        # Make sure we are dealing with Qt widgets.
        body = c.frame.body
        wrapper = body.wrapper
        body_widget = wrapper.widget
        assert body.__class__.__name__ == 'LeoQtBody'
        assert body.wrapper.__class__.__name__ == 'QTextEditWrapper'
        assert body_widget.__class__.__name__ == 'LeoQTextBrowser'

        # Cover various wrapper functions.
        wrapper.delete(0, 1)
        wrapper.flashCharacter(0)
        kinds = (
            'begin-line',
            'down',
            'end',
            'end-line',
            'exchange',
            'home',
            'left',
            'page-down',
            'page-up',
            'right',
            'up',
        )
        for extend in (True, False):
            for kind in kinds:
                wrapper.leoMoveCursorHelper(kind, extend)

        cursor = body_widget.textCursor()
        for moveMode in (cursor.MoveMode.MoveAnchor, cursor.MoveMode.KeepAnchor):
            for op in (cursor.MoveOperation.Up, cursor.MoveOperation.Up):
                wrapper.pageUpDown(op, moveMode)

        wrapper.set_config()
        wrapper.setFocus()
        wrapper.setSelectionRange(1, 2)

        # Cover LeoLineTextWidget.__init__
        LeoLineTextWidget(c, body_widget)

        # Cover LeoQTextBrowser.LeoQListWidget.__init__
        list_widget = LeoQTextBrowser.LeoQListWidget(c)
        assert list_widget.__class__.__name__ == 'LeoQListWidget'

    # @+node:ekr.20261127192442.1: *3* TestRealQtGui.test_qt_tree
    def test_qt_tree(self):

        def trace(s: str) -> None:
            print()
            print(f"test_qt_tree: {s}")

        c = self.c
        p = c.p

        # self.dump_headlines(c)

        # Make sure we are dealing with Qt widgets.
        tree = c.frame.tree
        assert tree.__class__.__name__ == 'LeoQtTree'
        assert tree.treeWidget.__class__.__name__ == 'LeoQTreeWidget'

        # self.create_test_outline()  # Optional.
        c.redraw()  # Required.

        tree.editLabel(p)  # Fully covered.
        e = tree.endEditLabel()  # Fully covered.
        assert e.__class__.__name__ == 'QLineEdit'

        c.redraw()  # Essential
        assert p == c.p

        # Test qtApp.keyboardModifiers.
        mods = g.app.gui.qtApp.keyboardModifiers()
        assert mods.__class__.__name__ == 'KeyboardModifier'

        isCtrl = bool(mods & mods.ControlModifier)
        isShift = bool(mods & mods.ShiftModifier)

        # Test onItemClicked.
        item = tree.position2item(p)
        tree.onItemClicked(item, 0)

        # Test onItemEntered
        tree.use_mouse_expand_gestures = True
        tree.onItemEntered(item, 0)

        # Create a list of images. Similar to LeoQtTree.getCompositeIconImage.
        tree.getCompositeIconImage(p.v)
        fnames = tree.icon_filenames_for_node(p.v)
        images = [tree.loaded_images.get(z) for z in fnames]
        tree.make_composite_icon(images)

    # @+node:ekr.20261201022754.1: *3* TestRealQtGui.test_startup
    def test_startup(self) -> None:
        # Test create_app(gui_name='qt') and LeoUnitTest.setUp().
        c = self.c
        assert c.exists
        c.close()

    # @+node:mike.20261207023200.1: *3* TestRealQtGui.test_fresh_startup_shows_master_frame
    def test_fresh_startup_shows_master_frame(self) -> None:
        import subprocess
        import sys
        import tempfile
        import textwrap

        repo_root = g.os_path_abspath(g.os_path_join(g.app.loadDir, '..', '..'))
        with tempfile.TemporaryDirectory() as tmpdir:
            code = (
                textwrap.dedent(
                    f"""
                    import os, sys
                    os.environ['HOME'] = {tmpdir!r}
                    os.environ['USERPROFILE'] = {tmpdir!r}
                    os.environ['QT_QPA_PLATFORM'] = 'offscreen'
                    os.environ.setdefault('PATH', '')
                    os.environ.setdefault('USER', 'test_user')
                    sys.path.insert(0, {repo_root!r})
                    from PyQt6 import QtWidgets
                    from leo.core import leoGlobals as g, runLeo
                    def check_and_quit(*args):
                        mf = g.app.gui.frameFactory.masterFrame
                        assert mf is not None
                        assert mf.isVisible()
                        return 0
                    QtWidgets.QApplication.exec = check_and_quit
                    sys.argv = ['leo', '--no-splash']
                    runLeo.run()
                """
                ).strip()
                + '\n'
            )
            proc = subprocess.run(
                [sys.executable, '-c', code],
                capture_output=True,
                cwd=repo_root,
                text=True,
                timeout=30,
            )
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, msg=output)
        self.assertNotIn('Traceback', output)

    # @+node:ekr.20261130050736.1: *3* TestRealQtGui.test_wheel_event
    def test_wheel_event(self) -> None:

        from PyQt6.QtCore import QPoint, QPointF, Qt
        from PyQt6.QtGui import QWheelEvent

        c = self.c
        w = c.frame.body.wrapper.widget
        c.active_stylesheet = ''

        def make_wheel_event(
            pos: QPointF | None = None,
            global_pos: QPointF | None = None,
            angle_delta: QPoint | None = None,
            pixel_delta: QPoint | None = None,
            modifiers: Qt.KeyboardModifier | None = Qt.KeyboardModifier.NoModifier,
        ) -> QWheelEvent:
            local_pos = pos if pos is not None else QPointF(10.0, 10.0)
            screen_pos = global_pos if global_pos is not None else local_pos
            return QWheelEvent(
                local_pos,
                screen_pos,
                pixel_delta if pixel_delta is not None else QPoint(0, 0),
                angle_delta if angle_delta is not None else QPoint(0, -120),
                Qt.MouseButton.NoButton,
                modifiers,
                Qt.ScrollPhase.NoScrollPhase,
                False,
            )

        event = make_wheel_event(modifiers=Qt.KeyboardModifier.ControlModifier)
        self.assertEqual(event.modifiers(), Qt.KeyboardModifier.ControlModifier)
        w.wheelEvent(event)

    # @-others


# @-others

# @-leo
