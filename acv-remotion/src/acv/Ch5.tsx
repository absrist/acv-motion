// Chapter 5 "The Pause" graphics.
//  CH05-S01-ChapterCard  warm cream, a pause sign draws in
//  CH05-S03-Exodus       India map: lines leave Bengaluru for home states, 4.16 lakh sent home by train (flat day look)
//  CH05-S06-Rent         average 2BHK rent Rs 21,000 (2022) to Rs 40,900 (2026) (paper look)
//  CH05-S07-Languages    107 languages, share by mother tongue (paper look)
// Data: ch1/india.json. No source lines on screen.
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { D, Finish, Header, clamp, useJson } from "./Ch1Maps";

const io = Easing.inOut(Easing.cubic);
export const fade = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);
type India = { countries: { n: string; d: string }[]; rivers: { n: string; r: number; d: string }[]; px_per_deg: number };

// ============================================================ 5.1 chapter card
export const CH5_CARD_FRAMES = 240;
export const ChapterCardPause: React.FC = () => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [CH5_CARD_FRAMES - 16, CH5_CARD_FRAMES - 2], [1, 0], clamp);
  const bar = interpolate(frame, [20, 80], [0, 1], { ...clamp, easing: io });
  return (
    <Paper grain={0.08}>
      <AbsoluteFill style={{ opacity: out }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {[0, 1].map((i) => <rect key={i} x={900 + i * 76} y={250 + (1 - bar) * 150} width={44} height={150 * bar} fill="none" stroke={C.ink} strokeWidth={2.5} opacity={0.8} />)}
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 470, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: fade(frame, 60, 84), marginRight: "-0.34em" }}>CHAPTER 5</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: fade(frame, 78, 108) }}>The Pause</div>
        </div>
      </AbsoluteFill>
    </Paper>
  );
};

// ============================================================ 5.3 the exodus
export const EXODUS_FRAMES = 720;
const HOME: [string, number, number, number, number][] = [ // label, lon, lat, label dx, dy
  ["BIHAR", 85.1, 25.6, 14, -30], ["UTTAR PRADESH", 80.9, 26.8, -120, -44], ["ODISHA", 85.8, 20.3, 18, 0], ["WEST BENGAL", 88.4, 22.6, 18, 8],
  ["JHARKHAND", 85.3, 23.3, 18, -6], ["ASSAM", 91.7, 26.1, -20, -40], ["NORTH KARNATAKA", 76.8, 16.6, -250, -10], ["RAJASTHAN", 75.8, 26.9, -150, -10],
];
export const Exodus: React.FC = () => {
  const frame = useCurrentFrame();
  const m = useJson<India>("ch1/india.json");
  if (!m) return <AbsoluteFill style={{ backgroundColor: D.sea }} />;
  const S = m.px_per_deg, Z = 1.02, CX = 690, CY = 540;
  const c0 = [(82 - 80) * Math.cos((20 * Math.PI) / 180) * S, -(21.6 - 20) * S];
  const ll = (lon: number, lat: number): [number, number] => [((lon - 80) * Math.cos((20 * Math.PI) / 180) * S - c0[0]) * Z + CX, (-(lat - 20) * S - c0[1]) * Z + CY];
  const blr = ll(77.59, 12.97);
  const mapIn = fade(frame, 4, 40);
  const num = interpolate(frame, [330, 480], [0, 4.16], { ...clamp, easing: Easing.out(Easing.quad) });
  return (
    <AbsoluteFill style={{ backgroundColor: D.sea }}>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: mapIn }}>
        <g transform={`translate(${CX - c0[0] * Z},${CY - c0[1] * Z}) scale(${Z})`}>
          {m.countries.map((c, i) => <path key={i} d={c.d} fill={c.n === "India" ? D.india : D.land} stroke="rgba(30,27,24,0.35)" strokeWidth={c.n === "India" ? 1.4 : 0.6} />)}
        </g>
        {HOME.map(([n, lon, lat], i) => {
          const p = ll(lon, lat), t0 = 110 + i * 22;
          const k = interpolate(frame, [t0, t0 + 110], [0, 1], { ...clamp, easing: io });
          const mx = (blr[0] + p[0]) / 2 + (p[1] - blr[1]) * 0.16, my = (blr[1] + p[1]) / 2 - (p[0] - blr[0]) * 0.16;
          const dpath = `M${blr[0]},${blr[1]} Q${mx},${my} ${p[0]},${p[1]}`;
          return (
            <g key={n}>
              <path d={dpath} fill="none" stroke={D.accent} strokeWidth={2.6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} opacity={0.85} />
              <circle cx={p[0]} cy={p[1]} r={6} fill={D.accent} opacity={fade(frame, t0 + 96, t0 + 112)} />
            </g>
          );
        })}
        <circle cx={blr[0]} cy={blr[1]} r={10} fill={D.card} stroke={D.ink} strokeWidth={2.5} opacity={fade(frame, 50, 70)} />
      </svg>
      {HOME.map(([n, lon, lat, dx, dy], i) => {
        const p = ll(lon, lat);
        return <div key={n} style={{ position: "absolute", left: p[0] + dx, top: p[1] + dy - 10, fontFamily: mono, fontSize: 17, letterSpacing: "0.18em", color: D.ink, opacity: fade(frame, 206 + i * 22, 226 + i * 22) }}>{n}</div>;
      })}
      <div style={{ position: "absolute", left: blr[0] - 190, top: blr[1] + 18, fontFamily: sans, fontWeight: 500, fontSize: 22, letterSpacing: "0.2em", color: D.ink, opacity: fade(frame, 56, 76) }}>BENGALURU</div>
      <Header name="MAY AND JUNE 2020" sub="SPECIAL TRAINS HOME" o={fade(frame, 60, 84)} />
      <div style={{ position: "absolute", left: 1210, top: 330, opacity: fade(frame, 320, 344) }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: D.accent }}>SENT HOME BY TRAIN FROM KARNATAKA</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 6 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 190, lineHeight: 1, color: D.ink, fontVariantNumeric: "tabular-nums" }}>{num.toFixed(2)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 80, color: D.ink }}>lakh</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 36, color: D.ink, marginTop: 10 }}>workers, by the end of June</div>
        <div style={{ fontFamily: mono, fontSize: 22, color: D.mute, marginTop: 8 }}>about 0.42 million · most from Bengaluru</div>
        <div style={{ fontFamily: sans, fontSize: 32, color: D.accent, marginTop: 44, width: 560, lineHeight: 1.3, opacity: fade(frame, 540, 566) }}>The people who built the towers went home first.</div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 5.6 rent
export const RENT_FRAMES = 600;
export const Rent: React.FC = () => {
  const frame = useCurrentFrame();
  const k = interpolate(frame, [90, 330], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const rent = Math.round((21000 + (40900 - 21000) * k) / 100) * 100;
  const X0 = 240, X1 = 1140, Y0 = 860, H = 520, MAXV = 45000;
  const y = (v: number) => Y0 - (v / MAXV) * H;
  const x = X0 + (X1 - X0) * k;
  return (
    <Paper>
      <DateStamp text={String(Math.round(2022 + 4 * k))} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[0, 10000, 20000, 30000, 40000].map((v) => (
          <g key={v} opacity={fade(frame, 10, 40)}>
            <line x1={X0 - 20} y1={y(v)} x2={X1 + 40} y2={y(v)} stroke={C.ink} strokeWidth={1} opacity={v ? 0.14 : 0.7} />
            <text x={X0 - 34} y={y(v) + 7} textAnchor="end" fontFamily={mono} fontSize={20} fill={C.mute}>{v ? `${v / 1000},000` : "0"}</text>
          </g>
        ))}
        {[2022, 2023, 2024, 2025, 2026].map((yr, i) => <text key={yr} x={X0 + ((X1 - X0) * i) / 4} y={Y0 + 40} textAnchor="middle" fontFamily={mono} fontSize={20} fill={C.mute} opacity={fade(frame, 10, 40)}>{yr}</text>)}
        <line x1={X0} y1={y(21000)} x2={X1 + 40} y2={y(21000)} stroke={C.ink} strokeWidth={1.5} strokeDasharray="8 8" opacity={0.5 * fade(frame, 60, 80)} />
        <line x1={X0} y1={y(21000)} x2={x} y2={y(21000 + (40900 - 21000) * k)} stroke={C.rust} strokeWidth={5} strokeLinecap="round" opacity={fade(frame, 60, 80)} />
        <circle cx={X0} cy={y(21000)} r={9} fill={C.paper} stroke={C.ink} strokeWidth={3} opacity={fade(frame, 60, 80)} />
        <circle cx={x} cy={y(21000 + (40900 - 21000) * k)} r={10} fill={C.rust} opacity={fade(frame, 60, 80)} />
      </svg>
      <div style={{ position: "absolute", left: 1250, top: 250, opacity: fade(frame, 40, 64) }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.24em", color: C.rust }}>AVERAGE RENT, TWO-BEDROOM FLAT</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 14, marginTop: 6 }}>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 70, color: C.ink }}>Rs</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 128, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{rent.toLocaleString("en-IN")}</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 34, color: C.ink, marginTop: 8 }}>a month</div>
        <div style={{ fontFamily: sans, fontSize: 36, color: C.rust, marginTop: 50, opacity: fade(frame, 380, 404) }}>Nearly double, in four years.</div>
        <div style={{ fontFamily: mono, fontSize: 21, color: C.mute, marginTop: 14, opacity: fade(frame, 380, 404) }}>Rs 21,000 in 2022 · Rs 40,900 in 2026</div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 150, fontFamily: mono, fontSize: 20, letterSpacing: "0.2em", color: C.mute, opacity: fade(frame, 10, 40) }}>RUPEES A MONTH · BENGALURU</div>
    </Paper>
  );
};

// ============================================================ 5.7 languages
export const LANG_FRAMES = 720;
const LANGS: [string, number][] = [["Kannada", 44.5], ["Tamil", 15], ["Telugu", 14], ["Urdu", 12], ["Hindi", 6], ["Malayalam", 3], ["101 others", 5.5]];
export const Languages: React.FC = () => {
  const frame = useCurrentFrame();
  const n = Math.round(interpolate(frame, [40, 260], [0, 107], { ...clamp, easing: Easing.out(Easing.quad) }));
  const COLS = 18, X0 = 150, Y0 = 470, G = 40;
  return (
    <Paper>
      <div style={{ position: "absolute", left: X0, top: 130, opacity: fade(frame, 10, 34) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>MOTHER TONGUES IN BENGALURU DISTRICT</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 2 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 200, lineHeight: 1.05, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{n}</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: C.ink }}>languages</div>
        </div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: 107 }, (_, i) => {
          if (i >= n) return null;
          const big = i < 6;
          return <circle key={i} cx={X0 + 16 + (i % COLS) * G} cy={Y0 + Math.floor(i / COLS) * G} r={big ? 13 : 7 + random(`r${i}`) * 4} fill={big ? C.ink : "none"} stroke={C.ink} strokeWidth={1.6} opacity={big ? 0.9 : 0.6} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: X0, top: 760, fontFamily: sans, fontSize: 34, color: C.ink, opacity: fade(frame, 270, 294) }}>More than any other district in India.</div>
      <div style={{ position: "absolute", left: 1010, top: 250, width: 780 }}>
        {LANGS.map(([name, pct], i) => {
          const t0 = 320 + i * 26, w = interpolate(frame, [t0, t0 + 40], [0, pct], { ...clamp, easing: io });
          return (
            <div key={name} style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 26, opacity: fade(frame, t0, t0 + 14) }}>
              <div style={{ width: 190, textAlign: "right", fontFamily: sans, fontSize: 30, color: C.ink }}>{name}</div>
              <div style={{ width: w * 10.5, height: 40, background: i === 0 ? C.rust : i === 6 ? "transparent" : C.ink, border: i === 6 ? `2px solid ${C.ink}` : "none", boxSizing: "border-box" }} />
              <div style={{ fontFamily: mono, fontSize: 24, color: C.mute, fontVariantNumeric: "tabular-nums" }}>{w.toFixed(pct % 1 ? 1 : 0)}%</div>
            </div>
          );
        })}
        <div style={{ fontFamily: sans, fontSize: 32, color: C.ink, marginTop: 30, marginLeft: 208, opacity: fade(frame, 540, 566) }}>Counted in 2011. <span style={{ color: C.rust }}>Nobody has counted since.</span></div>
      </div>
    </Paper>
  );
};
