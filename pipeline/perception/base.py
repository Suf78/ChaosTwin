"""Abstract detector interface and normalized detection record."""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from pydantic import BaseModel, Field


class DetectionRecord(BaseModel):
    """Single tracked object detection on one video frame."""

    frame: int
    id: str
    vehicle_class: str = Field(alias="class")
    box: list[float]  # normalized [x1, y1, x2, y2] in [0, 1]
    confidence: float

    model_config = {"populate_by_name": True}


class Detector(ABC):
    """Base interface for video object detectors + trackers."""

    @abstractmethod
    def detect(
        self,
        video: Path,
        prompts: list[str] | None = None,
        clip_hash: str | None = None,
        force: bool = False,
    ) -> list[DetectionRecord]:
        """Run detection and tracking on `video` and return normalized records."""
        raise NotImplementedError
