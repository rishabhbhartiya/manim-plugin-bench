"""Static checks on generated code, plus the per-task verdict.

`uses_plugin` exists because a model can pass a render check by ignoring
the plugin and drawing everything with core Manim. The task asks for the
plugin, so the code must import it and actually use the classes the task
names.
"""

from __future__ import annotations

import ast
import re
from dataclasses import asdict, dataclass, field

FENCE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.S)


def extract_code(completion: str) -> str:
    """Return the Python code from a model completion.

    Takes the longest fenced block if there is one (models often add a short
    usage snippet after the real scene), otherwise the whole text.
    """
    blocks = FENCE.findall(completion)
    if blocks:
        return max(blocks, key=len).strip() + "\n"
    return completion.strip() + "\n"


@dataclass
class StaticReport:
    parses: bool
    imported_modules: list[str] = field(default_factory=list)
    missing_imports: list[str] = field(default_factory=list)
    used_names: list[str] = field(default_factory=list)
    missing_classes: list[str] = field(default_factory=list)
    forbidden_used: list[str] = field(default_factory=list)
    syntax_error: str | None = None

    @property
    def uses_plugin(self) -> bool:
        return self.parses and not self.missing_imports and not self.missing_classes

    def to_dict(self) -> dict:
        d = asdict(self)
        d["uses_plugin"] = self.uses_plugin
        return d


def _root(module: str | None) -> str:
    return (module or "").split(".")[0]


def static_check(
    code: str,
    required_imports: list[str],
    required_classes: list[str],
    forbidden: list[str] | None = None,
) -> StaticReport:
    """Check imports and class usage without running the code.

    required_imports -- top-level module names, e.g. ["manim_dsa"]; any
                        import form counts (import x, import x.y as z,
                        from x.y import A, from x import *).
    required_classes -- names that must be *used* (called, subclassed or
                        referenced), not just imported. Matched against bare
                        names and attribute access, so `MTree(...)`,
                        `md.MTree(...)` and `class S(MTree)` all count.
    forbidden        -- names the solution must not use (e.g. a core Manim
                        class the task wants replaced by the plugin's own).
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return StaticReport(parses=False, missing_imports=list(required_imports),
                            missing_classes=list(required_classes),
                            syntax_error=f"line {e.lineno}: {e.msg}")

    imported: set[str] = set()
    imported_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(_root(alias.name))
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            imported.add(_root(node.module))
            for alias in node.names:
                imported_names.add(alias.name)

    # A name counts as used when it is read somewhere outside the import
    # statements: a call, a base class, an argument, an attribute access.
    used: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            used.add(node.id)
        elif isinstance(node, ast.Attribute):
            used.add(node.attr)

    missing_imports = [m for m in required_imports if m not in imported]
    missing_classes = [c for c in required_classes if c not in used]
    forbidden_used = [f for f in (forbidden or []) if f in used]
    return StaticReport(
        parses=True,
        imported_modules=sorted(imported),
        missing_imports=missing_imports,
        used_names=sorted(n for n in used if n in set(required_classes) | set(forbidden or [])),
        missing_classes=missing_classes,
        forbidden_used=forbidden_used,
    )


def verdict(task: dict, static: StaticReport, render: dict | None, frames: dict | None = None) -> dict:
    """Combine the checks a task asks for into pass/fail.

    pass@1 counts a sample as solved only when every listed check passes.
    The "frames" check (harness/frames.py) needs a non-blank video whose last
    frames are not cut off by the frame edge; tasks that fill the frame on
    purpose (a starfield backdrop, say) set "frame_edge_ok": true.
    """
    checks = task.get("checks", ["renders", "uses_plugin"])
    results: dict[str, bool] = {}
    if "uses_plugin" in checks:
        results["uses_plugin"] = static.uses_plugin and not static.forbidden_used
    if "renders" in checks:
        results["renders"] = bool(render and render.get("ok"))
    if "min_duration" in checks:
        dur = (render or {}).get("duration_s") or 0.0
        results["min_duration"] = dur >= float(task.get("min_duration_s", 1.0))
    if "frames" in checks:
        fr = frames or {}
        ok = bool(fr.get("not_blank"))
        if not task.get("frame_edge_ok"):
            ok = ok and bool(fr.get("in_frame"))
        results["frames"] = ok
    return {"passed": all(results.values()) if results else False, "checks": results}
