import socket
import struct
import time
from pathlib import Path
import numpy as np
from PIL import Image, ImageSequence

ESP32_IP = "192.168.178.61" #"192.168.178.183"
ESP32_PORT = 4210
WIDTH = 64
HEIGHT = 64
CHUNK_RGB_BYTES = 1200  # 400 pixels per chunk
DEFAULT_FPS = 20

# Choose pixel-art resampling ("nearest") or smooth ("lanczos")
PIXEL_ART = True
RESAMPLE = Image.Resampling.NEAREST if PIXEL_ART else Image.Resampling.LANCZOS


def load_media_frames(path_str: str, fallback_fps: float = DEFAULT_FPS):
    """
    Returns a list of (rgb_uint8_64x64_array, duration_seconds) tuples.
    Works for both static images (PNG, JPG) and animated GIFs.
    """
    path = Path(path_str)
    frames = []

    with Image.open(path) as im:
        is_animated = getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1
        iterator = ImageSequence.Iterator(im) if is_animated else [im]

        for raw_frame in iterator:
            rgba = raw_frame.convert("RGBA")
            # Composite over solid black so transparent areas become (0, 0, 0)
            black_bg = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
            composited = Image.alpha_composite(black_bg, rgba).convert("RGB")

            if composited.size != (WIDTH, HEIGHT):
                composited = composited.resize((WIDTH, HEIGHT), RESAMPLE)

            arr = np.asarray(composited, dtype=np.uint8)  # shape: (64, 64, 3)

            if is_animated:
                duration_ms = raw_frame.info.get("duration", im.info.get("duration", int(1000 / fallback_fps)))
                # Match common browser/player behavior for very small GIF delays
                if duration_ms <= 10:
                    duration_ms = 100
                delay = max(duration_ms / 1000.0, 0.005)
            else:
                delay = 1.0 / fallback_fps

            frames.append((arr, delay))

    return frames


def stream_frames_udp(media_path: str, loop: bool = True):
    frames = load_media_frames(media_path)
    if not frames:
        raise ValueError(f"No frames loaded from {media_path}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    total_bytes = WIDTH * HEIGHT * 3
    total_chunks = (total_bytes + CHUNK_RGB_BYTES - 1) // CHUNK_RGB_BYTES

    header_struct = struct.Struct("!BBBB")  # msg_type, frame_id, chunk_idx, total_chunks
    packet_buf = bytearray(header_struct.size + CHUNK_RGB_BYTES)
    packet_view = memoryview(packet_buf)

    frame_id = 0
    next_time = time.monotonic()

    try:
        while True:
            for rgb_array, delay in frames:
                now = time.monotonic()
                if now < next_time:
                    time.sleep(next_time - now)
                    now = time.monotonic()

                frame_view = memoryview(rgb_array).cast("B")

                for chunk_idx in range(total_chunks):
                    start = chunk_idx * CHUNK_RGB_BYTES
                    end = min(start + CHUNK_RGB_BYTES, total_bytes)
                    chunk_len = end - start

                    header_struct.pack_into(packet_buf, 0, 0x01, frame_id, chunk_idx, total_chunks)
                    packet_view[header_struct.size : header_struct.size + chunk_len] = frame_view[start:end]
                    sock.sendto(packet_view[: header_struct.size + chunk_len], (ESP32_IP, ESP32_PORT))
                    time.sleep(0.0005)  # 0.5 ms pause between chunks (~5.5 ms total across 11 chunks)

                frame_id = (frame_id + 1) & 0xFF
                next_time += delay
                if next_time < now - delay:
                    next_time = now + delay

            if not loop:
                break
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()