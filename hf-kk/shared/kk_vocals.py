"""Separate vocals with torchaudio HDemucs (MUSDB-HQ+), then list sung phrases.
Usage: ComfyUI venv python -I kk_vocals.py <song.mp3> <out_prefix>
Writes <out_prefix>_vocals.wav and <out_prefix>_phrases.json (start, end, rms of each sung phrase)."""
import sys, glob, os, subprocess, json
import numpy as np, torch, torchaudio
from torchaudio.pipelines import HDEMUCS_HIGH_MUSDB_PLUS as BUNDLE

ff = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin\ffmpeg.exe"))[0]
src, pre = sys.argv[1], sys.argv[2]
SR = BUNDLE.sample_rate
raw = subprocess.run([ff, "-v", "error", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
wav = torch.from_numpy(np.frombuffer(raw, dtype=np.float32).copy()).view(-1, 2).T  # (2, n)
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = BUNDLE.get_model().to(dev).eval()
ref = wav.mean(0)
mix = (wav - ref.mean()) / ref.std()
seg, ov = 10 * SR, int(0.1 * 10 * SR)
n = mix.shape[1]
out = torch.zeros(4, 2, n)
fade = torchaudio.transforms.Fade(fade_in_len=0, fade_out_len=ov, fade_shape="linear")
start, end = 0, seg + ov
with torch.no_grad():
    while start < n - ov:
        chunk = mix[:, start:min(end, n)].unsqueeze(0).to(dev)
        y = model(chunk)[0].cpu()
        y = fade(y)
        out[:, :, start:start + y.shape[-1]] += y
        if start == 0:
            fade.fade_in_len = ov; start += seg - ov
        else:
            start += seg
        end += seg
        if end >= n: fade.fade_out_len = 0
out = out * ref.std() + ref.mean()
voc = out[BUNDLE.sources.index("vocals") if hasattr(BUNDLE, "sources") else 3]
src_names = model.sources
voc = out[src_names.index("vocals")]
subprocess.run([ff, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", pre + "_vocals.wav"],
               input=voc.T.contiguous().numpy().astype(np.float32).tobytes(), check=True)
# phrases from the vocal envelope
v = voc.mean(0).numpy()
hop = SR // 50  # 20 ms
frames = len(v) // hop
rms = np.sqrt((v[:frames * hop].reshape(frames, hop) ** 2).mean(1) + 1e-12)
db = 20 * np.log10(rms)
thr = np.percentile(db, 90) - 24
on = db > thr
# close gaps < 250 ms, drop blips < 200 ms
def runs(mask):
    r, s = [], None
    for i, m in enumerate(mask):
        if m and s is None: s = i
        if not m and s is not None: r.append([s, i]); s = None
    if s is not None: r.append([s, len(mask)])
    return r
rr = runs(on)
merged = []
for a, b in rr:
    if merged and a - merged[-1][1] < 13: merged[-1][1] = b
    else: merged.append([a, b])
phr = [{"start": round(a * 0.02, 2), "end": round(b * 0.02, 2), "db": round(float(db[a:b].mean()), 1)}
       for a, b in merged if b - a >= 10]
json.dump({"threshold_db": round(float(thr), 1), "phrases": phr}, open(pre + "_phrases.json", "w"), indent=0)
print(pre, len(phr), "phrases")
