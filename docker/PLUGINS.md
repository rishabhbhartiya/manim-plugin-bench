# Tier 1 plugins (benchmark v1)

All versions are pinned in `requirements.lock.txt` together with `manim==0.22.1`
(latest stable, released 27 Oct 2026). The 12 plugins install together in a
clean Python 3.13 venv with no resolver conflicts (checked 29 Nov 2026), and
every one has a smoke scene in `smoke/` that renders.

| Plugin | Version | Import name | License | Source |
| --- | --- | --- | --- | --- |
| manim-voiceover | 0.4.0 | `manim_voiceover` | MIT | https://github.com/ManimCommunity/manim-voiceover |
| manim-extensions | 1.0.6 | `manim_extensions` | MIT | https://github.com/ExploreMaths/manim_extensions |
| manim-chemistry | 0.5.1 | `manim_chemistry` | MIT | https://github.com/UnMolDeQuimica/manim-Chemistry |
| manim-eng | 0.1.0 | `manim_eng` | MIT | https://github.com/overegneered/manim-eng |
| manim-dsa | 0.4.0 | `manim_dsa` | MIT | https://github.com/F4bbi/manim-dsa |
| manim-ml | 0.0.24 | `manim_ml` | MIT | https://github.com/helblazer811/ManimMachineLearning |
| manim-pymunk | 1.2.0 | `manim_pymunk` | MIT (license file in wheel) | https://github.com/HHP999/manim_pymunk |
| manim-code-blocks-redux | 1.0.14 | `manim_code_blocks` | MIT | https://github.com/CasualCodersProjects/manim-code-blocks |
| manim-ec | 0.1.0 | `manim_ec` | MIT | https://github.com/ddzhang04/manim_ec |
| manim-straightedge-compass | 0.1.1 | `manim_sc` | MIT | (no repo link on PyPI) |
| statanim | 0.1.9 | `statanim` | MIT | https://github.com/rishabhbhartiya/statanim |
| llmanim | 0.1.3 | `llmanim` | MIT | https://github.com/rishabhbhartiya/LLManim |

## Left out of v1

- **manim-slides 5.7.0**: does not work with manim 0.22.1. Rendering fails with
  a `KeyError: 'write_to_movie'`, and after patching that, with a
  `max_files_cached` `ValueError`. Dropping to manim 0.21 is not an option
  because manim-extensions needs >= 0.22. Revisit when manim-slides supports 0.22.
- **manim-physics**: fails to install on Python 3.12+. Physics tasks use
  `manim_extensions` and `manim_pymunk` instead.

## Environment notes

- **Offline voiceover.** The harness swaps every manim-voiceover TTS service for
  a silent stub whose length follows the word count (`harness/shims/path/mpb_tts_stub.py`),
  so evaluation needs no network and no API keys. Set `MPB_STUB_TTS=0` to turn it off.
- **tkinter shim.** manim auto-imports every installed plugin, and manim-pymunk
  has a stray `from tkinter.messagebox import NO`, so `import manim` fails on
  Python builds without tkinter (including `python:3.13-slim`). A fallback
  `tkinter.messagebox` is appended to the end of `sys.path`, so a real tkinter
  always wins.
- **Offline code-blocks import.** manim-code-blocks-redux downloads
  `ozh/github-colors/colors.json` when it is imported. `harness/shims/path/mpb_offline_urls.py`
  serves that one URL from a bundled copy (`mpb_github_colors.json`, the plugin's 14 languages,
  MIT), so imports work offline. Set `MPB_OFFLINE_URLS=0` to turn it off.
- **Fonts.** manim-dsa defaults to Cascadia Code; the image installs
  `fonts-cascadia-code` to avoid warning floods.
- The lockfile was generated on Python 3.13, which is also the Docker base.
