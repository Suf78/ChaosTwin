"""Centralised config loaded from environment variables.

All pipeline modules import from here - never read os.environ directly.
"""
from __future__ import annotations

import os
from pathlib import Path

# Meta API
MODEL_API_KEY: str = os.environ.get("MODEL_API_KEY", "")
META_BASE_URL: str = os.environ.get("META_BASE_URL", "https://api.meta.ai/v1")
SAM_MODEL: str = os.environ.get("SAM_MODEL", "sam-3.1")
SPARK_MODEL: str = os.environ.get("SPARK_MODEL", "muse-spark-1.3")

# Hugging Face / Open Models
HF_TOKEN: str = os.environ.get("HF_TOKEN", "") or os.environ.get("HUGGINGFACE_TOKEN", "")

# Pipeline tuning
SAMPLE_FPS: int = int(os.environ.get("SAMPLE_FPS", "10"))
MAX_COST_USD: float = float(os.environ.get("MAX_COST_USD", "2.0"))
SAM_TILE_COUNT: int = int(os.environ.get("SAM_TILE_COUNT", "4"))
SAM_MASK_ENCODING: str = os.environ.get("SAM_MASK_ENCODING", "lossless")
SAM_INCLUDE_CONFIDENCE: bool = (
    os.environ.get("SAM_INCLUDE_CONFIDENCE", "true").lower() == "true"
)
VEHICLE_CLASSES: list[str] = [
    c.strip()
    for c in os.environ.get(
        "VEHICLE_CLASSES", "car,motorcycle,auto rickshaw,bus,truck"
    ).split(",")
]

# SUMO
SUMO_HOME: str = os.environ.get("SUMO_HOME", "")
SUMO_SEEDS: int = int(os.environ.get("SUMO_SEEDS", "3"))
SUMO_CALIB_MAX_ITER: int = int(os.environ.get("SUMO_CALIB_MAX_ITER", "30"))
SUMO_REPLAY_HZ: int = int(os.environ.get("SUMO_REPLAY_HZ", "5"))

# Signal plan hard limits
PLAN_MIN_CYCLE_SEC: int = int(os.environ.get("PLAN_MIN_CYCLE_SEC", "40"))
PLAN_MAX_CYCLE_SEC: int = int(os.environ.get("PLAN_MAX_CYCLE_SEC", "120"))
PLAN_MIN_GREEN_SEC: int = int(os.environ.get("PLAN_MIN_GREEN_SEC", "7"))
PLAN_YELLOW_SEC: int = int(os.environ.get("PLAN_YELLOW_SEC", "3"))
PLAN_ALL_RED_SEC: int = int(os.environ.get("PLAN_ALL_RED_SEC", "2"))
PLAN_MAX_CANDIDATES: int = int(os.environ.get("PLAN_MAX_CANDIDATES", "8"))

# Webster signal timing defaults (per junction)
WEBSTER_SAT_FLOW_PCU_PER_HR: float = float(
    os.environ.get("WEBSTER_SAT_FLOW_PCU_PER_HR", "1800.0")
)
WEBSTER_STARTUP_LOST_TIME_SEC: float = float(
    os.environ.get("WEBSTER_STARTUP_LOST_TIME_SEC", "0.0")
)

# Caching and storage
PIPELINE_CACHE_DIR: Path = Path(os.environ.get("PIPELINE_CACHE_DIR", "data/cache"))
PIPELINE_DATA_DIR: Path = Path(os.environ.get("PIPELINE_DATA_DIR", "data"))
PIPELINE_FORCE: bool = os.environ.get("PIPELINE_FORCE", "false").lower() == "true"

# Observability
LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
LOG_JSON: bool = os.environ.get("LOG_JSON", "false").lower() == "true"
COST_LOG_PATH: Path = Path(os.environ.get("COST_LOG_PATH", "data/cost.json"))

# Fallback
USE_LOCAL_SAM_FALLBACK: bool = (
    os.environ.get("USE_LOCAL_SAM_FALLBACK", "false").lower() == "true"
)
