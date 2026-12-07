import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


class FFmpegError(Exception):
    pass


def extract_metadata(video_path: str, ffprobe_path: str = "ffprobe") -> dict:
    """Run ffprobe and return a metadata dict for the video."""
    cmd = [
        ffprobe_path,
        "-v", "quiet",
        "-print_format", "json",
        "-show_streams",
        "-show_format",
        video_path,
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        logger.error("ffprobe failed for %s: %s", video_path, exc.stderr)
        raise FFmpegError(f"ffprobe failed: {exc.stderr}") from exc
    except FileNotFoundError as exc:
        logger.error("ffprobe not found: %s", exc)
        raise FFmpegError("ffprobe executable not found") from exc

    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    # Defaults
    duration: float | None = None
    width: int | None = None
    height: int | None = None
    fps: float | None = None
    codec: str | None = None
    has_audio = False
    container_format: str | None = fmt.get("format_name")
    size_bytes: int = int(fmt.get("size", 0))

    if fmt.get("duration"):
        try:
            duration = float(fmt["duration"])
        except ValueError:
            pass

    for stream in streams:
        codec_type = stream.get("codec_type", "")
        if codec_type == "video" and codec is None:
            codec = stream.get("codec_name")
            width = stream.get("width")
            height = stream.get("height")
            # Derive fps from r_frame_rate fraction e.g. "30000/1001"
            r_frame_rate = stream.get("r_frame_rate", "")
            if "/" in r_frame_rate:
                try:
                    num, den = r_frame_rate.split("/")
                    den_val = int(den)
                    fps = int(num) / den_val if den_val else None
                except (ValueError, ZeroDivisionError):
                    fps = None
            # Fallback to avg_frame_rate
            if fps is None:
                avg = stream.get("avg_frame_rate", "")
                if "/" in avg:
                    try:
                        num, den = avg.split("/")
                        den_val = int(den)
                        fps = int(num) / den_val if den_val else None
                    except (ValueError, ZeroDivisionError):
                        fps = None
            # Stream-level duration fallback
            if duration is None and stream.get("duration"):
                try:
                    duration = float(stream["duration"])
                except ValueError:
                    pass
        elif codec_type == "audio":
            has_audio = True

    return {
        "duration": duration,
        "width": width,
        "height": height,
        "fps": fps,
        "codec": codec,
        "has_audio": has_audio,
        "container_format": container_format,
        "size_bytes": size_bytes,
    }


def generate_thumbnails(
    video_path: str,
    video_id: int,
    data_dir: str,
    duration: float,
    ffmpeg_path: str = "ffmpeg",
) -> list[str]:
    """Extract frames at 0%, 25%, 50%, 75% of duration. Returns list of paths."""
    out_dir = Path(data_dir) / "thumbnails" / str(video_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    timestamps = [0.0, duration * 0.25, duration * 0.50, duration * 0.75]
    paths: list[str] = []

    for i, ts in enumerate(timestamps):
        output_path = str(out_dir / f"thumb_{i}.jpg")
        cmd = [
            ffmpeg_path,
            "-ss", str(ts),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",
            output_path,
            "-y",
        ]
        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            paths.append(output_path)
        except subprocess.CalledProcessError as exc:
            logger.error("ffmpeg thumbnail failed at ts=%s: %s", ts, exc.stderr)
            raise FFmpegError(f"ffmpeg thumbnail generation failed: {exc.stderr}") from exc
        except FileNotFoundError as exc:
            logger.error("ffmpeg not found: %s", exc)
            raise FFmpegError("ffmpeg executable not found") from exc

    return paths


def generate_preview_strip(
    video_path: str,
    video_id: int,
    data_dir: str,
    duration: float,
    ffmpeg_path: str = "ffmpeg",
) -> str:
    """Generate a 320px-wide preview image at the midpoint. Returns path."""
    out_dir = Path(data_dir) / "previews" / str(video_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = str(out_dir / "preview.jpg")

    cmd = [
        ffmpeg_path,
        "-ss", str(duration / 2),
        "-i", video_path,
        "-vframes", "1",
        "-vf", "scale=320:-1",
        "-q:v", "5",
        output_path,
        "-y",
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as exc:
        logger.error("ffmpeg preview failed: %s", exc.stderr)
        raise FFmpegError(f"ffmpeg preview generation failed: {exc.stderr}") from exc
    except FileNotFoundError as exc:
        logger.error("ffmpeg not found: %s", exc)
        raise FFmpegError("ffmpeg executable not found") from exc

    return output_path
