# @+leo-ver=5-thin
# @+node:ekr.20031218072017.3603: * @file leoUndo.py
"""
Leo's undo/redo manager.

For the Theory of Operation, see Leo's appendices:
https://leo-editor.github.io/leo-editor/appendices.html
"""

# @+<< leoUndo imports & annotations >>
# @+node:ekr.20220821074023.1: ** << leoUndo imports & annotations >>
from __future__ import annotations
from collections.abc import Callable, Generator
from contextlib import contextmanager
from copy import deepcopy
from typing import cast, Self, TYPE_CHECKING
from types import TracebackType
from leo.core import leoGlobals as g
from leo.core.leoAPI import StringTextWrapper
from leo.core.leoNodes import Position, VNode
from leo.plugins.qt_text import QTextEditWrapper

if TYPE_CHECKING:
    from leo.core.leoCommands import Commands as Cmdr
    from leo.core.leoGui import LeoKeyEvent


# @-<< leoUndo imports & annotations >>


def cmd(name: str) -> Callable:
    """Command decorator for the Undoer class."""
    return g.new_cmd_decorator(name, ['c', 'undoer'])


# @+others
# @+node:ekr.20261005092455.1: ** class UndoBead
class UndoBead:
    # @+<< UndoBead: slots >>
    # @+node:ekr.20261006122714.1: *3* << UndoBead: slots >>
    __slots__ = (
        'c',
        'command_name',
        'old_p',
        'redo_finishers',
        'redo_functions',
        'redraw_finishers',
        'undoType',
        'undo_finishers',
        'undo_functions',
        'undoer',
        'w',
    )

    # @-<< UndoBead: slots >>

    def __repr__(self) -> str:  # pragma: no cover
        return f"UndoBead: {self.command_name or '<no command_name>'}"

    # @+others
    # @+node:ekr.20261007113407.1: *3* UndoBead.__init__
    def __init__(self, undoer: Undoer) -> None:
        c = undoer.c
        self.c = c
        self.command_name = None
        self.old_p = c.p.copy()
        self.redo_finishers: list[Callable] = []
        self.redo_functions: list[Callable] = []
        self.redraw_finishers: tuple[Callable, Callable] | None = None
        self.undoType = ''  # Required. Set by u.set_command_name
        self.undo_finishers: list[Callable] = []
        self.undo_functions: list[Callable] = []
        self.undoer = undoer
        self.w: QTextEditWrapper | None = None

    # @+node:ekr.20261014182326.1: *3* undoBead.add_redraw_finishers
    def add_redraw_finishers(
        self,
        redo_redraw_finisher: Callable,
        undo_redraw_finisher: Callable,
    ) -> None:

        if self.redraw_finishers is not None:  # pragma: no cover
            message = f"u.redraw_finishers already exist: {g.callers()=}\n"
            if g.unitTesting:
                assert False, message
            print()
            g.trace()

        self.redraw_finishers = redo_redraw_finisher, undo_redraw_finisher

    # @+node:ekr.20261010164513.1: *3* undoBead.add_recolor
    def add_recolor(self, new_p: Position, old_p: Position) -> None:

        c = self.c
        new_p = new_p.copy()
        old_p = old_p.copy()

        def recolor_redoer() -> None:
            c.frame.scanForTabWidth(new_p)
            c.recolor(new_p)

        def recolor_undoer() -> None:
            c.frame.scanForTabWidth(old_p)
            c.recolor(old_p)

        self.add_finishers(recolor_redoer, recolor_undoer)

    # @+node:ekr.20261010150247.10: *3* undoBead.add_redraw_and_edit
    def add_redraw_and_edit(self, new_p: Position, old_p: Position) -> None:

        c = self.c
        new_p = new_p.copy()
        old_p = old_p.copy()

        def redraw_and_edit_redoer_finisher() -> None:
            c.redrawAndEdit(new_p, selectAll=True)

        def redraw_and_edit_undoer_finisher() -> None:
            c.redrawAndEdit(old_p, selectAll=True)

        self.add_redraw_finishers(
            redraw_and_edit_redoer_finisher,
            redraw_and_edit_undoer_finisher,
        )

    # @+node:ekr.20261011192651.1: *3* undoBead.add_redraw_after_head_changed
    def add_redraw_after_head_changed(self) -> None:

        c = self.c

        # A single finisher suffices.
        def redraw_after_head_changed_finisher() -> None:
            c.redraw_after_head_changed()

        self.add_redraw_finishers(
            redraw_after_head_changed_finisher, redraw_after_head_changed_finisher
        )

    # @+node:ekr.20261006040132.1: *3* UndoBead.redo
    def redo(self) -> None:
        c = self.c
        for f in self.redo_functions:
            f()
        if self.redraw_finishers:
            self.redraw_finishers[0]()
        for f in self.redo_finishers:
            f()
        c.setChanged()  # Elegant!

    # @+node:ekr.20261006040137.2: *3* UndoBead.add_helpers & add_finishers
    def add_helpers(self, redo_function: Callable, undo_function: Callable) -> None:
        """Append the helpers (in correct order!) to the undo/redo lists."""
        if self.undoer.capture_level:  # pragma: no cover
            return
        self.redo_functions.append(redo_function)
        self.undo_functions.insert(0, undo_function)  # Execute in reverse order.

    def add_finishers(self, redo_finisher: Callable, undo_finisher: Callable) -> None:
        """Append the helpers (in correct order!) to the undo/redo lists."""
        if self.undoer.capture_level:  # pragma: no cover
            return
        self.redo_finishers.append(redo_finisher)
        self.undo_finishers.append(undo_finisher)  # Execute in given order.

    # @+node:ekr.20261006040137.1: *3* UndoBead.undo
    def undo(self) -> None:
        c = self.c
        for f in self.undo_functions:
            f()
        if self.redraw_finishers:
            self.redraw_finishers[1]()
        for f in self.undo_finishers:
            f()
        # A save may have occurred since this bead was created.
        c.setChanged()

    # @-others


# @+node:vivainio.202610110002.1: ** class TypingBead(UndoBead)
class TypingBead(UndoBead):
    """An incremental text patch, independent of the legacy Undoer ivars."""

    # @+<< TypingBead: slots >>
    # @+node:ekr.20261108044128.1: *3* << TypingBead: slots >>
    __slots__ = (
        # Only the *additional* ivars of the TypingBead class.
        'line_number',
        'marked',
        'new_ins',
        'new_lines',
        'new_sel',
        'old_ins',
        'old_lines',
        'old_lines_count',
        'old_p',
        'old_sel',
        'p',
        'redraw_count',
        'scroll',
    )  # fmt: skip
    # @-<< TypingBead: slots >>

    # @+others
    # @+node:ekr.20261014100558.1: *3* TypingBead.__init__
    def __init__(
        self,
        undoer: Undoer,
        p: Position,
        *,
        old_ins: int,
        old_sel: tuple[int, int],
        old_text: str,
    ) -> None:
        """Init a new Typing bead when a new bead is needed."""
        super().__init__(undoer)
        c = self.c
        # g.trace(f"{c.redraw_count=}")

        # Let block.
        w = c.frame.body.wrapper  # PR #5143
        w_text = w.getAllText()
        w_ins = w.getInsertPoint()
        w_sel = w.getSelectionRange()
        w_scroll = w.getYScrollPosition()

        # Bind ivars.
        self.command_name = self.undoType = 'Typing'
        self.p = p.copy()
        self.line_number = self.compute_line_number(w_ins, w_text)
        self.new_sel: tuple[int, int] = w_sel
        self.new_ins: int = w_ins
        self.new_lines: str = w_text
        self.old_ins = old_ins
        self.old_lines = old_text
        self.old_lines_count = old_text.count('\n')
        self.old_sel = old_sel
        self.redraw_count = c.redraw_count
        self.scroll: int = w_scroll
        self.marked = p.isMarked()
        self.w = w
        assert isinstance(self.w, (StringTextWrapper, QTextEditWrapper)), repr(w)  # For ty.

    # @+node:ekr.20261109034734.1: *3* TypingBead.compute_line_number
    def compute_line_number(self, ins: int, s: str) -> int:
        """Return the zeo based number of the line in s containing the given insert point."""
        # Like g.convertPythonIndexToRowCol.
        if not s or ins <= 0:  # pragma: no cover
            return 0
        i = min(ins, len(s))
        return s.count('\n', 0, i)  # Don't include i.

    # @+node:ekr.20261014100625.5: *3* TypingBead.undo
    def undo(self) -> None:
        c = self.c
        p = self.p
        w = self.w
        assert isinstance(w, (StringTextWrapper, QTextEditWrapper)), repr(w)  # For ty.

        # Update p's data.
        p.v.b = self.old_lines
        p.setDirty()
        if self.marked:
            c.setMarked(p)
        else:
            c.clearMarked(p)

        # Update global data.
        c.redraw(p)
        c.frame.scanForTabWidth(p)  # Calls frame.setTabWidth()
        c.recolor(p)  # Trigger pygments colorizing.

        # Update w *last*.
        w.setAllText(p.b)  # Trigger jEdit colorizing.
        w.setSelectionRange(*self.old_sel, insert=self.old_ins)
        if self.scroll is not None:
            w.setYScrollPosition(self.scroll)
        w.setFocus()

    # @+node:ekr.20261014100625.6: *3* TypingBead.redo
    def redo(self) -> None:
        c = self.c
        p = self.p
        w = self.w
        assert isinstance(w, (StringTextWrapper, QTextEditWrapper)), repr(w)  # For ty.

        # Update p's data.
        p.v.b = self.new_lines
        p.setDirty()
        if self.marked:
            c.setMarked(p)
        else:
            c.clearMarked(p)

        # Update global data.
        c.redraw(p)
        c.frame.scanForTabWidth(p)  # Calls frame.setTabWidth()
        c.recolor(p)  # Trigger pygments colorizing.

        # Update w *last*.
        w.setAllText(p.b)  # Trigger jEdit colorizing.
        w.setSelectionRange(*self.new_sel, insert=self.new_ins)
        if self.scroll is not None:
            w.setYScrollPosition(self.scroll)
        w.setFocus()

    # @-others


# @+node:ekr.20031218072017.3605: ** class Undoer
class Undoer:
    """A class that implements unlimited undo and redo."""

    # @+<< class Undoer: __slots__ >>
    # @+node:ekr.20261102102957.1: *3* << class Undoer: __slots__ >>
    __slots__ = (
        'bead',
        'beads',
        'c',
        'capture_level',
        'groupCount',
        'inHead',
        'max_undo_stack_size',
        'node_captures',
        'p',
        'realRedoMenuLabel',
        'realUndoMenuLabel',
        'redoMenuLabel',
        'redoing',
        'undoBead',
        'undoBeadLevel',
        'undoMenuLabel',
        'undoType',
        'undoing',
    )
    # @-<< class Undoer: __slots__ >>

    # @+others
    # @+node:ekr.20031218072017.3606: *3* u.__init__
    def __init__(self, c: Cmdr) -> None:
        self.c = c
        # State.
        self.bead = -1  # Index of the present bead.
        self.beads: list[UndoBead] = []  # List of undo nodes.
        self.capture_level = 0
        self.groupCount = 0
        self.inHead = False
        self.max_undo_stack_size = c.config.getInt('max-undo-stack-size') or 0
        self.node_captures: set[VNode] = set()
        self.p = cast(Position, None)
        self.realRedoMenuLabel = "Can't Redo"
        self.realUndoMenuLabel = "Can't Undo"
        self.redoMenuLabel = "Can't Redo"
        self.redoing = False
        self.undoBead: UndoBead | None = None
        self.undoBeadLevel = 0
        self.undoMenuLabel = "Can't Undo"
        self.undoType = "Can't Undo"
        self.undoing = False

    # @+node:ekr.20261102104518.1: *3* u: Entries
    # @+node:ekr.20031218072017.3610: *4* u.canRedo & canUndo
    # Translation does not affect these routines.

    def canRedo(self) -> bool:
        u = self
        return u.redoMenuLabel != "Can't Redo"

    def canUndo(self) -> bool:
        u = self
        return u.undoMenuLabel != "Can't Undo"

    # @+node:ekr.20230714012821.1: *4* u.clearAndWarn
    def clearAndWarn(self, command_name: str) -> None:
        """
        Clear all undo state, but *only* if we aren't in an undo-related `with` block.
        """
        u = self
        if u.undoBeadLevel == 0:  # PR #5025
            # We aren't in undo code.
            u.clearUndoState()
            # This message would be annoying.
            # g.es_print_unique_message(f"{command_name} is not undoable")

    # @+node:ekr.20031218072017.3609: *4* u.clearUndoState
    def clearUndoState(self) -> None:
        """Clears the entire Undo state."""
        u = self
        u.setRedoType("Can't Redo")
        u.setUndoType("Can't Undo")
        u.beads = []
        u.bead = -1

    # @+node:ekr.20031218072017.2030: *4* u.redo
    @cmd('redo')
    def redo(self, event: LeoKeyEvent | None = None) -> None:
        """Redo the operation undone by the last undo."""
        u = self
        c = u.c
        if not c.p:  # pragma: no cover
            return
        # End editing *before* getting state.
        c.endEditing()
        if not u.canRedo():
            return
        obj = u.getBead(u.bead + 1)
        if not obj:  # pragma: no cover
            return

        # Init status.
        u.redoing = True
        u.groupCount = 0

        # Dispatch.
        try:
            if isinstance(obj, UndoBead):
                obj.redo()
            else:  # pragma: no cover
                g.es_print_unique_message(f"no redo helper for {u.undoType}")
            c.checkOutline()
        finally:
            u.redoing = False
        u.bead += 1
        u.setUndoTypes()

    # @+node:vivainio.202610110002.2: *4* u.type_text and helper
    def type_text(
        self,
        p: Position,
        oldText: str,
        *,
        oldIns: int,
        oldSel: tuple[int, int],
        oldYview: int | None = None,
    ) -> None:
        """
        Handle all undo tasks related to typing in the **body** pane.
        Push a new UndoTyping bead or merge the incoming changes to the top UndoTyping bead.

        This method is neither an action nor a context.

        Called by:
        - ec.selfInsertCommand.
        - LeoQListWidget.select_callback.
        - QTextEditWrapper.onTextChanged.
        """
        if self.undoing or self.redoing:
            return
        # Let block.
        u = self
        c = u.c
        b = u.getBead(u.bead)
        w = c.frame.body.wrapper
        w_ins = w.getInsertPoint()
        w_sel = w.getSelectionRange()
        w_text = w.getAllText()
        if oldText == w_text:
            return
        if (
            not isinstance(b, TypingBead)
            or not u.beads
            or u.bead != len(u.beads) - 1
            or b.p.v != p.v
            or b.line_number != b.compute_line_number(w_ins, w_text)
            or c.redraw_count != b.redraw_count
            or abs(w_ins - oldIns) > 1
        ):
            # Can't merge: create a new TypingBead.

            # This is the only instantiation of TypingBead in Leo.
            b = TypingBead(u, p, old_ins=oldIns, old_sel=oldSel, old_text=oldText)
            u.pushBead(b)
        else:
            # Can merge: use the existing TypingBead.
            b.new_lines = w_text
            b.new_sel = w_sel
            b.new_ins = w_ins
        p.v.b = w_text  # Do **not** use p.b = w_text!!!
        u._update_after_typing(p, w)

    # @+node:ekr.20201127035748.1: *5* u._update_after_typing
    def _update_after_typing(self, p: Position, w: QTextEditWrapper) -> None:
        """Update everything after changing body text."""
        c = self.c

        # An ever-present unit test.
        assert g.isTextWrapper(w), g.callers()

        # Let block.
        w_text = w.getAllText()
        w_ins = w.getInsertPoint()
        w_sel = w.getSelectionRange()

        # Update p's data.
        if p == c.p:
            assert p.b == w_text, (w, g.callers())
        p.v.insertSpot = w_ins
        i, j = w_sel
        p.v.selectionStart, p.v.selectionLength = (i, j - i)
        if not p.isDirty():
            p.setDirty()

        # Update icons.
        val = p.computeIcon()
        if not hasattr(p.v, "iconVal") or val != p.v.iconVal:
            p.v.iconVal = val

        # Update global data.
        if not c.isChanged():
            c.setChanged()
        if p == c.p:
            c.frame.scanForTabWidth(p)  # Calls frame.setTabWidth()
            c.recolor()

        # Ensure focus.
        w.setFocus()

    # @+node:ekr.20031218072017.2039: *4* u.undo
    @cmd('undo')
    def undo(self, event: LeoKeyEvent | None = None) -> None:
        """Undo the operation described by the undo parameters."""
        u = self
        c = u.c
        if not c.p:  # pragma: no cover
            g.trace('no current position')
            return
        # End editing *before* getting state.
        c.endEditing()
        if not u.canUndo():
            return
        obj = u.getBead(u.bead)
        if not obj:  # pragma: no cover
            return

        # Init status.
        u.undoing = True
        u.groupCount = 0

        # Dispatch.
        try:
            if isinstance(obj, UndoBead):
                obj.undo()
            else:  # pragma: no cover
                g.es_print_unique_message(f"no undo helper for {u.undoType}")
            c.checkOutline()
        finally:
            u.undoing = False
        u.bead -= 1
        u.setUndoTypes()

    # @+node:ekr.20261015042013.1: *4* u: actions
    # These are Leo's **undo action** methods. They:
    #
    # - Must *not* have an @contextmanager decorator.
    # - Must *not* have ui finishers: they must *not* call UndoBead.add_finishers.
    # - Must appear in an undo context.

    # Client code should create undo contexts using u.move_node, u.change_node, or u.change_outline.
    # Use u.move_node if possible. Use u.change_outline only if u.change_node won't work.

    # Examples:

    # with u.move_node(p, 'command name'):
    #     # An action

    # with u.change_node(p, 'command name'):
    #     # An action

    # with u.change_outline(p, 'command name'):
    #     # An action

    # Don't create "bare" undo contexts:

    # with c.undoer:  # Discouraged, even in unit tests.
    #     u.set_command_name('command name')
    #     # An action
    # @+node:ekr.20261009185938.1: *5* u.change_headline
    def change_headline(self, p: Position, new_h: str, *, ch: str = '') -> None:
        """
        Change a headline and preserve directives, dirty bits and editor state.

        Called *only* from LeoTree.onHeadChanged
        """
        u = self
        b = u._require_bead()
        c = u.c
        old_h = p.h
        if old_h == new_h:  # pragma: no cover
            return

        p = p.copy()

        def update(head: str) -> None:
            c.p = p
            p.initHeadString(head)
            p.setDirty()  # Call p.v.setAllAncestorAtFileNodesDirty()
            c.frame.tree.setHeadline(p, head)

        # Do the action.
        # Leave the live editor alone: it may contain multiline abbreviation text.
        p.initHeadString(new_h)
        p.setDirty()  # Call p.v.setAllAncestorAtFileNodesDirty()
        c.frame.scanForTabWidth(p)
        c.recolor(p)
        g.doHook('headkey2', c=c, p=p, ch=ch, changed=True)

        # Add helpers

        def change_headline_redoer() -> None:
            update(new_h)

        def change_headline_undoer() -> None:
            update(old_h)

        b.add_helpers(change_headline_redoer, change_headline_undoer)
        b.add_recolor(p, p)

    # @+node:ekr.20261006155509.1: *5* u.clone_node
    def clone_node(self, p: Position) -> Position:
        """
        Clone p, returning and selecting the new occurrence.

        Example usage, from Leo's clone-node command:

        with u.change_outline('clone-node'):
            clone = u.clone_node(c.p)  # Cloning a node is *always* valid.
            c.p = clone
            c.treeWantsFocus()
            return clone
        """
        u = self
        b = u._require_bead()
        c = u.c
        old_p = p.copy()
        clone = p.clone()

        # Do the action.
        clone.setDirty()
        c.p = clone
        clone_p = clone.copy()
        clone_p.setAllAncestorAtFileNodesDirty()

        def clone_redoer() -> None:
            clone_p._linkAfter(old_p)
            clone_p.setDirty()
            c.p = clone_p

        def clone_undoer() -> None:
            clone_p.doDelete(old_p)
            c.p = old_p

        b.add_helpers(clone_redoer, clone_undoer)
        return clone

    # @+node:ekr.20261005143707.1: *5* u.delete_node
    def delete_node(self, p: Position) -> None:
        """
        Delete node p.

        Example usage, from Leo's delete-node command:

        with u.change_node(op_name):
            u.delete_node(p)  # Calculates new c.p.
            c.redraw(p)
        """
        u = self
        b = u._require_bead()
        c = u.c
        old_p = p.copy()
        old_back, old_parent = p.back(), p.parent()
        new_p = p.visBack(c) if p.hasVisBack(c) else p.next()
        if not new_p:  # pragma: no cover
            g.trace("Can not delete the outline's only node")
            return

        # Do the action. The calling undoer (u.change_node) saves/restores the ui.
        old_p.doDelete(new_p)
        c.p = new_p
        new_p.setDirty()
        c.p.setAllAncestorAtFileNodesDirty()
        c.checkOutline()

        def delete_node_redoer() -> None:
            old_p.doDelete()
            c.p = new_p
            u._redraw(new_p)

        def delete_node_undoer() -> None:
            if old_back:
                old_p._linkAfter(old_back)
            elif old_parent:
                old_p._linkAsNthChild(old_parent, 0)
            else:
                old_p._linkAsRoot()
            old_p.setDirty()
            c.p = old_p
            u._redraw(old_p)

        b.add_helpers(delete_node_redoer, delete_node_undoer)

    # @+node:ekr.20261006155622.1: *5* u.insert_node
    def insert_node(
        self,
        p: Position,
        *,
        as_child: bool = False,
        index: int | None = None,
        before: bool = False,
    ) -> Position:
        """
        Insert a node, at the position given by the kwargs.

        For example usage, see the source code for the following Leo commands:

        - insert-as-first-child.
        - insert-as-last-child.
        - insert-child
        - insert-node
        - insert-node-before.
        """
        u = self
        b = u._require_bead()
        c = u.c
        old_p = p.copy()
        if before:
            new_p = p.insertBefore()
            # Inserting before p changes p's original index.
        elif (
            as_child
            or p.hasChildren() and p.isExpanded()
            or c.hoistStack and p == c.hoistStack[-1].p  # ty:ignore[missing-attribute]
        ):  # fmt: skip
            if index is None:
                insert_at_end = c.config.getBool('insert-new-nodes-at-end')
                index = p.numberOfChildren() if insert_at_end else 0
            new_p = p.insertAsNthChild(index)
        else:
            new_p = p.insertAfter()

        # Do the action.
        new_p.setDirty()
        c.p = new_p
        parent = new_p.parent()
        back = new_p.back()
        saved = new_p.copy()
        new_p.setAllAncestorAtFileNodesDirty()

        def insert_node_redoer() -> None:
            if back:
                saved._linkAfter(back)
            elif parent:
                saved._linkAsNthChild(parent, 0)
            else:
                saved._linkAsRoot()
            saved.setDirty()
            c.p = saved

        def insert_node_undoer() -> None:
            saved.doDelete()
            old_p.setAllAncestorAtFileNodesDirty()
            c.p = old_p

        b.add_helpers(insert_node_redoer, insert_node_undoer)
        g.doHook('create-node', c=c, p=new_p)
        return new_p

    # @+node:ekr.20261005094529.2: *5* u.set_command_name
    def set_command_name(self, command_name: str) -> None:
        u = self
        b = u._require_bead()
        assert isinstance(b, UndoBead), repr(b)
        if u.undoBeadLevel == 1:
            b.command_name = command_name
            b.undoType = command_name
            # Menu labels are updated when the completed bead is pushed.

    # @+node:ekr.20261015042249.1: *4* u: contexts
    # These are Leo's **undo context** methods. They:
    #
    # - Create an **undo context**.
    # - Must have @contextmanager decorators.
    # - Must have ui finishers: they must call UndoBead.add_finishers.
    # - May be nested (directly or indirectly) in other undo contexts.

    # Client code:
    #
    # - Should use u.change_node, u.change_outline, or u.move_node.
    # - Should never need to call u.change_recent_files.
    # @+node:vivainio.202610110001.1: *5* u.change_node
    @contextmanager
    def change_node(self, p: Position, command_name: str) -> Generator[Undoer]:
        """
        Handle doing, undoing, and redoing changes to one node.

        Example usage, from Leo's promote-bodies command:

        with u.change_node(p, 'promote-bodies'):
            p.b = ''.join(result).rstrip() + '\n\n'
        """
        u = self
        c = u.c
        if u.undoing or u.redoing:  # pragma: no cover
            yield u
            return
        if not c.changed:  # pragma: no cover
            c.setChanged()
        with u:
            u.set_command_name(command_name)
            if u.capture_level > 0 or p.v in u.node_captures:
                yield u
                return
            old_p = c.p
            old_state = u.capture_node(p.v)
            old_ui = u.capture_ui()
            u.node_captures.add(p.v)
            try:
                yield u
            finally:
                u.node_captures.remove(p.v)

            new_p = c.p
            new_state = u.capture_node(p.v)
            if old_state == new_state:
                return

            assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.

            u._redraw(new_p)  # PR #5027 Redraw only if node has changed.
            new_ui = u.capture_ui()

            def change_node_redoer() -> None:
                u.restore_node(p.v, new_state)

            def change_node_undoer() -> None:
                u.restore_node(p.v, old_state)

            u.undoBead.add_helpers(change_node_redoer, change_node_undoer)

            def change_node_ui_redoer() -> None:
                u._redraw(new_p)
                u.restore_ui(new_ui)

            def change_node_ui_undoer() -> None:
                u._redraw(old_p)
                u.restore_ui(old_ui)

            u.undoBead.add_finishers(change_node_ui_redoer, change_node_ui_undoer)

    # @+node:vivainio.202610110001.2: *5* u.change_outline & helpers
    @contextmanager
    def change_outline(self, command_name: str) -> Generator[Undoer]:
        """
        Handle doing, undoing, and redoing changes throughout an outline.

        Prefer u.change_node for actions affecting only a single node.

        This method scans the entire outline, but creates minimal undo/redo data.
        Despite the scan, this method is fast, taking about 0.04 sec. to scan LeoPyRef.leo.

        For example usage, look for calls to this method.

        Here is am example from c.demote:

        with u.change_outline('demote'):
            parent_v = p._parentVnode()
            n = p.childIndex()
            followingSibs = parent_v.children[n + 1 :]
            # Remove the moved nodes from the parent's children.
            parent_v.children = parent_v.children[: n + 1]
            # Add the moved nodes to p's children
            p.v.children.extend(followingSibs)
            # Adjust the parent links in the moved nodes.
            # There is no need to adjust descendant links.
            for child in followingSibs:
                child.parents.remove(parent_v)
                child.parents.append(p.v)
            p.expand()
            p.setDirty()
            c.p = p
        """
        u = self
        c = u.c
        if u.undoing or u.redoing:  # pragma: no cover
            yield u
            return
        if not c.changed:
            c.setChanged()
        with u:
            u.set_command_name(command_name)
            if u.capture_level > 0:  # pragma: no cover
                yield u
                return
            assert not u.node_captures, "Use change_outline outside change_node for bulk edits"
            old_p = c.p
            old_state = u.capture_outline()
            old_ui = u.capture_ui()
            u.capture_level += 1
            try:
                yield u
            finally:
                u.capture_level -= 1

            new_p = c.p  # PR #5005
            u._redraw(new_p)  # PR #5005: calls new_p.setDirty()
            new_state = u.capture_outline()
            old_delta, new_delta = {}, {}
            for v in old_state.keys() | new_state.keys():
                old = old_state.get(v)
                new = new_state.get(v)
                if old is None:
                    # A node was inserted.
                    old = (*new[:2], tuple(p for p in new[2] if p not in old_state))  # type:ignore
                if new is None:
                    # A node was deleted.
                    new = (*old[:2], tuple(p for p in old[2] if p not in new_state))
                if old != new:
                    old_delta[v], new_delta[v] = old, new
            if not old_delta:
                return

            assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.
            new_ui = u.capture_ui()

            def change_outline_redoer() -> None:
                u.restore_outline(new_delta)

            def change_outline_undoer() -> None:
                u.restore_outline(old_delta)

            u.undoBead.add_helpers(change_outline_redoer, change_outline_undoer)

            def change_outline_ui_redoer() -> None:
                u.restore_ui(new_ui)
                u._redraw(new_p)  # Calls new_p.setDirty()

            def change_outline_ui_undoer() -> None:
                u.restore_ui(old_ui)
                u._redraw(old_p)  # Calls old_p.setDirty()

            u.undoBead.add_finishers(change_outline_ui_redoer, change_outline_ui_undoer)

    # @+node:ekr.20261015041620.2: *6* u.capture_outline
    def capture_outline(self) -> dict:
        u = self
        c = u.c
        result = {}
        pending = [c.hiddenRootNode]
        while pending:
            v = pending.pop()
            if v in result:  # pragma: no cover
                continue
            result[v] = u.capture_node(v), tuple(v.children), tuple(v.parents)
            pending.extend(v.children)
        return result

    # @+node:ekr.20261015041620.3: *6* u.restore_outline
    def restore_outline(self, delta: dict) -> None:
        # Restore every link before touching content or propagating dirty bits.
        u = self
        for v in delta:
            v.setAllAncestorAtFileNodesDirty()
        for v, (_, children, parents) in delta.items():
            v.children = list(children)
            v.parents = list(parents)
        for v, (state, _, _) in delta.items():
            u.restore_node(v, state)

    # @+node:vivainio.202610110001.4: *5* u.change_recent_files
    @contextmanager
    def change_recent_files(self, command_name: str = 'Clear Recent Files') -> Generator[Undoer]:
        """
        Handling doing, undoing and redoing for the 'Clear Recent Files' menu item.
        """
        u = self
        rf = g.app.recentFilesManager
        old_files = rf.recentFiles[:]
        with u:
            u.set_command_name(command_name)
            yield u
            new_files = rf.recentFiles[:]
            if old_files == new_files:
                return

            assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.

            def restore_recent_files(files: list[str]) -> None:
                rf.recentFiles = files[:]
                for frame in g.app.windowList:
                    rf.createRecentFilesMenuItems(frame.c)
                rf.writeRecentFilesFile(u.c)

            def change_recent_files_redoer() -> None:
                restore_recent_files(new_files)

            def change_recent_files_undoer() -> None:
                restore_recent_files(old_files)

            u.undoBead.add_helpers(change_recent_files_redoer, change_recent_files_undoer)

    # @+node:vivainio.202610110003.1: *5* u.move_node
    @contextmanager
    def move_node(self, p: Position, command_name: str) -> Generator[Undoer]:
        """
        Handle doing, undoing, and redoing moving a node.

        Example usage, from Leo's move-outline-to-last-child command:

        with u.move_node(p, 'move-outline-to-last-child'):
            p.setDirty()
            p.moveToNthChildOf(parent, len(parent.v.children) - 1)
            p.setDirty()
            c.p = p
        """
        u = self
        c = u.c
        if u.undoing or u.redoing:  # pragma: no cover
            yield u
            return
        if not c.changed:
            c.setChanged()
        with u:
            u.set_command_name(command_name)
            if u.capture_level > 0:  # pragma: no cover
                yield u
                return
            old_p, old_ui = p.copy(), u.capture_ui()
            yield u
            new_p = p.copy()
            if old_p.v != c.p.v:  # pragma: no cover
                message = f"u.move_node changed p.v: {p.v.h=} {g.callers()=}"
                g.es_print_unique_message(message)

            if old_p == new_p:
                return

            assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.
            new_ui = u.capture_ui()
            u._redraw(new_p)  # PR #5005: calls new_p.setDirty()

            def move(source: Position, target: Position) -> None:
                source.v._cutLink(source.childIndex(), source._parentVnode())
                target.v._addLink(target.childIndex(), target._parentVnode())
                # These call p.v.setAllAncestorAtFileNodesDirty()
                source.setDirty()
                target.setDirty()

            def move_position_redoer() -> None:
                move(old_p, new_p)

            def move_position_undoer() -> None:
                move(new_p, old_p)

            u.undoBead.add_helpers(move_position_redoer, move_position_undoer)

            def restore_ui_redoer() -> None:
                u.restore_ui(new_ui)
                u._redraw(new_p)

            def restore_ui_undoer() -> None:
                u.restore_ui(old_ui)
                u._redraw(old_p)

            u.undoBead.add_finishers(restore_ui_redoer, restore_ui_undoer)

    # @+node:ekr.20261018041400.1: *5* u:common context helpers
    # @+node:vivainio.202610110001.3: *6* u.capture_node
    def capture_node(self, v: VNode) -> tuple:
        """
        Record everything needed by u.restore_node.
        """
        return v.h, v.b, v.isMarked(), deepcopy(v.u)

    # @+node:ekr.20261015041620.4: *6* u.capture_ui
    def capture_ui(self) -> tuple:
        c = self.c
        w = c.frame.body.wrapper
        return c.p.copy(), w.getSelectionRange(), w.getInsertPoint(), w.getYScrollPosition()

    # @+node:ekr.20261015041620.1: *6* u.restore_node
    def restore_node(self, v: VNode, state: tuple) -> None:
        """
        Restore everything related to the given VNode:
        - dirty bits, including calling setAllAncestorAtFileNodesDirty.
        - marked bits.
        - uAs.
        - v.b
        - v.h
        """
        u = self
        c = u.c
        head, body, marked, ua = state
        head_changed = v.h != head
        v.initHeadString(head)
        v.setBodyString(body)
        v.u = deepcopy(ua)
        if marked:
            v.setMarked()
        else:
            v.clearMarked()
        val = v.computeIcon()
        if not hasattr(v, "iconVal") or val != v.iconVal:
            v.iconVal = val
        v.setAllAncestorAtFileNodesDirty()
        v.setDirty()

        # Keep the headline editor from restoring stale text at the next redraw.
        if head_changed:
            for p in c.vnode2allPositions(v):
                c.frame.tree.setHeadline(p, head)

    # @+node:ekr.20261015041620.5: *6* u.restore_ui
    def restore_ui(self, state: tuple) -> None:
        c = self.c
        p, sel, ins, scroll = state
        c.p = p
        c.frame.scanForTabWidth(c.p)
        c.recolor(c.p)
        w = c.frame.body.wrapper
        w.setSelectionRange(*sel, insert=ins)
        w.setYScrollPosition(scroll)

        # Do *not* call w.setAllText here!

    # @+node:ekr.20261015041852.1: *4* u: redrawers & finishers
    # @+node:ekr.20261025152930.1: *5* u._redraw
    def _redraw(self, p: Position) -> None:
        """Redraw now and choose the command's single undo/redo redraw."""
        u = self
        c = u.c
        w = c.frame.body.wrapper

        # Ignore redrawers in inner levels.
        if u.undoBeadLevel > 1:  # pragma: no cover
            return

        p.setDirty()  # Call p.v.setAllAncestorAtFileNodesDirty()
        preserve_body = p == c.p  # PR #5059.
        if preserve_body:
            sel, ins, scroll = w.getSelectionRange(), w.getInsertPoint(), w.getYScrollPosition()
        c.updateSyntaxColorer(p)
        c.recolor()
        c.redraw(p)
        if preserve_body:
            w.setSelectionRange(*sel, insert=ins)
            w.setYScrollPosition(scroll)

    # @+node:ekr.20261011193020.1: *5* u.redraw_after_head_changed
    def redraw_after_head_changed(self) -> None:
        """Refresh headlines now and after undo/redo."""
        u = self
        u._require_bead()
        c = u.c
        # Ignore redrawers in inner levels.
        if u.undoBeadLevel > 1:  # pragma: no cover
            return
        if not c.changed:
            c.setChanged()
        c.p.setDirty()  # p.setDirty() calls p.v.setAllAncestorAtFileNodesDirty()
        c.redraw_after_head_changed()
        assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.
        u.undoBead.add_redraw_after_head_changed()

    # @+node:ekr.20261011190258.1: *5* u.redraw_and_edit
    def redraw_and_edit(self, new_p: Position) -> None:
        """Redraw and edit now and after undo/redo."""
        u = self
        c = u.c
        u._require_bead()
        # Ignore redrawers in inner levels.
        if u.undoBeadLevel > 1:  # pragma: no cover
            return
        if not c.changed:
            c.setChanged()
        c.p.setDirty()  # p.setDirty() calls p.v.setAllAncestorAtFileNodesDirty()
        c.redrawAndEdit(new_p, selectAll=True)
        assert isinstance(u.undoBead, UndoBead), repr(u.undoBead)  # For ty.
        u.undoBead.add_redraw_and_edit(new_p, u.undoBead.old_p)

    # @+node:ekr.20050416092908.1: *3* u: Helpers
    # @+node:ekr.20261005094529.1: *4* u.__enter__ and __exit__
    def __enter__(self) -> Self:
        """Compose nested operations into one bead, published on outermost exit."""
        u = self
        if u.undoBeadLevel == 0:
            u.undoBead = UndoBead(u)
        u.undoBeadLevel += 1
        assert u.undoBead
        return u

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: object,
        traceback: TracebackType | None,
    ) -> None:
        u = self
        b = u.undoBead
        assert b
        u.undoBeadLevel -= 1
        if u.undoBeadLevel:
            return
        u.undoBead = None
        if b.undo_functions and not (u.undoing or u.redoing):
            if not b.command_name:  # pragma: no cover
                raise AssertionError("Missing call to u.set_command_name")
            # Record partial mutations even if the command raised an exception.
            u.pushBead(b)

    # @+node:vivainio.202610110004.1: *4* u._require_bead
    def _require_bead(self) -> UndoBead:
        """Reject helper calls outside a context before any mutation occurs."""
        assert isinstance(self.undoBead, UndoBead), "Undo helper requires 'with c.undoer'"
        return self.undoBead

    # @+node:ekr.20060127052111.1: *4* u.cutStack
    def cutStack(self) -> None:
        """Cut the stack back to u.max_undo_stack_size entries."""
        u = self
        n = u.max_undo_stack_size
        if u.bead >= n > 0:
            # This work regardless of how many items appear after bead n.
            u.beads = u.beads[-n:]
            u.bead = n - 1

    # @+node:EKR.20040526150818: *4* u.getBead
    def getBead(self, n: int) -> UndoBead | None:
        """Set Undoer ivars from the bead at the top of the undo stack."""
        u = self
        return u.beads[n] if 0 <= n < len(u.beads) else None

    peekBead = getBead  # Compatibility

    # @+node:ekr.20060127113243: *4* u.pushBead
    def pushBead(self, bead: UndoBead) -> None:
        u = self
        u.bead += 1
        u.beads[u.bead :] = [bead]
        u.setUndoTypes()

    # @+node:ekr.20031218072017.3613: *4* u.redoMenuName, undoMenuName
    def redoMenuName(self, name: str) -> str:
        if name.startswith("Can't Redo"):
            return name
        return "Redo " + name

    def undoMenuName(self, name: str) -> str:
        if name.startswith("Can't Undo"):
            return name
        return "Undo " + name

    # @+node:ekr.20031218072017.3614: *4* u.setRedoType
    # These routines update both the ivar and the menu label.

    def setRedoType(self, theType: str) -> None:
        u = self
        frame = u.c.frame
        if not isinstance(theType, str):  # pragma: no cover
            g.trace(f"oops: expected string for command, got {theType!r}")
            g.trace(g.callers())
            theType = '<unknown>'
        menu = frame.menu.getMenu("Edit")
        name = u.redoMenuName(theType)
        if name != u.redoMenuLabel:
            # Update menu using old name.
            realLabel = frame.menu.getRealMenuName(name)
            if realLabel == name:
                underline = -1 if g.match(name, 0, "Can't") else 0
            else:  # pragma: no cover
                underline = realLabel.find("&")
            realLabel = realLabel.replace("&", "")
            frame.menu.setMenuLabel(menu, u.realRedoMenuLabel, realLabel, underline=underline)
            u.redoMenuLabel = name
            u.realRedoMenuLabel = realLabel

    # @+node:ekr.20091221145433.6381: *4* u.setUndoType
    def setUndoType(self, theType: str) -> None:
        u = self
        frame = u.c.frame
        if not isinstance(theType, str):  # pragma: no cover
            g.trace(f"oops: expected string for command, got {repr(theType)}")
            g.trace(g.callers())
            theType = '<unknown>'
        menu = frame.menu.getMenu("Edit")
        name = u.undoMenuName(theType)
        if name != u.undoMenuLabel:
            # Update menu using old name.
            realLabel = frame.menu.getRealMenuName(name)
            if realLabel == name:
                underline = -1 if g.match(name, 0, "Can't") else 0
            else:
                # Do *not* change this line!
                underline = realLabel.find("&")  # pragma: no cover
            realLabel = realLabel.replace("&", "")
            frame.menu.setMenuLabel(menu, u.realUndoMenuLabel, realLabel, underline=underline)
            u.undoType = theType
            u.undoMenuLabel = name
            u.realUndoMenuLabel = realLabel

    # @+node:ekr.20031218072017.3616: *4* u.setUndoTypes
    def setUndoTypes(self) -> None:
        u = self
        # Set the undo type and undo menu label.
        if bead := u.getBead(u.bead):
            u.setUndoType(bead.undoType)
        else:
            u.setUndoType("Can't Undo")
        # Set only the redo menu label.
        if bead := u.getBead(u.bead + 1):
            u.setRedoType(bead.undoType)
        else:
            u.setRedoType("Can't Redo")
        u.cutStack()

    # @-others


# @-others
# @@language python
# @@tabwidth -4
# @@pagewidth 70
# @-leo
