// Chapter 7 "The Thirst" and Chapter 8 "Epilogue: Summer 2027" graphics.
//  CH07-S01-ChapterCard   lake blue, a water line sinks
//  CH07-S02-KaveriRoute   the river, the pipe to the city, and the 450 m climb (flat day look)
//  CH07-S03-UnderCity     cross-section: rain soaks in, then concrete, run-off, a falling water table, deeper wells (paper)
//  CH07-S05-Reservoir2023 KRS gauge falls to 22.33 tmcft, Nov 2023 (paper)
//  CH07-S06-Borewells     139 dots = 13,900 borewells; 69 go dry (paper)
//  CH07-S07-Supply        1,450 + 775 = 2,225 million litres a day (paper)
//  CH07-S09-Reservoir2026 KRS gauge: 46.78 (Dec 2025) to 15.85 tmcft (Dec 2026), alarm red (paper)
//  CH08-S01-Monsoon       the 2026 monsoon: India 12.6% short, Karnataka 35%, Bengaluru Urban 36% (paper)
//  CH08-S02-HowLong       two estimates on one calendar: 90 days and about 7 months (paper)
//  CH08-S03-CensusForm    a census form with one blank left (paper)
//  CH08-S06-EndCard       closing card
// Data: ch1/india.json. No source lines on screen.
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, DateStamp, Logo, Paper, mono, sans, serif } from "./theme";
import { D, Finish, Header, Tag, clamp, useJson } from "./Ch1Maps";
import { fade } from "./Ch5";

const io = Easing.inOut(Easing.cubic);
const ALARM = "#C4281C";
type India = { countries: { n: string; d: string }[]; rivers: { n: string; r: number; d: string }[]; px_per_deg: number };

// ============================================================ 7.1 chapter card
export const CH7_CARD_FRAMES = 240;
export const ChapterCardThirst: React.FC = () => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [CH7_CARD_FRAMES - 16, CH7_CARD_FRAMES - 2], [1, 0], clamp);
  const lvl = interpolate(frame, [0, 240], [560, 800], { ...clamp, easing: Easing.inOut(Easing.sin) });
  return (
    <AbsoluteFill style={{ backgroundColor: "#DDE5E8" }}>
      <AbsoluteFill style={{ opacity: out }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <rect x={0} y={lvl} width={1920} height={1080 - lvl} fill="#6D9EBF" opacity={0.85} />
          <line x1={0} y1={560} x2={1920} y2={560} stroke="#3D7598" strokeWidth={1.5} strokeDasharray="14 12" opacity={0.6} />
          <path d={`M0,${lvl} ${Array.from({ length: 33 }, (_, i) => `L${i * 60},${lvl + Math.sin(i * 0.9 + frame / 14) * 3}`).join(" ")}`} fill="none" stroke="#3D7598" strokeWidth={2.5} />
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 250, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: "#2F5F80", opacity: fade(frame, 14, 34), marginRight: "-0.34em" }}>CHAPTER 7</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: fade(frame, 30, 58) }}>The Thirst</div>
        </div>
      </AbsoluteFill>
      <Finish grain={0.08} />
    </AbsoluteFill>
  );
};

// ============================================================ 7.2 the Kaveri route
export const KAVERI_FRAMES = 900;
const STOPS: [string, string, number, number][] = [["INTAKE", "", 77.183, 12.308], ["T.K. HALLI", "PUMPS 1", 77.19, 12.42], ["HAROHALLI", "PUMPS 2", 77.47, 12.68], ["TATAGUNI", "PUMPS 3", 77.5, 12.84], ["BENGALURU", "", 77.59, 12.97]];
export const KaveriRoute: React.FC = () => {
  const frame = useCurrentFrame();
  const m = useJson<India>("ch1/india.json");
  if (!m) return <AbsoluteFill style={{ backgroundColor: D.india }} />;
  const S = m.px_per_deg, kx = Math.cos((20 * Math.PI) / 180);
  const raw = (lon: number, lat: number): [number, number] => [(lon - 80) * kx * S, -(lat - 20) * S];
  const zf = interpolate(frame, [0, 150], [0, 1], { ...clamp, easing: io });
  const Z = Math.exp(Math.log(7) + (Math.log(21) - Math.log(7)) * zf);
  const c = raw(77.05 + 0.1 * zf, 12.75 - 0.03 * zf), CX = 820, CY = 400;
  const ll = (lon: number, lat: number): [number, number] => { const p = raw(lon, lat); return [(p[0] - c[0]) * Z + CX, (p[1] - c[1]) * Z + CY]; };
  const krs = ll(76.57, 12.42);
  const pts = STOPS.map((s) => ll(s[2], s[3]));
  const pipe = interpolate(frame, [300, 520], [0, 1], { ...clamp, easing: io });
  const prof = fade(frame, 560, 590);
  const climb = interpolate(frame, [590, 760], [0, 1], { ...clamp, easing: io });
  // profile panel
  const PX = 330, PW = 1080, PY = 1000, PH = 150;
  const profPts: [number, number][] = [[0, 0], [0.04, 0.3], [0.5, 0.34], [0.54, 0.66], [0.78, 0.7], [0.82, 0.97], [1, 1]];
  const shown = profPts.filter((p) => p[0] <= climb + 0.001);
  return (
    <AbsoluteFill style={{ backgroundColor: D.india }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${CX - c[0] * Z},${CY - c[1] * Z}) scale(${Z})`}>
          {m.rivers.filter((r) => r.n === "Cauvery").map((r, i) => <path key={i} d={r.d} fill="none" stroke={D.water} strokeWidth={7 / Z} strokeLinecap="round" strokeLinejoin="round" />)}
          {m.rivers.filter((r) => r.n !== "Cauvery").map((r, i) => <path key={i} d={r.d} fill="none" stroke={D.water} strokeWidth={2.2 / Z} opacity={0.45} />)}
        </g>
        <path d={pts.map((p, i) => `${i ? "L" : "M"}${p[0]},${p[1]}`).join("")} fill="none" stroke={D.accent} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - pipe} />
        {pts.map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={i === 4 ? 12 : 8} fill={D.card} stroke={D.ink} strokeWidth={2.5} opacity={fade(frame, 290 + i * 70, 306 + i * 70)} />)}
        {/* a small dam at KRS: the lake held back on the upstream (west) side, a curved wall with buttresses on the downstream side */}
        <g transform={`translate(${krs[0]},${krs[1]}) rotate(18)`} opacity={fade(frame, 170, 196)}>
          <path d="M-6,-30 C-34,-46 -80,-38 -94,-14 C-104,4 -86,28 -52,32 C-30,35 -14,31 -6,30 Q-16,0 -6,-30 Z" fill={D.water} stroke={D.shore} strokeWidth={2} transform={`scale(${interpolate(frame, [176, 230], [0.35, 1], { ...clamp, easing: io })})`} />
          <path d="M-6,-34 Q-18,0 -6,34" fill="none" stroke={D.ink} strokeWidth={10} />
          <path d="M-6,-34 Q-18,0 -6,34" fill="none" stroke={D.card} strokeWidth={4} />
          {[-24, -12, 0, 12, 24].map((y) => { const x = -6 - (1 - (y * y) / 1156) * 6; return <line key={y} x1={x + 5} y1={y} x2={x + 17} y2={y} stroke={D.ink} strokeWidth={3} />; })}
        </g>
      </svg>
      <Tag x={krs[0] - 4} y={krs[1] - 40} bx={krs[0] - 30} by={krs[1] - 140} title="KRS DAM" sub="THE CITY'S RESERVOIR" o={fade(frame, 176, 200)} />
      <Tag x={pts[0][0]} y={pts[0][1]} bx={pts[0][0] + 110} by={pts[0][1] + 10} title="THE INTAKE" sub="THE WATER LEAVES THE RIVER" o={fade(frame, 250, 274)} />
      <Tag x={pts[4][0]} y={pts[4][1]} bx={pts[4][0] + 120} by={pts[4][1] - 70} title="BENGALURU" sub="ABOUT 100 KM OF PIPE" o={fade(frame, 510, 534)} />
      <div style={{ position: "absolute", left: 96, top: 150, fontFamily: mono, fontSize: 19, letterSpacing: "0.22em", color: D.shore, opacity: fade(frame, 160, 184) }}>RIVER KAVERI</div>
      <Header name="WHERE THE WATER COMES FROM" sub="KAVERI TO BENGALURU" o={fade(frame, 20, 44)} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 800, bottom: 0, background: "rgba(250,247,241,0.95)", borderTop: "1.5px solid rgba(30,27,24,0.6)", opacity: prof }}>
        <svg width={1920} height={280} style={{ position: "absolute" }}>
          <line x1={PX} y1={PY - 800} x2={PX + PW} y2={PY - 800} stroke={D.ink} strokeWidth={1.5} opacity={0.5} />
          <path d={`M${PX},${PY - 800} ${shown.map((p) => `L${PX + p[0] * PW},${PY - 800 - p[1] * PH}`).join(" ")} L${PX + (shown[shown.length - 1]?.[0] ?? 0) * PW},${PY - 800} Z`} fill="rgba(109,158,191,0.3)" stroke={D.shore} strokeWidth={3} strokeLinejoin="round" />
          {[0.02, 0.52, 0.8].map((x, i) => <text key={i} x={PX + x * PW} y={PY - 780} textAnchor="middle" fontFamily={mono} fontSize={17} fill={D.mute} opacity={climb > x ? 1 : 0}>PUMPS {i + 1}</text>)}
        </svg>
        <div style={{ position: "absolute", left: 96, top: 40, fontFamily: mono, fontSize: 19, letterSpacing: "0.2em", color: D.accent }}>THE CLIMB</div>
        <div style={{ position: "absolute", left: 96, top: 76, fontFamily: sans, fontSize: 26, color: D.ink, width: 210, lineHeight: 1.25 }}>river level to city level</div>
        <div style={{ position: "absolute", right: 96, top: 50, textAlign: "right", opacity: fade(frame, 740, 764) }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 92, lineHeight: 1, color: D.ink }}>450 m</div>
          <div style={{ fontFamily: sans, fontSize: 25, color: D.ink, marginTop: 8 }}>uphill, every litre</div>
        </div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 7.3 under the city
export const UNDER_FRAMES = 840;
export const UnderCity: React.FC = () => {
  const frame = useCurrentFrame();
  const G = 430; // ground line
  const cover = interpolate(frame, [250, 400], [0, 1], { ...clamp, easing: io });
  const table = interpolate(frame, [400, 700], [560, 900], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const wells = [520, 960, 1380];
  return (
    <Paper>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={0} y={G} width={1920} height={650} fill="#D9C9A8" />
        {Array.from({ length: 70 }, (_, i) => <circle key={i} cx={random(`sx${i}`) * 1920} cy={G + 20 + random(`sy${i}`) * 620} r={2 + random(`sr${i}`) * 3} fill="#B9A682" opacity={0.6} />)}
        <rect x={0} y={table} width={1920} height={1080 - table} fill="#6D9EBF" opacity={0.75} />
        <line x1={0} y1={table} x2={1920} y2={table} stroke="#3D7598" strokeWidth={3} />
        <line x1={0} y1={560} x2={1920} y2={560} stroke="#3D7598" strokeWidth={1.5} strokeDasharray="12 10" opacity={fade(frame, 420, 450) * 0.7} />
        {/* buildings */}
        {Array.from({ length: 16 }, (_, i) => {
          const x = 60 + i * 118, h = 60 + random(`bh${i}`) * 150, late = i % 2 === 1;
          const k = late ? cover : 1;
          return <rect key={i} x={x} y={G - h * k} width={84} height={h * k} fill="#EFE6D6" stroke={C.ink} strokeWidth={2} opacity={late ? fade(frame, 250, 290) : 1} />;
        })}
        {/* trees on the open ground, fading as it is covered */}
        {Array.from({ length: 8 }, (_, i) => <circle key={i} cx={190 + i * 236} cy={G - 26} r={24} fill={C.green} opacity={0.8 * (1 - cover)} />)}
        <rect x={0} y={G - 4} width={1920 * cover} height={14} fill={C.ink} />
        {/* rain */}
        {Array.from({ length: 60 }, (_, i) => {
          const x = random(`rx${i}`) * 1920, ph = (frame * 16 + random(`rp${i}`) * 900) % 900;
          const soak = cover < 0.5 || x > 1920 * cover;
          const y = 20 + ph;
          if (y < G - 10) return <line key={i} x1={x} y1={y} x2={x - 4} y2={y + 26} stroke="#3D7598" strokeWidth={2} opacity={0.7} />;
          if (soak && y < table) return <circle key={i} cx={x} cy={y} r={3.5} fill="#3D7598" opacity={0.8} />;
          if (!soak) return <circle key={i} cx={x + (y - G) * 2.2} cy={G - 12} r={3.5} fill="#3D7598" opacity={0.8} />;
          return null;
        })}
        {/* storm drain on the right */}
        <g opacity={fade(frame, 330, 360)}>
          <path d={`M1800,${G - 4} v70 h120`} fill="none" stroke={C.ink} strokeWidth={4} />
          <rect x={1804} y={G + 20} width={116} height={42} fill="#3D7598" opacity={0.7} />
        </g>
        {/* borewells */}
        {wells.map((x, i) => {
          const d0 = 600, d = i === 1 ? Math.max(d0, table + 60) : i === 0 ? d0 : Math.max(d0, Math.min(table + 30, 760));
          const dry = d < table;
          return (
            <g key={x} opacity={fade(frame, 60 + i * 20, 80 + i * 20)}>
              <line x1={x} y1={G - 6} x2={x} y2={d} stroke={C.ink} strokeWidth={5} />
              <rect x={x - 12} y={G - 30} width={24} height={24} fill={C.paper} stroke={C.ink} strokeWidth={2.5} />
              <circle cx={x} cy={d} r={8} fill={dry ? ALARM : "#3D7598"} />
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: 96, top: 80, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: fade(frame, 6, 30) }}>UNDER THE CITY</div>
      <div style={{ position: "absolute", right: 110, top: 80, textAlign: "right", fontFamily: sans, fontSize: 36, color: C.ink }}>
        <div style={{ opacity: fade(frame, 90, 114) * (1 - fade(frame, 250, 280)) }}>Rain soaks in. The ground fills.</div>
        <div style={{ opacity: fade(frame, 300, 324), marginTop: -46 }}>On concrete, rain runs off.</div>
      </div>
      <div style={{ position: "absolute", left: 96, top: 520, fontFamily: mono, fontSize: 19, letterSpacing: "0.16em", color: "#2F5F80", background: "rgba(239,230,214,0.85)", padding: "4px 10px", opacity: fade(frame, 440, 464) }}>WHERE THE WATER USED TO BE</div>
      <div style={{ position: "absolute", left: wells[1] + 26, top: 930, fontFamily: sans, fontSize: 30, color: C.paper, background: "rgba(30,27,24,0.82)", padding: "8px 16px", opacity: fade(frame, 700, 724) }}>Some wells now go down 1,500 feet.</div>
      <div style={{ position: "absolute", left: wells[0] - 150, top: 640, fontFamily: mono, fontSize: 20, letterSpacing: "0.14em", color: ALARM, background: "rgba(239,230,214,0.9)", padding: "4px 10px", opacity: fade(frame, 620, 644) }}>DRY</div>
    </Paper>
  );
};

// ============================================================ 7.5 and 7.9 the reservoir gauge
export const RES_FRAMES = 720;
const FULL = 49.45;
export const Reservoir: React.FC<{ mode: "2023" | "2026" }> = ({ mode }) => {
  const frame = useCurrentFrame();
  const late = mode === "2026";
  const from = late ? 46.78 : FULL, to = late ? 15.85 : 22.33;
  const k = interpolate(frame, [110, 420], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const v = from + (to - from) * k;
  const X = 250, W = 470, TOP = 210, H = 640;
  const y = (t: number) => TOP + H - (t / FULL) * H;
  const col = late && k > 0.6 ? ALARM : "#3D7598";
  const done = fade(frame, 440, 466);
  return (
    <Paper>
      <DateStamp text={late ? (k < 0.5 ? "5 DEC 2025" : "5 DEC 2026") : k < 0.5 ? "MONSOON 2023" : "22 NOV 2023"} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={X} y={y(v)} width={W} height={TOP + H - y(v)} fill={late && k > 0.6 ? "#B4705F" : "#6D9EBF"} opacity={0.85} />
        <path d={`M${X},${y(v)} ${Array.from({ length: 13 }, (_, i) => `L${X + (i * W) / 12},${y(v) + Math.sin(i * 1.3 + frame / 12) * 2.5}`).join(" ")}`} fill="none" stroke={col} strokeWidth={3} />
        <path d={`M${X},${TOP - 30} V${TOP + H} H${X + W} V${TOP - 30}`} fill="none" stroke={C.ink} strokeWidth={4} />
        {[0, 10, 20, 30, 40].map((t) => (
          <g key={t}><line x1={X - 16} y1={y(t)} x2={X} y2={y(t)} stroke={C.ink} strokeWidth={2} /><text x={X - 26} y={y(t) + 7} textAnchor="end" fontFamily={mono} fontSize={20} fill={C.mute}>{t}</text></g>
        ))}
        <line x1={X - 16} y1={y(FULL)} x2={X + W + 16} y2={y(FULL)} stroke={C.ink} strokeWidth={1.5} strokeDasharray="8 8" />
        <text x={X + W + 26} y={y(FULL) + 7} fontFamily={mono} fontSize={19} fill={C.mute}>FULL · 49.45</text>
        {late && <g opacity={fade(frame, 470, 494)}><line x1={X} y1={y(22.33)} x2={X + W + 16} y2={y(22.33)} stroke={C.ink} strokeWidth={2} strokeDasharray="4 6" /><text x={X + W + 26} y={y(22.33) + 7} fontFamily={mono} fontSize={19} fill={C.ink}>NOV 2023 · 22.33</text></g>}
        {late && <g opacity={0.8}><line x1={X} y1={y(46.78)} x2={X + W + 16} y2={y(46.78)} stroke={C.ink} strokeWidth={1.5} strokeDasharray="4 6" /><text x={X + W + 26} y={y(46.78) + 7} fontFamily={mono} fontSize={19} fill={C.mute}>DEC 2025 · 46.78</text></g>}
      </svg>
      <div style={{ position: "absolute", left: X, top: TOP + H + 22, width: W, textAlign: "center", fontFamily: mono, fontSize: 19, letterSpacing: "0.18em", color: C.mute }}>THOUSAND MILLION CUBIC FEET</div>
      <div style={{ position: "absolute", left: 1080, top: 250, opacity: fade(frame, 30, 54) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>KRS RESERVOIR · WATER STORED</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 210, lineHeight: 1.05, color: late && k > 0.6 ? ALARM : C.ink, fontVariantNumeric: "tabular-nums" }}>{v.toFixed(2)}</div>
          <div style={{ fontFamily: sans, fontSize: 38, color: C.ink }}>tmcft</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 36, color: C.ink, marginTop: 10, opacity: done }}>{late ? "A third of what it held a year before." : "Less than half full, with summer still ahead."}</div>
        <div style={{ fontFamily: sans, fontSize: 32, color: late ? ALARM : C.rust, marginTop: 30, width: 640, lineHeight: 1.3, opacity: fade(frame, 520, 546) }}>{late ? "And lower than before the crisis of 2024." : "195 taluks of Karnataka were declared drought-hit."}</div>
      </div>
    </Paper>
  );
};

// ============================================================ 7.6 borewells
export const BORE_FRAMES = 720;
export const Borewells: React.FC = () => {
  const frame = useCurrentFrame();
  const N = 139, DRY = 69, COLS = 20, X0 = 150, Y0 = 250, G = 46;
  const order = React.useMemo(() => Array.from({ length: N }, (_, i) => [random(`bo${i}`), i] as [number, number]).sort((a, b) => a[0] - b[0]).map((p) => p[1]), []);
  const rank = React.useMemo(() => { const r: number[] = []; order.forEach((idx, k) => (r[idx] = k)); return r; }, [order]);
  const dry = interpolate(frame, [200, 480], [0, DRY], { ...clamp, easing: Easing.inOut(Easing.sin) });
  return (
    <Paper>
      <DateStamp text="MARCH 2024" />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: N }, (_, i) => {
          const a = fade(frame, 30 + (i % COLS) * 3 + Math.floor(i / COLS) * 8, 50 + (i % COLS) * 3 + Math.floor(i / COLS) * 8);
          const d = Math.max(0, Math.min(1, dry - rank[i]));
          const cx = X0 + (i % COLS) * G, cy = Y0 + Math.floor(i / COLS) * 96;
          return (
            <g key={i} opacity={a}>
              <line x1={cx} y1={cy} x2={cx} y2={cy + 58} stroke={C.ink} strokeWidth={2.5} opacity={0.7} />
              <circle cx={cx} cy={cy + 66} r={9} fill={d > 0.5 ? "none" : "#3D7598"} stroke={d > 0.5 ? ALARM : "#3D7598"} strokeWidth={2.5} />
              {d > 0.5 && <path d={`M${cx - 5},${cy + 61} l10,10 m0,-10 l-10,10`} stroke={ALARM} strokeWidth={2} />}
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: 1180, top: 250, opacity: fade(frame, 180, 204) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>BOREWELLS THAT RAN DRY</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 210, lineHeight: 1.05, color: ALARM, fontVariantNumeric: "tabular-nums" }}>{(Math.round(dry) * 100).toLocaleString("en-US")}</div>
        <div style={{ fontFamily: sans, fontSize: 38, color: C.ink }}>of 13,900</div>
        <div style={{ fontFamily: sans, fontSize: 32, color: C.ink, marginTop: 40, width: 600, lineHeight: 1.3, opacity: fade(frame, 520, 546) }}>Half of the wells counted. <span style={{ color: C.rust }}>In one summer.</span></div>
      </div>
      <div style={{ position: "absolute", left: X0 - 10, top: 960, fontFamily: mono, fontSize: 20, color: C.mute, opacity: fade(frame, 60, 90) }}>one mark = 100 borewells</div>
    </Paper>
  );
};

// ============================================================ 7.7 supply
export const SUPPLY_FRAMES = 660;
export const Supply: React.FC = () => {
  const frame = useCurrentFrame();
  const X0 = 190, PX = 0.62; // px per MLD
  const a = interpolate(frame, [40, 140], [0, 1450], { ...clamp, easing: io });
  const b = interpolate(frame, [230, 330], [0, 775], { ...clamp, easing: io });
  return (
    <Paper>
      <DateStamp text={frame < 230 ? "BEFORE OCT 2024" : "OCTOBER 2024"} />
      <div style={{ position: "absolute", left: X0, top: 200, opacity: fade(frame, 10, 34) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>KAVERI WATER PUMPED TO THE CITY</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 200, lineHeight: 1.05, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{Math.round(a + b).toLocaleString("en-US")}</div>
          <div style={{ fontFamily: sans, fontSize: 38, color: C.ink }}>million litres a day</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 560, display: "flex", height: 96 }}>
        <div style={{ width: a * PX, background: "#3D7598" }} />
        <div style={{ width: b * PX, background: C.rust }} />
      </div>
      <div style={{ position: "absolute", left: X0, top: 676, fontFamily: mono, fontSize: 22, color: "#2F5F80", opacity: fade(frame, 140, 160) }}>STAGES 1 TO 4 · ABOUT 1,450</div>
      <div style={{ position: "absolute", left: X0 + 1450 * PX, top: 676, fontFamily: mono, fontSize: 22, color: C.rust, opacity: fade(frame, 330, 350) }}>STAGE V · 775 MORE</div>
      <div style={{ position: "absolute", left: X0, top: 800, fontFamily: sans, fontSize: 36, color: C.ink, opacity: fade(frame, 420, 446) }}>For more than 1.5 crore people. <span style={{ fontFamily: mono, fontSize: 22, color: C.mute }}>(15 million)</span></div>
      <div style={{ position: "absolute", left: X0, top: 870, fontFamily: sans, fontSize: 36, color: C.rust, opacity: fade(frame, 500, 526) }}>All of it from one river.</div>
    </Paper>
  );
};

// ============================================================ 8.1 the monsoon of 2026
export const MONSOON_FRAMES = 660;
const RAIN: [string, string, number][] = [["India", "759 mm of a normal 869 mm", 12.6], ["Karnataka", "551 mm of a normal 852 mm", 35], ["Bengaluru Urban", "the city's own district", 36]];
export const Monsoon: React.FC = () => {
  const frame = useCurrentFrame();
  const W = 1000;
  return (
    <Paper>
      <DateStamp text="MONSOON 2026" />
      <div style={{ position: "absolute", left: 190, top: 180, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: fade(frame, 10, 34) }}>RAIN THAT FELL, AGAINST A NORMAL YEAR</div>
      <div style={{ position: "absolute", left: 190, top: 280 }}>
        {RAIN.map(([n, note, short], i) => {
          const t = 60 + i * 130, k = interpolate(frame, [t + 10, t + 90], [0, 1], { ...clamp, easing: io });
          const fill = 100 - short * k;
          return (
            <div key={n} style={{ marginBottom: 54, opacity: fade(frame, t, t + 18) }}>
              <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}>
                <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 38, color: C.ink }}>{n}</div>
                <div style={{ fontFamily: mono, fontSize: 20, color: C.mute }}>{note}</div>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 30, marginTop: 12 }}>
                <div style={{ position: "relative", width: W, height: 64, border: `2px solid ${C.ink}`, boxSizing: "border-box" }}>
                  <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${fill}%`, background: "#3D7598" }} />
                  <div style={{ position: "absolute", left: `${fill}%`, right: 0, top: 0, bottom: 0, background: "repeating-linear-gradient(135deg, rgba(196,40,28,0.5) 0 4px, transparent 4px 12px)" }} />
                </div>
                <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 72, color: i ? ALARM : C.ink, fontVariantNumeric: "tabular-nums" }}>{(short * k).toFixed(i ? 0 : 1)}%<span style={{ fontFamily: sans, fontWeight: 400, fontSize: 30, color: C.ink }}> short</span></div>
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 190, top: 930, fontFamily: sans, fontSize: 36, color: C.ink, opacity: fade(frame, 500, 526) }}>Karnataka declared a drought. <span style={{ color: C.rust }}>The second in four years.</span></div>
    </Paper>
  );
};

// ============================================================ 8.2 how long the water lasts
export const HOWLONG_FRAMES = 720;
const MONTHS = ["DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG"];
export const HowLong: React.FC = () => {
  const frame = useCurrentFrame();
  const X0 = 190, MW = 160, Y = 330;
  const day = (d: number) => X0 + (d / 30.4) * MW; // days after 1 Dec 2026
  const start = day(4);
  const a = interpolate(frame, [120, 240], [0, 90], { ...clamp, easing: io });
  const b = interpolate(frame, [330, 480], [0, 212], { ...clamp, easing: io });
  const bar = (y: number, days: number, col: string, who: string, what: string, o: number) => (
    <div style={{ position: "absolute", left: 0, top: y, opacity: o }}>
      <div style={{ position: "absolute", left: start, top: 0, width: (days / 30.4) * MW, height: 70, background: col }} />
      <div style={{ position: "absolute", left: start + (days / 30.4) * MW + 22, top: -8, whiteSpace: "nowrap" }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 58, lineHeight: 1, color: C.ink }}>{what}</div>
        <div style={{ fontFamily: mono, fontSize: 20, letterSpacing: "0.14em", color: col, marginTop: 8 }}>{who}</div>
      </div>
    </div>
  );
  return (
    <Paper>
      <div style={{ position: "absolute", left: X0, top: 130, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: fade(frame, 10, 34) }}>HOW LONG WILL THE STORED WATER LAST? · TWO ESTIMATES</div>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: fade(frame, 30, 60) }}>
        <line x1={X0} y1={Y} x2={X0 + MW * 8.4} y2={Y} stroke={C.ink} strokeWidth={2.5} />
        {MONTHS.map((mn, i) => (
          <g key={mn}><line x1={X0 + i * MW} y1={Y - 14} x2={X0 + i * MW} y2={Y + 14} stroke={C.ink} strokeWidth={2} /><text x={X0 + i * MW + 12} y={Y - 26} fontFamily={mono} fontSize={22} fill={C.mute}>{mn}{i === 0 ? " 2026" : i === 1 ? " 2027" : ""}</text></g>
        ))}
        <g opacity={fade(frame, 540, 566)}>
          <line x1={day(90)} y1={Y} x2={day(90)} y2={820} stroke={C.ink} strokeWidth={2} strokeDasharray="6 7" />
          <line x1={day(182)} y1={Y} x2={day(182)} y2={820} stroke="#3D7598" strokeWidth={2} strokeDasharray="6 7" />
        </g>
      </svg>
      {bar(420, a, ALARM, "A MEMBER OF THE STATE ASSEMBLY", "about 90 days", fade(frame, 110, 130))}
      {bar(580, b, "#3D7598", "THE WATER BOARD", "about 7 months", fade(frame, 320, 340))}
      <div style={{ position: "absolute", left: day(90) - 130, top: 836, width: 260, textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.12em", color: C.ink, opacity: fade(frame, 540, 566) }}>1 MARCH 2027<br />CENSUS DAY</div>
      <div style={{ position: "absolute", left: day(182) - 130, top: 836, width: 260, textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.12em", color: "#2F5F80", opacity: fade(frame, 540, 566) }}>JUNE<br />THE RAINS ARE DUE</div>
      <div style={{ position: "absolute", left: X0, top: 960, fontFamily: sans, fontSize: 34, color: C.ink, opacity: fade(frame, 620, 646) }}>Both are estimates. They use different figures for how much the city drinks.</div>
    </Paper>
  );
};

// ============================================================ 8.3 the census form
export const CENSUS27_FRAMES = 660;
export const CensusForm: React.FC = () => {
  const frame = useCurrentFrame();
  const type = (s: string, t0: number) => s.slice(0, Math.max(0, Math.floor((frame - t0) / 2)));
  const rows: [string, string, number][] = [["CITY", "Bengaluru", 70], ["LAST COUNTED", "2011", 150], ["PEOPLE, THEN", "84.4 lakh  (8.4 million)", 220], ["REFERENCE DATE", "1 March 2027", 320]];
  const blink = Math.floor(frame / 12) % 2 === 0;
  return (
    <Paper>
      <div style={{ position: "absolute", left: 300, top: 120, width: 1000, height: 840, background: "#F8F3E8", border: `2px solid ${C.ink}`, boxShadow: "0 18px 50px rgba(40,30,15,0.2)", transform: "rotate(-1.2deg)", opacity: fade(frame, 6, 36) }}>
        <div style={{ padding: "50px 64px" }}>
          <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.3em", color: C.rust }}>FORM 1 · HOUSE AND PEOPLE COUNT</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 62, color: C.ink, marginTop: 10, borderBottom: `3px double ${C.ink}`, paddingBottom: 18 }}>Census of India, 2027</div>
          {rows.map(([k, v, t]) => (
            <div key={k} style={{ display: "flex", alignItems: "flex-end", marginTop: 44 }}>
              <div style={{ width: 300, fontFamily: mono, fontSize: 22, letterSpacing: "0.16em", color: C.mute, paddingBottom: 8 }}>{k}</div>
              <div style={{ flex: 1, borderBottom: `1.5px solid ${C.ink}`, fontFamily: sans, fontWeight: 500, fontSize: 40, color: "#2A4A7A", height: 56, paddingLeft: 8 }}>{type(v, t)}</div>
            </div>
          ))}
          <div style={{ display: "flex", alignItems: "flex-end", marginTop: 54 }}>
            <div style={{ width: 300, fontFamily: mono, fontSize: 22, letterSpacing: "0.16em", color: C.rust, paddingBottom: 8 }}>PEOPLE, NOW</div>
            <div style={{ flex: 1, borderBottom: `2.5px solid ${C.rust}`, height: 66, paddingLeft: 8 }}>{frame > 400 && blink && <div style={{ width: 4, height: 50, background: "#2A4A7A", marginTop: 6 }} />}</div>
          </div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 1400, top: 330, opacity: fade(frame, 430, 456) }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 210, lineHeight: 1, color: C.ink }}>16</div>
        <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 6 }}>years since<br />the last count</div>
        <div style={{ fontFamily: sans, fontSize: 30, color: C.rust, marginTop: 36, width: 400, lineHeight: 1.3, opacity: fade(frame, 520, 546) }}>Every number for today's city is an estimate.</div>
      </div>
    </Paper>
  );
};

// ============================================================ 8.6 end card
export const END_FRAMES = 360;
export const EndCard: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Paper grain={0.08}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 400, textAlign: "center" }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 84, color: C.ink, opacity: fade(frame, 20, 50) }}>Bengaluru</div>
        <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.3em", color: C.rust, marginTop: 14, opacity: fade(frame, 44, 70), marginRight: "-0.3em" }}>THE CITY RUNNING OUT OF ROOM</div>
        <div style={{ width: 120, height: 2, background: C.ink, margin: "54px auto 0", opacity: fade(frame, 80, 100) }} />
        <div style={{ fontFamily: sans, fontSize: 30, color: C.ink, marginTop: 44, opacity: fade(frame, 100, 126) }}>Sources, picture credits and notes on the reconstructed scenes are in the description.</div>
        <div style={{ display: "flex", justifyContent: "center", marginTop: 76 }}><Logo width={230} opacity={fade(frame, 150, 176)} /></div>
      </div>
    </Paper>
  );
};
