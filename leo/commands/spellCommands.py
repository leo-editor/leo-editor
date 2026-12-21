# @+leo-ver=5-thin
# @+node:ekr.20150514040239.1: * @file ../commands/spellCommands.py
"""Leo's spell-checking commands."""

# @+<< spellCommands imports & annotations >>
# @+node:ekr.20150514050530.1: ** << spellCommands imports & annotations >>
from __future__ import annotations

import re
from typing import Any, cast, TYPE_CHECKING

# Third-party annotations. Should never fail!
try:
    import enchant
except Exception:
    print('spellCommands.py: can not import enchant')
    enchant = None

from leo.core import leoGlobals as g

if TYPE_CHECKING:  # pragma: no cover
    from leo.core.leoCommands import Commands as Cmdr
    from leo.core.leoGui import LeoKeyEvent
    from leo.core.leoNodes import Position
    from leo.core.leoQt import QtWidgets
    from leo.plugins.qt_frame import QEvent

    SpellDict = Any
    KWargs = Any
# @-<< spellCommands imports & annotations >>


# @+others
# @+node:ekr.20110605121601.18385: ** class LeoQtSpellTab
class LeoQtSpellTab:
    # @+others
    # @+node:ekr.20110605121601.18386: *3* LeoQtSpellTab.__init__
    def __init__(
        self,
        c: Cmdr,
        handler: SpellTabHandler,
        label: QtWidgets.QLabel,
        listBox: QtWidgets.QListWidget,
    ) -> None:
        """Ctor for LeoQtSpellTab class."""
        self.c = c
        self.handler = handler
        self.wordLabel = label
        self.listBox = listBox
        self.fillbox([])

    # @+node:ekr.20110605121601.18389: *3* LeoQtSpellTab:Event handlers
    # @+node:ekr.20110605121601.18390: *4* LeoQtSpellTab.onAddButton
    def onAddButton(self) -> None:
        """Handle a click in the Add button in the Check Spelling dialog."""
        self.handler.add()

    # @+node:ekr.20110605121601.18391: *4* LeoQtSpellTab.onChangeButton & onChangeThenFindButton
    def onChangeButton(self, event: QEvent | None = None) -> None:
        """Handle a click in the Change button in the Spell tab."""
        if self.updateButtons():
            self.handler.change()
        self.updateButtons()

    def onChangeThenFindButton(self, event: QEvent | None = None) -> None:
        """Handle a click in the "Change, Find" button in the Spell tab."""
        if self.updateButtons():
            self.handler.change()
            if self.handler.change():
                self.handler.find()
            self.updateButtons()

    # @+node:ekr.20110605121601.18392: *4* LeoQtSpellTab.onFindButton
    def onFindButton(self) -> None:
        """Handle a click in the Find button in the Spell tab."""
        c = self.c
        self.handler.find()
        self.updateButtons()
        c.invalidateFocus()
        c.bodyWantsFocus()

    # @+node:ekr.20110605121601.18393: *4* LeoQtSpellTab.onHideButton
    def onHideButton(self) -> None:
        """Handle a click in the Hide button in the Spell tab."""
        self.handler.hide()

    # @+node:ekr.20110605121601.18394: *4* LeoQtSpellTab.onIgnoreButton
    def onIgnoreButton(self, event: QEvent | None = None) -> None:
        """Handle a click in the Ignore button in the Check Spelling dialog."""
        self.handler.ignore()

    # @+node:ekr.20110605121601.18395: *4* LeoQtSpellTab.onMap
    def onMap(self, event: QEvent | None = None) -> None:
        """Respond to a Tk <Map> event."""
        self.update(show=False, fill=False)

    # @+node:ekr.20110605121601.18396: *4* LeoQtSpellTab.onSelectListBox
    def onSelectListBox(self, event: QEvent | None = None) -> None:
        """Respond to a click in the selection listBox."""
        c = self.c
        self.updateButtons()
        c.bodyWantsFocus()

    # @+node:ekr.20110605121601.18397: *3* LeoQtSpellTab:Helpers
    # @+node:ekr.20110605121601.18398: *4* LeoQtSpellTab.bringToFront
    def bringToFront(self) -> None:
        self.c.frame.log.selectTab('Spell')

    # @+node:ekr.20110605121601.18399: *4* LeoQtSpellTab.fillbox
    def fillbox(self, alts: list[str], word: str | None = None) -> None:
        """Update the suggestions listBox in the Check Spelling dialog."""
        self.suggestions = alts
        if not word:
            word = ""
        self.wordLabel.setText("Suggestions for: " + word)
        self.listBox.clear()
        if self.suggestions:
            self.listBox.addItems(self.suggestions)
            self.listBox.setCurrentRow(0)

    # @+node:ekr.20110605121601.18400: *4* LeoQtSpellTab.getSuggestion
    def getSuggestion(self) -> str:
        """Return the selected suggestion from the listBox."""
        idx = self.listBox.currentRow()
        value = self.suggestions[idx]
        return value

    # @+node:ekr.20110605121601.18401: *4* LeoQtSpellTab.update
    def update(self, show: bool = True, fill: bool = False) -> None:
        """Update the Spell Check dialog."""
        c = self.c
        if fill:
            self.fillbox([])
        self.updateButtons()
        if show:
            self.bringToFront()
            c.bodyWantsFocus()

    # @+node:ekr.20110605121601.18402: *4* LeoQtSpellTab.updateButtons
    def updateButtons(self) -> bool:
        """Enable or disable buttons in the Check Spelling dialog."""
        c = self.c
        top, w = c.frame.top, c.frame.body.wrapper
        state = bool(self.suggestions and w.hasSelection())
        top.leo_spell_btn_Change.setDisabled(not state)
        top.leo_spell_btn_FindChange.setDisabled(not state)
        return state

    # @-others


# @+node:ekr.20150514063305.499: ** class SpellTabHandler
class SpellTabHandler:
    """A class to create and manage Leo's Spell Check dialog."""

    # @+others
    # @+node:ekr.20150514063305.501: *3* SpellTabHandler.__init__
    def __init__(self, c: Cmdr, label: QtWidgets.QLabel, listBox: QtWidgets.QListWidget) -> None:
        """Ctor for SpellTabHandler class."""
        self.c = c
        self.body = c.frame.body
        self.currentWord: str = ''
        self.outerScrolledFrame = None
        self.seen: set[str] = set()  # Adding a word to seen will ignore it until restart.
        self.tab = LeoQtSpellTab(c, self, label, listBox)

    # @+node:ekr.20150514063305.503: *3* SpellTabHandler.add
    def add(self, event: LeoKeyEvent | None = None) -> None:
        """Add the selected suggestion to the dictionary."""
        c = self.c
        if w := self.currentWord:
            c.spellCommands.add(w)
            self.tab.onFindButton()

    # @+node:ekr.20150514063305.504: *3* SpellTabHandler.change
    def change(self, event: LeoKeyEvent | None = None) -> bool:
        """Make the selected change to the text"""
        c = self.c
        p = c.p
        u = c.undoer
        w = c.frame.body.wrapper
        with u.change_outline('spell.change'):
            if selection := self.tab.getSuggestion():
                i = getattr(self.tab, 'change_i', None)
                j = getattr(self.tab, 'change_j', None)
                if i is not None and j is not None:
                    start, end = i, j
                else:
                    start, end = w.getSelectionRange()
                if start is not None:
                    if start > end:
                        start, end = end, start
                    w.delete(start, end)
                    w.insert(start, selection)
                    w.setSelectionRange(start, start + len(selection))
                    p.v.b = w.getAllText()
                    c.invalidateFocus()
                    c.bodyWantsFocus()
                    return True
            # The focus must never leave the body pane.
            c.invalidateFocus()
            c.bodyWantsFocus()
            return False

    # @+node:ekr.20150514063305.505: *3* SpellTabHandler.find & helper
    # Create a pattern that matches words, including contractions.

    # The following pattern below is only approximate!
    # The find method checks and modifies its results.

    re_word = re.compile(r"(\w+(['`]\w+)?)", flags=re.UNICODE)
    re_part = re.compile(r'[a-zA-z]+')
    re_http = re.compile(r'.*?(http|https)://(.*?)$')

    def find(self, event: LeoKeyEvent | None = None) -> str | None:
        """
        Find the next unknown word.

        Return the word for unit tests.
        """
        c = self.c
        p = c.p
        sc = c.spellCommands
        w = c.frame.body.wrapper
        c.selectPosition(p)
        s = w.getAllText().rstrip()
        ins = w.getInsertPoint()
        last_p = p.copy()
        while True:
            # Note: despite the tests below, finditer is a crucial speed boost.
            for m in self.re_word.finditer(s[ins:]):
                start, word = m.start(0), m.group(0)

                # Strip leading and trailing underscores.
                # sc.process_word throw ValueError otherwise.
                while word and word.startswith(('_', '`')):
                    word = word[1:]
                    start += 1
                if not word:
                    continue
                while word and word.endswith(('_', '`')):
                    word = word[:-1]
                if not word:
                    continue

                # Make sure the spell checker won't throw ValueError.
                if '_' in word:
                    # Only check up to those parts containing word characters.
                    parts = word.split('_')
                    parts = [z for z in parts if z]  # Handle '__'.
                    for i, part in enumerate(parts):
                        if not self.re_part.match(part):
                            word = '_'.join(parts[:i]).replace('__', '_')
                            if not word:
                                continue
                else:
                    parts = [word]
                    if not self.re_part.match(word):
                        continue

                # Ignore the word if numbers precede or follow it.
                # Seems difficult to do this in the regex itself.
                k1 = ins + start - 1
                if k1 >= 0 and s[k1].isdigit():
                    continue

                # Special case: f-strings delimited by single quotes.
                #               Don't bother testing for the obsolete u'xxx' syntax.
                if word.startswith("f'"):
                    word = word[2:]
                    start += 2
                    if not word:
                        continue

                # Don't check short words.
                if len(word) < 3:
                    continue

                # Don't check words following `(http|https)://`.
                i, j = g.getLine(s, ins + start)
                line = s[i:j]
                m = self.re_http.match(line)
                if m and word in m.group(2):
                    continue

                # Special case: \b, \n, and \t delimit words.
                #               It's hard to test for this in the regex.
                alt_word = None
                if word.startswith(('b', 'n', 't')) and k1 >= 0 and s[k1] == '\\':
                    alt_word = word  # Search two ways.
                    word = word[1:]
                    start += 1
                    if not word:
                        continue

                # Last checks.
                k2 = ins + start + len(word)
                if k2 < len(s) and s[k2].isdigit():
                    continue
                if word.startswith('_') or word.endswith('_'):
                    g.trace('Can not happen: underscore in word', repr(word))
                    continue
                if word in self.seen:
                    continue

                # Look up word and alt_word.
                try:
                    # Note: sc.process_word munges the word!
                    alts: list[str] = sc.process_word(word)

                    # Look up the alternate word if the word was not found.
                    if alts and alt_word:
                        if alts2 := sc.process_word(alt_word):
                            # Add the top three *new* suggestions to the top of alts.
                            new_alts = [
                                alts2[i]
                                for i in range(3)
                                if i < len(alts2) and alts2[i] not in alts
                            ]
                            for z in reversed(new_alts):
                                alts.insert(0, z)
                        else:
                            alts = []  # Done.
                except ValueError:
                    # g.printObj(parts, tag=f"Fail: word: {word!r}")
                    continue
                if alts:
                    self.currentWord = word
                    i = ins + start
                    j = i + len(word)
                    self.showMisspelled(p)
                    self.tab.fillbox(alts, word)
                    c.invalidateFocus()
                    c.bodyWantsFocus()
                    w.setSelectionRange(i, j, insert=j)
                    k = g.see_more_lines(s, j, 4)
                    w.see(k)
                    return alts[0]  # For unit tests.
                # Don't add misspellings.
                self.seen.add(word)
            # No more misspellings in p
            if g.unitTesting:
                return None
            p.moveToThreadNext()
            if p:
                ins = 0
                s = p.b
            else:
                g.es("no more misspellings")
                c.selectPosition(last_p)
                self.tab.fillbox([])
                c.invalidateFocus()
                c.bodyWantsFocus()
                return None

    # @+node:ekr.20160415033936.1: *4* SpellTabHandler.showMisspelled
    def showMisspelled(self, p: Position) -> None:
        """Show the position p, contracting the tree as needed."""
        c = self.c
        redraw = not p.isVisible(c)
        # New in Leo 4.4.8: show only the 'sparse' tree when redrawing.
        if c.sparse_spell and not c.p.isAncestorOf(p):
            for p2 in c.p.self_and_parents(copy=False):
                p2.contract()
                redraw = True
        for p2 in p.parents(copy=False):
            if not p2.isExpanded():
                p2.expand()
                redraw = True
        if redraw:
            c.redraw(p)
        else:
            c.selectPosition(p)

    # @+node:ekr.20150514063305.508: *3* SpellTabHandler.hide
    def hide(self, event: LeoKeyEvent | None = None) -> None:
        self.c.frame.log.selectTab('Log')

    # @+node:ekr.20150514063305.509: *3* SpellTabHandler.ignore
    def ignore(self, event: LeoKeyEvent | None = None) -> None:
        """Ignore the incorrect word for the duration of this spell check session."""
        c = self.c
        if w := self.currentWord:
            c.spellCommands.ignore(w)
            self.tab.onFindButton()

    # @-others


# @+node:ekr.20150514063305.481: ** class SpellCommandsClass
class SpellCommandsClass:
    """Commands to support the Spell Tab."""

    # @+others
    # @+node:ekr.20150514063305.482: *3*  spell.__init__
    def __init__(self, c: Cmdr) -> None:
        """Ctor for SpellCommandsClass class."""
        if g.app.initing and not g.unitTesting:
            return
        if enchant is None:
            return

        self.c = c
        self.handler = cast(SpellTabHandler, None)  # Instantiated by dw.createSpellTab
        self.page_width = c.config.getInt("page-width")  # for wrapping
        self.spell_as_you_type = False
        self.suggestion_idx = 0
        self.suggestions: list[str] = []
        self.suggestions_idx: int | None = None
        self.word: str | None = None
        self.wrap_as_you_type = False

        ### Experimental.
        self.init_language()
        self.d = enchant.Dict(self.language)

        # fn = self.find_user_dict()
        # self.d = self.open_dict_file(fn)
        # g.app.spellDict = self.d

        ### From DefaultWraper.__init__

        # self.user_fn = self.find_user_dict()
        # if not g.os_path_exists(self.user_fn):
        #     self.create(self.user_fn)
        # self.main_fn = self.find_main_dict()

    # @+node:ekr.20261220041614.3: *3* spell.add
    def add(self, word: str) -> None:
        """Add a word to the user dictionary."""
        self.d.add(word)

    # @+node:ekr.20261220040947.1: *3* spell.as_you_type_next
    def as_you_type_next(self) -> None:

        if not self.suggestions:
            g.es('no suggestions')
            return
        word = self.suggestions[self.suggestion_idx]
        self.suggestion_idx = (self.suggestion_idx + 1) % len(self.suggestions)
        self.as_you_type_replace(word)

    # @+node:ekr.20261220034836.10: *3* spell.as_you_type_onkey (helper)
    def as_you_type_onkey(self, tag: str, kwargs: KWargs) -> None:
        """as_you_type_onkey - handle a keystroke in the body when
        spell as you type is active

        :Parameters:
        - `tag`: hook tag
        - `kwargs`: hook arguments
        """
        if kwargs['c'] != self.c:
            return
        if kwargs['ch'] not in '\'",.:) \n\t':
            return
        c = self.c
        handler = c.spellCommands.handler
        spell_ok = True
        if self.spell_as_you_type:  # might just be for wrapping
            w = c.frame.body.wrapper
            txt = w.getAllText()
            i = w.getInsertPoint()
            word = txt[:i].rsplit(None, 1)[-1]
            if word := ''.join(i if i.isalpha() else ' ' for i in word).split():
                word = word[-1]
                if suggests := handler.spellController.process_word(word):
                    spell_ok = False
                    g.es(
                        ' '.join(suggests[:5]) + ('...' if len(suggests) > 5 else ''),
                        color='red',
                    )
                elif suggests is not None:
                    spell_ok = False
                    g.es('[no suggestions]')
                self.suggestions = suggests
                self.suggestion_idx = 0
                self.word = word
        if spell_ok and self.wrap_as_you_type and kwargs['ch'] == ' ':
            w = c.frame.body.wrapper
            txt = w.getAllText()
            i = w.getInsertPoint()
            # calculate the current column
            parts = txt.split('\n')
            popped = 0  # chars on previous lines
            while len(parts[0]) + popped < i:
                popped += len(parts.pop(0)) + 1  # +1 for the \n that's gone
            col = i - popped
            if col > self.page_width:
                txt = txt[:i] + '\n' + txt[i:]  # replace space with \n
                w.setAllText(txt)
                c.p.b = txt
                w.setInsertPoint(i + 1)  # must come after c.p.b assignment

    # @+node:ekr.20261220034836.11: *3* spell.as_you_type_replace (helper)
    def as_you_type_replace(self, word: str) -> None:
        """as_you_type_replace - replace the word behind the cursor
        with `word`

        :Parameters:
        - `word`: word to use as replacement
        """
        c = self.c
        w = c.frame.body.wrapper
        txt = w.getAllText()
        j = i = w.getInsertPoint()
        i -= 1
        while i and not txt[i].isalpha():
            i -= 1
        xtra = j - i
        j = i + 1
        while i and txt[i].isalpha():
            i -= 1
        if i or (txt and not txt[0].isalpha()):
            i += 1
        txt = txt[:i] + word + txt[j:]
        w.setAllText(txt)
        c.p.b = txt
        w.setInsertPoint(i + len(word) + xtra - 1)
        c.bodyWantsFocusNow()

    # @+node:ekr.20261220042907.1: *3* spell.as_you_type_toggle
    def as_you_type_toggle(self) -> None:
        if self.spell_as_you_type:
            self.spell_as_you_type = False
            if not self.wrap_as_you_type:
                g.unregisterHandler('bodykey2', self.as_you_type_onkey)
            g.es("Spell as you type disabled")
        else:
            self.spell_as_you_type = True
            if not self.wrap_as_you_type:
                g.registerHandler('bodykey2', self.as_you_type_onkey)
            g.es("Spell as you type enabled")

    # @+node:ekr.20261220043106.1: *3* spell.as_you_type_undo
    def as_you_type_undo(self) -> None:
        if self.word:
            self.as_you_type_replace(self.word)
        else:
            g.es('No previous word')

    # @+node:ekr.20261220043306.1: *3* spell.as_you_type_wrap
    def as_you_type_wrap(self) -> None:
        if self.wrap_as_you_type:
            self.wrap_as_you_type = False
            if not self.spell_as_you_type:
                g.unregisterHandler('bodykey2', self.as_you_type_onkey)
            g.es("Wrap as you type disabled")
        else:
            self.wrap_as_you_type = True
            if not self.spell_as_you_type:
                g.registerHandler('bodykey2', self.as_you_type_onkey)
            g.es("Wrap as you type enabled")

    # @+node:ekr.20150514063305.513: *3* spell.clean_dict
    def clean_dict(self, fn: str) -> None:
        if not g.os_path_exists(fn):
            return
        with open(fn, mode='rb') as f:
            s = f.read()
        # Blanks lines cause troubles.
        s2 = s.replace(b'\r', b'').replace(b'\n\n', b'\n')
        if s2.startswith(b'\n'):
            s2 = s2[1:]
        if s == s2:
            return
        g.es_print('cleaning', fn)
        with open(fn, mode='wb') as f:
            f.write(s2)

    # @+node:ekr.20180207071114.5: *3* spell.create
    def create(self, fn: str) -> None:
        """Create the given file with empty contents."""
        # Make the directories as needed.
        if not fn:
            return
        if theDir := g.os_path_dirname(fn):
            ok = g.makeAllNonExistentDirectories(theDir)
            # #1453: Don't assume the directory exists.
            if not ok:
                g.error(f"did not create directory: {theDir}")
                return
        # Create the file.
        try:
            f = open(fn, mode='wb')
            f.close()
            g.note(f"created: {fn}")
        except OSError:
            g.error(f"can not create: {fn}")
        except Exception:
            g.error(f"unexpected error creating: {fn}")
            g.es_exception()

    # @+node:ekr.20180207073536.1: *3* spell.create_dict_from_file
    def create_dict_from_file(self, fn: str, language: str) -> SpellDict:
        try:
            return enchant.DictWithPWL(language, fn)
        except Exception:
            return {}

    # @+node:ekr.20180207074613.1: *3* spell.default_dict
    def default_dict(self, language: str) -> Any:
        try:
            return enchant.Dict(language)
        except Exception:
            return {}

    # @+node:ekr.20261220052115.4: *3* spell.find_main_dict
    def find_main_dict(self) -> str | None:
        """Return the full path to the global dictionary."""
        c = self.c
        fn = c.config.getString('main-spelling-dictionary')
        if fn and g.os_path_exists(fn):
            return fn
        # Default to ~/.leo/main_spelling_dict.txt
        fn = g.finalize_join(g.app.homeDir, '.leo', 'main_spelling_dict.txt')
        return fn if g.os_path_exists(fn) else None

    # @+node:ekr.20261220041614.4: *3* spell.find_user_dict
    def find_user_dict(self) -> str:
        """Return the full path to the local dictionary."""
        c = self.c
        join = g.finalize_join
        table = (
            # Settings first.
            c.config.getString('enchant-local-dictionary'),
            # #108: then the .leo directory.
            join(g.app.homeDir, '.leo', 'spellpyx.txt'),
            # The plugins directory as a last resort.
            join(g.app.loadDir, "..", "plugins", 'spellpyx.txt'),
        )
        for path in table:
            if g.os_path_exists(path):
                return path
        g.es_print('Creating ~/.leo/spellpyx.txt')
        # #1453: Return the default path.
        return join(g.app.homeDir, '.leo', 'spellpyx.txt')

    # @+node:ekr.20150514063305.515: *3* spell.ignore
    def ignore(self, word: str) -> None:
        self.d.add_to_session(word)

    # @+node:ekr.20261220041614.5: *3* spell.init_language
    def init_language(self) -> None:
        """Init self.language."""
        c = self.c
        language_s = c.config.getString('enchant-language') or ''
        language = g.toUnicode(language_s) or 'en_US'
        try:
            enchant.dict_exists(language)
        except AttributeError:
            # Likely an install error.
            # open_dict_file gives the error.
            pass
        except Exception:
            if language == 'en_US':
                g.es_exception()  # Valid language.
            else:
                g.warning('Invalid language code for Enchant', repr(language))
                g.es_print('Using "en_US" instead')
                g.es_print('Use @string enchant_language to specify your language')
            language = 'en_US'
        self.language = language

    # @+node:ekr.20261220041614.6: *3* spell.open_dict_file
    def open_dict_file(self, fn: str) -> SpellDict:  # A pyenchant dict or a DefaultDict.
        """Open or create the dict with the given fn."""
        language = self.language
        if not fn or not language:
            return {}
        if g.app.spellDict:
            return g.app.spellDict
        if not g.os_path_exists(fn):
            # Fix bug 1175013: leo/plugins/spellpyx.txt is
            # both source controlled and customized.
            self.create(fn)
        if g.os_path_exists(fn):
            # Merge the local and global dictionaries.
            try:
                self.clean_dict(fn)
                d = enchant.DictWithPWL(language, fn)
            except Exception:
                try:
                    d = enchant.Dict(language)
                except Exception:
                    d = {}
        else:
            # A fallback. Unlikely to happen.
            try:
                d = enchant.Dict(language)
            except Exception:
                d = {}
        if not d:
            g.es_print('Error opening dictionary')
            g.es_print('pip install pyenchant, NOT enchant')
        return d

    # @+node:ekr.20261220041746.1: *3* spell.open_spell_tab
    def open_spell_tab(self) -> None:
        """Open the Spell Checker tab in the log pane."""
        if g.unitTesting:
            return
        c = self.c
        log = c.frame.log
        log.selectTab('Spell')

        self.suggestions = []
        self.suggestions_idx = None
        self.word = None
        self.spell_as_you_type = False
        self.wrap_as_you_type = False

    # @+node:ekr.20150514063305.517: *3* spell.process_word
    def process_word(self, word: str) -> list[str]:
        """
        Check the word. Return None if the word is properly spelled.
        Otherwise, return a list of alternatives.
        """
        d = self.d
        if not d:
            return []
        if d.check(word):
            return []
        # Speed doesn't matter here. The more we find, the more convenient.
        # Remove all digits.
        word = ''.join([i for i in word if not i.isdigit()])
        if d.check(word) or d.check(word.lower()):
            return []
        if word.find('_') > -1:
            # Snake case.
            words = word.split('_')
            for word2 in words:
                if not d.check(word2) and not d.check(word2.lower()):
                    return d.suggest(word)
            return []
        if words := g.unCamel(word):
            for word2 in words:
                if not d.check(word2) and not d.check(word2.lower()):
                    return d.suggest(word)
            return []
        return d.suggest(word)

    # @+node:ekr.20261220052115.6: *3* spell.read_words
    def read_words(self, kind: str, fn: str) -> set[str]:
        """Return all the words from the dictionary file."""
        words = set()
        try:
            with open(fn, 'rb') as f:
                s = g.toUnicode(f.read())
                # #1688: Do this in place.
                for line in g.splitLines(s):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        words.add(line)
        except Exception:
            g.es_print(f"can not open {kind} dictionary: {fn}")
        return words

    # @+node:ekr.20261220052115.7: *3* spell.save_dict
    def save_dict(self, kind: str, fn: str, trace: bool = False) -> None:
        """
        Save the dictionary whose name is given, alphabetizing the file.
        Write added words to the file if kind is 'user'.
        """
        if not fn:
            return
        words = self.read_words(kind, fn)
        if not words:
            return
        words = set(words)
        if kind == 'user':
            for word in self.d.added_words:
                words.add(word)
        aList = sorted(words, key=lambda s: s.lower())
        f = open(fn, mode='wb')
        s = '\n'.join(aList) + '\n'
        f.write(g.toEncodedString(s))
        f.close()

    # @+node:ekr.20261220052115.8: *3* spell.save_main/user_dict
    def save_main_dict(self, trace: bool = False) -> None:
        if self.main_fn:
            self.save_dict('main', self.main_fn, trace=trace)

    def save_user_dict(self, trace: bool = False) -> None:
        if self.user_fn:
            self.save_dict('user', self.user_fn, trace=trace)

    # @+node:ekr.20180209142310.1: *3* spell.show_info
    def show_info(self) -> None:
        g.es_print('pyenchant spell checker')
        g.es_print(f"user dictionary:   {self.find_user_dict()}")
        try:
            aList = enchant.list_dicts()
            aList2 = [a for a, b in aList]
            g.es_print(f"main dictionaries: {', '.join(aList2)}")
        except Exception:
            g.es_exception()

    # @-others


# @+node:ekr.20180211104019.1: ** 'clean-main-spell-dict'
@g.command('clean-main-spell-dict')
@g.command('clean-user-spell-dict')
def clean_main_spell_dict(event: LeoKeyEvent | None = None) -> None:
    """Clean the pyenchant spelling dictionary."""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.save_main_dict()


# @+node:ekr.20261220034836.4: ** 'show-spell-info'
@g.command('show-spell-info')
def show_spell_info(event: LeoKeyEvent | None = None) -> None:
    """Show the location of the main and user spelling dictionaries"""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.show_info()


# @+node:ekr.20261220034836.5: ** 'spell-as-you-type-next'
@g.command('spell-as-you-type-next')
def as_you_type_next(event: LeoKeyEvent | None = None) -> None:
    """as_you_type_next - cycle word behind cursor to next suggestion."""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.as_you_type_next()

    # if not self.suggestions:
    #     g.es('[no suggestions]')
    #     return
    # word = self.suggestions[self.suggestion_idx]
    # self.suggestion_idx = (self.suggestion_idx + 1) % len(self.suggestions)
    # self.as_you_type_replace(word)


# @+node:ekr.20261220034836.6: ** 'spell-as-you-type-toggle'
@g.command('spell-as-you-type-toggle')
def as_you_type_toggle(event: LeoKeyEvent | None = None) -> None:
    """as_you_type_toggle - toggle spell as you type."""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.as_you_type_toggle()


# @+node:ekr.20261220034836.7: ** 'spell-as-you-type-undo'
@g.command('spell-as-you-type-undo')
def as_you_type_undo(event: LeoKeyEvent | None = None) -> None:
    """as_you_type_undo - replace word behind cursor with word
    user typed before it started cycling suggestions.
    """
    c = event.get('c') if event else None
    if c:
        c.spellCommands.as_you_type_undo()


# @+node:ekr.20261220034836.8: ** 'spell-as-you-type-wrap'
@g.command('spell-as-you-type-wrap')
def as_you_type_wrap(event: LeoKeyEvent | None = None) -> None:
    """as_you_type_wrap - toggle wrap as you type."""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.as_you_type_wrap()


# @+node:ekr.20261220034836.9: ** 'spell-tab-open'
@g.command('spell-tab-open')
def openSpellTab(event: LeoKeyEvent | None = None) -> None:
    """Open the Spell Checker tab in the log pane."""
    c = event.get('c') if event else None
    if c:
        c.spellCommands.open_spell_tab()


# @-others
# @@language python
# @@tabwidth -4
# @-leo
