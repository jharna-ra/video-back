
import os
from pathlib import Path


class SAM2NotConfigured(RuntimeError):
    pass


class SAM2Tracker:
    def __init__(self):
        self.checkpoint = os.getenv("SAM2_CHECKPOINT", "")
        self.config = os.getenv("SAM2_CONFIG", "")
        self.predictor = None

    def load(self):
        if not self.checkpoint or not self.config:
            raise SAM2NotConfigured(
                "SAM 2 is not configured. Set SAM2_CHECKPOINT "
                "and SAM2_CONFIG to the official model files."
            )

        if not Path(self.checkpoint).is_file():
            raise SAM2NotConfigured("SAM 2 checkpoint file not found.")

        try:
            from sam2.build_sam import build_sam2_video_predictor
        except ImportError as exc:
            raise SAM2NotConfigured(
                "Install the official SAM 2 repository and its dependencies."
            ) from exc

        self.predictor = build_sam2_video_predictor(
            self.config,
            self.checkpoint
        )

        return self.predictor

    def track(self, frames_directory, start_frame, box):
        """
        SAM 2 video predictor integration.

        Requires the official SAM 2 video predictor installation.
        Returns a per-frame binary mask sequence.
        """

        predictor = self.predictor or self.load()

        state = predictor.init_state(
            video_path=str(frames_directory)
        )

        x1, y1, x2, y2 = box

        predictor.add_new_points_or_box(
            inference_state=state,
            frame_idx=start_frame,
            obj_id=1,
            box=[x1, y1, x2, y2]
        )

        masks = {}

        for frame_index, object_ids, mask_logits in predictor.propagate_in_video(state):
            if 1 not in object_ids:
                continue

            object_position = object_ids.index(1)
            mask = mask_logits[object_position]
            masks[int(frame_index)] = (
                mask.detach().cpu().numpy().squeeze() > 0
            )

        return masks
