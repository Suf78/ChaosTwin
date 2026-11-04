"""Unit tests for the ingest stage."""
from __future__ import annotations

from pathlib import Path

from pipeline.ingest.ingest import hash_file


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
