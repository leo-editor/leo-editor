# leo/__init__.py

# Must be @edit to bypyass check_leo_sync.py

# The function allows the following code to work::
#
#     import leo
#     leo.run()


def run(*args, **keys) -> None:  # pragma: no cover

    from leo.core import runLeo

    runLeo.run(*args, **keys)
