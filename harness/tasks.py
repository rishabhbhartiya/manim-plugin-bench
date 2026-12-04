"""Load and validate benchmark task files (tasks/<plugin>/<NNN>.json)."""

from __future__ import annotations

import json
from pathlib import Path

DIFFICULTIES = {"easy", "medium", "hard"}
KNOWN_CHECKS = {"renders", "uses_plugin", "min_duration", "frames"}
REQUIRED = {
    "id": str,
    "plugin": str,
    "plugin_version": str,
    "difficulty": str,
    "prompt": str,
    "required_imports": list,
    "required_classes": list,
    "reference_solution": str,
    "checks": list,
}
OPTIONAL = {
    "forbidden": list,
    "min_duration_s": (int, float),
    "tags": list,
    "scene": str,
    "notes": str,
    "frame_edge_ok": bool,
}


def validate_task(task: dict, path: Path | None = None) -> list[str]:
    """Return a list of problems; empty means the task is well-formed."""
    where = f"{path}: " if path else ""
    problems = []
    for key, typ in REQUIRED.items():
        if key not in task:
            problems.append(f"{where}missing '{key}'")
        elif not isinstance(task[key], typ):
            problems.append(f"{where}'{key}' should be {typ.__name__}")
    for key, typ in OPTIONAL.items():
        if key in task and not isinstance(task[key], typ):
            problems.append(f"{where}'{key}' has the wrong type")
    unknown = set(task) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        problems.append(f"{where}unknown keys {sorted(unknown)}")
    if problems:
        return problems
    if task["difficulty"] not in DIFFICULTIES:
        problems.append(f"{where}difficulty must be one of {sorted(DIFFICULTIES)}")
    bad_checks = set(task["checks"]) - KNOWN_CHECKS
    if bad_checks:
        problems.append(f"{where}unknown checks {sorted(bad_checks)}")
    if "min_duration" in task["checks"] and "min_duration_s" not in task:
        problems.append(f"{where}'min_duration' check needs 'min_duration_s'")
    if not task["id"].startswith(task["plugin"] + "/"):
        problems.append(f"{where}id should start with '{task['plugin']}/'")
    if path is not None and path.stem != task["id"].split("/")[-1]:
        problems.append(f"{where}file name should match the id ({task['id']})")
    if len(task["prompt"].split()) < 8:
        problems.append(f"{where}prompt is too short to be unambiguous")
    return problems


def load_tasks(tasks_dir: Path, plugins: list[str] | None = None) -> list[dict]:
    tasks = []
    for path in sorted(Path(tasks_dir).glob("*/*.json")):
        task = json.loads(path.read_text())
        task["_path"] = str(path)
        if plugins and task.get("plugin") not in plugins:
            continue
        tasks.append(task)
    return tasks
