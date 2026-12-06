import os
import time
import math
import subprocess
import numpy as np

def load_all_frames():
    print("Loading 96 unique cleaned frames via FFmpeg pipe...")
    cmd = 'ffmpeg -v error -i cleaned_unique_frames/frame_%04d.jpg -f rawvideo -pix_fmt rgb24 pipe:1'
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, shell=True)
    raw = proc.stdout.read()
    proc.wait()
    frames = np.frombuffer(raw, dtype=np.uint8).reshape((96, 1080, 1920, 3))
    print(f"Loaded {len(frames)} frames into memory ({frames.nbytes / 1e6:.1f} MB).")
    return frames

def harmonic_ease(t):
    """Sinusoidal ease-in-out: quintessential weightless zero-g drift curve."""
    t = max(0.0, min(1.0, t))
    return 0.5 * (1.0 - math.cos(math.pi * t))

def render_animation(fps=60, output_name="robotic_rover_exploded_cinematic_60fps.mp4", frames=None):
    t_start_hold = 1.2      # Opening hero hold duration (seconds)
    t_disassembly = 8.0     # Weightless slow-motion disassembly (seconds)
    t_end_hold = 2.5        # Final exploded breathing hold (seconds)
    
    total_duration = t_start_hold + t_disassembly + t_end_hold  # 11.7 seconds
    total_frames = int(round(total_duration * fps))
    num_unique = len(frames) # 96
    
    print(f"\n=======================================================")
    print(f" Rendering {output_name}")
    print(f" Target: {fps} FPS | Duration: {total_duration:.1f}s | Frames: {total_frames}")
    print(f"=======================================================")
    
    # FFmpeg encoder process with high-profile H.264
    ffmpeg_cmd = [
        'ffmpeg', '-y',
        '-f', 'rawvideo',
        '-vcodec', 'rawvideo',
        '-s', '1920x1080',
        '-pix_fmt', 'rgb24',
        '-r', str(fps),
        '-i', '-',
        # Controlled color grade: deep velvety studio black pedestal, rim pop
        '-vf', 'eq=contrast=1.03:brightness=-0.008:saturation=1.02',
        '-c:v', 'libx264',
        '-preset', 'slow',
        '-crf', '16',
        '-pix_fmt', 'yuv420p',
        output_name
    ]
    
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    sw = time.time()
    
    for i in range(total_frames):
        t = i / float(fps)
        
        if t < t_start_hold:
            # Phase 1: Opening hero hold on assembled rover
            # Subtle rim highlight tracing
            progress = t / t_start_hold
            # Gently blend through first 2 frames for subtle camera orbit
            f_orbit = progress * 1.5
            f_low = int(math.floor(f_orbit))
            f_high = min(2, f_low + 1)
            alpha = f_orbit - f_low
            w1 = int(round(alpha * 256))
            w0 = 256 - w1
            out_frame = ((frames[f_low].astype(np.uint16) * w0 + frames[f_high].astype(np.uint16) * w1) >> 8).astype(np.uint8)
            
        elif t < (t_start_hold + t_disassembly):
            # Phase 2: Weightless slow-motion disassembly
            disasm_t = (t - t_start_hold) / t_disassembly
            ease_prog = harmonic_ease(disasm_t)
            
            # Map ease_prog to frame indices from 1 to 95
            exact_f = 1.0 + ease_prog * (num_unique - 1 - 1.0)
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
            # Phase 3: Final exploded view hold with gentle breathing
            hold_t = (t - t_start_hold - t_disassembly) / t_end_hold
            breath = math.sin(2.0 * math.pi * hold_t)
            base_frame = frames[num_unique - 1]
            # Breathing highlight: subtle specular pulse (+/- 1.2%)
            factor = 1.0 + 0.012 * breath
            out_frame = np.clip(base_frame.astype(np.float32) * factor, 0, 255).astype(np.uint8)
                
        proc.stdin.write(out_frame.tobytes())
        
        if i % (fps * 2) == 0:
            print(f"  Progress: {i}/{total_frames} frames ({t:.1f}s / {total_duration:.1f}s)...")
            
    proc.stdin.close()
    proc.wait()
    elapsed = time.time() - sw
    print(f"Successfully rendered {output_name} in {elapsed:.2f}s ({total_frames / elapsed:.1f} fps).\n")

if __name__ == "__main__":
    frames = load_all_frames()
    render_animation(fps=60, output_name="robotic_rover_exploded_cinematic_60fps.mp4", frames=frames)
    render_animation(fps=120, output_name="robotic_rover_exploded_cinematic_120fps.mp4", frames=frames)
