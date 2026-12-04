"""Minimal tkinter stand-in for headless render machines.

manim-pymunk 1.2.0 has a stray `from tkinter.messagebox import NO` in
manim_pymunk/constraints/VPivotJoint.py. Manim loads every installed plugin
when it is imported, so on a machine without tkinter that one line breaks
`import manim` for all plugins. This shim is put on PYTHONPATH by the
harness only; it is used only if the real tkinter is missing.
"""
