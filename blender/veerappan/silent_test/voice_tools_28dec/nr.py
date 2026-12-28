import numpy as np, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
PRE = "aresample=48000,volume=28dB,alimiter=limit=0.7:attack=2:release=40:level=0,highpass=f=75:poles=2,"; EQ = "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=1.5,highshelf=f=10000:g=1.5,deesser=i=0.35:m=0.5:f=0.5,"; CO = "acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=2:knee=4"
SN = "asendcmd=c='0.2 afftdn sn start; 2.4 afftdn sn stop',afftdn=nr={n}:nf=-50"; G = "agate=threshold=0.012:ratio=2.2:range=0.12:attack=4:release=260:knee=4,"
V = {"none": PRE + EQ + CO, "sn12": PRE + SN.format(n=12) + "," + EQ + CO, "sn18": PRE + SN.format(n=18) + "," + EQ + CO, "sn12gate": PRE + SN.format(n=12) + "," + EQ + G + CO, "nf36": PRE + "afftdn=nr=14:nf=-36," + EQ + CO}
def run(k): x = np.frombuffer(subprocess.run([FF, "-v", "error", "-t", "150", "-i", S + "raw_v7.wav", "-af", V[k], "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); return k, x
R = dict(ThreadPoolExecutor(3).map(run, V)); h = 2400; x0 = R["none"]; e0 = 20 * np.log10(np.sqrt((x0[:len(x0) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); room = np.where(e0 < np.percentile(e0, 25))[0]; voice = np.where(e0 > np.percentile(e0, 80))[0]; f = np.fft.rfftfreq(h, 1 / 48000); w = np.hanning(h)
def sp(x, I): return np.mean([np.abs(np.fft.rfft(x[i * h:i * h + h] * w)) ** 2 for i in I], 0)
B = ((75, 300), (300, 1000), (1000, 3000), (3000, 6000), (6000, 12000))
for k, x in R.items():
    e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); print(f"{k:9s} room {np.median(e[room]):6.1f} voice {np.median(e[voice]):6.1f} between {np.median(e[voice]) - np.median(e[room]):5.1f} | voice per band against 'none':", [round(float(10 * np.log10(sp(x, voice)[(f >= a) & (f < b)].mean() / sp(x0, voice)[(f >= a) & (f < b)].mean())), 1) for a, b in B], "| room per band:", [round(float(10 * np.log10(sp(x, room)[(f >= a) & (f < b)].mean() / sp(x0, room)[(f >= a) & (f < b)].mean())), 1) for a, b in B])
