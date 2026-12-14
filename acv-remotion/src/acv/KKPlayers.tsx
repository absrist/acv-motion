// Kannada Klub lofi players: one structure, many looks.
// Every skin shows the same five things in the bottom-left corner: art, Kannada title, English title + subtitle,
// progress with times, and a visualizer driven by the song. The skin only changes how they are drawn.
import React from "react";
import { Img, staticFile } from "remotion";
import { loadFont as loadBaloo } from "@remotion/google-fonts/BalooTamma2";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";

const kn = loadBaloo("normal", { weights: ["600", "700"], subsets: ["kannada", "latin"] }).fontFamily;
const ui = loadInter("normal", { weights: ["400", "500", "600", "700", "800"], subsets: ["latin"] }).fontFamily;
const hand = loadCaveat("normal", { weights: ["500", "700"], subsets: ["latin"] }).fontFamily;
const mono = loadMono("normal", { weights: ["400", "600"], subsets: ["latin"] }).fontFamily;

export type SkinName = "glass" | "cassette" | "vinyl" | "radio" | "ipod" | "ticket" | "minimal" | "polaroid" | "nowbar" | "notebook" | "film" | "widget";

export type SkinProps = {
  frame: number;
  t: number;
  dur: number;
  progress: number;
  bars: number[]; // 0..1, 22 bands
  bass: number; // 0..1
  art: string;
  titleKn: string;
  titleEn: string;
  subtitle: string;
  accent: string;
};

// Kannada titles vary a lot in length: shrink the size for long ones so they stay on one line.
const fit = (title: string, base: number, chars = 12) => Math.round(base * Math.min(1, chars / Math.max(1, [...title].length)));
const one: React.CSSProperties = { whiteSpace: "nowrap" };

const fmt = (s: number) => {
  const x = Math.max(0, Math.floor(s));
  return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, "0")}`;
};

const Bars: React.FC<{ v: number[]; color: string; w?: number; h?: number; gap?: number; min?: number; radius?: number }> = ({ v, color, w = 5, h = 34, gap = 3, min = 3, radius = 3 }) => (
  <div style={{ display: "flex", alignItems: "flex-end", gap, height: h }}>
    {v.map((x, i) => <div key={i} style={{ width: w, height: min + x * (h - min), borderRadius: radius, background: color }} />)}
  </div>
);

const Track: React.FC<{ p: number; fill: string; back: string; h?: number; knob?: boolean }> = ({ p, fill, back, h = 5, knob }) => (
  <div style={{ position: "relative", height: h, borderRadius: h, background: back }}>
    <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${p * 100}%`, borderRadius: h, background: fill }} />
    {knob && <div style={{ position: "absolute", left: `calc(${p * 100}% - 7px)`, top: h / 2 - 7, width: 14, height: 14, borderRadius: 7, background: fill, boxShadow: "0 0 10px rgba(0,0,0,.4)" }} />}
  </div>
);

const Times: React.FC<{ t: number; dur: number; font?: string; color?: string; size?: number }> = ({ t, dur, font = ui, color = "rgba(255,255,255,.7)", size = 15 }) => (
  <div style={{ display: "flex", justifyContent: "space-between", fontFamily: font, fontSize: size, color, marginTop: 7, fontVariantNumeric: "tabular-nums" }}>
    <span>{fmt(t)}</span><span>-{fmt(dur - t)}</span>
  </div>
);

const shadow = "0 24px 60px rgba(0,0,0,.45)";

// ---------------------------------------------------------------- cassette
const Cassette: React.FC<SkinProps> = (p) => {
  const reel = (cx: number, pack: number) => (
    <g transform={`translate(${cx} 74)`}>
      <circle r={pack} fill="#3b2a1e" />
      <g transform={`rotate(${p.frame * 9})`}>
        <circle r={19} fill="#f4efe4" stroke="#bbb" strokeWidth={2} />
        {[0, 60, 120, 180, 240, 300].map((a) => <rect key={a} x={-2.5} y={-17} width={5} height={8} fill="#777" transform={`rotate(${a})`} />)}
        <circle r={6} fill="#444" />
      </g>
    </g>
  );
  return (
    <div style={{ width: 560, height: 350, borderRadius: 22, background: `linear-gradient(160deg, ${p.accent} 0%, color-mix(in srgb, ${p.accent} 70%, black) 100%)`, boxShadow: `${shadow}, inset 0 2px 0 rgba(255,255,255,.35)`, position: "relative", padding: 22, boxSizing: "border-box" }}>
      {[[14, 14], [530, 14], [14, 322], [530, 322]].map(([x, y], i) => <div key={i} style={{ position: "absolute", left: x, top: y, width: 14, height: 14, borderRadius: 7, background: "radial-gradient(#ddd, #777)" }} />)}
      <div style={{ background: "#f6efdd", borderRadius: 10, padding: "12px 18px 10px", height: 236, boxSizing: "border-box", position: "relative",
        backgroundImage: "repeating-linear-gradient(180deg, transparent 0 33px, rgba(200,80,60,.25) 33px 35px)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 40, 14), color: "#2a1d12", lineHeight: 1.05, ...one }}>{p.titleKn}</div>
            <div style={{ fontFamily: hand, fontSize: 26, color: "#5a3c22", marginTop: 0 }}>{p.titleEn} · {p.subtitle}</div>
          </div>
          <Bars v={p.bars.slice(0, 14)} color="#c0533b" w={4} h={30} gap={2} />
        </div>
        <svg width={476} height={120} style={{ position: "absolute", left: 18, bottom: 0 }}>
          <rect x={88} y={40} width={300} height={68} rx={34} fill="#1c1611" />
          {reel(150, 22 + (1 - p.progress) * 16)}
          {reel(326, 22 + p.progress * 16)}
          <rect x={202} y={56} width={72} height={36} rx={4} fill="rgba(255,255,255,.08)" />
        </svg>
      </div>
      <div style={{ position: "absolute", left: 120, right: 120, bottom: 0, height: 52, background: "rgba(0,0,0,.22)", clipPath: "polygon(8% 0, 92% 0, 100% 100%, 0 100%)",
        display: "flex", alignItems: "center", justifyContent: "center", fontFamily: mono, fontSize: 17, color: "#f6efdd", letterSpacing: 2 }}>
        {fmt(p.t)} / {fmt(p.dur)}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- vinyl
const Vinyl: React.FC<SkinProps> = (p) => (
  <div style={{ display: "flex", alignItems: "center", gap: 0 }}>
    <div style={{ position: "relative", width: 270, height: 270, zIndex: 2 }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", transform: `rotate(${p.frame * 8.25}deg)`, boxShadow: shadow,
        background: "repeating-radial-gradient(circle, #111 0 2px, #1d1d1d 2px 4px)" }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: "conic-gradient(from 30deg, rgba(255,255,255,0) 0deg, rgba(255,255,255,.10) 40deg, rgba(255,255,255,0) 80deg, rgba(255,255,255,0) 200deg, rgba(255,255,255,.08) 240deg, rgba(255,255,255,0) 280deg)" }} />
        <Img src={staticFile(p.art)} style={{ position: "absolute", left: 85, top: 85, width: 100, height: 100, borderRadius: "50%", objectFit: "cover", border: `4px solid ${p.accent}` }} />
        <div style={{ position: "absolute", left: 130, top: 130, width: 10, height: 10, borderRadius: 5, background: "#ddd" }} />
      </div>
      <svg width={300} height={300} style={{ position: "absolute", left: 0, top: -20, overflow: "visible" }}>
        <g transform={`translate(262 30) rotate(${14 + p.progress * 20})`}>
          <circle r={14} fill="#c9c9c9" stroke="#888" strokeWidth={2} />
          <line x1={0} y1={0} x2={-8} y2={175} stroke="#d8d8d8" strokeWidth={6} strokeLinecap="round" />
          <rect x={-20} y={168} width={22} height={34} rx={4} fill="#bbb" transform="rotate(18 -8 175)" />
        </g>
      </svg>
    </div>
    <div style={{ marginLeft: -40, paddingLeft: 62, paddingRight: 28, paddingTop: 22, paddingBottom: 20, width: 390, borderRadius: 22, color: "white",
      background: `linear-gradient(135deg, color-mix(in srgb, ${p.accent} 55%, black) 0%, rgba(20,12,10,.82) 100%)`, boxShadow: shadow }}>
      <div style={{ fontFamily: ui, fontSize: 13, fontWeight: 700, letterSpacing: 3, opacity: 0.7 }}>NOW PLAYING</div>
      <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 42), lineHeight: 1.15, marginTop: 6, ...one }}>{p.titleKn}</div>
      <div style={{ fontFamily: ui, fontSize: 17, opacity: 0.75, ...one, overflow: "hidden", textOverflow: "ellipsis" }}>{p.titleEn} · {p.subtitle}</div>
      <div style={{ margin: "14px 0 12px" }}><Bars v={p.bars} color="rgba(255,255,255,.85)" w={9} h={30} gap={4} /></div>
      <Track p={p.progress} fill={p.accent} back="rgba(255,255,255,.2)" />
      <Times t={p.t} dur={p.dur} />
    </div>
  </div>
);

// ---------------------------------------------------------------- radio
const Radio: React.FC<SkinProps> = (p) => {
  const nums = [88, 92, 96, 100, 104, 108];
  return (
    <div style={{ width: 620, height: 300, borderRadius: 26, position: "relative", boxShadow: shadow,
      background: "repeating-linear-gradient(92deg, rgba(0,0,0,.08) 0 3px, rgba(255,255,255,.03) 3px 9px), linear-gradient(180deg, #7a4a28, #4a2a15)" }}>
      <div style={{ position: "absolute", left: 22, top: 22, width: 220, height: 256, borderRadius: 18, background: "#d8c7a2",
        backgroundImage: "radial-gradient(rgba(60,40,20,.55) 2px, transparent 2.6px)", backgroundSize: "11px 11px",
        boxShadow: "inset 0 0 18px rgba(0,0,0,.45)", transform: `scale(${1 + p.bass * 0.025})` }} />
      <div style={{ position: "absolute", left: 262, top: 22, right: 22, height: 74, borderRadius: 10, background: "linear-gradient(180deg, #f3e6c3, #e4d09f)", boxShadow: "inset 0 0 10px rgba(0,0,0,.35)", overflow: "hidden" }}>
        <div style={{ display: "flex", justifyContent: "space-between", padding: "8px 16px 0", fontFamily: mono, fontSize: 14, color: "#3a2a18" }}>{nums.map((n) => <span key={n}>{n}</span>)}</div>
        <div style={{ position: "absolute", left: 16, right: 16, top: 34, height: 18, backgroundImage: "repeating-linear-gradient(90deg, #3a2a18 0 1.5px, transparent 1.5px 10px)" }} />
        <div style={{ position: "absolute", top: 4, bottom: 4, left: `calc(16px + ${p.progress} * (100% - 32px))`, width: 3, background: "#c0281b", boxShadow: "0 0 6px rgba(192,40,27,.6)" }} />
      </div>
      <div style={{ position: "absolute", left: 262, top: 110, right: 22, padding: "10px 16px", borderRadius: 8, background: "linear-gradient(180deg, #e7c77a, #b08a3e)", boxShadow: "inset 0 1px 0 rgba(255,255,255,.5)" }}>
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 38, 14), color: "#2b1a08", lineHeight: 1.1, ...one }}>{p.titleKn}</div>
        <div style={{ fontFamily: ui, fontWeight: 600, fontSize: 15, color: "#4a3412", letterSpacing: 1 }}>{p.titleEn.toUpperCase()} · {p.subtitle.toUpperCase()}</div>
      </div>
      <div style={{ position: "absolute", left: 262, bottom: 22, right: 22, display: "flex", alignItems: "center", gap: 18 }}>
        <div style={{ width: 30, height: 30, borderRadius: 15, background: `radial-gradient(circle, rgba(120,255,150,${0.35 + p.bass * 0.65}) 0%, #0b3a1a 70%)`, boxShadow: `0 0 ${8 + p.bass * 18}px rgba(120,255,150,${0.3 + p.bass * 0.5})` }} />
        <div style={{ flex: 1, fontFamily: mono, fontSize: 16, color: "#f3e6c3" }}>{fmt(p.t)} / {fmt(p.dur)}</div>
        {[0, 1].map((k) => (
          <div key={k} style={{ width: 46, height: 46, borderRadius: 23, background: "radial-gradient(circle at 35% 35%, #e9d39a, #8a6a2c)", position: "relative", transform: `rotate(${k ? p.progress * 270 : p.t * 2}deg)` }}>
            <div style={{ position: "absolute", left: 21, top: 4, width: 4, height: 14, background: "#3a2a18", borderRadius: 2 }} />
          </div>
        ))}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- iPod
const IPod: React.FC<SkinProps> = (p) => (
  <div style={{ width: 290, height: 470, borderRadius: 34, padding: 18, boxSizing: "border-box", boxShadow: `${shadow}, inset 0 2px 1px rgba(255,255,255,.9)`,
    background: `linear-gradient(160deg, #fbfbfb, color-mix(in srgb, ${p.accent} 25%, #d9d9d9))` }}>
    <div style={{ height: 200, borderRadius: 10, background: "#eef3f6", border: "2px solid #9aa4aa", padding: 10, boxSizing: "border-box", boxShadow: "inset 0 0 8px rgba(0,0,0,.18)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: ui, fontSize: 11, fontWeight: 700, color: "#333", borderBottom: "1px solid #b9c2c7", paddingBottom: 3 }}>
        <span>▶</span><span>Now Playing</span><span>▮▮▯</span>
      </div>
      <div style={{ display: "flex", gap: 10, marginTop: 9 }}>
        <Img src={staticFile(p.art)} style={{ width: 84, height: 84, objectFit: "cover", borderRadius: 3, boxShadow: "0 3px 8px rgba(0,0,0,.3)" }} />
        <div style={{ minWidth: 0 }}>
          <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 25, 10), color: "#111", lineHeight: 1.15 }}>{p.titleKn}</div>
          <div style={{ fontFamily: ui, fontSize: 12, color: "#444", fontWeight: 600 }}>{p.titleEn}</div>
          <div style={{ fontFamily: ui, fontSize: 11, color: "#666" }}>{p.subtitle}</div>
        </div>
      </div>
      <div style={{ marginTop: 8 }}><Bars v={p.bars} color={p.accent} w={7} h={22} gap={3} min={2} radius={1} /></div>
      <div style={{ marginTop: 6 }}><Track p={p.progress} fill={p.accent} back="#c9d2d7" h={7} /></div>
      <Times t={p.t} dur={p.dur} color="#333" size={11} />
    </div>
    <div style={{ width: 196, height: 196, borderRadius: 98, margin: "22px auto 0", position: "relative", background: "linear-gradient(180deg, #fafafa, #e6e6e6)", boxShadow: "inset 0 2px 6px rgba(0,0,0,.15), 0 1px 0 #fff" }}>
      <div style={{ position: "absolute", left: 66, top: 66, width: 64, height: 64, borderRadius: 32, background: "linear-gradient(180deg, #f0f0f0, #dcdcdc)", boxShadow: "0 1px 3px rgba(0,0,0,.2)" }} />
      {[["MENU", 98, 22], ["⏭", 172, 98], ["⏯", 98, 172], ["⏮", 24, 98]].map(([s, x, y]) => (
        <div key={s as string} style={{ position: "absolute", left: (x as number) - 30, top: (y as number) - 10, width: 60, textAlign: "center", fontFamily: ui, fontWeight: 700, fontSize: 13, color: "#9a9a9a" }}>{s}</div>
      ))}
    </div>
  </div>
);

// ---------------------------------------------------------------- train ticket
const Ticket: React.FC<SkinProps> = (p) => {
  const code = p.bars.concat(p.bars.slice().reverse());
  return (
    <div style={{ display: "flex", width: 660, height: 250, filter: "drop-shadow(0 20px 40px rgba(0,0,0,.45))" }}>
      <div style={{ flex: 1, background: "#f3ead4", borderRadius: "14px 0 0 14px", padding: "18px 26px", position: "relative", backgroundImage: "radial-gradient(rgba(120,90,40,.10) 1px, transparent 1.4px)", backgroundSize: "6px 6px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: mono, fontSize: 14, color: "#7a2c1d", letterSpacing: 2, fontWeight: 600 }}>
          <span>KANNADA KLUB</span><span></span>
        </div>
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 50, 13), color: "#22180e", lineHeight: 1.15, marginTop: 8, ...one }}>{p.titleKn}</div>
        <div style={{ fontFamily: mono, fontSize: 16, color: "#4a3a26" }}>{p.titleEn.toUpperCase()} · {p.subtitle.toUpperCase()}</div>
        <div style={{ position: "relative", marginTop: 24, height: 18 }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 8, borderTop: "2px dashed #9b8a6a" }} />
          <div style={{ position: "absolute", left: 0, top: 8, width: `${p.progress * 100}%`, borderTop: `3px solid ${p.accent}` }} />
          {[0, 0.25, 0.5, 0.75, 1].map((s) => <div key={s} style={{ position: "absolute", left: `calc(${s * 100}% - 5px)`, top: 4, width: 10, height: 10, borderRadius: 5, background: s <= p.progress ? p.accent : "#f3ead4", border: `2px solid ${p.accent}` }} />)}
          <div style={{ position: "absolute", left: `calc(${p.progress * 100}% - 11px)`, top: -2, width: 22, height: 22, borderRadius: 11, background: p.accent, boxShadow: "0 0 0 4px rgba(255,255,255,.7)" }} />
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: mono, fontSize: 14, color: "#4a3a26", marginTop: 8 }}>
          <span>FROM {fmt(p.t)}</span><span>TO {fmt(p.dur)}</span>
        </div>
        <div style={{ position: "absolute", right: 30, top: 46, width: 86, height: 86, borderRadius: 43, border: `3px solid ${p.accent}`, color: p.accent, opacity: 0.55, transform: "rotate(-16deg)",
          display: "flex", alignItems: "center", justifyContent: "center", fontFamily: mono, fontWeight: 600, fontSize: 15, textAlign: "center", lineHeight: 1.1 }}>KK</div>
      </div>
      <div style={{ width: 130, background: "#ece1c6", borderRadius: "0 14px 14px 0", borderLeft: "3px dashed #b5a27c", padding: "20px 14px", boxSizing: "border-box", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ fontFamily: mono, fontSize: 13, color: "#7a2c1d", fontWeight: 600, letterSpacing: 1 }}>NO. 0712</div>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 1.5, height: 120 }}>
          {code.map((v, i) => <div key={i} style={{ width: i % 3 === 0 ? 3 : 1.5, height: 40 + v * 80, background: "#22180e" }} />)}
        </div>
        <div style={{ fontFamily: mono, fontSize: 12, color: "#4a3a26" }}></div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- minimal
const Minimal: React.FC<SkinProps> = (p) => (
  <div style={{ width: 640, color: "white", textShadow: "0 4px 24px rgba(0,0,0,.6)" }}>
    <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "space-between" }}>
      <div>
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 78, 11), lineHeight: 1.05, ...one }}>{p.titleKn}</div>
        <div style={{ fontFamily: ui, fontWeight: 500, fontSize: 20, letterSpacing: 4, opacity: 0.8, marginTop: 6, ...one }}>{p.titleEn.toUpperCase()} · LOFI COVER</div>
      </div>
      <Bars v={p.bars.slice(0, 12)} color="rgba(255,255,255,.9)" w={2} h={48} gap={5} min={4} radius={1} />
    </div>
    <div style={{ marginTop: 22, display: "flex", alignItems: "center", gap: 16, fontFamily: ui, fontSize: 15, opacity: 0.85, fontVariantNumeric: "tabular-nums" }}>
      <span>{fmt(p.t)}</span>
      <div style={{ flex: 1 }}><Track p={p.progress} fill="rgba(255,255,255,.95)" back="rgba(255,255,255,.25)" h={2} knob /></div>
      <span>{fmt(p.dur)}</span>
    </div>
  </div>
);

// ---------------------------------------------------------------- polaroid
const Polaroid: React.FC<SkinProps> = (p) => (
  <div style={{ width: 380, padding: "18px 18px 16px", background: "#fbf8f1", boxShadow: shadow, transform: "rotate(-4deg)", position: "relative" }}>
    <div style={{ position: "absolute", left: 120, top: -16, width: 100, height: 34, background: "rgba(235,220,180,.75)", transform: "rotate(3deg)" }} />
    <Img src={staticFile(p.art)} style={{ width: 344, height: 270, objectFit: "cover", display: "block", filter: "saturate(1.05) contrast(1.02)" }} />
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginTop: 10 }}>
      <div>
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 38, 12), color: "#2a2018", lineHeight: 1.1, ...one }}>{p.titleKn}</div>
        <div style={{ fontFamily: hand, fontWeight: 700, fontSize: 24, color: p.accent, marginTop: -2, ...one }}>{p.titleEn} ~ Lofi Cover</div>
      </div>
      <Bars v={p.bars.slice(2, 12)} color={p.accent} w={3} h={34} gap={3} />
    </div>
    <svg width={344} height={16} viewBox="0 0 304 16" preserveAspectRatio="none" style={{ display: "block", marginTop: 8 }}>
      <path d="M0 8 Q 38 2 76 8 T 152 8 T 228 8 T 304 8" stroke="#cfc6b6" strokeWidth={2} fill="none" />
      <path d="M0 8 Q 38 2 76 8 T 152 8 T 228 8 T 304 8" stroke="#2a2018" strokeWidth={2.5} fill="none" strokeDasharray={`${p.progress * 330} 400`} />
    </svg>
    <Times t={p.t} dur={p.dur} font={hand} color="#5a4a3a" size={20} />
  </div>
);

// ---------------------------------------------------------------- now-playing bar with a song waveform
const WAVE = Array.from({ length: 56 }, (_, i) => 0.35 + 0.65 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.43 + 1)));
const NowBar: React.FC<SkinProps> = (p) => (
  <div style={{ width: 820, height: 128, borderRadius: 64, padding: "0 34px 0 22px", boxSizing: "border-box", display: "flex", alignItems: "center", gap: 20, color: "white",
    background: "rgba(14,14,18,.72)", backdropFilter: "blur(18px)", WebkitBackdropFilter: "blur(18px)", border: "1px solid rgba(255,255,255,.12)", boxShadow: shadow }}>
    <Img src={staticFile(p.art)} style={{ width: 88, height: 88, borderRadius: 44, objectFit: "cover", transform: `rotate(${p.frame * 1.5}deg)`, border: `3px solid ${p.accent}` }} />
    <div style={{ width: 270 }}>
      <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 34, 12), lineHeight: 1.1, whiteSpace: "nowrap" }}>{p.titleKn}</div>
      <div style={{ fontFamily: ui, fontSize: 14, opacity: 0.7, ...one, overflow: "hidden", textOverflow: "ellipsis" }}>{p.titleEn}</div>
    </div>
    <div style={{ flex: 1 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 2.5, height: 54 }}>
        {WAVE.map((w, i) => {
          const pos = i / (WAVE.length - 1);
          const near = Math.max(0, 1 - Math.abs(pos - p.progress) * 12);
          const live = p.bars[i % p.bars.length] * near;
          return <div key={i} style={{ flex: 1, height: 6 + w * 34 + live * 14, borderRadius: 3, background: pos <= p.progress ? p.accent : "rgba(255,255,255,.28)" }} />;
        })}
      </div>
      <Times t={p.t} dur={p.dur} size={13} />
    </div>
  </div>
);

// ---------------------------------------------------------------- notebook page
const Notebook: React.FC<SkinProps> = (p) => (
  <div style={{ width: 560, height: 330, transform: "rotate(-2deg)", position: "relative", boxShadow: shadow, borderRadius: 6,
    background: "#fdfbf4", backgroundImage: "linear-gradient(90deg, transparent 58px, rgba(220,80,80,.55) 58px 60px, transparent 60px), repeating-linear-gradient(180deg, transparent 0 39px, rgba(90,140,200,.35) 39px 41px)",
    backgroundPositionY: "0, 52px", padding: "60px 30px 20px 80px", boxSizing: "border-box" }}>
    <div style={{ position: "absolute", left: 30, right: 30, top: -12, display: "flex", justifyContent: "space-between" }}>
      {Array.from({ length: 13 }, (_, i) => <div key={i} style={{ width: 14, height: 30, borderRadius: 7, border: "3px solid #8a8f96", background: "transparent" }} />)}
    </div>
    <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 52, 13), color: p.accent, lineHeight: 1.0, ...one }}>{p.titleKn}</div>
    <div style={{ fontFamily: hand, fontWeight: 700, fontSize: 30, color: "#334", marginTop: 4 }}>{p.titleEn} — {p.subtitle}</div>
    <div style={{ marginTop: 14, display: "flex", alignItems: "flex-end", gap: 5, height: 40 }}>
      {p.bars.map((v, i) => <div key={i} style={{ width: 3, height: 6 + v * 34, background: "#556", transform: `rotate(${(i % 3) - 1}deg)`, opacity: 0.8 }} />)}
    </div>
    <svg width={440} height={22} style={{ display: "block", marginTop: 10 }}>
      <path d="M0 12 C 40 4, 80 18, 120 10 S 200 4, 240 12 S 320 18, 360 10 S 420 6, 440 12" stroke={p.accent} strokeWidth={4} fill="none" strokeLinecap="round" strokeDasharray={`${p.progress * 470} 600`} />
    </svg>
    <div style={{ display: "flex", justifyContent: "space-between", width: 440, fontFamily: hand, fontSize: 24, color: "#445" }}><span>{fmt(p.t)}</span><span>{fmt(p.dur)}</span></div>
  </div>
);

// ---------------------------------------------------------------- film strip
const Film: React.FC<SkinProps> = (p) => {
  const holes = (top: boolean) => (
    <div style={{ position: "absolute", left: 0, right: 0, [top ? "top" : "bottom"]: 8, height: 14, overflow: "hidden" }}>
      <div style={{ display: "flex", gap: 14, transform: `translateX(${-(p.frame * 1.2) % 32}px)` }}>
        {Array.from({ length: 26 }, (_, i) => <div key={i} style={{ flex: "0 0 18px", height: 14, borderRadius: 3, background: "#e9dfc9", opacity: 0.85 }} />)}
      </div>
    </div>
  );
  return (
    <div style={{ width: 700, height: 236, background: "#15120f", borderRadius: 6, position: "relative", boxShadow: shadow, padding: "34px 16px", boxSizing: "border-box", display: "flex", gap: 12 }}>
      {holes(true)}{holes(false)}
      <Img src={staticFile(p.art)} style={{ width: 210, height: 168, objectFit: "cover", borderRadius: 3, filter: "sepia(.15)" }} />
      <div style={{ flex: 1, background: "#221c16", borderRadius: 3, padding: "14px 20px", boxSizing: "border-box", color: "#f3e6cf", position: "relative" }}>
        <div style={{ fontFamily: mono, fontSize: 13, color: p.accent, letterSpacing: 3 }}>NOW PLAYING</div>
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 44, 12), lineHeight: 1.15, marginTop: 4, ...one }}>{p.titleKn}</div>
        <div style={{ fontFamily: ui, fontSize: 16, opacity: 0.75 }}>{p.titleEn} · {p.subtitle}</div>
        <div style={{ position: "absolute", right: 18, top: 16 }}><Bars v={p.bars.slice(0, 10)} color={p.accent} w={4} h={26} gap={3} radius={0} /></div>
        <div style={{ position: "absolute", left: 20, right: 20, bottom: 12 }}>
          <Track p={p.progress} fill={p.accent} back="rgba(255,255,255,.15)" h={4} />
          <Times t={p.t} dur={p.dur} font={mono} size={13} color="rgba(243,230,207,.75)" />
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- lock-screen widget
const Widget: React.FC<SkinProps> = (p) => (
  <div style={{ width: 380, height: 380, borderRadius: 46, overflow: "hidden", position: "relative", boxShadow: shadow, color: "white" }}>
    <Img src={staticFile(p.art)} style={{ position: "absolute", inset: -40, width: 460, height: 460, objectFit: "cover", filter: "blur(30px) saturate(1.4) brightness(.6)" }} />
    <div style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, rgba(0,0,0,0), color-mix(in srgb, ${p.accent} 30%, rgba(0,0,0,.55)))` }} />
    <div style={{ position: "absolute", inset: 0, padding: 30 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <Img src={staticFile(p.art)} style={{ width: 120, height: 120, borderRadius: 22, objectFit: "cover", boxShadow: "0 10px 26px rgba(0,0,0,.45)" }} />
        <Bars v={p.bars.slice(0, 5)} color={p.accent} w={6} h={30} gap={4} />
      </div>
      <div style={{ fontFamily: kn, fontWeight: 700, fontSize: fit(p.titleKn, 44, 11), lineHeight: 1.1, marginTop: 20, ...one }}>{p.titleKn}</div>
      <div style={{ fontFamily: ui, fontSize: 17, opacity: 0.75 }}>{p.titleEn} · {p.subtitle}</div>
      <div style={{ marginTop: 22 }}><Track p={p.progress} fill="white" back="rgba(255,255,255,.3)" h={6} /></div>
      <Times t={p.t} dur={p.dur} size={14} />
    </div>
  </div>
);

export const SKINS: Record<Exclude<SkinName, "glass">, React.FC<SkinProps>> = {
  cassette: Cassette, vinyl: Vinyl, radio: Radio, ipod: IPod, ticket: Ticket, minimal: Minimal,
  polaroid: Polaroid, nowbar: NowBar, notebook: Notebook, film: Film, widget: Widget,
};
