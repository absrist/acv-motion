// Veerappan CH10 (Chapter X, The Farmhouse): the South India locator, in ChatGPT's look (2026-12-19 overnight).
//   VEER-CH10-S05-Locator  30-31 Jul 2000: Parvathamma driven ~200 km to Bengaluru that night; next morning, Chennai.
//   VEER-CH10-S15-Heli     16 Nov 2000: two helicopters from Singampettai, HAL first, then Jakkur at 12.25 pm.
// Map: DataMeet states (CC BY 4.0, credit in the description), Telangana drawn inside Andhra Pradesh (2000).
// Data: scripts/prep_veer_locator.py -> ./south_india.json. Look: the HyperFrames kit's GPT theme (boxed amber date,
// white-hot red pins with slow drifting rings, lit amber lines, typewriter tags with a rough edge), re-made in React.
// Routes nobody recorded are drawn as a lit line without claiming a road; flights are a dashed lit arc.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import MAP from "./south_india.json";

const FPS = 24;
export const VEER_LOC_FRAMES = 360;
export type P = [number, number];
export const PL = MAP.places as unknown as Record<string, P>;

// ---------- fonts (same files as the HyperFrames kit) ----------
export const useFonts = () => {
  const [h] = useState(() => delayRender("veer fonts"));
  useEffect(() => {
    const ff = [
      new FontFace("Special Elite", `url(${staticFile("veer/fonts/SpecialElite-Regular.ttf")})`),
      new FontFace("Courier Prime", `url(${staticFile("veer/fonts/CourierPrime-Bold.ttf")})`, { weight: "700" }),
      new FontFace("Courier Prime", `url(${staticFile("veer/fonts/CourierPrime-Regular.ttf")})`, { weight: "400" }),
    ];
    Promise.all(ff.map((f) => f.load().then((x) => (document.fonts as unknown as { add: (f: FontFace) => void }).add(x))))
      .then(() => continueRender(h))
      .catch(() => continueRender(h));
  }, [h]);
};

// ---------- camera ----------
export type Cam = { f: number; c: P; s: number };
export const camAt = (keys: Cam[], f: number) => {
  if (f <= keys[0].f) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f <= b.f) {
      const u = Easing.inOut(Easing.cubic)((f - a.f) / (b.f - a.f));
      return { f, c: [a.c[0] + (b.c[0] - a.c[0]) * u, a.c[1] + (b.c[1] - a.c[1]) * u] as P, s: a.s * Math.pow(b.s / a.s, u) };
    }
  }
  return keys[keys.length - 1];
};
export const toScreen = (cam: Cam, p: P): P => [(p[0] - cam.c[0]) * cam.s + 960, (p[1] - cam.c[1]) * cam.s + 540];

// ---------- lines: sampled polylines, drawn up to a progress, in screen space (constant width) ----------
export const catmull = (pts: P[], n = 18): P[] => {
  const out: P[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)) as P);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};
export const arc = (a: P, b: P, bend = 0.22, off = 0, n = 80): P[] => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1];
  const L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L;
  const cx = mx + nx * L * bend, cy = my + ny * L * bend;
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n, u = 1 - t;
    const x = u * u * a[0] + 2 * u * t * cx + t * t * b[0], y = u * u * a[1] + 2 * u * t * cy + t * t * b[1];
    return [x + nx * off * Math.sin(Math.PI * t), y + ny * off * Math.sin(Math.PI * t)] as P;
  });
};
export const partial = (pts: P[], prog: number): P[] => {
  if (prog <= 0) return [];
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = seg.reduce((s, v) => s + v, 0);
  let want = total * Math.min(1, prog);
  const out: P[] = [pts[0]];
  for (let i = 0; i < seg.length; i++) {
    if (want >= seg[i]) { out.push(pts[i + 1]); want -= seg[i]; continue; }
    const u = want / seg[i];
    out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]);
    break;
  }
  return out;
};
export const dPath = (pts: P[]) => (pts.length < 2 ? "" : "M" + pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" L"));

const LitLine: React.FC<{ pts: P[]; cam: Cam; prog: number; dashed?: boolean; head?: boolean }> = ({ pts, cam, prog, dashed, head = true }) => {
  const sp = partial(pts.map((p) => toScreen(cam, p)), prog);
  if (sp.length < 2) return null;
  const tip = sp[sp.length - 1];
  const dash = dashed ? "11 8" : undefined;
  return (
    <g>
      <path d={dPath(sp)} fill="none" stroke="#F4A340" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={0.28}
        strokeDasharray={dash} style={{ filter: "blur(4px)" }} />
      <path d={dPath(sp)} fill="none" stroke="#FFD39A" strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dash}
        style={{ filter: "drop-shadow(0 0 2px rgba(244,163,64,.95)) drop-shadow(0 0 6px rgba(244,163,64,.5))" }} />
      {head && prog < 1 ? <circle cx={tip[0]} cy={tip[1]} r={3.2} fill="#fff4e0" style={{ filter: "drop-shadow(0 0 5px rgba(255,190,100,1))" }} /> : null}
    </g>
  );
};

// ---------- the white-hot red pin with slow drifting rings (the user's pick, 2026-12-18/19) ----------
export const Pin: React.FC<{ at: P; f: number; start: number }> = ({ at, f, start }) => {
  const t = (f - start) / FPS;
  if (t < 0) return null;
  const op = Math.min(1, t / 0.35);
  const per = 2.8, rings = [0, 1].map((k) => {
    const tt = t - 0.5 - k * (per / 2);
    if (tt < 0) return null;
    const ph = (tt % per) / per;
    const r = 6.5 + (22 - 6.5) * Math.sin((ph * Math.PI) / 2);
    const o = ph < 0.3 / per ? ph / (0.3 / per) * 0.95 : 0.95 * (1 - ph);
    return <circle key={k} cx={at[0]} cy={at[1]} r={r} fill="none" stroke="#ff3a2a" strokeWidth={1.6} opacity={o}
      style={{ filter: "drop-shadow(0 0 3px rgba(255,40,25,.85))" }} />;
  });
  return (
    <g opacity={op}>
      {rings}
      <circle cx={at[0]} cy={at[1]} r={5.2} fill="url(#whitehot)"
        style={{ filter: "drop-shadow(0 0 4px rgba(255,50,32,.95)) drop-shadow(0 0 12px rgba(255,36,20,.5))" }} />
    </g>
  );
};

// ---------- typewriter tag (Look V1 .tag: rough white edge on black) ----------
export const Tag: React.FC<{ at: P; f: number; start: number; text: string; sub?: string; side?: "r" | "l"; dy?: number }> = ({ at, f, start, text, sub, side = "r", dy = -26 }) => {
  const t = (f - start) / FPS;
  if (t < 0) return null;
  const op = interpolate(t, [0, 0.35], [0, 1], { extrapolateRight: "clamp" });
  const dx = interpolate(t, [0, 0.45], [side === "r" ? -8 : 8, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const box = (txt: string, small: boolean) => (
    <div style={{ position: "relative", display: "table", marginBottom: 8, marginLeft: small ? (side === "r" ? 26 : 0) : 0,
      marginRight: small && side === "l" ? 26 : 0, alignSelf: side === "r" ? "flex-start" : "flex-end" }}>
      <div style={{ position: "absolute", inset: -2, border: "2.5px solid #f2efe8", background: "rgba(6,6,6,.9)", filter: "url(#rough)" }} />
      <span style={{ position: "relative", display: "block", whiteSpace: "nowrap", letterSpacing: ".02em",
        padding: small ? "7px 12px 5px" : "9px 15px 7px", color: small ? "#d9d5cc" : "#f4f1ea",
        fontFamily: small ? "Courier Prime" : "Special Elite", fontWeight: small ? 700 : 400, fontSize: small ? 22 : 30 }}>{txt}</span>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: side === "r" ? at[0] + 26 : undefined, right: side === "l" ? 1920 - at[0] + 26 : undefined,
      top: at[1] + dy, opacity: op, transform: `translateX(${dx}px)`, display: "flex", flexDirection: "column" }}>
      {box(text, false)}
      {sub ? box(sub, true) : null}
    </div>
  );
};

// a context place: a small soft dot and a quiet label (not an event)
const Ctx: React.FC<{ at: P; name: string; op: number; dy?: number }> = ({ at, name, op, dy = -12 }) => (
  <div style={{ position: "absolute", left: at[0], top: at[1], opacity: op }}>
    <div style={{ position: "absolute", left: -3, top: -3, width: 6, height: 6, borderRadius: 3, background: "#e8e5dc", boxShadow: "0 0 6px rgba(232,229,220,.7)" }} />
    <div style={{ position: "absolute", left: 10, top: dy - 12, fontFamily: "Courier Prime", fontWeight: 700, fontSize: 21, color: "rgba(232,229,220,.72)",
      letterSpacing: ".04em", whiteSpace: "nowrap", textShadow: "0 0 6px rgba(0,0,0,.9)" }}>{name}</div>
  </div>
);

// ---------- the boxed amber date (GPT theme) and the DAY n OF 108 tag ----------
export const DateBox: React.FC<{ f: number; dates: { f: number; text: string; day?: string }[] }> = ({ f, dates }) => {
  const els = dates.map((d, i) => {
    const next = dates[i + 1];
    // one date at a time: the old one fades out (5 frames), then the new one fades in (6 frames), never both at once
    const op = next
      ? interpolate(f, [d.f + 5, d.f + 11, next.f, next.f + 5], [i === 0 ? 1 : 0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : interpolate(f, [d.f + 5, d.f + 11], [i === 0 ? 1 : 0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div key={i} style={{ position: "absolute", left: 0, top: 0, opacity: op }}>
        <div style={{ position: "absolute", left: 64, top: 44, fontFamily: "Courier Prime", fontWeight: 700, fontSize: 50, letterSpacing: ".06em",
          textTransform: "uppercase", padding: "10px 22px 12px", borderRadius: 7, color: "#ffb547", background: "rgba(8,14,13,.62)",
          border: "2px solid rgba(244,163,64,.92)", whiteSpace: "nowrap", lineHeight: 1,
          textShadow: "0 0 5px rgba(255,170,70,.85), 0 0 16px rgba(244,140,40,.45)",
          boxShadow: "0 0 9px rgba(244,163,64,.6), 0 0 26px rgba(244,140,40,.22), inset 0 0 12px rgba(244,163,64,.22)" }}>{d.text}</div>
        {d.day ? (
          <div style={{ position: "absolute", left: 74, top: 140 }}>
            <div style={{ position: "relative", display: "table" }}>
              <div style={{ position: "absolute", inset: -2, border: "2.5px solid #f2efe8", background: "rgba(6,6,6,.9)", filter: "url(#rough)" }} />
              <span style={{ position: "relative", display: "block", padding: "7px 12px 5px", fontFamily: "Special Elite", fontSize: 24, color: "#f4f1ea", whiteSpace: "nowrap" }}>{d.day}</span>
            </div>
          </div>
        ) : null}
      </div>
    );
  });
  return <>{els}</>;
};

// ---------- the map ----------
const Land: React.FC<{ cam: Cam; zoneOp: number }> = ({ cam, zoneOp }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <radialGradient id="sea" cx="50%" cy="45%" r="75%">
        <stop offset="0%" stopColor="#12324a" /><stop offset="100%" stopColor="#081722" />
      </radialGradient>
      <radialGradient id="whitehot" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stopColor="#ffffff" /><stop offset="20%" stopColor="#fff3ec" /><stop offset="40%" stopColor="#ff9a80" />
        <stop offset="64%" stopColor="#ff3a26" /><stop offset="100%" stopColor="#d8160c" />
      </radialGradient>
      <pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#397F78" strokeWidth="1.2" opacity="0.5" />
      </pattern>
    </defs>
    <rect width={1920} height={1080} fill="url(#sea)" />
    <g transform={`translate(960 540) scale(${cam.s}) translate(${-cam.c[0]} ${-cam.c[1]})`}>
      {MAP.land.map((d, i) => <path key={i} d={d} fill="#102D27" />)}
      {MAP.land.map((d, i) => <path key={`c${i}`} d={d} fill="none" stroke="#4f9c91" strokeOpacity={0.42} strokeWidth={1.6} vectorEffect="non-scaling-stroke" />)}
      {MAP.borders.map((d, i) => <path key={`b${i}`} d={d} fill="none" stroke="#397F78" strokeOpacity={0.7} strokeWidth={1.3} strokeDasharray="7 5" vectorEffect="non-scaling-stroke" />)}
      {MAP.zone.map((d, i) => (
        <g key={`z${i}`} opacity={zoneOp}>
          <path d={d} fill="rgba(57,127,120,.16)" />
          <path d={d} fill="url(#hatch)" />
          <path d={d} fill="none" stroke="#5fb3a7" strokeWidth={1.4} vectorEffect="non-scaling-stroke" style={{ filter: "drop-shadow(0 0 3px rgba(57,127,120,.9))" }} />
        </g>
      ))}
    </g>
  </svg>
);

const StateLabels: React.FC<{ cam: Cam; op: number }> = ({ cam, op }) => (
  <>
    {Object.entries(MAP.labels as unknown as Record<string, P>).map(([k, p]) => {
      const s = toScreen(cam, p);
      const sea = k.includes("SEA") || k.includes("BAY");
      return (
        <div key={k} style={{ position: "absolute", left: s[0], top: s[1], transform: "translate(-50%,-50%)", opacity: op,
          fontFamily: "Special Elite", fontSize: sea ? 22 : 25, letterSpacing: ".34em", whiteSpace: "nowrap",
          color: sea ? "rgba(120,170,200,.42)" : "rgba(232,229,220,.36)" }}>{k}</div>
      );
    })}
  </>
);

export const Frame: React.FC<{ children: React.ReactNode; f: number; total: number; top?: React.ReactNode }> = ({ children, f, total, top }) => {
  const fade = interpolate(f, [0, 12, total - 10, total], [0, 1, 1, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="rough" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="2" /><feDisplacementMap in="SourceGraphic" scale="3.5" /></filter>
      </svg>
      <AbsoluteFill style={{ opacity: fade }}>{children}</AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 52%, rgba(0,0,0,.62) 100%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 14% 10%, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 26%)" }} />
      <AbsoluteFill style={{ opacity: fade }}>{top}</AbsoluteFill>
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile("veer/grain.png")})`, backgroundPosition: `${(f * 37) % 256}px ${(f * 61) % 256}px`, opacity: 0.16, mixBlendMode: "overlay" }} />
    </AbsoluteFill>
  );
};

// ---------- S05: the night drive to Bengaluru, then Chennai ----------
// NH 948 (the old NH 209), Gajanur - Chamarajanagar - Yelandur - Malavalli - Kanakapura - Bengaluru, 197 km: Google Maps'
// first road route for the trip (checked 2026-12-19); which road the car took that night is not on record.
const ROAD: P[] = (MAP as unknown as { routes: Record<string, P[]> }).routes.gaj_blr;
export const VeerS05Locator: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  const cam = camAt([{ f: 0, c: [-170, 120], s: 1.75 }, { f: 120, c: [-110, 20], s: 1.4 }, { f: 196, c: [-106, 14], s: 1.42 }, { f: 262, c: [520, -20], s: 0.95 }, { f: 360, c: [530, -24], s: 0.97 }], f);
  const road = interpolate(f, [34, 150], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const fly = interpolate(f, [222, 300], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const S = (k: string) => toScreen(cam, PL[k]);
  const flight = arc(PL.Bengaluru, PL.Chennai, -0.16);
  return (
    <Frame f={f} total={VEER_LOC_FRAMES} top={<DateBox f={f} dates={[{ f: 0, text: "30 July 2000", day: "DAY 1 OF 108" }, { f: 184, text: "31 July 2000", day: "DAY 2 OF 108" }]} />}>
      <Land cam={cam} zoneOp={0.85} />
      <StateLabels cam={cam} op={0.9} />
      <Ctx at={S("Mysuru")} name="Mysuru" op={0.85} />
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <LitLine pts={ROAD} cam={cam} prog={road} />
        <LitLine pts={flight} cam={cam} prog={fly} dashed />
        <Pin at={S("Gajanur")} f={f} start={8} />
        <Pin at={S("Bengaluru")} f={f} start={150} />
        <Pin at={S("Chennai")} f={f} start={300} />
      </svg>
      <Tag at={S("Gajanur")} f={f} start={16} text="Gajanur" sub="the farm" />
      <Tag at={S("Bengaluru")} f={f} start={154} text="Bengaluru" sub="about 200 km, that night" side="l" dy={-104} />
      <Tag at={S("Chennai")} f={f} start={304} text="Chennai" sub="the next morning, by air" side="l" dy={18} />
    </Frame>
  );
};

// ---------- S15: two helicopters home, 16 Nov ----------
export const VeerS15Heli: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  // close on Singampettai, pull out with the two helicopters so both ends stay in frame, then in on HAL and Jakkur
  const cam = camAt([{ f: 0, c: [40, 250], s: 1.9 }, { f: 40, c: [40, 250], s: 1.9 }, { f: 170, c: [30, 40], s: 1.3 }, { f: 230, c: [28, 30], s: 1.32 }, { f: 330, c: [15, -215], s: 2.0 }, { f: 360, c: [15, -218], s: 2.04 }], f);
  const h1 = interpolate(f, [40, 200], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const h2 = interpolate(f, [52, 212], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const hop = interpolate(f, [236, 284], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const S = (k: string) => toScreen(cam, PL[k]);
  return (
    <Frame f={f} total={VEER_LOC_FRAMES} top={<DateBox f={f} dates={[{ f: 0, text: "16 November 2000" }]} />}>
      <Land cam={cam} zoneOp={0.75} />
      <StateLabels cam={cam} op={0.9} />
      <Ctx at={S("Erode")} name="Erode" op={0.8} dy={16} />
      <Ctx at={S("Mettur")} name="Mettur" op={0.8} />
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <LitLine pts={arc(PL.Singampettai, PL.HAL, 0.10, 9)} cam={cam} prog={h1} dashed />
        <LitLine pts={arc(PL.Singampettai, PL.HAL, 0.10, -9)} cam={cam} prog={h2} dashed />
        <LitLine pts={arc(PL.HAL, PL.Jakkur, 0.25)} cam={cam} prog={hop} dashed />
        <Pin at={S("Singampettai")} f={f} start={8} />
        <Pin at={S("HAL")} f={f} start={204} />
        <Pin at={S("Jakkur")} f={f} start={284} />
      </svg>
      <Tag at={S("Singampettai")} f={f} start={16} text="Singampettai" sub="the school ground" />
      <Tag at={S("HAL")} f={f} start={208} text="HAL airport" sub="Bengaluru, first" />
      <Tag at={S("Jakkur")} f={f} start={288} text="Jakkur aerodrome" sub="12.25 pm" side="l" />
    </Frame>
  );
};

export const RegVeer: React.FC = () => (
  <>
    <Composition id="VEER-CH10-S05-Locator" component={VeerS05Locator} durationInFrames={VEER_LOC_FRAMES} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S15-Heli" component={VeerS15Heli} durationInFrames={VEER_LOC_FRAMES} fps={FPS} width={1920} height={1080} />
  </>
);
