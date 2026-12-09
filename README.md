Leo https://leo-editor.github.io/leo-editor/ 6.9.1 is now available on [GitHub](https://github.com/leo-editor/leo-editor/releases) and [pypi](https://pypi.org/project/leo/).

Leo is an [outline-oriented text editor](https://leo-editor.github.io/leo-editor/preface.html).

**The highlights of Leo 6.9.1**

Leo 6.9.0 was withdrawn because of a serious bug.
Leo 6.9.1 contains all of the features listed below.

**Links: 6.9.1**

- [6.9.1 Issues](https://github.com/leo-editor/leo-editor/issues?q=is%3Aissue+milestone%3A6.9.1+)
- [6.9.1 Pull Requests](https://github.com/leo-editor/leo-editor/pulls?q=is%3Apr+milestone%3A6.9.1)

**The highlights of Leo 6.9.0**

- Fix a serious security vulnerability.
  All of Leo's users should upgrade to Leo 6.9.0 immediately.
  Many thanks to Dilanka Kaushal Hewage (r3vpwnx), for finding and fixing this vulnerability.

- Remove an long-standing confusion about what backspaces mean in find strings::

  - Non-regex finds treat backspaces as normal characters.
  - Regex finds treat backspaces as escape characters.

- Add the ``promote-to-at-others``, ``promote-section-def`` and ``ty`` commands.

- Improve the ``next-line`` and ``prev-line`` commands.

- Improve the Rust importer.

Codebase changes

- Convert all of Leo's codebase to a new, much simpler undo API.
  This is a **breaking change** for any undoable script or plugin.

- Complete the transition from Python-based checkers (black, pyflakes, pylint)
  to Rust-based checkers (ruff format, ruff lint, ty).
  These changes affected annotations and suppressions throughout Leo's code base.

- Drop support for Python 3.10. Add support for Python 3.15.

- The usual bug fixes.

**Links: 6.9.0**

- [6.9.0 Issues](https://github.com/leo-editor/leo-editor/issues?q=is%3Aissue+milestone%3A6.9.0+)
- [6.9.0 Pull Requests](https://github.com/leo-editor/leo-editor/pulls?q=is%3Apr+milestone%3A6.9.0)

**General links**

- [Install Leo](https://leo-editor.github.io/leo-editor/installing.html)
- [Documentation](https://leo-editor.github.io/leo-editor/leo_toc.html)
- [Tutorials](https://leo-editor.github.io/leo-editor/tutorial.html)
- [Video tutorials](https://leo-editor.github.io/leo-editor/screencasts.html)
- [Forum](https://groups.google.com/group/leo-editor)
- [Leo on GitHub](https://github.com/leo-editor/leo-editor)
- [LeoVue](https://github.com/kaleguy/leovue#leo-vue)
- [What people are saying about Leo](https://leo-editor.github.io/leo-editor/testimonials.html)
- [More links](https://leo-editor.github.io/leo-editor/leoLinks.html)

