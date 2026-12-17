"""Check the generated scratch VO: transcribe every line with faster-whisper and flag lines that don't match the script.
Run with the cinema venv:  cinema-env\\Scripts\\python.exe -I vo_check.py
Writes 04 Voiceover/Generated scratch/vo_check.txt and prints the flagged lines as SHOT_NN (redo them with vo_generate.py --only ... --redo)."""
import difflib, json, os, re, sys
os.environ.setdefault("HF_HOME", r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\hf-cache")
from faster_whisper import WhisperModel
import wave, numpy as np
def load16(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; sr = w.getframerate()
    n = int(len(a) * 16000 / sr); return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)

VO = r"S:\ACViO\Why Every Bollywood Hit Is Now a Remix\04 Voiceover\Generated scratch"
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()

def main():
    shots = json.load(open(os.path.join(VO, "vo_lines_v5.json"), encoding="utf-8"))
    m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)
    rows, bad = [], []
    for s in shots:
        n = 0
        for it in s["items"]:
            if it[0] != "say": continue
            n += 1; f = os.path.join(VO, "lines_paced", f"{s['id']}_{n:02d}.wav")
            if not os.path.exists(f): bad.append((f"{s['id']}_{n:02d}", 0, "MISSING", it[2])); continue
            segs, info = m.transcribe(load16(f), beam_size=1, language="en", vad_filter=False)
            heard = " ".join(x.text for x in segs).strip()
            r = difflib.SequenceMatcher(None, norm(it[2]), norm(heard)).ratio()
            spw = info.duration * 0.92 / max(1, len(it[2].split()))
            rows.append(f"{s['id']}_{n:02d}\t{r:.2f}\t{info.duration:5.1f}s\t{it[2]}\t|\t{heard}")
            if r < 0.75 or spw > 0.75: bad.append((f"{s['id']}_{n:02d}", r, f"{info.duration:.1f}s", heard))
    open(os.path.join(VO, "vo_check.txt"), "w", encoding="utf-8").write("\n".join(rows))
    print(f"{len(rows)} lines checked, {len(bad)} flagged")
    for b in bad: print(*b, sep="  |  ")
    print("REDO:", ",".join(b[0] for b in bad))

if __name__ == "__main__":
    sys.exit(main())
