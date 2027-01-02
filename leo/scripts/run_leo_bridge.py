# @+leo-ver=5-thin
# @+node:ekr.20261229135920.1: * @file ../scripts/run_leo_bridge.py
# @@language python

from leo.core import leoBridge

ekr_path = r'C:\Users\Dev\ekr.leo'

bridge = leoBridge.controller(gui='nullGui', verbose=True)
# print(f"{bridge=}")
if bridge.isOpen():
    g = bridge.globals()
    # print(f"{g=}")
    c = bridge.openLeoFile(ekr_path)
fn = f"{c.fileName()}" or f"New file: {ekr_path}"
print(f"Loaded {fn}!")
# @-leo
