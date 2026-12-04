"""Offline stand-in for every manim-voiceover speech service.

Model-written voiceover code usually picks a real service (GTTSService,
OpenAIService, AzureService, ...). Those need the network, API keys or a
microphone, which an eval machine does not have and which would make scores
depend on outside services. This hook swaps each service's __init__ and
generate_from_text for a version that writes a silent MP3 whose length
follows the text (about 2.5 words a second, at least 1 second).

What the code under test still has to get right: the VoiceoverScene base
class, set_speech_service(), the `with self.voiceover(text=...) as tracker`
block, tracker.duration, bookmarks. Only the audio itself is fake.

Enabled by the harness through sitecustomize (MPB_STUB_TTS=1, the default).
"""

from __future__ import annotations

import importlib.abc
import importlib.machinery
import re
import subprocess
import sys
from pathlib import Path

WORDS_PER_SECOND = 2.5
MIN_SECONDS = 1.0
_PATCHED_ATTR = "_mpb_stubbed"


def _seconds_for(text: str) -> float:
    words = len(re.findall(r"\w+", text))
    return round(max(MIN_SECONDS, words / WORDS_PER_SECOND), 2)


def _write_silence(path: Path, seconds: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
         "-i", "anullsrc=r=24000:cl=mono", "-t", str(seconds),
         "-q:a", "9", "-acodec", "libmp3lame", str(path)],
        check=True,
    )


def _stub_init(self, *args, **kwargs):
    from manim_voiceover.services.base import initialize_speech_service

    keep = {k: kwargs[k] for k in ("global_speed", "cache_dir") if k in kwargs}
    initialize_speech_service(self, keep)


def _stub_generate(self, text, cache_dir=None, path=None, **kwargs):
    from manim_voiceover.helper import remove_bookmarks

    if cache_dir is None:
        cache_dir = self.cache_dir
    input_text = remove_bookmarks(text)
    input_data = {"input_text": input_text, "service": "mpb_stub"}
    cached = self.get_cached_result(input_data, cache_dir)
    if cached is not None:
        return cached
    audio_name = (self.get_audio_basename(input_data) + ".mp3") if path is None else str(path)
    _write_silence(Path(cache_dir) / audio_name, _seconds_for(input_text))
    return {"input_text": text, "input_data": input_data, "original_audio": audio_name}


def _patch_module(module) -> None:
    try:
        from manim_voiceover.services.base import SpeechService
    except Exception:
        return
    for obj in list(vars(module).values()):
        if (isinstance(obj, type) and issubclass(obj, SpeechService)
                and obj is not SpeechService and not getattr(obj, _PATCHED_ATTR, False)):
            obj.__init__ = _stub_init
            obj.generate_from_text = _stub_generate
            obj.__abstractmethods__ = frozenset()
            setattr(obj, _PATCHED_ATTR, True)


class _Loader(importlib.abc.Loader):
    def __init__(self, inner):
        self.inner = inner

    def create_module(self, spec):
        return self.inner.create_module(spec)

    def exec_module(self, module):
        self.inner.exec_module(module)
        _patch_module(module)


class _Finder(importlib.abc.MetaPathFinder):
    PREFIX = "manim_voiceover.services."

    def find_spec(self, fullname, path, target=None):
        if not fullname.startswith(self.PREFIX) or fullname.endswith((".base", ".cache")):
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if spec is None or spec.loader is None:
            return spec
        spec.loader = _Loader(spec.loader)
        return spec


def install() -> None:
    if not any(isinstance(f, _Finder) for f in sys.meta_path):
        sys.meta_path.insert(0, _Finder())
