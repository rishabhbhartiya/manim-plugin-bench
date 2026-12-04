"""Render a Manim scene from source code in an isolated subprocess.

The render is the ground truth of the benchmark: code that does not render
scores zero, whatever it looks like. Each render runs in its own temporary
directory and process, with a hard timeout, so a hanging or crashing scene
cannot affect the next one.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

SHIMS_DIR = Path(__file__).parent / "shims"

# Base classes that make a class a renderable scene. Plugins ship their own
# Scene subclasses (Slide, VoiceoverScene, SpaceScene, EuclidScene, ...), so
# anything whose base name ends in "Scene" or "Slide" counts.
SCENE_BASE_PATTERN = re.compile(r"(Scene|Slide)$")


@dataclass
class RenderResult:
    status: str  # "ok" | "error" | "timeout" | "no_scene" | "syntax_error"
    scene: str | None = None
    error_type: str | None = None
    error_message: str | None = None
    duration_s: float | None = None  # length of the rendered video
    render_time_s: float = 0.0
    video_path: str | None = None
    stderr_tail: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["ok"] = self.ok
        return d


def find_scene_classes(code: str) -> list[str]:
    """Names of classes in `code` that subclass something ending in Scene/Slide."""
    tree = ast.parse(code)
    names = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for base in node.bases:
            base_name = (
                base.id
                if isinstance(base, ast.Name)
                else base.attr
                if isinstance(base, ast.Attribute)
                else ""
            )
            if SCENE_BASE_PATTERN.search(base_name):
                names.append(node.name)
                break
    return names


_EXC_LINE = re.compile(r"^(?:[\w.]+\.)?([A-Z]\w*(?:Error|Exception|Exit|Interrupt))\s*:?\s*(.*)$")


def parse_error(stderr: str) -> tuple[str | None, str | None]:
    """Pull the final exception type and message out of a traceback.

    Manim prints tracebacks through rich, which draws box characters around
    them, so the box characters are stripped before matching.
    """
    lines = [re.sub(r"^[\s│╭╰─╮╯┃]+|[\s│╭╰─╮╯┃]+$", "", l) for l in stderr.splitlines()]
    lines = [l for l in lines if l]
    for line in reversed(lines):
        m = _EXC_LINE.match(line)
        if m:
            return m.group(1), m.group(2)[:300]
    return None, None


def video_duration(path: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        return round(float(out.stdout.strip()), 3)
    except (ValueError, subprocess.TimeoutExpired):
        return None


def render_code(
    code: str,
    scene: str | None = None,
    timeout: int = 180,
    quality: str = "l",
    keep_dir: Path | None = None,
    python: str = sys.executable,
) -> RenderResult:
    """Render `code` and report what happened.

    scene    -- class to render; defaults to the last scene class in the file
                (models often write helper scenes first, the real one last).
    quality  -- manim quality flag: l (480p15), m, h. The benchmark uses l.
    keep_dir -- copy the rendered video here instead of deleting it.
    """
    try:
        scenes = find_scene_classes(code)
    except SyntaxError as e:
        return RenderResult(status="syntax_error", error_type="SyntaxError",
                            error_message=f"line {e.lineno}: {e.msg}")
    if scene is None:
        if not scenes:
            return RenderResult(status="no_scene", error_type="NoSceneFound",
                                error_message="no class subclassing a Scene or Slide")
        scene = scenes[-1]

    with tempfile.TemporaryDirectory(prefix="mpb_") as tmp:
        tmp = Path(tmp)
        (tmp / "scene.py").write_text(code)
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            [str(SHIMS_DIR / "path")] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else [])
        )
        env.setdefault("MPLBACKEND", "Agg")
        cmd = [
            python, "-m", "manim", "render", f"-q{quality}",
            "--disable_caching", "--media_dir", str(tmp / "media"),
            "--progress_bar", "none", "--verbosity", "WARNING",
            "scene.py", scene,
        ]
        t0 = time.monotonic()
        try:
            proc = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True,
                                  text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return RenderResult(status="timeout", scene=scene, error_type="Timeout",
                                error_message=f"render exceeded {timeout}s",
                                render_time_s=round(time.monotonic() - t0, 2))
        elapsed = round(time.monotonic() - t0, 2)
        stderr = (proc.stderr or "") + (proc.stdout or "")
        videos = sorted((tmp / "media").rglob("*.mp4")) if (tmp / "media").exists() else []
        videos = [v for v in videos if "partial_movie_files" not in v.parts]
        images = sorted((tmp / "media").rglob("*.png")) if (tmp / "media").exists() else []

        if proc.returncode != 0 or not (videos or images):
            etype, emsg = parse_error(stderr)
            if proc.returncode == 0:
                etype, emsg = etype or "NoOutput", emsg or "render finished but wrote no file"
            return RenderResult(status="error", scene=scene, error_type=etype or "UnknownError",
                                error_message=emsg, render_time_s=elapsed,
                                stderr_tail=stderr[-2000:])

        out = videos[-1] if videos else images[-1]
        result = RenderResult(status="ok", scene=scene, render_time_s=elapsed,
                              duration_s=video_duration(out) if videos else 0.0)
        if keep_dir is not None:
            keep_dir.mkdir(parents=True, exist_ok=True)
            dest = keep_dir / out.name
            shutil.copy2(out, dest)
            result.video_path = str(dest)
        return result


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Render one Manim file and print the result as JSON.")
    ap.add_argument("file")
    ap.add_argument("--scene")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--keep", type=Path)
    args = ap.parse_args()
    r = render_code(Path(args.file).read_text(), scene=args.scene,
                    timeout=args.timeout, keep_dir=args.keep)
    print(json.dumps(r.to_dict(), indent=2))
