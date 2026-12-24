"""Canonical vehicle class mapping between prompt text and SUMO/schema class IDs."""
from __future__ import annotations

# Maps human/detector prompt strings to canonical SUMO vType / schema class IDs.
PROMPT_TO_CLASS_ID: dict[str, str] = {
    "car": "car",
    "motorcycle": "motorcycle",
    "auto rickshaw": "auto_rickshaw",
    "auto_rickshaw": "auto_rickshaw",
    "bus": "bus",
    "truck": "truck",
}

CLASS_ID_TO_PROMPT: dict[str, str] = {
    "car": "car",
    "motorcycle": "motorcycle",
    "auto_rickshaw": "auto rickshaw",
    "bus": "bus",
    "truck": "truck",
}

CANONICAL_CLASS_IDS: tuple[str, ...] = (
    "car",
    "motorcycle",
    "auto_rickshaw",
    "bus",
    "truck",
)


def to_class_id(label: str) -> str:
    """Normalize a prompt label or class name to its canonical class ID."""
    key = label.strip().lower()
    if key in PROMPT_TO_CLASS_ID:
        return PROMPT_TO_CLASS_ID[key]
    return key.replace(" ", "_")


def to_prompt(class_id: str) -> str:
    """Return the detector prompt string for a canonical class ID."""
    key = to_class_id(class_id)
    return CLASS_ID_TO_PROMPT.get(key, key.replace("_", " "))
