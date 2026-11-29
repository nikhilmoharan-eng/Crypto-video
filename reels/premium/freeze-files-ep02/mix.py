"""Mix voice-over + music bed + SFX for Freeze Files EP 02 and mux with the HyperFrames render."""
import subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/explainer-reel/engine"))
import audio as AU

HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 81.9
EV = [(t - 0.05, "whoosh", .4) for t in (14.6, 31.0, 39.7, 47.0, 56.5, 64.4, 73.0)] + [
      (0.2, "riser", .3), (3.25, "hit", .7), (5.18, "whoosh", .4), (12.9, "pop", .4), (13.3, "pop", .4), (13.7, "pop", .4), (15.39, "chime", .5),
      (22.0, "pop", .4), (23.34, "pop", .4), (25.46, "thud", .7), (27.6, "chime", .6), (32.07, "chime", .5), (33.73, "pop", .4), (35.0, "hit", .5),
      (36.93, "pop", .4), (37.6, "pop", .4), (38.2, "pop", .4), (40.8, "chime", .5), (42.44, "hit", .5), (43.2, "hit", .5), (45.87, "thud", 1.0),
      (51.7, "chime", .5), (53.95, "pop", .5), (59.9, "pop", .5), (61.72, "chime", .5), (71.3, "thud", .8), (76.3, "chime", .6), (80.44, "tick", .6)]

vo, sr = sf.read(os.path.join(HERE, "voiceover.wav"), dtype="float32")
if vo.ndim > 1: vo = vo.mean(1)
n = int(DUR * AU.SR)
v = np.zeros(n, np.float32); v[:min(n, len(vo))] = vo[:n]
fx = np.zeros(n + AU.SR, np.float32)
rng = np.random.default_rng(4)
for t, k, g in EV:
    AU.place(fx, AU.sfx(k, rng), t, g)
mb = AU.music_bed(DUR + 0.5, bpm=96, mood="tense")[:n]
from scipy.ndimage import maximum_filter1d, uniform_filter1d
env = uniform_filter1d(maximum_filter1d(np.abs(v), int(0.05 * AU.SR)), int(0.2 * AU.SR))
duck = 1 - 0.45 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
out = v * 1.0 + fx[:n] * 0.5 + mb * duck * 0.6
out = out / (np.abs(out).max() + 1e-9) * 0.89
sf.write(os.path.join(HERE, "mix.wav"), np.stack([out, out], 1), AU.SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "video_silent.mp4"), "-i", os.path.join(HERE, "mix.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                "-ar", "48000", "-shortest", "-movflags", "+faststart", os.path.join(HERE, "freeze-files-ep02.mp4")], check=True)
print("done")
