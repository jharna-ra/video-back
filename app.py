
import os
import json
import uuid
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

from flask import Flask, request, jsonify, send_from_directory, url_for
from flask_cors import CORS

from config import (
    UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR,
    MAX_UPLOAD_MB, MAX_VIDEO_SECONDS,
    FRONTEND_ORIGIN
)

from sam2_tracker import SAM2Tracker, SAM2NotConfigured
from propainter_runner import ProPainterRunner, ProPainterNotConfigured


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": "*" if FRONTEND_ORIGIN == "*"
            else [FRONTEND_ORIGIN]
        }
    }
)


@app.get("/")
def home():
    return jsonify({
        "service": "ObjectErase AI",
        "status": "online"
    })


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "sam2": "configuration required",
        "propainter": "configuration required"
    })


def extract_frames(video_path, frames_dir):
    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Could not open the uploaded video.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0 or width <= 0 or height <= 0 or count <= 0:
        cap.release()
        raise ValueError("Invalid video properties.")

    if count / fps > MAX_VIDEO_SECONDS:
        cap.release()
        raise ValueError(
            f"Video must be no longer than {MAX_VIDEO_SECONDS} seconds."
        )

    frames_dir.mkdir(parents=True, exist_ok=True)

    index = 0

    while True:
        success, frame = cap.read()

        if not success:
            break

        frame_path = frames_dir / f"{index:08d}.png"

        if not cv2.imwrite(str(frame_path), frame):
            cap.release()
            raise RuntimeError("Could not save extracted frame.")

        index += 1

    cap.release()

    return {
        "fps": fps,
        "width": width,
        "height": height,
        "count": index
    }


def validate_box(box, width, height):
    if not isinstance(box, list) or len(box) != 4:
        raise ValueError("Box must contain four coordinates.")

    if any(not isinstance(v, (int, float)) for v in box):
        raise ValueError("Box coordinates must be numbers.")

    x1, y1, x2, y2 = map(int, box)

    if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
        raise ValueError("Selection is outside the video frame.")

    return [x1, y1, x2, y2]


def preserve_audio(original, processed, final):
    command = [
        "ffmpeg", "-y",
        "-i", str(processed),
        "-i", str(original),
        "-map", "0:v:0",
        "-map", "1:a:0?",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        str(final)
    ]

    subprocess.run(
        command,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        timeout=300
    )


@app.post("/api/process")
def process_video():
    job = uuid.uuid4().hex
    job_dir = TEMP_DIR / job
    job_dir.mkdir(parents=True, exist_ok=True)

    video_path = job_dir / "input_video"
    frames_dir = job_dir / "frames"
    masks_dir = job_dir / "masks"

    try:
        if "video" not in request.files:
            return jsonify(success=False, error="Video is required."), 400

        upload = request.files["video"]

        if not upload.filename:
            return jsonify(success=False, error="Invalid video filename."), 400

        upload.save(video_path)

        try:
            box = json.loads(request.form["box"])
            start_frame = int(request.form["frame_index"])
        except Exception:
            return jsonify(
                success=False,
                error="Invalid selection information."
            ), 400

        info = extract_frames(video_path, frames_dir)

        if start_frame < 0 or start_frame >= info["count"]:
            return jsonify(success=False, error="Invalid selected frame."), 400

        box = validate_box(box, info["width"], info["height"])

        # Track selected object through the video.
        tracker = SAM2Tracker()
        masks = tracker.track(frames_dir, start_frame, box)

        if not masks:
            raise RuntimeError("SAM 2 did not produce object masks.")

        masks_dir.mkdir(exist_ok=True)

        for index, mask in masks.items():
            mask = np.asarray(mask, dtype=np.uint8) * 255

            if mask.shape != (info["height"], info["width"]):
                mask = cv2.resize(
                    mask,
                    (info["width"], info["height"]),
                    interpolation=cv2.INTER_NEAREST
                )

            mask_path = masks_dir / f"{index:08d}.png"

            if not cv2.imwrite(str(mask_path), mask):
                raise RuntimeError("Could not save tracking mask.")

        # Run temporal video inpainting.
        propainter = ProPainterRunner()

        result_dir = OUTPUT_DIR / job
        result_dir.mkdir(exist_ok=True)

        propainter.run(
            frames_dir,
            masks_dir,
            result_dir
        )

        # This point is reached only when ProPainter integration
        # has been implemented for the installed version.
        raise RuntimeError(
            "Configure the ProPainter output video and audio muxing "
            "before enabling downloads."
        )

    except (SAM2NotConfigured, ProPainterNotConfigured) as exc:
        return jsonify(success=False, error=str(exc)), 503

    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400

    except Exception as exc:
        app.logger.exception("Processing failed")
        return jsonify(success=False, error=str(exc)), 500

    finally:
        shutil.rmtree(job_dir, ignore_errors=True)


@app.get("/outputs/<path:filename>")
def download_output(filename):
    return send_from_directory(
        OUTPUT_DIR,
        filename,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000"))
    )
