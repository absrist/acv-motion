// Veerappan CH10 S09a-d: the 108-day desk calendar (2026-12-20, PC; user, 17:40: "Finish CH10 first").
// Replaces the flat strip (VeerStrip.tsx). From the user's notes on first cut v1: "S09a-d need a better motion graphic (a
// proper calendar? mission names; ask ChatGPT)"; ChatGPT's frame: 03 Storyboard/GPT References/04 Motion graphics/
// GPT_CH10_S09_archival_calendar_v1.png; design: CH10 redo brief v2, 5.3. Look: the film's FINAL look (20 Dec 16:15):
// whites and greys on the night colour, the neon golden-orange glow (veerFinal.ts = the kit's own filters) for time and
// Gopal's trips (date, day counter, the current day, mission bars), red place-style beacons for what happened, box cards.
//   VEER-CH10-S09a  30 Jul -> 24 Aug (day 26): the kidnap; missions 1 and 2
//   VEER-CH10-S09b  25 Aug -> 6 Sep (day 39): the court's stay (29 Aug), the deal (31 Aug) that dies on 1 Sep; mission 3
//   VEER-CH10-S09c  7 -> 30 Sep (day 63): mission 4, Nagappa escapes (night of 27-28 Sep); pull back to the days gone
//   VEER-CH10-S09d  1 -> 16 Oct (day 79): mission 5, Govindaraj freed; 7 Nov and 14 Nov wait ahead
// Dates: "Rajkumar Kidnap - How It Happened v1" (The emissaries' trips). Day 1 = 30 Jul 2000, 16 Oct = day 79 (Rediff's
// count), 14 Nov = day 108. 1 Jul 2000 = Saturday, 1 Aug Tuesday, 1 Sep Friday, 1 Oct Sunday, 1 Nov Wednesday (checked).
// Mission names: the brief's suggestions (closer to the record) until the user picks.
import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import { useFonts } from "./VeerLocator";
import { glowDefs } from "./veerFinal";

const FPS = 24;
const N = 192; // 8 s each
type P = [number, number];

// ---------- the calendar, in paper px ----------
const CW = 88, CH = 66, PAD = 28, PW = 7 * CW + 2 * PAD; // a month panel: 672 px
const BIND = 46, HEAD = 62, WK = 34;
const GY = BIND + HEAD + WK; // grid top
const ROWS = 6, MARGIN = 24;
const SHEET_W = 5 * PW + 2 * MARGIN; // 3408
const SHEET_H = GY + ROWS * CH + 26; // 564
type Month = { name: string; first: number; days: number; off: number };
const MONTHS: Month[] = [
  { name: "JULY", first: 6, days: 31, off: -29 }, // kidnap day = date + off
  { name: "AUGUST", first: 2, days: 31, off: 2 },
  { name: "SEPTEMBER", first: 5, days: 30, off: 33 },
  { name: "OCTOBER", first: 0, days: 31, off: 63 },
  { name: "NOVEMBER", first: 3, days: 30, off: 94 },
];
const panelX = (m: number) => MARGIN + m * PW;
const cellAt = (m: number, date: number): [number, number] => {
  const i = date - 1 + MONTHS[m].first;
  return [panelX(m) + PAD + (i % 7) * CW, GY + Math.floor(i / 7) * CH];
};
const md = (d: number): [number, number] => {
  for (let m = 4; m >= 0; m--) {
    const date = d - MONTHS[m].off;
    if (date >= 1 && date <= MONTHS[m].days) return [m, date];
  }
  return [0, 1];
};
const cellOfDay = (d: number) => { const [m, date] = md(d); return cellAt(m, date); };
const dateText = (d: number) => { const [m, date] = md(d); return `${date} ${MONTHS[m].name} 2000`; };

// ---------- story ----------
type Mission = { n: number; a: number; b: number; name: string; softA?: boolean; softB?: boolean; labelDay?: number; below?: boolean };
const MISSIONS: Mission[] = [
  { n: 1, a: 4, b: 13, name: "THE FIRST TAPE" },          // in 2 Aug from Talavadi, back in Chennai 11 Aug
  { n: 2, a: 18, b: 26, name: "24 KM ON FOOT" },          // night of 16 Aug -> 24 Aug
  { n: 3, a: 31, b: 39, name: "THE DEAL THAT DIED" },     // 29 Aug -> 6 Sep
  { n: 4, a: 53, b: 63, name: "THE TOUGHEST TRIP", softB: true }, // night of 20 Sep -> back by 30 Sep
  { n: 5, a: 77, b: 79, name: "ONE HOSTAGE OUT", softA: true, labelDay: 78, below: true },   // talks from about 14 Oct -> 16 Oct
  { n: 6, a: 105, b: 108, name: "THE RELEASE" },          // left Chennai night of 11 Nov -> 14 Nov
];
type Ev = { id: string; days: number[]; title: string; sub: string; dx: number; dy: number };
const EVENTS: Ev[] = [
  { id: "kidnap", days: [1], title: "The kidnap", sub: "30 July · Gajanur", dx: 70, dy: 96 },
  { id: "stay", days: [31], title: "Court stay", sub: "29 August", dx: -40, dy: 118 },
  { id: "deal", days: [33], title: "The deal", sub: "31 August", dx: 120, dy: 118 },
  { id: "nagappa", days: [60, 61], title: "Nagappa escapes", sub: "Night of 27-28 Sept", dx: 40, dy: 170 },
  { id: "govindaraj", days: [79], title: "Govindaraj freed", sub: "16 October", dx: 70, dy: 150 },
];

// ---------- the four returns ----------
type Ret = { k: [number, number][]; cam: [number, number, number, number][]; cards: string[]; missions: number[]; ahead?: number[]; labelsOut?: number; hide?: string[] };
const RETURNS: Record<string, Ret> = {
  a: { k: [[0, 1], [44, 1], [168, 26], [191, 26]], cam: [[0, 600, 330, 1.15], [191, 790, 334, 1.21]], cards: ["kidnap"], missions: [1, 2] },
  b: { k: [[0, 26], [18, 26], [172, 39], [191, 39]], cam: [[0, 1270, 330, 1.2], [191, 1450, 334, 1.25]], cards: ["stay", "deal"], missions: [3] },
  c: { k: [[0, 39], [12, 39], [116, 63], [191, 63]], cam: [[0, 1716, 290, 1.40], [116, 1716, 292, 1.46], [176, SHEET_W / 2, SHEET_H / 2 + 10, 0.54], [191, SHEET_W / 2, SHEET_H / 2 + 10, 0.54]], cards: ["nagappa"], missions: [4], labelsOut: 122 },
  d: { k: [[0, 63], [18, 63], [150, 79], [191, 79]], cam: [[0, 2620, 330, 1.18], [191, 2800, 334, 1.24]], cards: ["govindaraj"], missions: [5], ahead: [101, 108] },
  // Chapter II (24 Dec 2026): the same calendar, each time it stops on the date the line says ("2 August.", "16 August.")
  e: { k: [[0, 2], [16, 2], [50, 4], [191, 4]], cam: [[0, 690, 330, 1.25], [62, 975, 262, 1.62], [191, 990, 256, 1.72]], cards: [], missions: [] },
  f: { k: [[0, 13], [16, 13], [56, 18], [191, 18]], cam: [[0, 1110, 262, 1.5], [66, 1035, 250, 1.6], [191, 1032, 247, 1.66]], cards: [], missions: [] },
  // Chapter III (24 Dec 2026, Mac). hide: no red dot on 29 August, it would give the court's stay away before the line does
  g: { k: [[0, 4], [16, 4], [40, 5], [287, 5]], cam: [[0, 990, 256, 1.6], [60, 1062, 256, 1.66], [287, 1078, 252, 1.82]], cards: [], missions: [] }, // "3 August."
  h: { k: [[0, 5], [18, 5], [50, 7], [143, 7]], cam: [[0, 1062, 256, 1.62], [60, 1190, 258, 1.66], [143, 1200, 256, 1.72]], cards: [], missions: [] }, // "2 days later, it's decided."
  i: { k: [[0, 12], [4, 12], [34, 21], [84, 21], [112, 30], [239, 30]], cam: [[0, 1040, 300, 1.36], [84, 1050, 300, 1.42], [239, 1040, 300, 1.50]], cards: [], missions: [] }, // "19 August. ... 28 August. Day 30."
  j: { k: [[0, 30], [22, 30], [46, 31], [191, 31]], cam: [[0, 990, 282, 1.56], [60, 1030, 280, 1.60], [191, 1036, 272, 1.68]], cards: [], missions: [], hide: ["stay"] }, // "29 August. That morning,"
  // Chapter V (24 Dec 2026, Mac): "28 September. Day 61." S09c runs on to the 30th, so this one stops on the 28th
  k: { k: [[0, 60], [14, 60], [36, 61], [143, 61]], cam: [[0, 1650, 300, 1.52], [60, 1735, 296, 1.60], [143, 1742, 292, 1.66]], cards: [], missions: [] },
};
const SCY = 600; // where the paper's camera centre sits on screen (the date and counter keep the top)

const ease = Easing.inOut(Easing.cubic);
const track = (keys: [number, number][], f: number) => {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [fa, a] = keys[i], [fb, b] = keys[i + 1];
    if (f <= fb) return a + (b - a) * ease((f - fa) / (fb - fa));
  }
  return keys[keys.length - 1][1];
};
const camAt = (keys: [number, number, number, number][], f: number) => {
  if (f <= keys[0][0]) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f <= b[0]) {
      const u = ease((f - a[0]) / (b[0] - a[0]));
      return [f, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] * Math.pow(b[3] / a[3], u)] as [number, number, number, number];
    }
  }
  return keys[keys.length - 1];
};
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

// ---------- the red beacon (the kit's place marker, made in SVG): a white-hot red dot, rings drift out and fade ----------
const Beacon: React.FC<{ x: number; y: number; f: number; t0: number; a: number }> = ({ x, y, f, t0, a }) => {
  const per = 2.8 * FPS;
  const rings = [0, 1].map((i) => {
    const u = ((f - t0 + i * per / 2) % per + per) % per / per;
    const r = 5 + 17 * Math.sin((u * Math.PI) / 2);
    const o = (u < 0.1 ? u / 0.1 : 1 - (u - 0.1) / 0.9) * 0.95;
    return <circle key={i} cx={x} cy={y} r={r} fill="none" stroke="#ff3a2a" strokeWidth={1.6} opacity={o * a} />;
  });
  return (
    <g style={{ filter: "drop-shadow(0 0 3px rgba(255,40,25,.85))" }}>
      {rings}
      <circle cx={x} cy={y} r={5.5} fill="url(#veerBeacon)" opacity={a} />
    </g>
  );
};

const NEON: React.CSSProperties = {
  position: "absolute", fontFamily: "Courier Prime", fontWeight: 700, lineHeight: 1, textTransform: "uppercase",
  color: "#FFD49A", WebkitTextStroke: "1.3px #FFA238", whiteSpace: "nowrap",
};

// ---------- one return ----------
const Calendar: React.FC<{ r: string }> = ({ r }) => {
  useFonts();
  const f = useCurrentFrame();
  const R = RETURNS[r];
  const k = track(R.k, f);
  const [, cx, cy, s] = camAt(R.cam, f);
  const S = (p: P): P => [(p[0] - cx) * s + 960, (p[1] - cy) * s + SCY];
  const reach = (d: number) => clamp01((k - d) * 4 + 1); // 0 -> 1 as the count reaches day d
  const day = Math.max(1, Math.floor(k + 1e-6));
  const fAt = (v: number) => { let t = 0; while (t < N && track(R.k, t) < v - 0.25) t++; return t; }; // the frame the count reaches v
  const fadeIn = interpolate(f, [0, 14], [0, 1], { extrapolateRight: "clamp" });
  const labelsA = R.labelsOut ? interpolate(f, [R.labelsOut, R.labelsOut + 10], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;

  // the sheet
  const [sx, sy] = S([0, 0]);
  const sw = SHEET_W * s, sh = SHEET_H * s;

  // cells
  const cells: React.ReactNode[] = [];
  const nums: React.ReactNode[] = [];
  let cur: React.ReactNode = null;
  MONTHS.forEach((M, m) => {
    for (let date = 1; date <= M.days; date++) {
      const d = date + M.off;
      const [x, y] = S(cellAt(m, date));
      const w = CW * s, h = CH * s, ins = 3.5 * s;
      if (x + w < -40 || x > 1960) continue;
      const inside = d >= 1 && d <= 108;
      const re = inside ? reach(d) : 0;
      const hl = inside ? re * (1 - reach(d + 1)) : 0;
      const passed = re - hl;
      const fillA = 0.15 * passed + 0.26 * hl;
      cells.push(
        <rect key={`c${m}-${date}`} x={x + ins} y={y + ins} width={w - 2 * ins} height={h - 2 * ins} rx={3 * s}
          fill={`rgba(255,164,70,${fillA.toFixed(3)})`}
          stroke={inside ? `rgba(${Math.round(242 + 13 * passed)},${Math.round(240 - 64 * passed)},${Math.round(233 - 143 * passed)},${(0.11 + 0.12 * passed).toFixed(3)})` : "rgba(242,240,233,.05)"}
          strokeWidth={1} />,
      );
      const col = !inside ? "#4B514D" : passed > 0.5 ? "#D2D0C9" : "#70756F";
      nums.push(
        <text key={`n${m}-${date}`} x={x + 11 * s} y={y + 25 * s} fontFamily="Courier Prime" fontWeight={700} fontSize={19 * s} fill={col} opacity={1 - hl}>{date}</text>,
      );
      if (hl > 0.01) {
        cur = (
          <g key="cur" opacity={hl}>
            <rect x={x + ins} y={y + ins} width={w - 2 * ins} height={h - 2 * ins} rx={3 * s} fill="none" stroke="#FFA238" strokeWidth={1.6} style={{ filter: "url(#acvGlowLine)" }} />
            <text x={x + 11 * s} y={y + 25 * s} fontFamily="Courier Prime" fontWeight={700} fontSize={19 * s} fill="#FFD49A" stroke="#FFA238" strokeWidth={0.8} style={{ filter: "url(#acvGlowDay)" }}>{date}</text>
          </g>
        );
      }
    }
  });

  // mission bars: per week row, drawn up to the count; uncertain ends dashed
  const bars: React.ReactNode[] = [];
  const labels: React.ReactNode[] = [];
  MISSIONS.forEach((Mi) => {
    if (k < Mi.a - 0.25) return;
    let seg: { x0: number; x1: number; y: number; soft: boolean }[] = [];
    for (let d = Mi.a; d <= Mi.b; d++) {
      const re = reach(d);
      if (re <= 0) break;
      const [x, y] = S(cellOfDay(d));
      const soft = (Mi.softA && d === Mi.a) || (Mi.softB && d === Mi.b) || false;
      const yb = y + (CH - 11) * s;
      const x0 = x + (d === Mi.a ? 9 : 0) * s, x1 = x0 + (CW * s - (d === Mi.a ? 9 * s : 0) - (d === Mi.b ? 9 * s : 0)) * re;
      const last = seg[seg.length - 1];
      if (last && !soft && !last.soft && Math.abs(last.y - yb) < 1 && Math.abs(last.x1 - x0) < 2) last.x1 = x1;
      else seg.push({ x0, x1, y: yb, soft });
    }
    seg.forEach((g, i) => bars.push(
      <path key={`m${Mi.n}-${i}`} d={`M${g.x0.toFixed(1)} ${g.y.toFixed(1)}L${g.x1.toFixed(1)} ${g.y.toFixed(1)}`} stroke="#FFD69A" strokeWidth={2.2}
        strokeDasharray={g.soft ? "6 6" : undefined} fill="none" strokeLinecap="round" />,
    ));
    if (seg.length && R.missions.includes(Mi.n) && k >= (Mi.labelDay ?? Mi.a) - 0.25) {
      const la = clamp01((f - fAt(Mi.labelDay ?? Mi.a)) / 8) * labelsA;
      const [x, y] = S(cellOfDay(Mi.labelDay ?? Mi.a));
      labels.push(
        <div key={`ml${Mi.n}`} style={{ position: "absolute", left: x + 10 * s, top: Mi.below ? y + (CH + 2) * s + 4 : y + (CH - 15) * s - 26, opacity: la }}>
          <div style={{ position: "absolute", inset: "-10px -18px", background: "radial-gradient(ellipse at 50% 55%, rgba(8,12,11,.78) 30%, rgba(8,12,11,0) 72%)" }} />
          <div style={{ ...NEON, position: "relative", fontSize: 20, letterSpacing: ".12em", WebkitTextStroke: "0.8px #FFA238", filter: "url(#acvGlowDay)" }}>
            {`MISSION ${Mi.n} · ${Mi.name}`}
          </div>
        </div>,
      );
    }
  });

  // events: beacons stay once reached; the card only in its own return
  const beacons: React.ReactNode[] = [];
  const cards: React.ReactNode[] = [];
  EVENTS.forEach((E) => {
    if (k < E.days[0] - 0.25 || (R.hide ?? []).includes(E.id)) return;
    const t0 = fAt(E.days[0]);
    const a = t0 === 0 ? 1 : clamp01((f - t0) / 6);
    const pts = E.days.map((d) => { const [x, y] = S(cellOfDay(d)); return [x + (CW - 15) * s, y + 15 * s] as P; });
    pts.forEach((p, i) => beacons.push(<Beacon key={`${E.id}${i}`} x={p[0]} y={p[1]} f={f} t0={t0} a={a} />));
    if (!R.cards.includes(E.id)) return;
    let dead = 0;
    if (E.id === "deal") dead = clamp01((k - 33.6) * 2.5); // 1 Sep: the radio news, and the deal goes out
    const flick = dead > 0 && dead < 1 ? (Math.floor(f / 2) % 3 === 0 ? 0.25 : 1) : 1;
    const ca = clamp01((f - Math.max(t0, 16)) / 8) * labelsA * flick;
    const [px, py] = pts[pts.length - 1];
    const bx = px + E.dx, by = py + E.dy;
    const alive = E.id === "deal" && dead < 1;
    cards.push(
      <React.Fragment key={`card${E.id}`}>
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: ca }}>
          <path d={`M${px.toFixed(1)} ${(py + 9).toFixed(1)}L${px.toFixed(1)} ${(by - 4).toFixed(1)}L${(bx - 2).toFixed(1)} ${(by - 4).toFixed(1)}`} stroke="rgba(242,240,233,.55)" strokeWidth={1.2} fill="none" />
        </svg>
        <div style={{
          position: "absolute", left: bx, top: by - 30, opacity: ca, padding: "11px 18px 10px", borderRadius: 4,
          background: "rgba(17,25,23,.92)", boxShadow: alive ? "0 0 10px rgba(255,162,56,.35), 0 4px 18px rgba(0,0,0,.45)" : "0 4px 18px rgba(0,0,0,.45)",
          border: alive ? "1.5px solid #FFA238" : `1.5px solid rgba(242,240,233,${dead > 0.5 ? 0.22 : 0.42})`,
        }}>
          <div style={{ fontFamily: "Special Elite", fontSize: 30, lineHeight: 1.1, whiteSpace: "nowrap", color: dead > 0.5 ? "#858984" : "#F2F0E9",
            textDecoration: dead > 0.5 ? "line-through" : "none", textDecorationThickness: 1.5 }}>{E.title}</div>
          <div style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 18, letterSpacing: ".09em", textTransform: "uppercase", color: "#A8AAA5", marginTop: 7, whiteSpace: "nowrap" }}>
            {dead > 0.5 ? "1 Sept · gone" : E.sub}
          </div>
        </div>
      </React.Fragment>,
    );
  });

  // what waits ahead (S09d): the court's ruling and the release, as faint dashed rings, no words
  const ahead = (R.ahead ?? []).map((d) => {
    const [x, y] = S(cellOfDay(d));
    const a = interpolate(f, [150, 170], [0, 0.55], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return <rect key={`ah${d}`} x={x + 7 * s} y={y + 7 * s} width={(CW - 14) * s} height={(CH - 14) * s} rx={4 * s} fill="none" stroke="#A8AAA5" strokeWidth={1.2} strokeDasharray="5 5" opacity={a} />;
  });

  // binding
  const rings: React.ReactNode[] = [];
  for (let x = 44; x < SHEET_W - 30; x += 46) {
    const [hx, hy] = S([x, BIND * 0.62]);
    const [tx, ty] = S([x - 7, -16]);
    if (hx < -30 || hx > 1950) continue;
    rings.push(
      <g key={`b${x}`}>
        <circle cx={hx} cy={hy} r={5 * s} fill="#070a09" />
        <path d={`M${hx.toFixed(1)} ${hy.toFixed(1)}C${(hx - 1 * s).toFixed(1)} ${(hy - 22 * s).toFixed(1)} ${(tx - 6 * s).toFixed(1)} ${(ty + 6 * s).toFixed(1)} ${tx.toFixed(1)} ${ty.toFixed(1)}`}
          stroke="#7D817C" strokeWidth={3.4 * s} fill="none" strokeLinecap="round" />
        <path d={`M${(hx - 1 * s).toFixed(1)} ${(hy - 3 * s).toFixed(1)}C${(hx - 2 * s).toFixed(1)} ${(hy - 21 * s).toFixed(1)} ${(tx - 6 * s).toFixed(1)} ${(ty + 5 * s).toFixed(1)} ${(tx - 1 * s).toFixed(1)} ${(ty + 1 * s).toFixed(1)}`}
          stroke="rgba(216,215,209,.55)" strokeWidth={1 * s} fill="none" strokeLinecap="round" />
      </g>,
    );
  }

  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, #18211E 0%, #111917 55%, #0A0F0E 100%)", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: 0, height: 0 }} dangerouslySetInnerHTML={{ __html: glowDefs(f) }} />
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
          <defs>
            <radialGradient id="veerBeacon"><stop offset="0%" stopColor="#ffffff" /><stop offset="20%" stopColor="#fff3ec" /><stop offset="40%" stopColor="#ff9a80" /><stop offset="64%" stopColor="#ff3a26" /><stop offset="100%" stopColor="#d8160c" /></radialGradient>
            <linearGradient id="veerPaper" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#222C29" /><stop offset="100%" stopColor="#1A2320" /></linearGradient>
            <filter id="veerShadow" x="-10%" y="-10%" width="120%" height="130%"><feGaussianBlur stdDeviation={18 * s} /></filter>
            <pattern id="veerFibre" patternUnits="userSpaceOnUse" width={512} height={512}><image href={staticFile("veer/grain.png")} width={512} height={512} /></pattern>
          </defs>
          <rect x={sx + 10 * s} y={sy + 26 * s} width={sw} height={sh} rx={8 * s} fill="rgba(0,0,0,.55)" style={{ filter: "url(#veerShadow)" }} />
          <rect x={sx} y={sy} width={sw} height={sh} rx={8 * s} fill="url(#veerPaper)" stroke="rgba(242,240,233,.08)" strokeWidth={1} />
          <rect x={sx} y={sy} width={sw} height={sh} rx={8 * s} fill="url(#veerFibre)" opacity={0.07} style={{ mixBlendMode: "screen" }} />
          {[1, 2, 3, 4].map((m) => { const [x0, y0] = S([panelX(m), BIND + 12]); const [, y1] = S([0, SHEET_H - 16]); return <line key={`dv${m}`} x1={x0} y1={y0} x2={x0} y2={y1} stroke="rgba(242,240,233,.08)" strokeWidth={1} />; })}
          {MONTHS.map((M, m) => {
            const [x, y] = S([panelX(m) + PW / 2, BIND + 44]);
            return <text key={`mh${m}`} x={x} y={y} textAnchor="middle" fontFamily="Courier Prime" fontWeight={700} fontSize={26 * s} letterSpacing={0.16 * 26 * s} fill="#D8D7D1">{`${M.name} 2000`}</text>;
          })}
          {MONTHS.map((M, m) => ["S", "M", "T", "W", "T", "F", "S"].map((w, i) => {
            const [x, y] = S([panelX(m) + PAD + i * CW + CW / 2, GY - 11]);
            return <text key={`wd${m}${i}`} x={x} y={y} textAnchor="middle" fontFamily="Courier Prime" fontWeight={700} fontSize={14 * s} fill="#858984">{w}</text>;
          }))}
          {cells}
          {nums}
          {ahead}
          <g style={{ filter: "url(#acvGlowLine)" }}>{bars}</g>
          {cur}
          {rings}
          {beacons}
        </svg>
        {cards}
        {labels}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 58%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 13% 9%, rgba(5,9,8,.55) 0%, rgba(5,9,8,.22) 22%, rgba(0,0,0,0) 40%)" }} />
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <div style={{ ...NEON, left: 70, top: 52, fontSize: 50, letterSpacing: ".06em", filter: "url(#acvGlowDate)" }}>{dateText(day)}</div>
        <div style={{ ...NEON, right: 72, top: 62, fontSize: 30, letterSpacing: ".10em", WebkitTextStroke: "1.0px #FFA238", filter: "url(#acvGlowDay)" }}>{`DAY ${day} / 108`}</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile("veer/grain.png")})`, backgroundPosition: `${(f * 37) % 256}px ${(f * 61) % 256}px`, opacity: 0.10, mixBlendMode: "overlay" }} />
    </AbsoluteFill>
  );
};

export const VeerS09a: React.FC = () => <Calendar r="a" />;
export const VeerS09b: React.FC = () => <Calendar r="b" />;
export const VeerS09c: React.FC = () => <Calendar r="c" />;
export const VeerS09d: React.FC = () => <Calendar r="d" />;
export const VeerCh2A: React.FC = () => <Calendar r="e" />;
export const VeerCh2B: React.FC = () => <Calendar r="f" />;

export const VeerCh3A: React.FC = () => <Calendar r="g" />;
export const VeerCh3B: React.FC = () => <Calendar r="h" />;
export const VeerCh3C: React.FC = () => <Calendar r="i" />;
export const VeerCh3D: React.FC = () => <Calendar r="j" />;
export const VeerCh5A: React.FC = () => <Calendar r="k" />;

export const RegVeerCalendar: React.FC = () => (
  <>
    <Composition id="VEER-CH10-S09a-Calendar" component={VeerS09a} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09b-Calendar" component={VeerS09b} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09c-Calendar" component={VeerS09c} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09d-Calendar" component={VeerS09d} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH02-S09a1-Calendar" component={VeerCh2A} durationInFrames={144} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH02-S09a2-Calendar" component={VeerCh2B} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH03-S11-Calendar" component={VeerCh3A} durationInFrames={288} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH03-S11b-Calendar" component={VeerCh3B} durationInFrames={144} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH03-S11c-Calendar" component={VeerCh3C} durationInFrames={240} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH03-S11d-Calendar" component={VeerCh3D} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH05-S02b-Calendar" component={VeerCh5A} durationInFrames={144} fps={FPS} width={1920} height={1080} />
  </>
);
