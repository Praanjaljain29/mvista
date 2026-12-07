"""
VISTA video preprocessing utilities.

Provides frame extraction and temporal chunking helpers used by the
Experiment 10 video-memory pipeline.
"""

from __future__ import annotations

from PIL import Image
import cv2


def extract_frames_at_timestamps(
    video_path: str,
    timestamps_sec: list[float],
    image_size: int = 256,
) -> list[Image.Image]:
    """Extract PIL images from a video at the given timestamps.

    Args:
        video_path: Absolute path to the video file.
        timestamps_sec: List of timestamps in seconds to seek to.
        image_size: Output square size in pixels (resize to image_size × image_size).

    Returns:
        List of PIL RGB images, one per requested timestamp.  Timestamps that
        cannot be decoded are silently skipped.
    """
    cap = cv2.VideoCapture(video_path)
    frames: list[Image.Image] = []

    try:
        for ts in timestamps_sec:
            cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000.0)
            ret, frame = cap.read()
            if not ret:
                continue
            # OpenCV returns BGR; convert to RGB
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb).resize(
                (image_size, image_size), Image.BILINEAR
            )
            frames.append(pil_img)
    finally:
        cap.release()

    return frames


def sample_frames_1fps(
    video_path: str,
    image_size: int = 256,
) -> list[tuple[float, Image.Image]]:
    """Extract one frame per second from a video.

    Args:
        video_path: Absolute path to the video file.
        image_size: Output square size in pixels.

    Returns:
        List of (timestamp_sec, PIL_image) pairs in chronological order.
    """
    cap = cv2.VideoCapture(video_path)
    results: list[tuple[float, Image.Image]] = []

    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 25.0  # safe fallback

        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration_sec = frame_count / fps if fps > 0 else 0.0

        second = 0.0
        while second <= duration_sec:
            cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000.0)
            ret, frame = cap.read()
            if not ret:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb).resize(
                (image_size, image_size), Image.BILINEAR
            )
            results.append((second, pil_img))
            second += 1.0
    finally:
        cap.release()

    return results


def build_temporal_chunks(
    frame_timestamps: list[float],
    chunk_size: int = 5,
    stride: int = 5,
) -> list[list[int]]:
    """Partition frame indices into non-overlapping fixed-size windows.

    The last window is padded by repeating the final index if fewer than
    ``chunk_size`` frames remain.

    Args:
        frame_timestamps: Ordered list of frame timestamps (used only for length).
        chunk_size: Number of frames per chunk (default 5).
        stride: Step between chunk starts (default 5 — non-overlapping).

    Returns:
        List of index lists, each of length ``chunk_size``.
    """
    n = len(frame_timestamps)
    chunks: list[list[int]] = []

    start = 0
    while start < n:
        indices = list(range(start, min(start + chunk_size, n)))
        # Pad the last chunk if it is shorter than chunk_size
        while len(indices) < chunk_size:
            indices.append(indices[-1])
        chunks.append(indices)
        start += stride

    return chunks
