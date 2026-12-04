"""Unit tests for the static checks (no rendering, run in seconds)."""
from harness.checks import extract_code, static_check, verdict
from harness.render import find_scene_classes, parse_error

TASK = {"required_imports": ["manim_dsa"], "required_classes": ["MArray"],
        "checks": ["renders", "uses_plugin"]}


def check(code, **kw):
    return static_check(code, kw.get("imports", ["manim_dsa"]), kw.get("classes", ["MArray"]),
                        kw.get("forbidden"))


def test_direct_import_and_call():
    assert check("from manim_dsa import MArray\nx = MArray([1])").uses_plugin


def test_star_import():
    assert check("from manim_dsa import *\nx = MArray([1])").uses_plugin


def test_module_alias_attribute():
    assert check("import manim_dsa as md\nx = md.MArray([1])").uses_plugin


def test_submodule_import():
    assert check("from manim_dsa.m_collection.m_array import MArray\nMArray()").uses_plugin


def test_subclass_counts_as_use():
    assert check("from manim_dsa import MArray\nclass A(MArray): pass").uses_plugin


def test_import_without_use_fails():
    r = check("from manim_dsa import MArray\nx = 1")
    assert not r.uses_plugin and r.missing_classes == ["MArray"]


def test_core_manim_only_fails():
    r = check("from manim import *\nclass S(Scene):\n    def construct(self): self.add(Square())")
    assert not r.uses_plugin and r.missing_imports == ["manim_dsa"]


def test_forbidden_name_flagged():
    r = check("from manim_dsa import MArray\nfrom manim import Square\nMArray(); Square()",
              forbidden=["Square"])
    assert r.forbidden_used == ["Square"]
    assert not verdict(TASK, r, {"ok": True})["passed"]


def test_syntax_error():
    r = check("def broken(:\n")
    assert not r.parses and r.syntax_error


def test_extract_code_prefers_longest_block():
    text = "Here:\n```python\nfrom manim import *\nclass A(Scene):\n    pass\n```\nRun:\n```\nmanim -pql a.py A\n```"
    assert extract_code(text).startswith("from manim import *")


def test_extract_code_without_fence():
    assert extract_code("x = 1") == "x = 1\n"


def test_scene_detection_includes_plugin_bases():
    code = ("class A(Scene): pass\nclass B(VoiceoverScene): pass\nclass C(Slide): pass\n"
            "class D(SpaceScene): pass\nclass E(VGroup): pass\nclass F(m.ThreeDScene): pass")
    assert find_scene_classes(code) == ["A", "B", "C", "D", "F"]


def test_parse_error_from_rich_traceback():
    stderr = "│ foo │\n╰──────╯\nAttributeError: type object 'X' has no attribute 'y'\nManim v0.22.1\n"
    assert parse_error(stderr) == ("AttributeError", "type object 'X' has no attribute 'y'")


def test_verdict_requires_render():
    r = check("from manim_dsa import MArray\nMArray()")
    assert not verdict(TASK, r, {"ok": False})["passed"]
    assert verdict(TASK, r, {"ok": True})["passed"]


def test_min_duration():
    task = dict(TASK, checks=["renders", "min_duration"], min_duration_s=2)
    r = check("from manim_dsa import MArray\nMArray()")
    assert not verdict(task, r, {"ok": True, "duration_s": 1.5})["passed"]
    assert verdict(task, r, {"ok": True, "duration_s": 2.5})["passed"]
