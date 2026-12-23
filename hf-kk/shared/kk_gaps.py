"""Hear short pieces again where the word timing has gaps. Usage: cinema-env python shared/kk_gaps.py <vocals.wav> a-b a-b ..."""
import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
import ctranslate2; dev="cuda" if ctranslate2.get_cuda_device_count() else "cpu"
m=WhisperModel("large-v3",device=dev,compute_type="int8_float16" if dev=="cuda" else "int8")
for sp in sys.argv[2:]:
    a,b=map(float,sp.split("-"))
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
    r=np.sqrt((x**2).mean()) if len(x) else 0
    seg,_=m.transcribe(x,language="kn",word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    print(sp,f"{20*np.log10(r+1e-6):.0f}dB"," ".join(f"{a+w.start:.2f}-{a+w.end:.2f}:{w.word.strip()}" for s in seg for w in (s.words or [])),flush=True)
