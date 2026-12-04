"""Loaded automatically by Python because the harness puts this folder on
PYTHONPATH (render subprocesses only).

1. Appends ../fallback to the END of sys.path, so modules there are used
   only when the real ones are missing (a real tkinter always wins).
2. Installs the offline TTS stub for manim-voiceover unless MPB_STUB_TTS=0.
3. Serves known plugin downloads (manim-code-blocks' colour table) from local
   copies unless MPB_OFFLINE_URLS=0.
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_fallback = os.path.join(os.path.dirname(_here), "fallback")
if _fallback not in sys.path:
    sys.path.append(_fallback)

if os.environ.get("MPB_STUB_TTS", "1") != "0":
    try:
        import mpb_tts_stub

        mpb_tts_stub.install()
    except Exception as exc:  # never break a render because of the stub
        sys.stderr.write(f"[mpb] TTS stub not installed: {exc}\n")

if os.environ.get("MPB_OFFLINE_URLS", "1") != "0":
    try:
        import mpb_offline_urls

        mpb_offline_urls.install()
    except Exception as exc:
        sys.stderr.write(f"[mpb] offline URL shim not installed: {exc}\n")
