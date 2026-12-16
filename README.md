# ManimPlugin-Bench

A benchmark for generating code that uses **Manim Community plugins**: not core
Manim, but the plugin ecosystem listed at <https://plugins.manim.community>.
Each task asks for a short scene that must use a specific plugin. A solution
counts as passing only if it:

1. **renders** in a pinned environment (subprocess with a timeout),
2. **uses the plugin**: it imports the plugin and actually uses the classes
   the task names (checked on the AST, so drawing everything with core Manim fails), and
3. optionally runs for at least `min_duration_s` seconds, and
4. passes the **frame check** (v2, `harness/frames.py`): the video is sampled at
   12 frames; some frame must show content (not a blank screen), and the final
   frames must not touch the frame edge (nothing cut off). Motion is measured
   and reported but not gated, since a task may ask for a still picture. Tasks
   that fill the frame on purpose set `"frame_edge_ok": true`.

Status: **v0.1, Phase 0 done.** Harness, environment, 12 plugin smoke scenes and
manim-dsa, manim-chemistry, manim-eng, manim-pymunk, manim-extensions and statanim and manim-radar are complete (30 tasks each; statanim's are written against 0.1.9 and re-verified on 0.2.0 (30/30) using the components that work). manim-chess and manim-hardware have 20 each (small plugins). manim-ml has 20 (it is too broken on manim 0.22 for 30), manim-code-blocks-redux, manim-ec and manim-straightedge-compass have 20 each (small plugins), and llmanim has 20 covering only the components that work on manim 0.22. manim-voiceover is skipped for now (it needs a text-to-speech service),. The v1 target is 350 tasks across 14 plugins, reached.

## Layout

```
docker/        Dockerfile, pinned requirements.lock.txt, PLUGINS.md (versions, licenses, exclusions)
harness/       render.py (sandboxed render), checks.py (static checks + verdict),
               tasks.py (schema), evaluate.py (CLI), shims/ (offline TTS, tkinter fallback)
smoke/         one scene per plugin; proves each plugin renders in this environment
tasks/<plugin>/NNN.json       task definitions
solutions/<plugin>/NNN.py     reference solutions (every one passes its own task)
results/       verify/score outputs
tests/         pytest for the checker
```

## Setup

Local (Python 3.13, with ffmpeg, cairo/pango dev headers and a TeX install):

```bash
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r docker/requirements.lock.txt pytest
.venv/bin/python -m pytest -q tests
```

Docker (the reference environment; every published score should come from here):

```bash
docker build -f docker/Dockerfile -t manim-plugin-bench .
docker run --rm manim-plugin-bench            # verifies all reference solutions
```

Run all commands from the repo root.

## Commands

```bash
# Check every task file against the schema
python -m harness.evaluate validate --tasks tasks

# Render every reference solution (a task stays in only if its reference passes)
python -m harness.evaluate verify --tasks tasks --solutions solutions --out results/verify.jsonl

# Score a model. preds.jsonl: {"id": "manim-dsa/001", "completion": "...", "sample": 0}
python -m harness.evaluate score --tasks tasks --predictions preds.jsonl --out results/model.jsonl

# Render one file and print a JSON result
python -m harness.render smoke/manim_dsa.py --keep /tmp/out
```

`score` reports pass@1 and pass@5 (unbiased estimator from Chen et al. 2021),
broken down by plugin and difficulty, plus counts of failure types
(`AttributeError`, `ImportError`, `timeout`, `PluginNotUsed`, ...).
With several samples per task (the `sample` field), pass@k is computed per task.

## Task format

```json
{
  "id": "manim-dsa/004",
  "plugin": "manim-dsa",
  "plugin_version": "0.4.0",
  "difficulty": "easy",
  "prompt": "Using the manim-dsa plugin, show the array [5, 2, 8, 1] ...",
  "required_imports": ["manim_dsa"],
  "required_classes": ["MArray"],
  "reference_solution": "solutions/manim-dsa/004.py",
  "checks": ["renders", "uses_plugin", "min_duration", "frames"],
  "min_duration_s": 1.0,
  "tags": ["array", "swap", "highlight"],
  "notes": "optional: plugin quirks the reference works around"
}
```

Optional fields: `forbidden` (names that must not be used), `scene` (which
class to render; defaults to the last Scene subclass), `tags`, `notes`.

## Current numbers

| | |
| --- | --- |
| manim | 0.22.1 |
| Plugins in v1 | 12 (`docker/PLUGINS.md`) |
| Smoke scenes rendering | 12 / 12 |
| Tasks | 350: manim-dsa 30, manim-chemistry 30, manim-eng 30, manim-pymunk 30, manim-extensions 30, statanim 30, manim-radar 30 (each 10 easy, 13 medium, 7 hard), manim-ml 20, manim-code-blocks-redux 20, manim-ec 20, manim-straightedge-compass 20, llmanim 20, manim-chess 20, manim-hardware 20 (each 7 easy, 8 medium, 5 hard) |
| References passing | 350 / 350 |
| Checker tests | 15 passing |

## Plugin bugs found so far (upstream PR candidates)

| Plugin | Problem |
| --- | --- |
| manim-pymunk 1.2.0 | `from tkinter.messagebox import NO` in `VPivotJoint.py` breaks `import manim` on any Python without tkinter, because manim auto-loads plugins. The import is unused. |
| manim-pymunk 1.2.0 | `is_solid=False` always closes the outline (segment from the last point back to the first), so an open cup or U-shape gets a lid. `VPivotJoint(pivot_world=...)` draws its pivot marker and lines at `constraint.anchor_a`, which is body-local, so they appear in the wrong place. `set_collision_type` before `add_*_body` raises `AttributeError` (no `shapes` yet). |
| manim-dsa 0.4.0 | `MArray.pop()` / `MCollection.pop()` with the default `index=-1` shifts the *new* last cell one width to the left, so it overlaps its neighbour (and index labels get scrambled). `pop(len(arr.elements)-1)` works. |
| manim-dsa 0.4.0 | `arr[i]` returns the wrong cell: the first hidden element is never removed, so it stays at submobject 0 and every index is off by one (it gets worse after `swap`/`append`). The docs' own `mArray[2].animate.set_value(10)` example changes index 1. Fix: add `__getitem__` returning `self.elements[i]`. References use `arr.elements[i]`. |
| manim-dsa 0.4.0 | `MGraph({"A": []})` (a single node with no edges) raises `KeyError`. |
| manim-chemistry 0.5.1 | `molecule_from_string(..., format="mol")` always crashes: the MOL parser expects a list of lines but receives the raw string. References write a temp `.mol` file and use `molecule_from_file`. |
| manim-chemistry 0.5.1 | `ChemicalFormula` keeps only the first two non-oxygen elements (`NaHCO3` renders as `NaHO3`), and a repeated element keeps only its last count. |
| manim-chemistry 0.5.1 | `MMoleculeObject` never draws bonds to explicit hydrogens, and `explicit_hydrogens=True` raises `UnboundLocalError`. |
| manim-chemistry 0.5.1 | `GMAnimationBuilder(mol)` with default atoms/bonds raises `AttributeError: 'dict_values' object has no attribute 'copy'`. `rotate_atoms_about_bond` collapses the molecule. |
| manim-chemistry 0.5.1 | `BohrAtom` fills shells 2, 8, 18, so elements after argon get the wrong configuration (K shows 2, 8, 9). The 3D classes need the OpenGL renderer and are out of scope for v1. |
| manim-eng 0.1.0 | A voltage source's `voltage=` text takes the label slot, so `label=` is silently hidden when both are given. Auto-routed `Wire`s are horizontal/vertical only, so diagonal layouts (diamond bridges) come out tangled; box layouts work. |
| manim-extensions 1.0.6 | 198 of its 210 docstring examples render on manim 0.22. Of the 12 that fail, 6 need optional packages that are not declared as dependencies (cv2, shapely, segno, kociemba, svgpathtools), 3 need xelatex (Arabic/CJK), the `Pendulum`/`MultiPendulum` examples fail (`no attribute 'vspace'`), and `SingleRulerSceneExample` has no `from manim import *`. `algorithm.Queue` overlaps enqueued nodes with existing ones for some capacity/width settings (its own `QueueExample` shows it), `Node.UpdateValue` leaves the old digits visible, and `ColorText([r, g, b])` prints the numpy repr (`np.array([255,~128,~0])`). |
| manim-code-blocks-redux 1.0.14 | Every two-character operator is drawn as its last character twice: `+=`, `!=` and `<=` all show as `==`, and `=>` shows as `>>`, so code on screen is wrong without any error. The C++ tokenizer raises `Unrecognized Token` on preprocessor lines (`#include`, `#define`), and C rejects `#define`. Importing the module downloads `colors.json` from GitHub, so it crashes offline (the harness serves a local copy, see docker/PLUGINS.md). Token types missing from a custom `Theme` fall back to white, which is invisible on a light background, and some title colors (Lua `#000080`, Ruby `#701516`) are barely visible on the dark title tab. References avoid two-character operators and preprocessor lines. |
| manim-ec 0.1.0 | `ADASDiagram` does not accept `numbered_eq`, so the README quick start (`ADASDiagram(numbered_eq=True)`) raises `TypeError` in `Mobject.__init__`, and `LinkedISLM_ADAS` always raises it because it passes `numbered_eq` to `ADASDiagram`. Fix: add `numbered_eq=False` to `ADASDiagram.__init__` and pass it to `mark_equilibrium`. `get_shift_animation` never stores the moved curve label, so a second shift of the same curve leaves a stale label on screen (this happens in the README's own adverse-supply-shock flow). `mark_equilibrium` with a curve from `add_vertical_line` raises `KeyError`. `animate_shares_along` animates a group that is not in the scene, so the braces only appear at the end unless it is added first. References use `mark_equilibrium(..., numbered=True)`, build the linked layout from the two diagrams, and remove stale labels. |
| manim-straightedge-compass 0.1.1 | Works on manim 0.22; only documentation bugs. The README's low-level snippet imports `Arc`, `Line` and `TAU` from `manim_sc`, which does not export them (`ImportError`). The `EuclidScene` docstring example uses an undefined radius `d`. The compass drawing silently clamps its opening to about 4.15 units (two leg lengths), so a larger circle is drawn correctly but the tool no longer reaches it. References keep radii at or below 3.2. |
| llmanim 0.1.3 | The README example fails: it imports `TOKEN_COLOR` from `llmanim.styles.colors` (it is in `llmanim.base.shapes`) and uses `TokenRow.boxes` (the attribute is `token_boxes`). Most module docstring examples import `from attention...` / `from blocks...` without the `llmanim.` prefix. With the prefix fixed, 6 of 9 docstring examples still fail: `ProjectionAnim` has no `build`, the `FFNBlock` example passes a color string where an animation is expected, the `full_model` example passes `None` to `Scene.play`, the layer-norm example hits a `zip()` length mismatch, the embedding-lookup example and the multi-head demo fail LaTeX compilation, and `logits_sampling` imports `torch`, which is not a declared dependency. Component bugs: `BPEStepDisplay` passes `font_size` to `next_to`; curved `ArrowLabel` passes `scale_tips` to `VMobject.scale`; `attention_flow` tests a numpy array for truth; `PositionBadges` passes `corner_radius` to `Mobject`; `CausalMask.build_anim` never shows the masked cells unless the mask is added to the scene first; sub-layer kinds are case-sensitive (`"FFN"`, not `"ffn"`): an unknown kind highlights nothing, and `zoom_into` returns an empty animation that crashes `play`; `make_attention_weights` returns shape `(n_heads, seq, seq)` even for one head. Layout: `TransformerBlockDiagram`, `LayerStackAnim` and `WeightedSumAnim` are larger than the frame at default size, and the layer counter overlaps the stack. References use only the working components and scale them to fit. |
| statanim 0.1.9 (not re-checked on 0.2.0) | Many methods change the object in place and return it instead of returning an animation: `add_value_labels`, `highlight_bar/max/min`, `highlight_series`, `highlight_layer`, `highlight_box`; `reveal_capture_status` returns `None`. `self.play(chart.highlight_max())` raises `TypeError`, and `chart.animate.highlight_*()` raises "cannot pickle _thread.lock" because the chart keeps a reference to the scene. References call them directly, or use `RevealCapture` / `FadeIn` / `Create`. |
| statanim 0.1.9 (not re-checked on 0.2.0) | `Ticker3D.write_in()` sets opacity to 0 and then returns `FadeIn`, so the ticker never appears. README example 2 calls `NormalCurve3D.shade_region(x_lo=..., x_hi=...)`, but its parameters are `x_min`/`x_max`, so it raises `TypeError` (`PDFVisualizer3D.shade_region` does use `x_lo`/`x_hi`). The urn docstring passes `n_slots=`, which `Urn3D` does not accept. |
| statanim 0.1.9 (not re-checked on 0.2.0) | Crashes: `DieRollAnimation` (`Die3D` has no `die_size`), `MultiLinePlot3D`/`TimeSeriesPlot3D` (`NameError: scene`, line_plot3d.py:869), `ProbabilityTree3D` (`tip_length`), `PValueTicker3D.count_to` (zip length), demos `SamplingDistDemo`/`CLTDemo` (`_hist_panel_w`), `SpinnerDemo` (`about_point`), `DistributionsDemo` (`ManimColor` undefined), `NormalApproximationScene` (pickle), and the error-type / hypothesis scenes (Unicode α, β, H₀, − inside `MathTex`). `ViolinPlot3D` takes over 10 minutes to render. |
| statanim 0.1.9 (not re-checked on 0.2.0) | Mixed axis conventions: `HeatMap3D`, `DataTable3D`, `Urn3D` and the panels are built y-up (floor = x-z plane) while charts are z-up. Heat maps are invisible in a plain `Scene`, `DataTable3D` rows overlap from every camera angle, and the urn renders on its side. `LLNAccumulator.animate_draw` draws only the p line unless the accumulator is added to the scene first. Default chart heights clip at the top of the frame (references use `z_scale` and camera zoom). |
| manim-radar 0.1.2 | `set_scene_background()` only sets `config.background_color`, so called inside `construct()` (as the README does) it has no effect; the references also assign its return value to `self.camera.background_color`. `focus()`, `unfocus()`, `highlight_gap()` and `set_rim()` are not animations: they set state the chart's updater eases towards. Labels and the default radius clip the frame when pushed in. |
| manim-chess 0.0.38 | `convert_from_PGN` finds moves after the last `]`, so a PGN with no header returns no moves. `play_game` and `move_piece` move pieces instantly (no animation) and only wait one second per move. No promotion or capture animation. |
| manim-hardware 0.1.0 | The default 8-bit `HardwareDatapath` is wider than the frame at scale 1 (the ALU is cut off), so references scale it to 0.8. Cycles must be played one at a time because each reads committed register state. |
| manim-ml 0.0.24 | Many layers return an empty `AnimationGroup()` as a placeholder, and manim 0.22 refuses to play one. So `NeuralNetwork.make_forward_pass_animation()`, `make_neural_network_dropout_animation()`, the VAE architecture and `Create()` on networks with Conv2D/Image/Embedding layers all raise `ValueError`. Fix: skip empty groups (or use `Wait(0)`). References play each layer's own forward pass and use `FadeIn`. |
| manim-ml 0.0.24 | `NeuralNetwork.scale()` returns `None`, so `nn.scale(2).shift(...)` fails; `nn.animate.scale()` raises `AttributeError` (`ListGroup` has no `fill_rgbas`). |
| manim-ml 0.0.24 | `insert_layer` (`surrounding_rectangle` missing), `remove_layer` (`NameError: new_connective`), the max-pooling forward pass (`manim_ml.three_d_config` missing), Image -> Conv2D (`rotate()` signature), `TripletLayer`/`PairedQueryLayer` (image broadcast error) and residual `MathOperationLayer` connections (abstract `BlankConnective`) all crash. `layout_direction="top_to_bottom"` stacks layers on top of each other, `VectorLayer` shows one value, and `light_mode` draws edges white on white. |
| manim-slides 5.7.0 | Incompatible with manim 0.22 (`write_to_movie` KeyError, then `max_files_cached` ValueError). |
| manim-physics | Does not install on Python 3.12+. |

Each fixed upstream bug becomes a version-pinned task note here and a merged PR
on the author's profile.

## Known checker limitation

The checks prove the code renders, uses the plugin and is not blank or cut off,
not that the picture is right. For example, manim-dsa code that uses `arr[i]` renders but highlights the
wrong cell, and still passes. The v2 frame check catches blank and cut-off output but does not compare against the reference
render (a thin outline that crosses the frame edge touches only a few edge pixels and can slip through). Every reference
solution is also checked by eye at 25/50/75/100% of its video. Comparing sampled frames with the reference is still open.

## Hugging Face export

`python data_pipeline/export_hf.py --out hf_dataset` writes `data/dev.jsonl` (84 tasks), `data/test.jsonl` (266) and a dataset card. The split is stratified by plugin and difficulty and deterministic.

## Roadmap

1. **Tasks:** about 30 per plugin, written and verified like manim-dsa
   (easy/medium/hard mix), with 10% held out as a hidden test split.
2. **Training data:** generate and render-filter candidate solutions from plugin
   docs and examples, dedup against the benchmark.
3. **Baselines:** done. Three API or large open models on dev and test (see the tables below).
4. **Fine-tune:** done (two runs). QLoRA SFT of SmolLM3-3B on 980 render-filtered examples (1 epoch, Kaggle T4): 24.4-28.2% on test across three runs (run 2, corrected loss: 28.2%; run 1: 27.8%; run 3, seed 7: 24.4%), against 0.0% for the base model on dev. Next: more data for the weak plugins (dsa, pymunk, statanim, eng), then DPO and GRPO with this harness as the render reward. Details in [`training/README.md`](training/README.md).
5. **Release:** the dataset is on Hugging Face. The adapters from both runs are prepared (private for now; run 2, with the corrected loss, is the one reported in the paper). A leaderboard Space is still open.

## Test-split reference solutions are private

To keep the test split usable for evaluation, this repo ships reference solutions only for the **dev** split
(84 of 350 tasks, every fifth task per plugin and difficulty). The 266 test solutions are kept in a private
repo so they do not end up in training data. Consequences:

- `python -m harness.evaluate validate` and `verify` work on everything available. Tasks whose reference is
  missing are skipped (and counted) rather than failing.
- Maintainers check out the private repo next to this one (`../manim-plugin-bench-private`, or set
  `MPB_PRIVATE_DIR`) and `verify` then covers all 350 tasks.
- Scoring a model needs no reference solution at all; the checks run on the generated code.

## Baselines (test split)

Pass@1 on the 266 test tasks (reference solutions hidden), open-book: the prompt includes a retrieved API
reference of the plugin. One sample per model, so expect about 3 points of noise. Generation ran on Kaggle
Benchmarks and scoring uses the harness.

| model | docs | pass@1 | passed |
|---|---|---|---|
| gemini-3.6-flash | v5 API reference | 72.6% | 193/266 |
| gemma-4-31b | v5 API reference | 66.2% | 176/266 |
| gpt-oss-120b | v5 API reference | 35.7% | 95/266 |
| SmolLM3-3B + LoRA fine-tune (ours, run 2) | v5 API reference | 28.2% | 75/266 |

The SmolLM3-3B row is our fine-tune of a 3B model (QLoRA on 980 filtered solutions written by gemini-3.6-flash for synthetic prompts, 1 epoch, greedy decoding, one sample). It is a different weight class from the other rows, so read it as a small-model baseline, not a direct comparison. The 95% range of a 266-task score is about plus or minus 5 points.

## Baselines (dev split)

Pass@1 on the 84 dev tasks, open-book (the prompt includes a retrieved API reference of the plugin).
Generation ran on Kaggle Benchmarks; scoring uses this harness. Dev numbers are for development: the
leaderboard that counts is on the hidden-solution **test** split (table above).

| model | docs | pass@1 (mean of samples) | samples | range |
|---|---|---|---|---|
| gemini-3.6-flash | v5 API reference | 67.1% | 3 | 64.3-71.4% |
| gemma-4-31b | v5 API reference | 58.3% | 3 | 54.8-60.7% |
| gpt-oss-120b | v5 API reference | 40.5% | 1 | - |
| SmolLM3-3B + LoRA fine-tune (ours, run 2) | v5 API reference | 27.4% | 1 | - |
| SmolLM3-3B base (no fine-tune) | v5 API reference | 0.0% | 1 | - |

The SmolLM3-3B base model passes 0 of 84 dev tasks: 50 of its 84 scripts have a SyntaxError, against 3 after the fine-tune.

Other docs versions (v4, and v5 plus known plugin bugs) are in [`baselines.md`](leaderboard/baselines.md).

- **Docs matter.** Without the API reference a closed-book pilot (9 tasks, 4 models) scored 0%.
- **One sample is noisy.** Re-running the same prompts moves pass@1 by about 5 points (84 tasks, 10-14
  tasks flip). Compare models only on averages of several samples.
- **Known plugin bugs.** Adding a short list of known plugin bugs ("errata") fixes tasks that never pass
  otherwise (for example `statanim/007`, `statanim/030`), but the overall number stays within noise.
- gpt-oss-120b often writes `manif` instead of `manim` in imports, which fails the task regardless of docs.

Full tables: [`leaderboard/baselines.md`](leaderboard/baselines.md). Reproduce with
`scripts/kaggle_generate.py` (generation) and `scripts/score_dir.py` (scoring).

## License

Harness and tasks: MIT. Plugins keep their own (all MIT, see `docker/PLUGINS.md`).