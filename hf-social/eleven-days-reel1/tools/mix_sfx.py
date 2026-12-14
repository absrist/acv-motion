# Places the earshot effects on their frames and mixes them into assets/media/sfx.wav (84 s).
# Each cue: (file, start_s, gain_dB). start = picture moment minus the file's peak time (see manifest).
import subprocess
CUES = [
  ("whoosh_1", 16.69, -11), ("thump_1", 20.30, 0), ("thump_2", 24.72, -1),   # into the Alice web; affair link; intelligence node
  ("hit_1", 29.99, -3),                                                       # RESIGNED
  ("tick_1", 37.61, -5), ("tick_2", 37.75, -5),                               # DAY 04, 08
  ("tick_3", 48.60, -5), ("tick_4", 51.77, -3),                               # DAY 10, 11
  ("thump_3", 56.06, -2),                                                     # the check mark, UNANIMOUS
  ("whoosh_2", 72.49, -11), ("hit_2", 75.59, -7), ("hit_1", 78.27, -2),       # into ONE / ELEVEN
  ("logo", 80.09, 0),                                                         # end card
]
args, parts = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"], []
for i, (f, t, g) in enumerate(CUES):
    args += ["-i", f"assets/sfx/{f}.wav"]
    ms = int(round(t * 1000))
    parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[a{i}]")
mix = "".join(f"[a{i}]" for i in range(len(CUES)))
fc = ";".join(parts) + f";{mix}amix=inputs={len(CUES)}:normalize=0,apad=whole_dur=84,atrim=0:84[out]"
args += ["-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le", "assets/media/sfx.wav"]
subprocess.run(args, check=True)
print("ok", len(CUES), "cues")
