"""Scratch narration for the remix film rough cut, in the user's cloned voice (Chatterbox, RTX 3060).
Run with the voice venv:
  ACV-CLAUDE-Tools\\voice-env\\Scripts\\python.exe -I vo_generate.py [vo_lines.json] [--only CH04_S01,CH04_S02] [--redo]
Reads vo_lines_v5.json (from vo_parse.py), writes one wav per spoken line to
  04 Voiceover/Generated scratch/lines/<SHOT>_<NN>.wav   (skips lines already on disk unless --redo)
Settings = the user's pick (working notes 2026-12-16): reference B, cfg 0.2, exaggeration 0.4.
This is a SCRATCH voice for timing the rough cut; the film is narrated by the user himself."""
import argparse, json, os, sys, time
os.environ.setdefault("HF_HOME", r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\hf-cache")
import torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS

FILM = r"S:\ACViO\Why Every Bollywood Hit Is Now a Remix"
REF = r"S:\ACViO\Assets\_Channel Assets\Voice\ACVIO_voice_ref_B.wav"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lines", nargs="?", default=os.path.join(FILM, r"04 Voiceover\Generated scratch\vo_lines_v5.json"))
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--fix", default="", help="exact lines to redo, e.g. CH04_S03_02,CH05_S01_01")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--exag", type=float, default=0.4)
    ap.add_argument("--cfg", type=float, default=0.2)
    a = ap.parse_args()
    shots = json.load(open(a.lines, encoding="utf-8"))
    only = {s for s in a.only.split(",") if s}
    outdir = os.path.join(os.path.dirname(a.lines), "lines"); os.makedirs(outdir, exist_ok=True)
    todo = [(s["id"], n, it[2]) for s in shots if not only or s["id"] in only
            for n, it in enumerate([i for i in s["items"] if i[0] == "say"], 1)]
    want = {l for l in a.fix.split(",") if l}
    if want: todo = [x for x in todo if f"{x[0]}_{x[1]:02d}" in want]
    else: todo = [x for x in todo if a.redo or not os.path.exists(os.path.join(outdir, f"{x[0]}_{x[1]:02d}.wav"))]
    print(f"{len(todo)} lines to make", flush=True)
    if not todo: return
    model = ChatterboxTTS.from_pretrained(device="cuda")
    model.prepare_conditionals(REF, exaggeration=a.exag)
    t0 = time.time()
    for k, (sid, n, text) in enumerate(todo, 1):
        torch.manual_seed(a.seed + n)
        wav = model.generate(text, exaggeration=a.exag, cfg_weight=a.cfg, temperature=0.75)
        ta.save(os.path.join(outdir, f"{sid}_{n:02d}.wav"), wav, model.sr)
        el = time.time() - t0
        print(f"[{k}/{len(todo)}] {sid}_{n:02d} {wav.shape[-1] / model.sr:4.1f}s  eta {el / k * (len(todo) - k) / 60:4.1f} min  {text}", flush=True)
    print("done", flush=True)

if __name__ == "__main__":
    sys.exit(main())
