"""Frame-based checks on a rendered video (v2).

The v1 checks only say a scene rendered, used the plugin and lasted a while.
A blank screen, a frozen picture or a drawing that runs off the frame passes
all of those. These checks sample the video and look at the pixels:

  not_blank   some frame has visible content (not just the background)
  has_motion  the picture changes between sampled frames (reported, not gated:
              a task may legitimately ask for a still picture)
  in_frame    the final frames have at most a few content pixels
              on the outermost ring of the frame (nothing cut off by the edge)

Everything is measured on a 320x180 downscale, ~12 frames per video.
"""
from __future__ import annotations

import subprocess

import numpy as np

W, H = 320, 180
N_FRAMES = 12
DIFF = 24            # per-channel distance from the background that counts as content
EDGE_PX = 6          # content pixels allowed on the outermost 1px ring of the frame
MIN_CONTENT = 0.002  # fraction of pixels that must be content in at least one frame
MIN_MOTION = 0.0008  # reported only: fraction of pixels that change between two sampled frames


def sample_frames(video: str, duration: float | None = None) -> np.ndarray:
    """Return an (n, H, W, 3) uint8 array of evenly spaced frames."""
    if not duration:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", video], capture_output=True, text=True)
        duration = float(out.stdout.strip() or 1.0)
    rate = max(N_FRAMES / max(duration, 0.1), 0.2)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={rate:.4f},scale={W}:{H}",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw[: n * W * H * 3], dtype=np.uint8).reshape(n, H, W, 3)


def analyse(frames: np.ndarray) -> dict:
    if len(frames) == 0:
        return {"frames": 0, "not_blank": False, "has_motion": False, "in_frame": False}
    q = (frames // 8).astype(np.int32)
    key = q[..., 0] * 1024 + q[..., 1] * 32 + q[..., 2]
    bg_key = np.bincount(key.ravel()).argmax()
    bg = np.array([(bg_key >> 10) & 31, (bg_key >> 5) & 31, bg_key & 31]) * 8 + 4
    content = np.abs(frames.astype(np.int16) - bg).max(axis=-1) > DIFF   # (n, H, W)
    frac = content.mean(axis=(1, 2))
    content_max = float(frac.max())

    gray = frames.astype(np.int16).mean(axis=-1)
    changed = max(float((np.abs(gray[i] - gray[j]) > 16).mean())
                  for i in range(len(frames)) for j in range(i + 1, len(frames))) if len(frames) > 1 else 0.0

    tail = content[-2:]
    ring = np.zeros((H, W), bool)
    ring[0] = ring[-1] = True
    ring[:, 0] = ring[:, -1] = True
    border = int(tail[:, ring].sum(axis=1).max()) if len(tail) else 0

    return {
        "frames": int(len(frames)),
        "content_max": round(content_max, 4),
        "motion": round(changed, 4),
        "border_px": border,
        "not_blank": content_max >= MIN_CONTENT,
        "has_motion": changed >= MIN_MOTION,
        "in_frame": border <= EDGE_PX,
    }


def frame_report(video: str, duration: float | None = None) -> dict:
    try:
        return analyse(sample_frames(video, duration))
    except Exception as e:  # never let analysis crash an evaluation
        return {"error": f"{type(e).__name__}: {e}", "not_blank": False, "has_motion": False, "in_frame": False}
