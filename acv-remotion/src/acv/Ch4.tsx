// Chapter 4 "Stopped" graphics.
//  CH04-S01-ChapterCard  rows of vehicles roll in, slow down and stop
//  CH04-S03-Vehicles     vehicles about 56 lakh (55.59, Mar 2015) to 1.28 crore (2026) against 14,000 km of road (paper look)
//  CH04-S04-OneKm        one kilometre of road and its 900 vehicles, two-wheelers picked out (paper look)
//  CH04-S05-ORR          the 17 km Outer Ring Road stretch, about 10 lakh workers (flat day look)
//  CH04-S06-TwoClocks    10 km at peak: 36 min 9 s (TomTom) beside 34.5 min (traffic police) (paper look)
//  CH04-S08-Metro        Namma Metro draws in, 6.7 km (2011) to 103.6 km (2026) (flat day look)
//  CH04-S09-Loop         a road is widened, fills again: the loop (paper look)
// Data: public/ch4/ch4.json from ACV-CLAUDE-Tools\scripts\prep_ch4.py + bengaluru/map.json. No source lines on screen.
import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { D, Finish, Header, Tag, clamp, useJson } from "./Ch1Maps";

type P2 = [number, number];
type Ch4 = { km_px: number; orr: { n: string; p: P2 }[]; metro: { name: string; col: string; t: number; pts: P2[] }[]; majestic: P2 };
type MapData = { box: number; outline: string; lakes: { d: string }[] };
const io = Easing.inOut(Easing.cubic);
const pathOf = (pts: P2[]) => pts.map((p, i) => `${i ? "L" : "M"}${p[0]},${p[1]}`).join("");

// ============================================================ 4.1 chapter card
export const CH4_CARD_FRAMES = 240;
export const ChapterCardStopped: React.FC = () => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [14, 34], [0, 1], clamp);
  const b = interpolate(frame, [30, 58], [0, 1], clamp);
  const out = interpolate(frame, [CH4_CARD_FRAMES - 16, CH4_CARD_FRAMES - 2], [1, 0], clamp);
  // distance travelled: fast, then easing to a dead stop at f150
  const travel = interpolate(frame, [0, 150], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ROWS = 5;
  return (
    <AbsoluteFill style={{ backgroundColor: "rgb(212,211,208)" }}>
      <AbsoluteFill style={{ opacity: out }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: ROWS }, (_, r) => {
            const y = 700 + r * 62, dir = r % 2 ? -1 : 1;
            let x = -40;
            const cars: React.ReactNode[] = [];
            for (let i = 0; i < 44; i++) {
              const w = 30 + random(`w${r}-${i}`) * 44;
              const gap = 8 + random(`g${r}-${i}`) * 10;
              const off = (1 - travel) * (1500 + random(`o${r}-${i}`) * 900) * dir;
              cars.push(<rect key={i} x={x + off} y={y} width={w} height={34} rx={5} fill="none" stroke={C.ink} strokeWidth={1.4} opacity={0.5} />);
              x += w + gap;
            }
            return <g key={r}>{cars}<line x1={0} y1={y + 48} x2={1920} y2={y + 48} stroke={C.ink} strokeWidth={1} strokeDasharray="26 22" opacity={0.25} /></g>;
          })}
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: a, marginRight: "-0.34em" }}>CHAPTER 4</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>Stopped</div>
        </div>
      </AbsoluteFill>
      <Finish grain={0.09} />
    </AbsoluteFill>
  );
};

// ============================================================ 4.3 vehicles against roads
export const VEH_FRAMES = 720;
export const Vehicles: React.FC = () => {
  const frame = useCurrentFrame();
  const yearF = interpolate(frame, [80, 330], [2015, 2026], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const lakh = 55.6 * Math.pow(128 / 55.6, (yearF - 2015) / 11); // smooth growth between the two known counts
  const inA = interpolate(frame, [10, 34], [0, 1], clamp);
  const roadIn = interpolate(frame, [380, 404], [0, 1], clamp);
  const per = interpolate(frame, [500, 526], [0, 1], clamp);
  const BW = 1180, X0 = 190;
  const vw = (lakh / 128) * BW;
  return (
    <Paper>
      <DateStamp text={String(Math.round(yearF))} />
      <div style={{ position: "absolute", left: X0, top: 190, opacity: inA }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>REGISTERED VEHICLES</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 24, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 200, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{lakh < 100 ? lakh.toFixed(1) : (lakh / 100).toFixed(2)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 84, color: C.ink }}>{lakh < 100 ? "lakh" : "crore"}</div>
          <div style={{ fontFamily: mono, fontSize: 24, color: C.mute, fontVariantNumeric: "tabular-nums" }}>{(lakh / 10).toFixed(1)} million</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 520, width: BW + 400, opacity: inA }}>
        <div style={{ fontFamily: mono, fontSize: 20, letterSpacing: "0.2em", color: C.mute }}>VEHICLES</div>
        <div style={{ position: "relative", height: 74, marginTop: 10 }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: vw, height: 74, background: C.ink }} />
          <div style={{ position: "absolute", left: (55.6 / 128) * BW, top: -8, width: 2, height: 90, background: C.rust }} />
          <div style={{ position: "absolute", left: (55.6 / 128) * BW + 10, top: 82, fontFamily: mono, fontSize: 18, color: C.rust }}>2015</div>
        </div>
        <div style={{ opacity: roadIn, marginTop: 62 }}>
          <div style={{ fontFamily: mono, fontSize: 20, letterSpacing: "0.2em", color: C.mute }}>ROADS</div>
          <div style={{ display: "flex", alignItems: "center", gap: 24, marginTop: 10 }}>
            <div style={{ width: (55.6 / 128) * BW, height: 74, boxSizing: "border-box", border: `2px solid ${C.ink}`, background: "repeating-linear-gradient(90deg, rgba(30,27,24,0.18) 0 26px, transparent 26px 48px) center/100% 3px no-repeat" }} />
            <div style={{ fontFamily: sans, fontSize: 32, color: C.ink }}>about 14,000 km. <span style={{ color: C.rust }}>They did not double.</span></div>
          </div>
        </div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 900, opacity: per, fontFamily: sans, fontSize: 36, color: C.ink }}>
        About <span style={{ fontFamily: serif, fontWeight: 700, fontSize: 56, color: C.rust }}>900</span> vehicles for every kilometre of road.
      </div>
    </Paper>
  );
};

// ============================================================ 4.4 one kilometre
export const ONEKM_FRAMES = 720;
export const OneKm: React.FC = () => {
  const frame = useCurrentFrame();
  const N = 900, TW = 612; // 68% two-wheelers (87 lakh of 1.28 crore)
  const kinds = useMemo(() => {
    const k = Array.from({ length: N }, (_, i) => (i < TW ? 0 : i < TW + 177 ? 1 : 2)); // 0 two-wheeler, 1 car, 2 other
    return k.map((v, i) => [random(`k${i}`), v] as [number, number]).sort((p, q) => p[0] - q[0]).map((p) => p[1]);
  }, []);
  const COLS = 75, ROWS = 12, X0 = 140, W = 1640, Y0 = 430, CW = W / COLS, RH = 31;
  const shown = interpolate(frame, [70, 380], [0, N], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const road = interpolate(frame, [6, 50], [0, 1], { ...clamp, easing: io });
  const hi = interpolate(frame, [440, 470], [0, 1], clamp);
  const delhi = interpolate(frame, [570, 596], [0, 1], clamp);
  return (
    <Paper>
      <div style={{ position: "absolute", left: X0, top: 110 }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: road }}>ONE KILOMETRE OF ROAD</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 2 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 190, lineHeight: 1.05, color: C.ink, fontVariantNumeric: "tabular-nums", opacity: road }}>{Math.round(shown)}</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, opacity: road }}>vehicles</div>
        </div>
      </div>
      <div style={{ position: "absolute", right: 140, top: 190, textAlign: "right", opacity: hi }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 110, lineHeight: 1, color: C.rust }}>68%</div>
        <div style={{ fontFamily: sans, fontSize: 32, color: C.ink, marginTop: 6 }}>are two-wheelers</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={X0 - 10} y={Y0 - 14} width={(W + 20) * road} height={ROWS * RH + 22} fill="#DDD4C2" stroke={C.ink} strokeWidth={1.5} />
        {kinds.map((k, i) => {
          const a = Math.max(0, Math.min(1, shown - i));
          if (a <= 0) return null;
          const cx = X0 + (i % COLS) * CW + CW / 2, cy = Y0 + Math.floor(i / COLS) * RH + RH / 2 - 3;
          const w = k === 0 ? 9 : k === 1 ? 17 : 19, h = k === 0 ? 5 : k === 1 ? 10 : 15;
          const col = k === 0 ? (hi > 0 ? C.rust : C.ink) : C.ink;
          return <rect key={i} x={cx - w / 2} y={cy - h / 2} width={w} height={h} rx={k === 0 ? 2.5 : 2} fill={k === 2 ? "none" : col} stroke={col} strokeWidth={1.4} opacity={a * (k === 0 ? 1 : 1 - hi * 0.55)} />;
        })}
        <g opacity={road}>
          <line x1={X0} y1={Y0 + ROWS * RH + 40} x2={X0 + W * road} y2={Y0 + ROWS * RH + 40} stroke={C.ink} strokeWidth={2} />
          <line x1={X0} y1={Y0 + ROWS * RH + 30} x2={X0} y2={Y0 + ROWS * RH + 50} stroke={C.ink} strokeWidth={2} />
          <line x1={X0 + W} y1={Y0 + ROWS * RH + 30} x2={X0 + W} y2={Y0 + ROWS * RH + 50} stroke={C.ink} strokeWidth={2} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: X0, right: 140, top: Y0 + ROWS * RH + 58, textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.2em", color: C.mute, opacity: road }}>1 KM</div>
      <div style={{ position: "absolute", left: X0, top: 950, display: "flex", gap: 34, fontFamily: mono, fontSize: 20, color: C.mute, opacity: road }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 14, height: 8, borderRadius: 3, background: hi > 0 ? C.rust : C.ink, display: "inline-block" }} />two-wheeler</span>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 22, height: 13, borderRadius: 2, background: C.ink, display: "inline-block" }} />car</span>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 24, height: 18, border: `1.5px solid ${C.ink}`, boxSizing: "border-box", display: "inline-block" }} />auto, cab, bus, lorry</span>
      </div>
      <div style={{ position: "absolute", right: 140, top: 946, fontFamily: sans, fontSize: 30, color: C.ink, opacity: delhi }}>Delhi: about 480.</div>
    </Paper>
  );
};

// ============================================================ 4.5 the Outer Ring Road stretch
export const ORR_FRAMES = 840;
export const OrrStretch: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch4>("ch4/ch4.json");
  const pts = useMemo(() => (d ? d.orr.map((o) => o.p) : []), [d]);
  const parks = useMemo(() => (pts.length < 2 ? [] : Array.from({ length: 120 }, (_, i) => {
    const u = random(`u${i}`) * (pts.length - 1), k = Math.min(pts.length - 2, Math.floor(u)), f = u - k;
    const a = pts[k], b = pts[k + 1];
    const nx = -(b[1] - a[1]), ny = b[0] - a[0], nl = Math.hypot(nx, ny) || 1;
    const off = (random(`s${i}`) - 0.5) * 34;
    return { x: a[0] + (b[0] - a[0]) * f + (nx / nl) * off, y: a[1] + (b[1] - a[1]) * f + (ny / nl) * off, u: u / (pts.length - 1), s: 1.6 + random(`z${i}`) * 2.2 };
  })), [pts]);
  if (!map || !d) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const zoom = interpolate(frame, [70, 230], [0, 1], { ...clamp, easing: io });
  const fx = 620, fy = 580; // focus point of the push-in
  const S = 1.02 + zoom * 1.5;
  const ox = interpolate(zoom, [0, 1], [960 - 500 * 1.02, 860 - fx * 2.52]), oy = interpolate(zoom, [0, 1], [548 - 500 * 1.02, 540 - fy * 2.52]);
  const scr = (p: P2): P2 => [p[0] * S + ox, p[1] * S + oy];
  const fill = interpolate(frame, [10, 50], [0, 1], clamp);
  const draw = interpolate(frame, [240, 360], [0, 1], { ...clamp, easing: io });
  const lit = interpolate(frame, [380, 560], [0, 1], clamp);
  const numIn = interpolate(frame, [560, 586], [0, 1], clamp);
  const workers = interpolate(frame, [560, 660], [0, 10], { ...clamp, easing: Easing.out(Easing.quad) });
  const ends: [number, number, number][] = [[0, -150, 90], [pts.length - 1, -210, -40]];
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 80% at 50% 50%, #E6E0D4 0%, #DCD5C7 60%, #CFC6B6 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <path d={map.outline} fill={D.india} opacity={fill} style={{ filter: "drop-shadow(0 6px 14px rgba(60,45,25,0.28))" }} />
          <g opacity={fill * 0.9}>{map.lakes.map((l, i) => <path key={i} d={l.d} fill={D.water} />)}</g>
          <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={2 / S * 1.4} strokeLinejoin="round" opacity={0.7 * fill} />
          {parks.map((p, i) => {
            const on = Math.max(0, Math.min(1, lit * 1.3 - p.u * 0.9 - random(`l${i}`) * 0.3) * 4);
            return <rect key={i} x={p.x - p.s} y={p.y - p.s} width={p.s * 2} height={p.s * 2} fill={D.accent} opacity={Math.min(1, on) * 0.75} />;
          })}
          <path d={pathOf(pts)} fill="none" stroke={D.card} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          <path d={pathOf(pts)} fill="none" stroke={D.ink} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        </g>
        {ends.map(([i]) => {
          const p = scr(pts[i]);
          return <circle key={i} cx={p[0]} cy={p[1]} r={9} fill={D.card} stroke={D.ink} strokeWidth={2.5} opacity={interpolate(frame, [i ? 350 : 240, i ? 366 : 256], [0, 1], clamp)} />;
        })}
      </svg>
      {ends.map(([i, dx, dy]) => {
        const p = scr(pts[i]);
        return <Tag key={i} x={p[0]} y={p[1]} bx={p[0] + dx} by={p[1] + dy} title={d.orr[i].n} sub={i ? "NORTH END" : "SOUTH END"} o={interpolate(frame, [i ? 356 : 246, i ? 376 : 266], [0, 1], clamp)} right />;
      })}
      <Header name="OUTER RING ROAD" sub="THE TECH PARK STRETCH" o={interpolate(frame, [230, 254], [0, 1], clamp)} />
      <div style={{ position: "absolute", left: 100, top: 380, textAlign: "left", opacity: numIn }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: D.accent }}>17 KM OF ROAD</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 190, lineHeight: 1, color: D.ink, fontVariantNumeric: "tabular-nums" }}>{Math.round(workers)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 80, color: D.ink }}>lakh</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 36, color: D.ink, marginTop: 10 }}>people work along it</div>
        <div style={{ fontFamily: mono, fontSize: 22, color: D.mute, marginTop: 8 }}>about 1 million · about 350 companies</div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 4.6 two clocks
export const CLOCKS_FRAMES = 600;
const Dial: React.FC<{ min: number; p: number; col: string }> = ({ min, p, col }) => {
  const R = 150, ang = (min / 60) * Math.PI * 2 * p;
  const large = ang > Math.PI ? 1 : 0;
  const ex = Math.sin(ang) * R, ey = -Math.cos(ang) * R;
  return (
    <svg width={300} height={300} viewBox="-170 -170 340 340" style={{ flexShrink: 0 }}>
      <circle r={R} fill="#F8F3E8" stroke={C.ink} strokeWidth={2.5} />
      {Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={-R + 8} x2={0} y2={-R + (i % 3 ? 18 : 26)} stroke={C.ink} strokeWidth={i % 3 ? 1.5 : 2.5} transform={`rotate(${i * 30})`} opacity={0.7} />)}
      {p > 0.001 && <path d={`M0,0 L0,${-R} A${R},${R} 0 ${large} 1 ${ex},${ey} Z`} fill={col} opacity={0.28} />}
      <line x1={0} y1={0} x2={ex * 0.92} y2={ey * 0.92} stroke={col} strokeWidth={5} strokeLinecap="round" />
      <circle r={7} fill={C.ink} />
    </svg>
  );
};
export const TwoClocks: React.FC = () => {
  const frame = useCurrentFrame();
  const inA = interpolate(frame, [10, 34], [0, 1], clamp);
  const p1 = interpolate(frame, [50, 170], [0, 1], { ...clamp, easing: io });
  const inB = interpolate(frame, [250, 274], [0, 1], clamp);
  const p2 = interpolate(frame, [280, 390], [0, 1], { ...clamp, easing: io });
  const foot = interpolate(frame, [450, 476], [0, 1], clamp);
  const card = (left: number, o: number, kicker: string, big: string, small: string, min: number, p: number, col: string) => (
    <div style={{ position: "absolute", left, top: 270, width: 780, opacity: o, display: "flex", gap: 34, alignItems: "center" }}>
      <Dial min={min} p={p} col={col} />
      <div>
        <div style={{ fontFamily: mono, fontSize: 21, letterSpacing: "0.22em", color: col }}>{kicker}</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 84, lineHeight: 1.15, color: C.ink, fontVariantNumeric: "tabular-nums", whiteSpace: "nowrap" }}>{big}</div>
        <div style={{ fontFamily: sans, fontSize: 28, color: C.ink, marginTop: 4 }}>{small}</div>
      </div>
    </div>
  );
  return (
    <Paper>
      <div style={{ position: "absolute", left: 0, right: 0, top: 110, textAlign: "center", fontFamily: mono, fontSize: 26, letterSpacing: "0.3em", color: C.ink, opacity: inA }}>TEN KILOMETRES, AT PEAK HOUR · 2025</div>
      {card(130, inA, "A NAVIGATION COMPANY", `${Math.floor(36.15 * p1)} min ${Math.round(((36.15 * p1) % 1) * 60)} s`, "measured from drivers' phones and cars", 36.15, p1, C.rust)}
      {card(1000, inB, "THE TRAFFIC POLICE", `${(34.5 * p2).toFixed(1)} min`, "from the city's own counts", 34.5, p2, C.water)}
      <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: foot }}>
        <div style={{ fontFamily: sans, fontSize: 38, color: C.ink }}>Two counts, a minute and a half apart. <span style={{ color: C.rust }}>Both about 17 km an hour.</span></div>
      </div>
    </Paper>
  );
};

// ============================================================ 4.8 the metro
export const METRO_FRAMES = 840;
const MILE: [number, number, number][] = [[60, 2011, 0], [130, 2011, 6.7], [330, 2017, 42.3], [560, 2025, 96.1], [660, 2026, 103.6]]; // frame, year, km open
export const Metro: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch4>("ch4/ch4.json");
  if (!map || !d) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const S = 1.0, ox = 640 - 500 * S, oy = 548 - 500 * S;
  const fill = interpolate(frame, [6, 46], [0, 1], clamp);
  const fs = MILE.map((m) => m[0]);
  const year = Math.round(interpolate(frame, fs, MILE.map((m) => m[1]), clamp));
  const km = interpolate(frame, fs, MILE.map((m) => m[2]), clamp);
  // each group of lines draws during its own window
  const WIN: [number, number][] = [[60, 130], [150, 330], [340, 400], [410, 480], [490, 560], [580, 660]];
  const mj: P2 = [d.majestic[0] * S + ox, d.majestic[1] * S + oy];
  const end = interpolate(frame, [700, 726], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 80% at 40% 50%, #E6E0D4 0%, #DCD5C7 60%, #CFC6B6 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <clipPath id="cityclip4"><path d={map.outline} /></clipPath>
          <path d={map.outline} fill={D.india} opacity={fill} style={{ filter: "drop-shadow(0 6px 14px rgba(60,45,25,0.28))" }} />
          <g opacity={fill * 0.6}>{map.lakes.map((l, i) => <path key={i} d={l.d} fill={D.water} />)}</g>
          <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={2} strokeLinejoin="round" opacity={0.7 * fill} />
          {d.metro.map((m, i) => {
            const p = interpolate(frame, WIN[m.t], [0, 1], { ...clamp, easing: io });
            return (
              <g key={i} opacity={p > 0 ? 1 : 0}>
                <path d={pathOf(m.pts)} fill="none" stroke={D.card} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
                <path d={pathOf(m.pts)} fill="none" stroke={m.col} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
              </g>
            );
          })}
        </g>
        <circle cx={mj[0]} cy={mj[1]} r={8} fill={D.card} stroke={D.ink} strokeWidth={2.5} opacity={interpolate(frame, [150, 170], [0, 1], clamp)} />
      </svg>
      <Tag x={mj[0]} y={mj[1]} bx={mj[0] - 400} by={mj[1] - 60} title="MAJESTIC" sub="WHERE THE LINES CROSS" o={interpolate(frame, [160, 184], [0, 1], clamp)} />
      <div style={{ position: "absolute", left: 1200, top: 200, opacity: interpolate(frame, [40, 64], [0, 1], clamp) }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: D.accent }}>NAMMA METRO · {year}</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 190, lineHeight: 1.05, color: D.ink, fontVariantNumeric: "tabular-nums" }}>{km < 99.95 ? km.toFixed(1) : km.toFixed(1)}</div>
          <div style={{ fontFamily: sans, fontSize: 44, color: D.ink }}>km</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 34, color: D.ink, marginTop: 6 }}>of line open</div>
        <div style={{ marginTop: 34, display: "flex", flexDirection: "column", gap: 10 }}>
          {[["PURPLE", "#7B4B94", 0], ["GREEN", "#4E8B57", 1], ["YELLOW", "#C9A227", 4], ["PINK", "#C7607F", 5]].map(([n, col, t]) => (
            <div key={n as string} style={{ display: "flex", alignItems: "center", gap: 14, opacity: interpolate(frame, [WIN[t as number][0], WIN[t as number][0] + 20], [0, 1], clamp) }}>
              <div style={{ width: 54, height: 7, borderRadius: 4, background: col as string }} />
              <div style={{ fontFamily: mono, fontSize: 19, letterSpacing: "0.18em", color: D.ink }}>{n} LINE</div>
            </div>
          ))}
        </div>
        <div style={{ marginTop: 34, fontFamily: sans, fontSize: 32, color: D.accent, opacity: end, width: 600, lineHeight: 1.3 }}>The first train ran in October 2011, on 6.7 km of line.</div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 4.9 the loop
export const LOOP_FRAMES = 720;
export const RoadLoop: React.FC = () => {
  const frame = useCurrentFrame();
  const X0 = 190, W = 1540, Y = 330, LH = 46;
  const wide = interpolate(frame, [200, 260], [0, 1], { ...clamp, easing: io }); // two lanes become four
  const lanes = 2 + 2 * wide;
  // how full the road is: full, then half-empty after widening, then full again
  const fillA = interpolate(frame, [30, 150], [0, 1], clamp);
  const fillB = interpolate(frame, [300, 470], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const PER = 34;
  const steps = ["The road is full", "Widen it", "Driving gets easier", "More people drive"];
  const stepT = [150, 200, 270, 360];
  const end = interpolate(frame, [540, 566], [0, 1], clamp);
  const cur = frame < 200 ? 0 : frame < 270 ? 1 : frame < 360 ? 2 : frame < 480 ? 3 : 0;
  return (
    <Paper>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={X0} y={Y - (lanes * LH) / 2} width={W} height={lanes * LH} fill="#DDD4C2" stroke={C.ink} strokeWidth={2} />
        {Array.from({ length: 3 }, (_, i) => {
          const y = Y - (lanes * LH) / 2 + (i + 1) * LH;
          if (y > Y + (lanes * LH) / 2 - 4) return null;
          return <line key={i} x1={X0} y1={y} x2={X0 + W} y2={y} stroke={C.ink} strokeWidth={1.2} strokeDasharray="22 18" opacity={0.4} />;
        })}
        {Array.from({ length: 4 }, (_, lane) => Array.from({ length: PER }, (_, i) => {
          const isNew = lane === 0 || lane === 3;
          const a = isNew ? Math.max(0, Math.min(1, fillB * PER * 1.05 - (random(`n${lane}-${i}`) * PER))) : Math.max(0, Math.min(1, fillA * PER * 1.05 - random(`a${lane}-${i}`) * PER));
          if (a <= 0 || (isNew && wide < 1)) return null;
          const y = Y + (lane - 1.5) * LH;
          const drift = isNew ? 0 : (1 - fillB) * wide * Math.sin(frame / 9 + i) * 3;
          return <rect key={`${lane}-${i}`} x={X0 + 10 + i * (W / PER) + drift} y={y - 12} width={W / PER - 12} height={24} rx={4} fill={isNew ? C.rust : C.ink} opacity={a * 0.9} />;
        }))}
      </svg>
      <div style={{ position: "absolute", left: X0, top: 120, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: interpolate(frame, [6, 30], [0, 1], clamp) }}>WHY A WIDER ROAD FILLS UP AGAIN</div>
      <div style={{ position: "absolute", left: X0, top: 560, width: W, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        {steps.map((s, i) => {
          const o = interpolate(frame, [stepT[i], stepT[i] + 20], [0, 1], clamp);
          const on = cur === i && frame >= stepT[i];
          return (
            <React.Fragment key={s}>
              <div style={{ opacity: o, width: 300, height: 120, boxSizing: "border-box", border: `2px solid ${on ? C.rust : C.ink}`, background: "#F8F3E8", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontFamily: sans, fontSize: 30, color: on ? C.rust : C.ink, padding: 14 }}>{s}</div>
              {i < 3 && <div style={{ opacity: interpolate(frame, [stepT[i + 1] - 10, stepT[i + 1] + 6], [0, 1], clamp), fontFamily: serif, fontSize: 54, color: C.ink }}>→</div>}
            </React.Fragment>
          );
        })}
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: interpolate(frame, [470, 500], [0, 1], clamp) }}>
        <path d={`M${X0 + W - 150},684 C${X0 + W - 150},790 ${X0 + 150},790 ${X0 + 150},692`} fill="none" stroke={C.rust} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - interpolate(frame, [470, 530], [0, 1], { ...clamp, easing: io })} />
        <path d={`M${X0 + 150},684 l-10,18 l20,0 z`} fill={C.rust} opacity={interpolate(frame, [526, 536], [0, 1], clamp)} />
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 880, textAlign: "center", fontFamily: sans, fontSize: 38, color: C.ink, opacity: end }}>
        More road brings more cars. <span style={{ color: C.rust }}>Then the road is full again.</span>
      </div>
    </Paper>
  );
};
