# @+leo-ver=5-thin
# @+node:ekr.20261204034108.1: * @file ../__init__.py
# leo/__init__.py

# This file makes the leo directory a package.

# The function allows the following code to work::
#
#     import leo
#     leo.run()


def run(*args, **keys) -> None:  # pragma: no cover
    # import pdb; pdb = pdb.set_trace  # type: ignore[assignment]
    from leo.core import runLeo

    runLeo.run(*args, **keys)


# @-leo
