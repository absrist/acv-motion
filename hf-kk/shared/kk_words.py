"""Word times from separated vocals. Usage: kk_words.py <vocals.wav> <out_vwords.json> [prompt.txt]"""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
import ctranslate2; dev = "cuda" if ctranslate2.get_cuda_device_count() else "cpu"
m = WhisperModel("large-v3", device=dev, compute_type="int8_float16" if dev == "cuda" else "int8")
prompt = open(sys.argv[3], encoding="utf-8").read() if len(sys.argv) > 3 else None
seg, info = m.transcribe(np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32), language="kn", word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=prompt, vad_filter=False)
out = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text, "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]} for s in seg]
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
for s in out: print(s["start"], s["end"], s["text"][:90])
