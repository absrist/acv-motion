// Chapter 2 "The Magnet" graphics.
//  CH02-S01-ChapterCard   cream cooling toward blue, lines drawn in to one point
//  CH02-S02-Institutions  the city outline with IISc, HAL, BEL, ISRO pinned (flat day look)
//  CH02-S04-Timeline      1978-1999 timeline, events appear in narration order (paper look)
//  CH02-S05-Population    dots fill the city as the count climbs, 1951-2025 (paper look)
//  CH02-S07-Census        a census sheet, every decade ticked, 2021 empty (paper look)
// Data: public/ch2/ch2.json from ACV-CLAUDE-Tools\scripts\prep_ch2.py + bengaluru/map.json. No source lines on screen.
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { D, Finish, Header, Tag, clamp, useJson } from "./Ch1Maps";

type Ch2 = { pins: Record<string, [number, number]>; dots: [number, number][] };
type MapData = { box: number; outline: string; lakes: { d: string }[] };
const io = Easing.inOut(Easing.cubic);

// ============================================================ 2.1 chapter card
export const CH2_CARD_FRAMES = 240;
export const ChapterCardMagnet: React.FC = () => {
  const frame = useCurrentFrame();
  const cool = interpolate(frame, [30, 220], [0, 1], clamp);
  const mix = (a: number, b: number) => Math.round(a + (b - a) * cool);
  const bg = `rgb(${mix(239, 220)},${mix(230, 229)},${mix(214, 232)})`;
  const a = interpolate(frame, [14, 34], [0, 1], clamp);
  const b = interpolate(frame, [30, 58], [0, 1], clamp);
  const out = interpolate(frame, [CH2_CARD_FRAMES - 16, CH2_CARD_FRAMES - 2], [1, 0], clamp);
  const cx = 960, cy = 800;
  const lines = Array.from({ length: 46 }, (_, i) => {
    const ang = (i / 46) * Math.PI * 2 + random(`a${i}`) * 0.1;
    const r0 = 620 + random(`r${i}`) * 520;
    const t0 = 44 + random(`t${i}`) * 90;
    const p = interpolate(frame, [t0, t0 + 70], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
    const r1 = r0 - (r0 - 16) * p;
    return { x0: cx + Math.cos(ang) * r0, y0: cy + Math.sin(ang) * r0 * 0.6, x1: cx + Math.cos(ang) * r1, y1: cy + Math.sin(ang) * r1 * 0.6, p };
  });
  const dot = interpolate(frame, [110, 150], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: bg }}>
      <AbsoluteFill style={{ opacity: out }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {lines.map((l, i) => (
            <g key={i} opacity={l.p > 0 ? 0.5 : 0}>
              <line x1={l.x0} y1={l.y0} x2={l.x1} y2={l.y1} stroke={C.ink} strokeWidth={1.2} opacity={0.45} />
              <circle cx={l.x1} cy={l.y1} r={3} fill={C.ink} />
            </g>
          ))}
          <circle cx={cx} cy={cy} r={8 + dot * 8} fill={C.rust} opacity={dot} />
          <circle cx={cx} cy={cy} r={30 + ((frame % 60) / 60) * 40} fill="none" stroke={C.rust} strokeWidth={1.5} opacity={dot * (1 - (frame % 60) / 60) * 0.7} />
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: a, marginRight: "-0.34em" }}>CHAPTER 2</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>The Magnet</div>
        </div>
      </AbsoluteFill>
      <Finish grain={0.09} />
    </AbsoluteFill>
  );
};

// ============================================================ 2.2 institutions
export const INST_FRAMES = 960;
const INST: { k: string; t: number; title: string; sub: string; dx: number; dy: number; right?: boolean }[] = [
  { k: "IISC", t: 110, title: "INDIAN INSTITUTE OF SCIENCE", sub: "1909 · SCIENCE", dx: -110, dy: 150, right: true },
  { k: "HAL", t: 270, title: "HINDUSTAN AERONAUTICS", sub: "1940 · AIRCRAFT", dx: 190, dy: 60 },
  { k: "BEL", t: 470, title: "BHARAT ELECTRONICS", sub: "1954 · ELECTRONICS", dx: -200, dy: -110, right: true },
  { k: "ISRO", t: 590, title: "ISRO", sub: "1972 · SPACE", dx: 230, dy: -150 },
];
export const Institutions: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch2>("ch2/ch2.json");
  if (!map || !d) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const z = interpolate(frame, [0, INST_FRAMES], [1.0, 1.09], clamp);
  const S = 1.02 * z, ox = 960 - 500 * S, oy = 548 - 500 * S;
  const scr = (p: [number, number]): [number, number] => [p[0] * S + ox, p[1] * S + oy];
  const draw = interpolate(frame, [6, 60], [0, 1], { ...clamp, easing: io });
  const fill = interpolate(frame, [30, 70], [0, 1], clamp);
  const core = scr(d.pins.CORE);
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 80% at 50% 50%, #E6E0D4 0%, #DCD5C7 60%, #CFC6B6 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <path d={map.outline} fill={D.india} opacity={fill} style={{ filter: "drop-shadow(0 6px 14px rgba(60,45,25,0.28))" }} />
          <g opacity={fill * 0.9}>
            {map.lakes.map((l, i) => (
              <path key={i} d={l.d} fill={D.water} />
            ))}
          </g>
          <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={2} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} opacity={0.75} />
        </g>
        <g opacity={interpolate(frame, [60, 84], [0, 0.75], clamp)}>
          <circle cx={core[0]} cy={core[1]} r={26} fill="none" stroke={D.ink} strokeWidth={1.5} strokeDasharray="3 6" />
        </g>
        {INST.map((it) => {
          const p = scr(d.pins[it.k]);
          const o = interpolate(frame, [it.t, it.t + 14], [0, 1], clamp);
          const ring = interpolate(frame, [it.t, it.t + 40], [0, 1], clamp);
          return (
            <g key={it.k} opacity={o}>
              <circle cx={p[0]} cy={p[1]} r={10 + ring * 46} fill="none" stroke={D.accent} strokeWidth={2} opacity={(1 - ring) * 0.8} />
              <circle cx={p[0]} cy={p[1]} r={11} fill={D.accent} stroke={D.card} strokeWidth={3} />
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: core[0] - 100, width: 200, top: core[1] + 34, textAlign: "center", fontFamily: mono, fontSize: 15, letterSpacing: "0.24em", color: D.ink, opacity: interpolate(frame, [60, 84], [0, 0.8], clamp) }}>OLD TOWN</div>
      {INST.map((it) => {
        const p = scr(d.pins[it.k]);
        return <Tag key={it.k} x={p[0]} y={p[1]} bx={p[0] + it.dx} by={p[1] + it.dy} title={it.title} sub={it.sub} o={interpolate(frame, [it.t + 8, it.t + 28], [0, 1], clamp)} right={it.right} />;
      })}
      <Header name="BENGALURU" sub="PUBLIC SCIENCE CAME FIRST" o={interpolate(frame, [10, 34], [0, 1], clamp)} />
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 2.4 timeline
export const TIMELINE_FRAMES = 1200;
const EV: { y: number; t: number; label: string; up: boolean }[] = [
  { y: 1985, t: 0, label: "Texas Instruments arrives", up: true },
  { y: 1991, t: 70, label: "India opens its economy. IT\u00a0parks.", up: false },
  { y: 1978, t: 470, label: "Electronics City", up: false },
  { y: 1998, t: 620, label: "IT park, Whitefield", up: true },
  { y: 1999, t: 760, label: "The year 2000 bug", up: false },
];
export const Timeline2: React.FC = () => {
  const frame = useCurrentFrame();
  const X0 = 200, X1 = 1720, Y = 560, Y0 = 1975, Y1 = 2001;
  const x = (y: number) => X0 + ((y - Y0) / (Y1 - Y0)) * (X1 - X0);
  const line = interpolate(frame, [0, 40], [0, 1], { ...clamp, easing: io });
  const end = interpolate(frame, [950, 990], [0, 1], clamp);
  return (
    <Paper>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={X0} y1={Y} x2={X0 + (X1 - X0) * line} y2={Y} stroke={C.ink} strokeWidth={2.5} />
        {Array.from({ length: Y1 - Y0 + 1 }, (_, i) => Y0 + i).map((y) => (
          <line key={y} x1={x(y)} y1={Y - (y % 5 === 0 ? 12 : 6)} x2={x(y)} y2={Y + (y % 5 === 0 ? 12 : 6)} stroke={C.ink} strokeWidth={y % 5 === 0 ? 2 : 1} opacity={line * (y % 5 === 0 ? 0.8 : 0.35)} />
        ))}
        {EV.map((e) => {
          const o = interpolate(frame, [e.t + 20, e.t + 36], [0, 1], clamp);
          const g = interpolate(frame, [e.t + 20, e.t + 48], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const dir = e.up ? -1 : 1;
          return (
            <g key={e.y} opacity={o}>
              <line x1={x(e.y)} y1={Y} x2={x(e.y)} y2={Y + dir * 150 * g} stroke={C.rust} strokeWidth={2} />
              <circle cx={x(e.y)} cy={Y} r={9} fill={C.rust} stroke={C.paper} strokeWidth={3} />
            </g>
          );
        })}
      </svg>
      {[1975, 1980, 1985, 1990, 1995, 2000].map((y) => (
        <div key={y} style={{ position: "absolute", left: x(y) - 40, width: 80, top: Y + 20, textAlign: "center", fontFamily: mono, fontSize: 17, color: C.mute, opacity: line * 0.8 }}>{y}</div>
      ))}
      {EV.map((e) => {
        const o = interpolate(frame, [e.t + 34, e.t + 54], [0, 1], clamp);
        const anchorRight = e.y >= 1998 && !e.up ? false : e.y >= 1998;
        return (
          <div key={e.y} style={{ position: "absolute", left: anchorRight ? undefined : x(e.y) - 6, right: anchorRight ? 1920 - x(e.y) - 6 : undefined, top: e.up ? Y - 330 : Y + 168, opacity: o, textAlign: anchorRight ? "right" : "left", background: e.y === 1978 || e.y === 1999 ? C.paper : undefined }}>
            <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 96, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{e.y}</div>
            <div style={{ fontFamily: sans, fontSize: 30, color: C.ink, marginTop: 10, maxWidth: 420, lineHeight: 1.25 }}>{e.label}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 96, textAlign: "center", opacity: end }}>
        <span style={{ fontFamily: mono, fontSize: 28, letterSpacing: "0.3em", color: C.rust }}>INDIA&apos;S SILICON VALLEY</span>
      </div>
    </Paper>
  );
};

// ============================================================ 2.5 population
export const POP_FRAMES = 720;
const POP: [number, number][] = [[1951, 0.779], [2011, 8.444], [2025, 14.4]]; // 1951 and 2011 census (city); 2025 UN estimate (metro)
export const Population: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch2>("ch2/ch2.json");
  const yearF = interpolate(frame, [96, 250, 300, 420], [1951, 2011, 2011, 2025], { ...clamp, easing: Easing.inOut(Easing.sin) });
  // smooth growth between the known points (same rate within each stretch)
  let k = 0;
  while (k < POP.length - 2 && yearF > POP[k + 1][0]) k++;
  const u = (yearF - POP[k][0]) / (POP[k + 1][0] - POP[k][0]);
  const pop = POP[k][1] * Math.pow(POP[k + 1][1] / POP[k][1], u);
  const MAP_PX = 900, MAP_X = 150, MAP_Y = 100, box = map?.box ?? 1000, sc = MAP_PX / box;
  const draw = interpolate(frame, [0, 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillIn = interpolate(frame, [18, 46], [0, 1], clamp);
  const n = d ? d.dots.length : 0;
  const shown = (pop / 14.4) * n;
  const textIn = interpolate(frame, [30, 50], [0, 1], clamp);
  const times = interpolate(frame, [520, 546], [0, 1], clamp);
  const W = 620, tx = (y: number) => ((y - 1951) / (2025 - 1951)) * W;
  return (
    <Paper>
      <DateStamp text={String(Math.round(yearF))} />
      <div style={{ position: "absolute", left: MAP_X, top: MAP_Y, width: MAP_PX, height: MAP_PX }}>
        {map && d && (
          <svg width={MAP_PX} height={MAP_PX} viewBox={`0 0 ${box} ${box}`}>
            <path d={map.outline} fill="#E3D9C5" opacity={fillIn} />
            {d.dots.map((p, i) => {
              const a = Math.max(0, Math.min(1, shown - i));
              if (a <= 0) return null;
              const fresh = Math.max(0, 1 - (shown - i) / 10) * interpolate(frame, [420, 450], [1, 0], clamp);
              return <circle key={i} cx={p[0]} cy={p[1]} r={(9.5 + fresh * 4) * a} fill={fresh > 0.05 ? C.rust : C.ink} opacity={0.9} />;
            })}
            <path d={map.outline} fill="none" stroke={C.ink} strokeWidth={3 / sc} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </svg>
        )}
      </div>
      <div style={{ position: "absolute", left: 1130, top: 250, opacity: textIn }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 26 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 200, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{pop < 10 ? (pop * 10 < 10 ? (pop * 10).toFixed(1) : Math.round(pop * 10)) : (pop / 10).toFixed(2)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 84, color: C.ink }}>{pop < 10 ? "lakh" : "crore"}</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 44, color: C.ink, marginTop: 24 }}>people</div>
        <div style={{ fontFamily: mono, fontSize: 24, color: C.mute, marginTop: 12, fontVariantNumeric: "tabular-nums" }}>{pop < 10 ? pop.toFixed(2) : pop.toFixed(1)} million</div>
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginTop: 30, fontFamily: mono, fontSize: 21, color: C.mute }}>
          <div style={{ width: 18, height: 18, borderRadius: 9, background: C.ink }} />
          one dot = 50,000 people (half a lakh)
        </div>
        <div style={{ position: "relative", width: W, height: 70, marginTop: 40 }}>
          <div style={{ position: "absolute", left: 0, top: 9, width: W, height: 2, background: "rgba(30,27,24,0.15)" }} />
          <div style={{ position: "absolute", left: 0, top: 9, width: tx(yearF), height: 2, background: C.rust }} />
          {POP.map(([y]) => {
            const on = yearF >= y - 0.01;
            return (
              <div key={y} style={{ position: "absolute", left: tx(y) - 7, top: 3 }}>
                <div style={{ width: 14, height: 14, borderRadius: 7, boxSizing: "border-box", border: `2px solid ${on ? C.rust : "rgba(30,27,24,0.35)"}`, background: on ? C.rust : C.paper }} />
                <div style={{ position: "absolute", top: 24, left: y === 2011 ? -44 : -20, width: 54, textAlign: "center", fontFamily: mono, fontSize: 18, color: on ? C.ink : C.mute }}>{y}</div>
              </div>
            );
          })}
        </div>
        <div style={{ marginTop: 30, fontFamily: sans, fontSize: 34, color: C.rust, opacity: times }}>About 18 times as many, in one lifetime.</div>
      </div>
    </Paper>
  );
};

// ============================================================ 2.7 census sheet
export const CENSUS_FRAMES = 600;
export const CensusSheet: React.FC = () => {
  const frame = useCurrentFrame();
  const years = [1951, 1961, 1971, 1981, 1991, 2001, 2011, 2021];
  const sheetIn = interpolate(frame, [6, 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const fade = interpolate(frame, [470, 570], [1, 0.12], clamp);
  const right = interpolate(frame, [300, 326], [0, 1], clamp);
  const next = interpolate(frame, [380, 406], [0, 1], clamp);
  return (
    <Paper>
      <div style={{ position: "absolute", left: 190, top: 120 + (1 - sheetIn) * 24, width: 760, height: 840, background: "#F8F3E8", border: "1.5px solid rgba(30,27,24,0.8)", boxShadow: "0 14px 44px rgba(40,25,10,0.22)", opacity: sheetIn * fade, transform: "rotate(-1.2deg)", padding: "44px 56px", boxSizing: "border-box" }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.3em", color: C.ink }}>CENSUS OF INDIA</div>
        <div style={{ fontFamily: sans, fontSize: 24, color: C.mute, marginTop: 8 }}>Bengaluru · people counted, every ten years</div>
        <div style={{ height: 2, background: C.ink, marginTop: 22, opacity: 0.8 }} />
        {years.map((y, i) => {
          const t0 = 44 + i * 26;
          const o = interpolate(frame, [t0, t0 + 12], [0, 1], clamp);
          const tick = interpolate(frame, [t0 + 8, t0 + 22], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
          const last = y === 2021;
          const miss = interpolate(frame, [262, 280], [0, 1], clamp);
          return (
            <div key={y} style={{ display: "flex", alignItems: "center", height: 78, borderBottom: "1px solid rgba(30,27,24,0.18)", opacity: o }}>
              <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 44, color: last ? C.rust : C.ink, width: 170, fontVariantNumeric: "tabular-nums" }}>{y}</div>
              <div style={{ flex: 1, fontFamily: mono, fontSize: 20, letterSpacing: "0.16em", color: last ? C.rust : C.mute, opacity: last ? miss : 1 }}>{last ? "NOT HELD" : "COUNTED"}</div>
              <svg width={52} height={52}>
                <rect x={4} y={4} width={44} height={44} fill="none" stroke={last ? C.rust : C.ink} strokeWidth={2} strokeDasharray={last ? "5 5" : undefined} />
                {!last && <path d="M12 27 L22 37 L41 14" fill="none" stroke={C.ink} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tick} />}
              </svg>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 1090, top: 310 }}>
        <div style={{ opacity: right }}>
          <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>LAST COUNT</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 230, lineHeight: 1.05, color: C.ink }}>2011</div>
        </div>
        <div style={{ opacity: next, marginTop: 36 }}>
          <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.mute }}>NEXT COUNT</div>
          <div style={{ fontFamily: sans, fontSize: 52, color: C.ink, marginTop: 8 }}>1 March 2027</div>
        </div>
      </div>
    </Paper>
  );
};
