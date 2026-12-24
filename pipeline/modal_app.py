"""Optional Modal runner for executing the ChaosTwin pipeline in a GPU container.

Usage:
    modal run pipeline/modal_app.py --clip sample-2
"""
from __future__ import annotations

import os
import subprocess
import sys

try:
    import modal
except ImportError:
    modal = None  # type: ignore

if modal is not None:
    app = modal.App("chaostwin-pipeline")

    image = (
        modal.Image.debian_slim(python_version="3.12")
        .apt_install("ffmpeg", "libgl1", "libglib2.0-0")
        .pip_install(
            "pydantic>=2.11",
            "numpy>=1.26",
            "ultralytics>=8.3.0",
            "lap>=0.5.12",
            "eclipse-sumo==1.26.0",
            "libsumo==1.26.0",
            "sumolib==1.26.0",
        )
    )

    @app.function(image=image, gpu="T4", timeout=900)
    def run_pipeline_modal(clip_name: str = "sample-2", force: bool = False) -> int:
        """Execute `python -m pipeline.run` inside a Modal T4 container."""
        cmd = [sys.executable, "-m", "pipeline.run", "--clip", clip_name]
        if force:
            cmd.append("--force")
        env = dict(os.environ)
        result = subprocess.run(cmd, env=env, check=False)
        return int(result.returncode)

    @app.local_entrypoint()
    def main(clip: str = "sample-2", force: bool = False) -> None:
        code = run_pipeline_modal.remote(clip, force)
        if code != 0:
            raise SystemExit(code)
else:
    def main() -> None:
        print("Modal is not installed locally. Run: pip install modal")


if __name__ == "__main__":
    main()
