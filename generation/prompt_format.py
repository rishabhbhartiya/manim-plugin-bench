"""The exact prompt text used for baselines, shared by training-data and evaluation code.

Must stay identical to HEADER / build_prompt in scripts/kaggle_generate.py (open-book mode);
tests/test_prompt_format.py checks that. A fine-tuned model has to be trained on, and tested with,
the same prompt the baselines saw, otherwise the comparison is not fair.
"""

HEADER = (
    "You write Manim Community Edition v0.22 scenes.\n"
    "Return ONE complete, runnable Python file in a single ```python code block, nothing else.\n"
    "Start with `from manim import *` and import the plugin the task names. Define exactly one Scene "
    "(or ThreeDScene) subclass that directly inherits from Scene/ThreeDScene, and do not read files "
    "or the network.\n\n"
)


def build_prompt(plugin: str, plugin_version: str, task_prompt: str, api_docs: str) -> str:
    base = f"{HEADER}Plugin: {plugin} (version {plugin_version})\n\n"
    base += ("API reference of the plugin (use these exact class names and import paths; "
             "do not invent others):\n```\n" + api_docs + "\n```\n\n")
    return base + f"Task: {task_prompt}\n"
