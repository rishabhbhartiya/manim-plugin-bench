"""Build a compact API cheat sheet per plugin from the INSTALLED package (open-book prompts).

    python scripts/make_api_docs.py --out api_docs

Writes api_docs/<plugin>.md: for every public class defined in the plugin's modules, its import
path, signature, first docstring line and public method signatures. Capped per plugin so the
prompt stays small. Run in the environment where the plugins are installed (the venv).
"""
import argparse
import importlib
import inspect
import json
import pkgutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_CHARS = 9000          # per plugin
MAX_METHODS = 14          # per class, chosen by overlap with the task prompt


QUIRKS = json.loads((ROOT / "api_docs" / "quirks.json").read_text()) if (ROOT / "api_docs" / "quirks.json").exists() else {}


ERRATA = json.loads((ROOT / "api_docs" / "errata.json").read_text()) if (ROOT / "api_docs" / "errata.json").exists() else {}


def plugin_modules():
    mods = defaultdict(set)
    for f in (ROOT / "tasks").glob("*/*.json"):
        t = json.loads(f.read_text())
        for m in t["required_imports"]:
            mods[t["plugin"]].add(m.split(".")[0])
    return mods


def first_line(obj):
    d = inspect.getdoc(obj) or ""
    return d.strip().splitlines()[0][:110] if d.strip() else ""


def sig(obj):
    try:
        s = str(inspect.signature(obj))
    except (TypeError, ValueError):
        return "(...)"
    return s if len(s) < 160 else s[:157] + "...)"


def walk(top):
    try:
        pkg = importlib.import_module(top)
    except Exception as e:
        print(f"  cannot import {top}: {e}", file=sys.stderr)
        return
    yield pkg
    if hasattr(pkg, "__path__"):
        for info in pkgutil.walk_packages(pkg.__path__, top + "."):
            if any(p.startswith("_") for p in info.name.split(".")[1:]):
                continue
            try:
                yield importlib.import_module(info.name)
            except BaseException:
                continue


import math
import re

STOP = set("a an the of to in on and or with for from by at as is are be it its this that then each into "
           "using use show draw animate animation animations make play screen centre center fade out "
           "side then also over under all one two three four five six seven eight nine ten first last".split())


def toks(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    words = re.findall(r"[A-Za-z]+", text.lower())
    out = []
    for w in words:
        if len(w) > 2 and w not in STOP:
            out.append(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


def attrs_of(cls):
    """Public instance attributes assigned in __init__ (self.x = ...) plus properties."""
    import ast
    import textwrap
    out = []
    try:
        src = textwrap.dedent(inspect.getsource(cls.__init__))
        for node in ast.walk(ast.parse(src)):
            targets = []
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                targets = [node.target]
            for tg in targets:
                if (isinstance(tg, ast.Attribute) and isinstance(tg.value, ast.Name)
                        and tg.value.id == "self" and not tg.attr.startswith("_") and tg.attr not in out):
                    out.append(tg.attr)
    except (OSError, TypeError, SyntaxError, IndentationError):
        pass
    for n, v in inspect.getmembers(cls, lambda o: isinstance(o, property)):
        fget = getattr(v, "fget", None)
        if (not n.startswith("_") and n not in out and fget is not None
                and fget.__qualname__.split(".")[0] == cls.__name__):   # skip properties inherited from Manim
            out.append(n)
    return out[:12]


def index_for(tops):
    """List of class entries: import line, signature, doc, method names."""
    entries, seen = [], set()
    for top in sorted(tops):
        if top == "manim":
            continue
        top_mod = None
        try:
            top_mod = importlib.import_module(top)
        except Exception:
            pass
        for mod in walk(top):
            for name, cls in inspect.getmembers(mod, inspect.isclass):
                if name.startswith("_") or cls.__module__.split(".")[0] != top or cls in seen:
                    continue
                seen.add(cls)
                try:
                    from manim import Scene
                    if issubclass(cls, Scene) and name.endswith("Demo") or name == "DemoScene":
                        continue
                except Exception:
                    pass
                home = cls.__module__
                if top_mod is not None and getattr(top_mod, name, None) is cls:
                    imp = f"from {top} import {name}"
                else:
                    imp = f"from {home} import {name}"
                methods, mtoks = [], []
                for mname, m in inspect.getmembers(cls, inspect.isfunction):
                    if mname.startswith("_") or m.__qualname__.split(".")[0] != name:
                        continue
                    tag = ""
                    try:
                        if "scene" in list(inspect.signature(m).parameters)[1:3]:
                            tag = "  [takes the scene and plays its own animations: just call it, do not pass it to self.play]"
                    except (TypeError, ValueError):
                        pass
                    methods.append(f".{mname}{sig(m)}  {first_line(m)}{tag}".rstrip())
                    mtoks.append(set(toks(mname) + toks(first_line(m))))
                at = attrs_of(cls)
                abstract = inspect.isabstract(cls)
                entries.append({"name": name, "imp": imp, "sig": sig(cls), "abstract": abstract,
                                "doc": first_line(cls) + ("  [ABSTRACT: cannot be instantiated; use a concrete subclass]" if abstract else ""),
                                "methods": methods, "mtoks": mtoks, "attrs": at,
                                "tokens": toks(name) * 3 + toks(first_line(cls)) + toks(" ".join(
                                    m.split("(")[0] for m in methods)) + toks(" ".join(at))})
        # module-level objects of the plugin's own types (e.g. `Rust = ProgrammingLanguage(...)`)
        if top_mod is not None:
            for name, obj in inspect.getmembers(top_mod):
                if (name.startswith("_") or inspect.ismodule(obj) or inspect.isclass(obj) or callable(obj)
                        or any(e["name"] == name for e in entries)):
                    continue
                if type(obj).__module__.split(".")[0] == top:
                    entries.append({"name": name, "imp": f"from {top} import {name}", "sig": "",
                                    "doc": f"module-level object, instance of {type(obj).__name__}",
                                    "methods": [], "mtoks": [], "attrs": [], "kind": "const",
                                    "tokens": toks(name) * 3 + toks(type(obj).__name__)})
        # public functions and anything else callable re-exported at the package top level
        if top_mod is not None:
            for name, obj in inspect.getmembers(top_mod):
                if name.startswith("_") or inspect.ismodule(obj) or any(e["name"] == name for e in entries):
                    continue
                if inspect.isfunction(obj) and obj.__module__.split(".")[0] == top:
                    entries.append({"name": name, "imp": f"from {top} import {name}", "sig": sig(obj),
                                    "doc": first_line(obj), "methods": [], "mtoks": [], "attrs": [],
                                    "tokens": toks(name) * 3 + toks(first_line(obj))})
                elif inspect.isclass(obj) and obj.__module__.split(".")[0] == top:
                    entries.append({"name": name, "imp": f"from {top} import {name}", "sig": sig(obj),
                                    "doc": first_line(obj), "methods": [], "mtoks": [], "attrs": [],
                                    "tokens": toks(name) * 3 + toks(first_line(obj))})
    return entries


def retrieve(entries, prompt, k):
    df = defaultdict(int)
    for e in entries:
        for t in set(e["tokens"]):
            df[t] += 1
    n = max(len(entries), 1)
    if len(entries) <= 20:            # small plugin: just show everything
        return list(entries)
    q = set(toks(prompt))
    scored = []
    for e in entries:
        s = 0.0
        for t in q:
            c = e["tokens"].count(t)
            if c:
                s += c * math.log(1 + n / df[t])
        scored.append((s, e))
    scored.sort(key=lambda x: -x[0])
    return [e for sc, e in scored[:k] if sc > 0]


def contents(entries, skip, cap=5000):
    """Table of contents: remaining public names grouped by import line, capped."""
    groups = defaultdict(list)
    for e in entries:
        if e["name"] not in skip:
            groups[e["imp"].rsplit(" import ", 1)[0]].append(e["name"] + (" (abstract)" if e.get("abstract") else ""))
    out, used = [], 0
    for imp, ns in sorted(groups.items()):
        line = f"{imp} import {', '.join(sorted(ns))}"
        if used + len(line) > cap:
            out.append("# ... (more not listed)")
            break
        out.append(line)
        used += len(line) + 1
    return "\n".join(out)


def pick_methods(e, q, n=MAX_METHODS):
    scored = []
    for i, (m, mt) in enumerate(zip(e["methods"], e.get("mtoks", []))):
        scored.append((-len(q & mt), i, m))
    scored.sort()
    keep = sorted(scored[:n], key=lambda x: x[1])      # back to source order
    return [m for _, _, m in keep]


def render(e, q=frozenset()):
    if e.get("kind") == "const":
        return f"{e['imp']}   # {e['doc']}"
    kind = 'def' if e['sig'] and not e['methods'] and e['imp'].split()[-1][:1].islower() else 'class'
    ms = "\n".join("    " + m for m in pick_methods(e, set(q)))
    at = ("\n    attributes: " + ", ".join(e.get("attrs", []))) if e.get("attrs") else ""
    return f"{e['imp']}\n{kind} {e['name']}{e['sig']}  - {e['doc']}" + at + (f"\n{ms}" if ms else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "api_docs")
    ap.add_argument("--k", type=int, default=15, help="classes per task")
    ap.add_argument("--errata", action="store_true",
                    help="also add api_docs/errata.json (known plugin bugs) -> open_book_errata.jsonl")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    idx = {pl: index_for(tops) for pl, tops in sorted(plugin_modules().items())}
    hit = tot = vis_hit = 0
    m_need = m_hit = 0
    sizes, rows, per_plugin = [], [], {}
    for f in sorted((ROOT / "tasks").glob("*/*.json")):
        t = json.loads(f.read_text())
        got = retrieve(idx[t["plugin"]], t["prompt"], args.k)
        names = {e["name"] for e in got}
        ok = all(c in names for c in t["required_classes"])
        hit += ok
        tot += 1
        pp = per_plugin.setdefault(t["plugin"], [0, 0]); pp[0] += ok; pp[1] += 1
        qt = frozenset(toks(t["prompt"]))
        text = "\n\n".join(render(e, qt) for e in got)
        toc = contents(idx[t["plugin"]], names)
        quirks = list(QUIRKS.get(t["plugin"], []))
        if args.errata:
            quirks += [x for x in ERRATA.get(t["plugin"], []) if x not in quirks]
        if toc:
            text += "\n\n# Other public names in this plugin (name only):\n" + toc
        if quirks:
            text += "\n\n# Known documentation errors (corrections):\n" + "\n".join("- " + x for x in quirks)
        visible = names | {n for n in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", toc)}
        vis_ok = all(c in visible for c in t["required_classes"])
        vis_hit += vis_ok
        sol = ROOT / t["reference_solution"]
        if sol.is_file():
            import ast
            used = {n.attr for n in ast.walk(ast.parse(sol.read_text())) if isinstance(n, ast.Attribute)}
            known = {m.split("(")[0].lstrip(".") for e in idx[t["plugin"]] for m in e["methods"]}
            need = used & known
            shown = {m for m in need if f".{m}(" in text}
            m_need += len(need); m_hit += len(shown)
        sizes.append(len(text))
        rows.append({"id": t["id"], "api_docs": text})
    with open(args.out / ("open_book_errata.jsonl" if args.errata else "open_book.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"methods used by the reference that are shown in the prompt: {m_hit}/{m_need}")
    print(f"required class visible in prompt (details or name list): {vis_hit}/{tot}")
    print(f"required classes retrieved in detail for {hit}/{tot} tasks (k={args.k}); "
          f"avg {sum(sizes)//len(sizes)} chars, max {max(sizes)}")
    for p, (h, n) in sorted(per_plugin.items()):
        print(f"  {p}: {h}/{n}")


if __name__ == "__main__":
    main()
