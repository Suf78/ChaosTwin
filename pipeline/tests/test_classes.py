"""Unit tests for canonical vehicle class mapping."""
from __future__ import annotations

from pipeline.classes import CANONICAL_CLASS_IDS, to_class_id, to_prompt


def test_auto_rickshaw_mapping() -> None:
    assert to_class_id("auto rickshaw") == "auto_rickshaw"
    assert to_class_id("Auto Rickshaw") == "auto_rickshaw"
    assert to_class_id("auto_rickshaw") == "auto_rickshaw"
    assert to_prompt("auto_rickshaw") == "auto rickshaw"


def test_all_canonical_classes_roundtrip() -> None:
    for cls_id in CANONICAL_CLASS_IDS:
        prompt = to_prompt(cls_id)
        assert to_class_id(prompt) == cls_id
