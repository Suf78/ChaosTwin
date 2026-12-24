"""Stage 0: Ingest — validate, transcode and hash the input clip.

Idempotent: skips if data/<hash>/meta.json already exists (use --force to override).
"""
from __future__ import annotations

import hashlib
import json
import logging
import subprocess
from pathlib import Path

from pipeline.config import PIPELINE_DATA_DIR, SAMPLE_FPS

log = logging.getLogger(__name__)

SUPPORTED_CODECS = {"h264", "hevc", "mpeg4"}
MIN_DURATION_SEC = 10
MAX_DURATION_SEC = 600
MIN_HEIGHT_PX = 360


def hash_file(path: Path, block: int = 1 << 20) -> str:
    """Return hex SHA-256 of a file without loading it all into memory."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    """Run ffprobe and return parsed JSON."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_streams", "-show_format", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)


def transcode(src: Path, dst: Path, fps: int) -> None:
    """Transcode src to H.264 MP4 with faststart at the target fps."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src),
            "-vf", f"fps={fps}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-movflags", "+faststart",
            "-an",
            str(dst),
        ],
        check=True,
    )


def ingest(
    clip_path: Path,
    clip_name: str,
    force: bool = False,
    title: str | None = None,
    location: str | None = None,
) -> dict:
    """Ingest a clip. Returns meta dict with clip_hash and output paths."""
    if not clip_path.exists():
        raise FileNotFoundError(f"Clip not found: {clip_path}")

    log.info("Probing %s", clip_path)
    info = probe(clip_path)

    video_streams = [s for s in info["streams"] if s["codec_type"] == "video"]
    if not video_streams:
        raise ValueError("No video stream found in clip.")
    vs = video_streams[0]

    codec = vs.get("codec_name", "").lower()
    if codec not in SUPPORTED_CODECS:
        log.warning("Codec %r may not be supported by Meta API — will transcode.", codec)

    duration = float(info["format"].get("duration", 0))
    if duration < MIN_DURATION_SEC:
        raise ValueError(f"Clip too short: {duration:.1f}s (min {MIN_DURATION_SEC}s)")
    if duration > MAX_DURATION_SEC:
        raise ValueError(f"Clip too long: {duration:.1f}s (max {MAX_DURATION_SEC}s)")

    height = int(vs.get("height", 0))
    if height < MIN_HEIGHT_PX:
        log.warning("Resolution %dpx height is below recommended 720p.", height)

    clip_hash = hash_file(clip_path)
    log.info("Clip hash: %s", clip_hash)

    out_dir = PIPELINE_DATA_DIR / clip_hash
    meta_path = out_dir / "meta.json"

    if meta_path.exists() and not force:
        log.info("Ingest already done for %s — skipping.", clip_hash[:8])
        return json.loads(meta_path.read_text())

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "raw").mkdir(exist_ok=True)

    transcoded = out_dir / "video.mp4"
    log.info("Transcoding to %s at %d fps", transcoded, SAMPLE_FPS)
    transcode(clip_path, transcoded, SAMPLE_FPS)

    t_info = probe(transcoded)
    t_streams = [s for s in t_info["streams"] if s["codec_type"] == "video"]
    if not t_streams:
        raise ValueError("No video stream found in transcoded clip.")
    t_vs = t_streams[0]
    t_duration = float(t_info["format"].get("duration", duration))
    t_width = int(t_vs.get("width", 0))
    t_height = int(t_vs.get("height", 0))
    t_codec = t_vs.get("codec_name", "").lower()

    poster_time = max(0, t_duration * 0.85)
    poster_path = out_dir / "poster.jpg"
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", str(poster_time),
            "-i", str(transcoded), "-vframes", "1",
            "-q:v", "3", str(poster_path),
        ],
        check=True,
    )

    meta = {
        "clipHash": clip_hash,
        "clipName": clip_name,
        "title": title or clip_name,
        "location": location or "Unknown",
        "srcPath": str(clip_path),
        "transcodedPath": str(transcoded),
        "posterPath": str(poster_path),
        "durationSec": round(t_duration, 2),
        "fps": SAMPLE_FPS,
        "width": t_width,
        "height": t_height,
        "codec": t_codec,
    }
    meta_path.write_text(json.dumps(meta, indent=2))
    log.info("Ingest complete: %s", meta_path)
    return meta
