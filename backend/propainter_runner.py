
import os
import subprocess
from pathlib import Path


class ProPainterNotConfigured(RuntimeError):
    pass


class ProPainterRunner:
    def __init__(self):
        self.repository = os.getenv("PROPAINTER_DIR", "")
        self.python = os.getenv("PROPAINTER_PYTHON", "python")
        self.inference_script = os.getenv(
            "PROPAINTER_INFERENCE_SCRIPT", ""
        )

    def validate(self):
        if not self.repository:
            raise ProPainterNotConfigured(
                "Set PROPAINTER_DIR to the official ProPainter repository."
            )

        if not Path(self.repository).is_dir():
            raise ProPainterNotConfigured(
                "ProPainter repository directory does not exist."
            )

        if not self.inference_script:
            raise ProPainterNotConfigured(
                "Set PROPAINTER_INFERENCE_SCRIPT to the inference "
                "entry point for your installed ProPainter version."
            )

        if not Path(self.inference_script).is_file():
            raise ProPainterNotConfigured(
                "ProPainter inference script was not found."
            )

    def run(self, frames_dir, masks_dir, output_dir):
        """
        This wrapper intentionally does not guess ProPainter CLI flags.
        The official repository's inference interface must be checked
        and configured for the installed version.
        """

        self.validate()

        raise ProPainterNotConfigured(
            "ProPainter is installed, but its version-specific inference "
            "arguments have not been configured. Connect this wrapper "
            "to the official inference interface before processing."
        )
