"""Script v5 -> narration lines per shot, for the generated scratch VO and the rough cut subtitles.
Usage: python -I vo_parse.py [script.md] [out.json]
Each shot: {"id": "CH04_S01", "items": [["say", "<subtitle text>", "<text for the voice model>"], ["pause", 1.0], ...]}
Skipped: [ACV: ...] (only the user can say those), [MUSIC: ...], [SOUND: ...], italic notes, tables.
The voice text spells out years and big numbers (Chatterbox reads digits badly); subtitles keep digits."""
import json, re, sys
from pathlib import Path

FILM = Path("S:/ACViO/Why Every Bollywood Hit Is Now a Remix")
SCRIPT = Path(sys.argv[1]) if len(sys.argv) > 1 else FILM / "02 Script/Drafts/Remix_script_v5.md"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else FILM / "04 Voiceover/Generated scratch/vo_lines_v5.json"

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()

def w99(n):
    if n < 20: return ONES[n]
    t, o = divmod(n, 10); return TENS[t] + ("-" + ONES[o] if o else "")

def w999(n):
    h, r = divmod(n, 100)
    s = (ONES[h] + " hundred") if h else ""
    if r: s = (s + " and " if s else "") + w99(r)
    return s or "zero"

def words(n):
    if n == 0: return "zero"
    parts = []
    for val, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        if n >= val:
            q, n = divmod(n, val); parts.append(w999(q) + " " + name)
    if n: parts.append(w999(n) if not parts or n >= 100 else "and " + w99(n))
    return " ".join(parts)

def year(n):
    if 2000 <= n <= 2009: return "two thousand" + (" and " + ONES[n - 2000] if n > 2000 else "")
    a, b = divmod(n, 100)
    return w99(a) + " " + ("hundred" if b == 0 else ("oh " + ONES[b] if b < 10 else w99(b)))

def tts(s):
    s = re.sub(r"\s*\([A-Za-z]+(?:-[A-Za-z]+)+(?: [A-Za-z]+(?:-[A-Za-z]+)*)*\)", "", s)  # (BUR-ming-um) guides
    s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2014", ", ").replace(" - ", ", ").replace(" / ", ", ")
    s = re.sub(r"\$([\d,]+)", lambda m: words(int(m.group(1).replace(",", ""))) + " dollars", s)
    s = re.sub(r"₹\s?([\d.]+)", lambda m: m.group(1) + " rupees", s)
    s = re.sub(r"\b(\d+)\.0\b", lambda m: words(int(m.group(1))) + " point oh", s)            # Masakali 2.0
    s = re.sub(r"\b(\d+)\.(\d+)\b", lambda m: words(int(m.group(1))) + " point " + " ".join(ONES[int(d)] for d in m.group(2)), s)
    s = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: {1: "first", 2: "second", 3: "third", 27: "twenty-seventh", 21: "twenty-first"}.get(int(m.group(1)), words(int(m.group(1))) + "th"), s)
    s = re.sub(r"\b2000s\b", "two thousands", s)
    s = re.sub(r"\b(\d{4})s\b", lambda m: year(int(m.group(1))).replace("ty", "ties"), s)  # 1970s
    s = re.sub(r"\b([2-9]0)s\b", lambda m: TENS[int(m.group(1)) // 10][:-1] + "ies", s)  # 60s
    s = re.sub(r"\b(1[89]\d\d|20\d\d)\b", lambda m: year(int(m.group(1))), s)
    s = re.sub(r"\b\d{1,3}(?:,\d{3})+\b", lambda m: words(int(m.group(0).replace(",", ""))), s)
    s = re.sub(r"\b(\d+)%", lambda m: words(int(m.group(1))) + " percent", s)
    s = re.sub(r"\b\d+\b", lambda m: words(int(m.group(0))), s)
    s = s.replace("A.R. Rahman", "A. R. Rahman").replace("R.D. Burman", "R. D. Burman").replace("&", " and ").replace(".,", ".").replace("I'm ACV", "I'm A. C. V.")
    return re.sub(r"\s+", " ", s).strip()

def sub(s):
    s = re.sub(r"\s*\([A-Za-z]+(?:-[A-Za-z]+)+(?: [A-Za-z]+(?:-[A-Za-z]+)*)*\)", "", s)
    return re.sub(r"\s+", " ", s.replace("*", "").replace(" / ", " ")).strip()

def main():
    shots, cur = [], None
    for raw in SCRIPT.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = re.match(r"^###\s+(CH\d\d_S\d\d[A-Z]?)\b", line)
        if m:
            cur = {"id": m.group(1), "head": line, "items": []}; shots.append(cur); continue
        if line.startswith("## "):
            cur = None; continue          # chapter heading or the notes at the end
        if cur is None or not line: continue
        low = line.lower()
        if low == "[beat]": cur["items"].append(["pause", 1.0]); continue
        if low.startswith("[long beat]"): cur["items"].append(["pause", 2.5]); continue
        if line[0] in "[*|-#>" or line.startswith("Clock:"): continue
        cur["items"].append(["say", sub(line), tts(line)])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(shots, indent=1, ensure_ascii=False), encoding="utf-8")
    n = sum(1 for s in shots for i in s["items"] if i[0] == "say")
    print(f"{len(shots)} shots, {n} lines -> {OUT}")

if __name__ == "__main__":
    main()
