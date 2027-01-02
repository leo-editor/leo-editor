# @+leo-ver=5-thin
# @+node:ekr.20180212072657.2: * @file leoCompare.py
"""Leo's base compare class."""

# @+<< leoCompare imports & annotations >>
# @+node:ekr.20220901161941.1: ** << leoCompare imports & annotations >>
from __future__ import annotations
from collections.abc import Iterator
import difflib
from typing import Any, TYPE_CHECKING
from leo.core import leoGlobals as g

if TYPE_CHECKING:  # pragma: no cover
    from leo.core.leoCommands import Commands as Cmdr
    from leo.core.leoGui import LeoKeyEvent
    from leo.core.leoNodes import Position

# @-<< leoCompare imports & annotations >>


# @+others
# @+node:ekr.20180211170333.1: ** class CompareLeoOutlines
class CompareLeoOutlines:
    """
    A class to do outline-oriented diffs of two or more .leo files.
    Similar to GitDiffController, adapted for use by scripts.
    """

    def __init__(self, c: Cmdr) -> None:
        """Ctor for the LeoOutlineCompare class."""
        self.c = c
        self.file_node: Position
        self.root: Position
        self.path1: str
        self.path2: str

    # @+others
    # @+node:ekr.20180211170333.2: *3* CompareLeoOutlines.diff_list_of_files (entry)
    def diff_list_of_files(self, aList: list[str], visible: bool = True) -> None:
        """
        The main entry point for scripts.
        """
        c = self.c
        u = c.undoer
        if len(aList) < 2:
            g.trace('Not enough files in', repr(aList))
            return
        c.selectPosition(c.lastTopLevel())
        with u.change_outline('diff-files'):
            self.root = self.create_root(aList)
            self.visible = visible
            while len(aList) > 1:
                path1 = aList[0]
                aList = aList[1:]
                for path2 in aList:
                    self.diff_two_files(path1, path2)  # adds to self.root
            self.finish()

    # @+node:ekr.20180211170333.3: *3* CompareLeoOutlines.diff_two_files
    def diff_two_files(self, fn1: str, fn2: str) -> None:
        """Create an outline describing the git diffs for fn."""
        self.path1, self.path2 = fn1, fn2
        s1 = self.get_file(fn1)
        s2 = self.get_file(fn2)
        lines1 = g.splitLines(s1)
        lines2 = g.splitLines(s2)
        diff_list = list(difflib.unified_diff(lines1, lines2, fn1, fn2))
        diff_list.insert(0, '@language patch\n')
        self.file_node = self.create_file_node(diff_list, fn1, fn2)
        # These will be left open
        c1 = self.open_outline(fn1)
        c2 = self.open_outline(fn2)
        if c1 and c2:
            self.make_diff_outlines(c1, c2)
            self.file_node.b = f"{self.file_node.b.rstrip()}\n@language {c2.target_language}\n"

    # @+node:ekr.20180211170333.4: *3* CompareLeoOutlines.Utils
    # @+node:ekr.20180211170333.5: *4* CompareLeoOutlines.compute_dicts
    def compute_dicts(self, c1: Cmdr, c2: Cmdr) -> tuple[dict, dict, dict]:
        """Compute inserted, deleted, changed dictionaries."""
        d1 = {v.fileIndex: v for v in c1.all_unique_nodes()}
        d2 = {v.fileIndex: v for v in c2.all_unique_nodes()}
        added = {key: d2.get(key) for key in d2 if not d1.get(key)}
        deleted = {key: d1.get(key) for key in d1 if not d2.get(key)}
        changed = {}
        for key in d1:
            if key in d2:
                v1 = d1.get(key)
                v2 = d2.get(key)
                assert v1 and v2
                assert v1.context != v2.context
                if v1.h != v2.h or v1.b != v2.b:
                    changed[key] = (v1, v2)
        return added, deleted, changed

    # @+node:ekr.20180211170333.6: *4* CompareLeoOutlines.create_compare_node
    def create_compare_node(self, c1: Cmdr, c2: Cmdr, d: dict[str, Any], kind: str) -> None:
        """Create nodes describing the changes."""
        if not d:
            return
        parent = self.file_node.insertAsLastChild()
        parent.setHeadString(kind)
        for key in d:
            if kind.lower() == 'changed':
                v1, v2 = d.get(key)  # type:ignore
                # Organizer node: contains diff
                organizer = parent.insertAsLastChild()
                organizer.h = v2.h
                body = list(
                    difflib.unified_diff(
                        g.splitLines(v1.b),
                        g.splitLines(v2.b),
                        self.path1,
                        self.path2,
                    )
                )
                if ''.join(body).strip():
                    body.insert(0, '@language patch\n')
                    body.append(f"@language {c2.target_language}\n")
                else:
                    body = ['Only headline has changed']
                organizer.b = ''.join(body)
                # Node 1:
                p1 = organizer.insertAsLastChild()
                p1.h = '1:' + v1.h
                p1.b = v1.b
                # Node 2:
                assert v1.fileIndex == v2.fileIndex
                p2 = organizer.insertAsLastChild()
                p2.h = '2:' + v2.h
                p2.b = v2.b
            else:
                v = d.get(key)
                assert v
                p = parent.insertAsLastChild()
                p.h = v.h
                p.b = v.b

    # @+node:ekr.20180211170333.7: *4* CompareLeoOutlines.create_file_node
    def create_file_node(self, diff_list: list, fn1: str, fn2: str) -> Position:
        """Create an organizer node for the file."""
        p = self.root.insertAsLastChild()
        p.h = f"{g.shortFileName(fn1).strip()}, {g.shortFileName(fn2).strip()}"
        p.b = ''.join(diff_list)
        return p

    # @+node:ekr.20180211170333.8: *4* CompareLeoOutlines.create_root
    def create_root(self, aList: list[str]) -> Position:
        """Create the top-level organizer node describing all the diffs."""
        c = self.c
        p = c.lastTopLevel().insertAfter()
        p.h = 'diff-leo-files'
        p.b = '\n'.join(aList) + '\n'
        return p

    # @+node:ekr.20180211170333.10: *4* CompareLeoOutlines.finish
    def finish(self) -> None:
        """Finish execution of this command."""
        c = self.c
        if hasattr(g.app.gui, 'frameFactory'):
            tff = g.app.gui.frameFactory
            tff.setTabForCommander(c)
        c.selectPosition(self.root)
        self.root.expand()
        c.bodyWantsFocus()
        c.redraw()

    # @+node:ekr.20180211170333.11: *4* CompareLeoOutlines.get_file
    def get_file(self, path: str) -> str:
        """Return the contents of the file whose path is given."""
        with open(path, 'rb') as f:
            s = f.read()
        return g.toUnicode(s).replace('\r', '')

    # @+node:ekr.20180211170333.13: *4* CompareLeoOutlines.make_diff_outlines
    def make_diff_outlines(self, c1: Cmdr, c2: Cmdr) -> None:
        """Create an outline-oriented diff from the outlines c1 and c2."""
        added, deleted, changed = self.compute_dicts(c1, c2)
        table = (
            (added,   'Added'),
            (deleted, 'Deleted'),
            (changed, 'Changed'),
        )  # fmt: skip
        for d, kind in table:
            self.create_compare_node(c1, c2, d, kind)

    # @+node:ekr.20180211170333.14: *4* CompareLeoOutlines.open_outline
    def open_outline(self, fn: str) -> Cmdr:
        """
        Find the commander for fn, creating a new outline tab if necessary.

        Using open commanders works because we always read entire .leo files.
        """
        for frame in g.app.windowList:
            if frame.c.fileName() == fn:
                return frame.c
        gui = None if self.visible else g.app.nullGui
        return g.openWithFileName(fn, gui=gui)

    # @-others


# @+node:ekr.20180214041049.1: ** Top-level commands and helpers
# @+node:ekr.20180213104556.1: *3* @g.command(diff-and-open-leo-files)
@g.command('diff-and-open-leo-files')
def diff_and_open_leo_files(event: LeoKeyEvent | None = None) -> None:
    """
    Open a dialog prompting for two or more .leo files.

    Opens all the files and creates a top-level node in c's outline showing
    the diffs of those files, two at a time.
    """
    diff_leo_files_helper(
        event,
        title="Diff And Open Leo Files",
        visible=True,
    )


# @+node:ekr.20180213040339.1: *3* @g.command(diff-leo-files)
@g.command('diff-leo-files')
def diff_leo_files(event: LeoKeyEvent | None = None) -> None:
    """
    Open a dialog prompting for two or more .leo files.

    Creates a top-level node showing the diffs of those files, two at a time.
    """
    diff_leo_files_helper(
        event,
        title="Diff Leo Files",
        visible=False,
    )


# @+node:ekr.20160331191740.1: *3* @g.command(diff-marked-nodes)
@g.command('diff-marked-nodes')
def diffMarkedNodes(event: LeoKeyEvent | None = None) -> None:
    """
    When two or more nodes are marked, this command creates a
    "diff marked node" as the last top-level node. The body of
    this node contains "diff n" nodes, one for each pair of compared
    nodes.

    Each diff n contains the diffs between the two diffed nodes, that is,
    difflib.Differ().compare(p1.b, p2.b).

    The children of the diff n are clones of the two compared nodes.
    """
    from leo.core.leoCommands import Commands

    c = event and event.get('c')
    if not c:
        return
    assert isinstance(c, Commands), repr(c)
    u = c.undoer
    aList = [z for z in c.all_unique_positions() if z.isMarked()]
    if len(aList) < 2:
        g.es_print('Please mark at least 2 nodes')
        return

    def _diff(p1: Position, p2: Position) -> Iterator[str]:
        return difflib.Differ().compare(
            g.splitLines(p1.b.rstrip() + '\n'),
            g.splitLines(p2.b.rstrip() + '\n')
        )  # fmt: skip

    c.selectPosition(c.lastTopLevel())
    with u.change_outline('diff-marked-nodes'):
        root = c.lastTopLevel().insertAfter()
        root.h = 'diff marked nodes'
        root.b = '\n'.join([z.h for z in aList]) + '\n'
        n = 0
        while len(aList) > 1:
            n += 1
            p1, p2 = aList[0], aList[1]
            aList = aList[1:]
            lines = _diff(p1, p2)
            p = root.insertAsLastChild()
            p.h = f"diff {n}"
            p.b = f"1: {p1.h}\n2: {p2.h}\n{''.join(list(lines))}"
            for p3 in (p1, p2):
                clone = p3.clone()
                clone.moveToLastChildOf(p)
        root.expand()
        c.p = root


# @+node:ekr.20180213104627.1: *3* diff_leo_files_helper
def diff_leo_files_helper(event: LeoKeyEvent | None, title: str, visible: bool) -> None:
    """Prompt for a list of Leo files to open."""
    if not event:
        return
    c = event.get('c')
    if not c:
        return
    filetypes = [
        ("Leo files", "*.leo *.leojs *.db"),
        ("All files", "*"),
    ]
    paths = g.app.gui.runOpenFilesDialog(c, title=title, filetypes=filetypes)
    if not paths:
        return
    if len(paths) == 1:
        # Prompt for another file.
        paths2 = g.app.gui.runOpenFileDialog(
            c,  # 2025/12/01
            title=title,
            filetypes=filetypes,
        )
        if not paths2:
            return
        paths.extend(paths2)
    c.bringToFront()
    assert len(paths) > 1
    CompareLeoOutlines(c).diff_list_of_files(paths, visible=visible)


# @-others
# @@language python
# @@tabwidth -4
# @@pagewidth 70
# @-leo
