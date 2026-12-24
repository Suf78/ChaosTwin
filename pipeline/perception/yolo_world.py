"""Ultralytics YOLO-World + ByteTrack detector (Phase 3)."""
from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import Any

from pipeline.classes import CANONICAL_CLASS_IDS, to_class_id, to_prompt
from pipeline.config import PIPELINE_CACHE_DIR
from pipeline.ingest.ingest import hash_file
from pipeline.perception.base import DetectionRecord, Detector

log = logging.getLogger(__name__)

DEFAULT_YOLO_WORLD_MODEL = "yolov8s-worldv2.pt"


def _cache_key(video_hash: str, model_name: str, prompts: list[str]) -> str:
    payload = json.dumps(
        {"videoHash": video_hash, "model": model_name, "prompts": prompts},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


class YoloWorldDetector(Detector):
    """Open-vocabulary detector using Ultralytics YOLO-World + ByteTrack."""

    def __init__(
        self,
        model_name: str = DEFAULT_YOLO_WORLD_MODEL,
        conf: float = 0.25,
        iou: float = 0.5,
        tracker: str = "bytetrack.yaml",
        cache_dir: Path | None = None,
    ) -> None:
        self.model_name = model_name
        self.conf = conf
        self.iou = iou
        self.tracker = tracker
        self.cache_dir = cache_dir or (PIPELINE_CACHE_DIR / "detections")

    def detect(
        self,
        video: Path,
        prompts: list[str] | None = None,
        clip_hash: str | None = None,
        force: bool = False,
    ) -> list[DetectionRecord]:
        if not video.exists():
            raise FileNotFoundError(f"Video not found: {video}")

        active_prompts = prompts or [to_prompt(c) for c in CANONICAL_CLASS_IDS]
        v_hash = clip_hash or hash_file(video)
        key = _cache_key(v_hash, self.model_name, active_prompts)
        cache_file = self.cache_dir / f"{key}.json"

        if cache_file.exists() and not force:
            log.info("Loaded cached YOLO-World detections from %s", cache_file)
            raw = json.loads(cache_file.read_text())
            return [DetectionRecord.model_validate(r, by_alias=True) for r in raw]

        from ultralytics import YOLO

        log.info(
            "Running %s + %s on %s for prompts=%s",
            self.model_name,
            self.tracker,
            video.name,
            active_prompts,
        )
        model: Any = YOLO(self.model_name)
        model.set_classes(active_prompts)

        records: list[DetectionRecord] = []
        results = model.track(
            source=str(video),
            tracker=self.tracker,
            persist=True,
            stream=True,
            conf=self.conf,
            iou=self.iou,
            verbose=False,
        )

        for frame_idx, r in enumerate(results):
            if r.boxes is None or r.boxes.id is None:
                continue
            h, w = r.orig_shape[:2]
            boxes = r.boxes.xyxy.cpu().numpy()
            track_ids = r.boxes.id.int().cpu().numpy()
            class_ids = r.boxes.cls.int().cpu().numpy()
            confs = r.boxes.conf.cpu().numpy()

            for box, tid, cid, score in zip(boxes, track_ids, class_ids, confs):
                raw_name = str(model.names[int(cid)])
                cls_id = to_class_id(raw_name)
                x1, y1, x2, y2 = (
                    round(max(0.0, min(1.0, float(box[0]) / w)), 4),
                    round(max(0.0, min(1.0, float(box[1]) / h)), 4),
                    round(max(0.0, min(1.0, float(box[2]) / w)), 4),
                    round(max(0.0, min(1.0, float(box[3]) / h)), 4),
                )
                records.append(
                    DetectionRecord(
                        frame=frame_idx,
                        id=f"trk_{int(tid)}",
                        vehicle_class=cls_id,
                        box=[x1, y1, x2, y2],
                        confidence=round(float(score), 4),
                    )
                )

        self.cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps([rec.model_dump(by_alias=True) for rec in records], indent=2)
        )
        log.info("Cached %d detections to %s", len(records), cache_file)
        return records
