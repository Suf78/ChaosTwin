"""Unit tests for the ingest stage."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from pytest import MonkeyPatch

from pipeline.ingest import ingest as ingest_mod
from pipeline.ingest.ingest import hash_file, ingest


def test_hash_file_deterministic(tmp_path: Path) -> None:
    f = tmp_path / "test.bin"
    f.write_bytes(b"hello world")
    h1 = hash_file(f)
    h2 = hash_file(f)
    assert h1 == h2
    assert len(h1) == 64  # sha256 hex


def test_hash_file_different_contents(tmp_path: Path) -> None:
    f1 = tmp_path / "a.bin"
    f2 = tmp_path / "b.bin"
    f1.write_bytes(b"aaa")
    f2.write_bytes(b"bbb")
    assert hash_file(f1) != hash_file(f2)


def test_ingest_force_reruns_and_probes_transcoded(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    clip = tmp_path / "sample.mp4"
    clip.write_bytes(b"fake-video-bytes")
    data_dir = tmp_path / "data"

    monkeypatch.setattr(ingest_mod, "PIPELINE_DATA_DIR", data_dir)

    probe_calls: list[Path] = []
    transcode_calls: list[tuple[Path, Path, int]] = []

    def fake_probe(path: Path) -> dict:
        probe_calls.append(path)
        if path == clip:
            return {
                "streams": [{"codec_type": "video", "codec_name": "hevc", "width": 1920, "height": 1080}],
                "format": {"duration": "30.0"},
            }
        # Transcoded file has different width/height/codec
        return {
            "streams": [{"codec_type": "video", "codec_name": "h264", "width": 1280, "height": 720}],
            "format": {"duration": "29.9"},
        }

    def fake_transcode(src: Path, dst: Path, fps: int) -> None:
        transcode_calls.append((src, dst, fps))
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(b"transcoded")

    monkeypatch.setattr(ingest_mod, "probe", fake_probe)
    monkeypatch.setattr(ingest_mod, "transcode", fake_transcode)
    monkeypatch.setattr(ingest_mod.subprocess, "run", lambda *a, **kw: None)

    meta1 = ingest(clip, "sample", force=False, title="Test Junction", location="Bengaluru")
    assert len(transcode_calls) == 1
    assert meta1["width"] == 1280
    assert meta1["height"] == 720
    assert meta1["codec"] == "h264"
    assert meta1["title"] == "Test Junction"
    assert meta1["location"] == "Bengaluru"

    # Without force, ingest skips transcoding
    meta2 = ingest(clip, "sample", force=False)
    assert len(transcode_calls) == 1
    assert meta2 == meta1

    # With force=True, ingest reruns transcoding
    meta3 = ingest(clip, "sample", force=True, title="Updated Title", location="Silk Board")
    assert len(transcode_calls) == 2
    assert meta3["title"] == "Updated Title"
    assert meta3["location"] == "Silk Board"


def test_run_cli_force_flag_passes_force_to_ingest(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    clips_dir = tmp_path / "data" / "clips"
    clips_dir.mkdir(parents=True)
    clip = clips_dir / "demo.mp4"
    clip.write_bytes(b"fake-video")

    monkeypatch.chdir(tmp_path)

    captured_force: list[bool] = []

    def fake_ingest(
        clip_path: Path,
        clip_name: str,
        force: bool = False,
        title: str | None = None,
        location: str | None = None,
    ) -> dict:
        captured_force.append(force)
        return {"clipHash": "abc1234567890", "clipName": clip_name}

    monkeypatch.setattr(ingest_mod, "ingest", fake_ingest)
    monkeypatch.setattr("pipeline.run.PIPELINE_DATA_DIR", tmp_path / "data")

    # Stub all downstream stages so run.main() completes
    for mod_name, fn_name in [
        ("pipeline.perception.scene_pass", "scene_pass"),
        ("pipeline.perception.sam_detect", "sam_detect"),
        ("pipeline.twin.calibrate", "calibrate"),
        ("pipeline.planner.plan_generate", "generate_and_score"),
        ("pipeline.bundle.write_bundle", "write_bundle"),
    ]:
        __import__(mod_name)
        monkeypatch.setattr(sys.modules[mod_name], fn_name, lambda meta, force=False: {})

    monkeypatch.setattr(sys, "argv", ["pipeline.run", "--clip", "demo", "--force"])
    from pipeline import run as run_mod

    run_mod.main()
    assert captured_force == [True]
    assert json.loads(json.dumps(captured_force)) == [True]
