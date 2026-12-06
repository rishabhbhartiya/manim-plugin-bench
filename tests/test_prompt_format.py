"""generation/prompt_format.py must produce exactly what scripts/kaggle_generate.py sends."""
import ast
from pathlib import Path

from generation.prompt_format import HEADER, build_prompt

ROOT = Path(__file__).resolve().parents[1]


def _kaggle_namespace():
    src = (ROOT / "scripts" / "kaggle_generate.py").read_text()
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("HEADER", "MODE", "_API") for t in n.targets))
            or (isinstance(n, ast.FunctionDef) and n.name == "build_prompt")]
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "kaggle_generate", "exec"), ns)
    return ns


def test_same_as_kaggle_generate():
    ns = _kaggle_namespace()
    assert ns["HEADER"] == HEADER
    ns["MODE"] = "open"
    ns["_API"]["x/1"] = "DOCS HERE"
    row = {"id": "x/1", "plugin": "manim-foo", "plugin_version": "1.2.3", "prompt": "Draw a thing."}
    assert ns["build_prompt"](row) == build_prompt("manim-foo", "1.2.3", "Draw a thing.", "DOCS HERE")
