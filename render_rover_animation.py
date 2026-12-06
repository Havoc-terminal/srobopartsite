import glob
import math
import subprocess
import time
import numpy as np


def load_frames(pattern="frames/frame_*.jpg"):
    """Load the image sequence into memory via FFmpeg raw RGB pipe."""
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No frames matched {pattern}")

    count = len(files)
    print(f"Loading {count} frames via FFmpeg...")
    cmd = [
        "ffmpeg",
        "-v", "error",
        "-i", "frames/frame_%04d.jpg",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "pipe:1",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    raw = proc.stdout.read()
    proc.wait()

    frames = np.frombuffer(raw, dtype=np.uint8).reshape((count, 1080, 1920, 3))
    print(f"Loaded {count} frames ({frames.nbytes / 1e6:.1f} MB).")
    return frames


def ease_in_out_sine(t):
    t = max(0.0, min(1.0, t))
    return 0.5 * (1.0 - math.cos(math.pi * t))


def render_video(frames, fps=60, output_name="rover_exploded_60fps.mp4"):
    """Render an eased exploded-view MP4 from the loaded frame sequence."""
    t_start_hold = 1.2
    t_disassembly = 8.0
    t_end_hold = 2.5

    total_duration = t_start_hold + t_disassembly + t_end_hold
    total_frames = int(round(total_duration * fps))
    num_unique = len(frames)

    print(f"\nRendering {output_name} ({fps} FPS, {total_duration:.1f}s, {total_frames} frames)")

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", "1920x1080",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "-",
        "-vf", "eq=contrast=1.03:brightness=-0.008:saturation=1.02",
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        output_name,
    ]

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    start_time = time.time()

    for i in range(total_frames):
        t = i / float(fps)

        if t < t_start_hold:
            progress = t / t_start_hold
            f_orbit = progress * 1.5
            f_low = int(math.floor(f_orbit))
            f_high = min(2, f_low + 1)
            alpha = f_orbit - f_low
            w1 = int(round(alpha * 256))
            w0 = 256 - w1
            out_frame = ((frames[f_low].astype(np.uint16) * w0 + frames[f_high].astype(np.uint16) * w1) >> 8).astype(np.uint8)

        elif t < (t_start_hold + t_disassembly):
            disasm_t = (t - t_start_hold) / t_disassembly
            ease_prog = ease_in_out_sine(disasm_t)

            exact_f = 1.0 + ease_prog * (num_unique - 2.0)
            f_low = int(math.floor(exact_f))
            f_high = min(num_unique - 1, f_low + 1)
            alpha = exact_f - f_low

            if alpha < 0.001:
                out_frame = frames[f_low]
            elif alpha > 0.999:
                out_frame = frames[f_high]
            else:
                w1 = int(round(alpha * 256))
                w0 = 256 - w1
                out_frame = ((frames[f_low].astype(np.uint16) * w0 + frames[f_high].astype(np.uint16) * w1) >> 8).astype(np.uint8)

        else:
            hold_t = (t - t_start_hold - t_disassembly) / t_end_hold
            breath = math.sin(2.0 * math.pi * hold_t)
            base_frame = frames[num_unique - 1]
            factor = 1.0 + 0.012 * breath
            out_frame = np.clip(base_frame.astype(np.float32) * factor, 0, 255).astype(np.uint8)

        proc.stdin.write(out_frame.tobytes())

        if i % (fps * 2) == 0:
            print(f"  Progress: {i}/{total_frames} frames ({t:.1f}s / {total_duration:.1f}s)")

    proc.stdin.close()
    proc.wait()
    elapsed = time.time() - start_time
    print(f"Finished {output_name} in {elapsed:.2f}s ({total_frames / elapsed:.1f} fps).")


if __name__ == "__main__":
    sequence = load_frames()
    render_video(sequence, fps=60, output_name="robotic_rover_exploded_cinematic_60fps.mp4")
    render_video(sequence, fps=120, output_name="robotic_rover_exploded_cinematic_120fps.mp4")
