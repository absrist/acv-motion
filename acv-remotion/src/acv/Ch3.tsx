// Chapter 3 "The Build" graphics.
//  CH03-S01-ChapterCard  cream cooling to concrete grey, blocks stack into a skyline
//  CH03-S03-BuiltSteps   100 squares fill with concrete, one measured year per beat: 8 / 35.5 / 48.5 / 69.4 / 86.6 % (paper look)
//  CH03-S05-LakesVanish  207 water bodies, 114 blink out, 93 left; then 105 surveyed lakes, 98% encroached (paper look)
//  CH03-S06-Edge         the built area spreads past the old city limit and swallows the edge places (flat day look)
//  CH03-S09-Boundary     the city limit jumps: 226 sq km -> 2007 (713 sq km) -> 2025 (five corporations) (flat day look)
//  CH03-S10-TowerLines   one tower, lines for water, road and drain that end nowhere; then many towers (paper look)
// Data: public/ch3/ch3.json from ACV-CLAUDE-Tools\scripts\prep_ch3.py + bengaluru/map.json + bengaluru/timemap.png. No source lines on screen.
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, Easing, cancelRender, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { InkRoads } from "./GMap";
import { D, Finish, Header, Tag, clamp, useJson } from "./Ch1Maps";

type Ch3 = { pins: Record<string, [number, number]>; lakes: { x: number; y: number; ha: number; lost: number; k: number }[] };
type MapData = { box: number; outline: string; lakes: { d: string }[] };
const io = Easing.inOut(Easing.cubic);
const CONCRETE = "#8E8A84";
const STEPS: [number, number][] = [[1973, 8.05], [1999, 35.51], [2005, 48.52], [2014, 69.42], [2022, 86.63]];

// ============================================================ 3.1 chapter card
export const CH3_CARD_FRAMES = 240;
export const ChapterCardBuild: React.FC = () => {
  const frame = useCurrentFrame();
  const cool = interpolate(frame, [30, 220], [0, 1], clamp);
  const mix = (a: number, b: number) => Math.round(a + (b - a) * cool);
  const bg = `rgb(${mix(220, 214)},${mix(229, 213)},${mix(232, 210)})`; // starts where the Ch 2 card ended, settles on concrete grey
  const a = interpolate(frame, [14, 34], [0, 1], clamp);
  const b = interpolate(frame, [30, 58], [0, 1], clamp);
  const out = interpolate(frame, [CH3_CARD_FRAMES - 16, CH3_CARD_FRAMES - 2], [1, 0], clamp);
  const N = 54, W = 1920 / N;
  return (
    <AbsoluteFill style={{ backgroundColor: bg }}>
      <AbsoluteFill style={{ opacity: out }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: N }, (_, i) => {
            const floors = 2 + Math.floor(random(`f${i}`) * 9 * (0.45 + 0.55 * Math.abs(Math.sin(i * 0.37 + 1))));
            const t0 = 40 + random(`t${i}`) * 70;
            return Array.from({ length: floors }, (_, j) => {
              const p = interpolate(frame, [t0 + j * 9, t0 + j * 9 + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
              if (p <= 0) return null;
              const h = 30;
              return <rect key={`${i}-${j}`} x={i * W + 3} y={1080 - (j + 1) * h - (1 - p) * 26} width={W - 6} height={h - 3} fill="none" stroke={C.ink} strokeWidth={1.3} opacity={p * 0.5} />;
            });
          })}
          <line x1={0} y1={1079} x2={1920} y2={1079} stroke={C.ink} strokeWidth={2} opacity={0.6} />
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: a, marginRight: "-0.34em" }}>CHAPTER 3</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>The Build</div>
        </div>
      </AbsoluteFill>
      <Finish grain={0.09} />
    </AbsoluteFill>
  );
};

// ============================================================ 3.3 built-up steps
export const STEPS_FRAMES = 840;
const STEP_T = [40, 190, 330, 470, 610]; // frame at which each measured year lands
export const BuiltSteps: React.FC = () => {
  const frame = useCurrentFrame();
  let pct = 0, year = 1973;
  for (let i = 0; i < STEPS.length; i++) {
    const prev = i === 0 ? 0 : STEPS[i - 1][1];
    const u = interpolate(frame, [STEP_T[i], STEP_T[i] + 60], [0, 1], { ...clamp, easing: io });
    if (u > 0) (pct = prev + (STEPS[i][1] - prev) * u, year = STEPS[i][0]);
  }
  // cells fill outward from a point left of centre, like the city did
  const order = useMemo(() => Array.from({ length: 100 }, (_, i) => i).sort((p, q) => {
    const d = (i: number) => Math.hypot((i % 10) - 3.6, Math.floor(i / 10) - 5.2) + random(`c${i}`) * 1.6;
    return d(p) - d(q);
  }), []);
  const rank = useMemo(() => { const r: number[] = []; order.forEach((idx, k) => (r[idx] = k)); return r; }, [order]);
  const gridIn = interpolate(frame, [0, 30], [0, 1], clamp);
  const CELL = 78, GX = 190, GY = 150;
  const W = 620, tx = (y: number) => ((y - 1973) / (2022 - 1973)) * W;
  const end = interpolate(frame, [700, 726], [0, 1], clamp);
  return (
    <Paper>
      <DateStamp text={String(year)} />
      <div style={{ position: "absolute", left: GX, top: GY, width: CELL * 10, height: CELL * 10, opacity: gridIn }}>
        {Array.from({ length: 100 }, (_, i) => {
          const a = Math.max(0, Math.min(1, pct - rank[i]));
          return (
            <div key={i} style={{ position: "absolute", left: (i % 10) * CELL + 4, top: Math.floor(i / 10) * CELL + 4, width: CELL - 8, height: CELL - 8, boxSizing: "border-box", border: "1.5px solid rgba(30,27,24,0.55)", background: "#BFCBA6" }}>
              <div style={{ position: "absolute", left: 0, bottom: 0, width: "100%", height: `${a * 100}%`, background: CONCRETE }} />
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 1130, top: 240, opacity: gridIn }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>BUILT OVER</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 14, marginTop: 6 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 230, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{pct < 10 ? pct.toFixed(0) : pct.toFixed(1)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 110, color: C.ink }}>%</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 20 }}>of the city&apos;s land</div>
        <div style={{ display: "flex", alignItems: "center", gap: 22, marginTop: 26, fontFamily: mono, fontSize: 20, color: C.mute }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, background: CONCRETE, display: "inline-block" }} />built</span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, background: "#BFCBA6", border: "1px solid rgba(30,27,24,0.5)", boxSizing: "border-box", display: "inline-block" }} />everything else</span>
        </div>
        <div style={{ position: "relative", width: W, height: 70, marginTop: 44 }}>
          <div style={{ position: "absolute", left: 0, top: 9, width: W, height: 2, background: "rgba(30,27,24,0.15)" }} />
          <div style={{ position: "absolute", left: 0, top: 9, width: tx(year), height: 2, background: C.rust }} />
          {STEPS.map(([y], i) => {
            const on = frame >= STEP_T[i] + 30;
            return (
              <div key={y} style={{ position: "absolute", left: tx(y) - 7, top: 3 }}>
                <div style={{ width: 14, height: 14, borderRadius: 7, boxSizing: "border-box", border: `2px solid ${on ? C.rust : "rgba(30,27,24,0.35)"}`, background: on ? C.rust : C.paper }} />
                <div style={{ position: "absolute", top: 24, left: y === 1999 ? -40 : -20, width: 54, textAlign: "center", fontFamily: mono, fontSize: 18, color: on ? C.ink : C.mute }}>{y}</div>
              </div>
            );
          })}
        </div>
        <div style={{ marginTop: 30, fontFamily: sans, fontSize: 34, color: C.rust, opacity: end }}>Nearly nine-tenths, in under fifty years.</div>
      </div>
    </Paper>
  );
};

// ============================================================ 3.5 lakes vanish
export const LAKES_FRAMES = 840;
export const LakesVanish: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch3>("ch3/ch3.json");
  const MAP_PX = 900, MAP_X = 150, MAP_Y = 100, box = map?.box ?? 1000, sc = MAP_PX / box;
  const draw = interpolate(frame, [0, 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillIn = interpolate(frame, [18, 46], [0, 1], clamp);
  const gone = interpolate(frame, [110, 400], [0, 114], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const count = 207 - Math.round(gone);
  const textIn = interpolate(frame, [30, 50], [0, 1], clamp);
  const part2 = interpolate(frame, [470, 496], [0, 1], clamp);
  const ringed = interpolate(frame, [520, 700], [0, 103], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const pct = Math.round((Math.min(103, ringed) / 105) * 100);
  return (
    <Paper>
      <div style={{ position: "absolute", left: MAP_X, top: MAP_Y, width: MAP_PX, height: MAP_PX }}>
        {map && d && (
          <svg width={MAP_PX} height={MAP_PX} viewBox={`0 0 ${box} ${box}`}>
            <path d={map.outline} fill="#E3D9C5" opacity={fillIn} />
            <InkRoads o={fillIn * 0.75} mains={fillIn} orr={fillIn} nice={fillIn} clipD={map.outline} k={1 / sc} halo="#E3D9C5" id="inkroadsL" />
            {d.lakes.map((l, i) => {
              const r = 5.5 + Math.sqrt(l.ha) * 0.62;
              const a = l.lost ? Math.max(0, Math.min(1, gone - l.k)) : 0; // 0 alive, 1 gone
              const blink = l.lost && a > 0 && a < 1 ? 1 : 0;
              return (
                <g key={i} opacity={fillIn}>
                  <circle cx={l.x} cy={l.y} r={r} fill="none" stroke={C.ink} strokeWidth={1.4} strokeDasharray="3 3" opacity={a * 0.45} />
                  <circle cx={l.x} cy={l.y} r={r * (1 - a * 0.25)} fill={blink ? C.rust : C.water} opacity={(1 - a) * 0.95} />
                </g>
              );
            })}
            <path d={map.outline} fill="none" stroke={C.ink} strokeWidth={3 / sc} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </svg>
        )}
      </div>
      <div style={{ position: "absolute", left: 1130, top: 170, opacity: textIn }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>WATER BODIES</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 230, lineHeight: 1.02, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{count}</div>
        <div style={{ fontFamily: sans, fontSize: 34, color: C.ink, marginTop: 6 }}>{count === 207 ? "counted in 1973" : count > 93 ? "and falling" : "left, of 207"}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 22, marginTop: 20, fontFamily: mono, fontSize: 20, color: C.mute }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, borderRadius: 9, background: C.water, display: "inline-block" }} />water</span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, borderRadius: 9, border: "1.5px dashed rgba(30,27,24,0.6)", boxSizing: "border-box", display: "inline-block" }} />gone</span>
        </div>
        <div style={{ marginTop: 44, opacity: part2 }}>
          <div style={{ height: 2, width: 620, background: "rgba(30,27,24,0.2)" }} />
          <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.2em", color: C.mute, marginTop: 26 }}>105 LAKES SURVEYED</div>
          <div style={{ display: "flex", flexWrap: "wrap", width: 630, gap: 6, marginTop: 14 }}>
            {Array.from({ length: 105 }, (_, i) => {
              const on = Math.max(0, Math.min(1, ringed - i));
              return <div key={i} style={{ width: 24, height: 24, borderRadius: 12, background: C.water, boxSizing: "border-box", border: `${3 * on}px solid ${C.rust}`, opacity: 0.95 }} />;
            })}
          </div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 20 }}>
            <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 96, lineHeight: 1, color: C.rust, fontVariantNumeric: "tabular-nums" }}>{pct}%</div>
            <div style={{ fontFamily: sans, fontSize: 34, color: C.ink }}>built into, at the edges</div>
          </div>
        </div>
      </div>
    </Paper>
  );
};

// ============================================================ shared: built-area fill from the timemap
const useTimemap = () => {
  const [tm, setTm] = useState<{ lvl: Uint8Array; inside: Uint8Array; cum: Float64Array; n: number } | null>(null);
  const [handle] = useState(() => delayRender("Loading timemap"));
  useEffect(() => {
    const im = new Image();
    im.onload = () => {
      const n = im.width;
      const cv = document.createElement("canvas");
      cv.width = n; cv.height = n;
      const cx = cv.getContext("2d")!;
      cx.drawImage(im, 0, 0);
      const px = cx.getImageData(0, 0, n, n).data;
      const lvl = new Uint8Array(n * n), inside = new Uint8Array(n * n), cum = new Float64Array(257);
      let count = 0;
      for (let i = 0; i < n * n; i++) { lvl[i] = px[i * 4]; if (px[i * 4 + 3] > 127) (inside[i] = 1, cum[lvl[i] + 1]++, count++); }
      for (let k = 1; k <= 256; k++) cum[k] = cum[k - 1] + cum[k] / count; // cum[k] = share of the city with level < k
      setTm({ lvl, inside, cum, n });
      continueRender(handle);
    };
    im.onerror = (e) => cancelRender(e);
    im.src = staticFile("bengaluru/timemap.png");
  }, [handle]);
  return tm;
};
const BuiltFill: React.FC<{ share: number; size: number; rgb?: [number, number, number] }> = ({ share, size, rgb = [168, 160, 150] }) => {
  const tm = useTimemap();
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    if (!tm || !ref.current) return;
    const { lvl, inside, cum, n } = tm;
    let k = 0;
    while (k < 256 && cum[k + 1] < share) k++;
    const thr = k + (share - cum[k]) / Math.max(1e-9, cum[k + 1] - cum[k]); // fractional level
    const ctx = ref.current.getContext("2d")!;
    const out = ctx.createImageData(n, n);
    let s = 987654;
    for (let i = 0; i < n * n; i++) {
      s = (s * 1103515245 + 12345) & 0x7fffffff;
      if (!inside[i]) continue;
      const a = Math.max(0, Math.min(1, (thr - lvl[i]) / 3 + 0.5));
      if (a <= 0) continue;
      const g = ((s & 0xff) - 128) / 128;
      out.data[i * 4] = rgb[0] + g * 6; out.data[i * 4 + 1] = rgb[1] + g * 6; out.data[i * 4 + 2] = rgb[2] + g * 6; out.data[i * 4 + 3] = 255 * a;
    }
    ctx.putImageData(out, 0, 0);
  }, [tm, share, rgb]);
  return <canvas ref={ref} width={tm?.n ?? 1000} height={tm?.n ?? 1000} style={{ position: "absolute", left: 0, top: 0, width: size, height: size }} />;
};
const OLD_K = Math.sqrt(226 / 713); // old city limit drawn as the outline shrunk about the old town (illustrative)

// ============================================================ 3.6 the edge
export const EDGE_FRAMES = 960;
const EDGE: { k: string; t: number; title: string; sub: string; dx: number; dy: number; right?: boolean }[] = [
  { k: "YELAHANKA", t: 300, title: "YELAHANKA", sub: "A TOWN TO THE NORTH", dx: 190, dy: -40 },
  { k: "WHITEFIELD", t: 420, title: "WHITEFIELD", sub: "A VILLAGE SETTLEMENT", dx: 150, dy: -120 },
  { k: "KENGERI", t: 520, title: "KENGERI", sub: "A TOWN ON THE MYSURU ROAD", dx: -20, dy: 170 },
  { k: "BELLANDUR", t: 620, title: "BELLANDUR", sub: "A LAKE AND ITS VILLAGES", dx: 250, dy: 10 },
  { k: "BOMMANAHALLI", t: 720, title: "BOMMANAHALLI", sub: "A VILLAGE ON THE HOSUR ROAD", dx: 140, dy: 160 },
];
export const Edge: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch3>("ch3/ch3.json");
  if (!map || !d) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const z = interpolate(frame, [0, EDGE_FRAMES], [1.0, 1.07], clamp);
  const S = 1.02 * z, ox = 900 - 500 * S, oy = 548 - 500 * S;
  const scr = (p: [number, number]): [number, number] => [p[0] * S + ox, p[1] * S + oy];
  const draw = interpolate(frame, [6, 60], [0, 1], { ...clamp, easing: io });
  const fill = interpolate(frame, [30, 70], [0, 1], clamp);
  const yearF = interpolate(frame, [110, 820], [1973, 2022], { ...clamp, easing: Easing.inOut(Easing.sin) });
  let k = 0;
  while (k < STEPS.length - 2 && yearF > STEPS[k + 1][0]) k++;
  const share = (STEPS[k][1] + ((yearF - STEPS[k][0]) / (STEPS[k + 1][0] - STEPS[k][0])) * (STEPS[k + 1][1] - STEPS[k][1])) / 100;
  const core = d.pins.CORE;
  const oldIn = interpolate(frame, [70, 100], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 80% at 50% 50%, #E6E0D4 0%, #DCD5C7 60%, #CFC6B6 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <path d={map.outline} fill={D.india} opacity={fill} style={{ filter: "drop-shadow(0 6px 14px rgba(60,45,25,0.28))" }} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: ox, top: oy, width: 1000 * S, height: 1000 * S, opacity: fill }}>
        <BuiltFill share={share} size={1000 * S} />
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <g opacity={fill * 0.9}>{map.lakes.map((l, i) => <path key={i} d={l.d} fill={D.water} />)}</g>
          <InkRoads o={fill} mains={fill} orr={(yearF - 1996) / 6} nice={(yearF - 2006) / 6} clipD={map.outline} halo="#E6E0D4" id="inkroadsE" />
          <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={2} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} opacity={0.75} />
          <g transform={`translate(${core[0]},${core[1]}) scale(${OLD_K}) translate(${-core[0]},${-core[1]})`} opacity={oldIn}>
            <path d={map.outline} fill="none" stroke={D.accent} strokeWidth={2.2 / OLD_K} strokeDasharray={`${8 / OLD_K} ${7 / OLD_K}`} strokeLinejoin="round" />
          </g>
        </g>
        {EDGE.map((it) => {
          const p = scr(d.pins[it.k]);
          const o = interpolate(frame, [it.t, it.t + 14], [0, 1], clamp);
          const ring = interpolate(frame, [it.t, it.t + 40], [0, 1], clamp);
          return (
            <g key={it.k} opacity={o}>
              <circle cx={p[0]} cy={p[1]} r={10 + ring * 46} fill="none" stroke={D.accent} strokeWidth={2} opacity={(1 - ring) * 0.8} />
              <circle cx={p[0]} cy={p[1]} r={9} fill={D.card} stroke={D.ink} strokeWidth={2.5} />
            </g>
          );
        })}
      </svg>
      {EDGE.map((it) => {
        const p = scr(d.pins[it.k]);
        return <Tag key={it.k} x={p[0]} y={p[1]} bx={p[0] + it.dx} by={p[1] + it.dy} title={it.title} sub={it.sub} o={interpolate(frame, [it.t + 8, it.t + 28], [0, 1], clamp)} right={it.right} />;
      })}
      <div style={{ position: "absolute", left: scr(core)[0] - 330, top: scr(core)[1] - 250, fontFamily: mono, fontSize: 18, letterSpacing: "0.2em", color: D.accent, opacity: oldIn * 0.95, background: "rgba(244,240,232,0.8)", padding: "3px 8px" }}>OLD CITY LIMIT</div>
      <Header name="BENGALURU" sub={`BUILT-UP LAND · ${Math.round(yearF)}`} o={interpolate(frame, [10, 34], [0, 1], clamp)} />
      <div style={{ position: "absolute", right: 90, bottom: 80, textAlign: "right", opacity: interpolate(frame, [100, 124], [0, 1], clamp) }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 120, lineHeight: 1, color: D.ink, fontVariantNumeric: "tabular-nums" }}>{Math.round(share * 100)}%</div>
        <div style={{ fontFamily: mono, fontSize: 18, letterSpacing: "0.24em", color: D.mute, marginTop: 6 }}>BUILT OVER</div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 3.9 the boundary jumps
export const BOUNDARY_FRAMES = 720;
const MERGED: { k: string; name: string }[] = [
  { k: "YELAHANKA", name: "Yelahanka" }, { k: "BYATARAYANAPURA", name: "Byatarayanapura" }, { k: "DASARAHALLI", name: "Dasarahalli" }, { k: "KRPURAM", name: "K.R. Puram" },
  { k: "MAHADEVAPURA", name: "Mahadevapura" }, { k: "BOMMANAHALLI", name: "Bommanahalli" }, { k: "RRNAGAR", name: "R.R. Nagar" }, { k: "KENGERI", name: "Kengeri" },
];
export const Boundary: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const d = useJson<Ch3>("ch3/ch3.json");
  if (!map || !d) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const S = 1.0, ox = 660 - 500 * S, oy = 548 - 500 * S;
  const scr = (p: [number, number]): [number, number] => [p[0] * S + ox, p[1] * S + oy];
  const core = d.pins.CORE;
  const inA = interpolate(frame, [6, 40], [0, 1], clamp);
  const jump = interpolate(frame, [200, 270], [0, 1], { ...clamp, easing: io }); // 2007
  const kNow = OLD_K + (1 - OLD_K) * jump;
  const area = Math.round(226 + (713 - 226) * jump);
  const five = interpolate(frame, [480, 520], [0, 1], clamp); // 2025
  const stage = frame < 200 ? 0 : frame < 480 ? 1 : 2;
  const rows: { y: string; a: string; b: string; t: number }[] = [
    { y: "Until 2007", a: "226 sq km", b: "One city corporation", t: 30 },
    { y: "2007", a: "713 sq km", b: "7 city councils, 1 town council and 110 villages added", t: 250 },
    { y: "2025", a: "About 720 sq km", b: "Split into five corporations under one authority", t: 500 },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 80% at 40% 50%, #E6E0D4 0%, #DCD5C7 60%, #CFC6B6 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`}>
          <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={1.2} strokeDasharray="4 6" opacity={inA * (1 - jump) * 0.4} />
          <g transform={`translate(${core[0]},${core[1]}) scale(${kNow}) translate(${-core[0]},${-core[1]})`} opacity={inA}>
            <path d={map.outline} fill={D.india} style={{ filter: "drop-shadow(0 6px 14px rgba(60,45,25,0.28))" }} />
            <path d={map.outline} fill="none" stroke={D.ink} strokeWidth={2.2 / kNow} strokeLinejoin="round" opacity={0.8} />
          </g>
          <g transform={`translate(${core[0]},${core[1]}) scale(${OLD_K}) translate(${-core[0]},${-core[1]})`} opacity={jump * 0.9}>
            <path d={map.outline} fill="rgba(180,80,47,0.07)" stroke={D.accent} strokeWidth={2 / OLD_K} strokeDasharray={`${8 / OLD_K} ${7 / OLD_K}`} strokeLinejoin="round" />
          </g>
          <InkRoads o={jump * 0.85} mains={jump} orr={jump} nice={jump} clipD={map.outline} halo="#EFEBE2" ring="#6B6257" orrAt={[77.672, 12.936]} id="inkroadsB" />
          {/* 2025: five corporations, drawn as simple dividing lines out of the old town (not the real ward lines) */}
          {[[-0.9, -1], [1, -0.42], [1, 0.5], [-0.15, 1], [-1, 0.25]].map(([vx, vy], i) => (
            <line key={i} x1={core[0]} y1={core[1]} x2={core[0] + vx * 620 * five} y2={core[1] + vy * 620 * five} stroke={D.accent} strokeWidth={2.4} opacity={five * 0.85} clipPath="url(#cityclip)" />
          ))}
          <clipPath id="cityclip"><path d={map.outline} /></clipPath>
        </g>
        {MERGED.map((m, i) => {
          const p = scr(d.pins[m.k]);
          const o = interpolate(frame, [280 + i * 12, 296 + i * 12], [0, 1], clamp) * (1 - five * 0.6);
          return <circle key={m.k} cx={p[0]} cy={p[1]} r={7} fill={D.accent} stroke={D.card} strokeWidth={2.5} opacity={o} />;
        })}
      </svg>
      {MERGED.map((m, i) => {
        const p = scr(d.pins[m.k]);
        const o = interpolate(frame, [286 + i * 12, 302 + i * 12], [0, 1], clamp) * (1 - five * 0.6);
        return <div key={m.k} style={{ position: "absolute", left: p[0] + 13, top: p[1] - 12, fontFamily: mono, fontSize: 16, letterSpacing: "0.08em", color: D.ink, opacity: o, background: "rgba(244,240,232,0.78)", padding: "1px 6px" }}>{m.name.toUpperCase()}</div>;
      })}
      <div style={{ position: "absolute", left: 1200, top: 150, width: 620 }}>
        <div style={{ opacity: inA }}>
          <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: D.accent }}>THE CITY LIMIT</div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
            <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 170, lineHeight: 1.05, color: D.ink, fontVariantNumeric: "tabular-nums" }}>{area}</div>
            <div style={{ fontFamily: sans, fontSize: 40, color: D.ink }}>sq km</div>
          </div>
        </div>
        <div style={{ marginTop: 26 }}>
          {rows.map((r, i) => {
            const o = interpolate(frame, [r.t, r.t + 20], [0, 1], clamp);
            const on = stage === i;
            return (
              <div key={r.y} style={{ opacity: o * (on ? 1 : 0.5), borderTop: "1.5px solid rgba(30,27,24,0.25)", padding: "18px 0" }}>
                <div style={{ display: "flex", alignItems: "baseline", gap: 18 }}>
                  <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 44, color: on ? D.accent : D.ink, width: 250 }}>{r.y}</div>
                  <div style={{ fontFamily: mono, fontSize: 22, color: D.ink }}>{r.a}</div>
                </div>
                <div style={{ fontFamily: sans, fontSize: 27, color: D.ink, marginTop: 6, lineHeight: 1.3 }}>{r.b}</div>
              </div>
            );
          })}
        </div>
      </div>
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 3.10 one tower, lines that end nowhere
export const TOWER_FRAMES = 720;
const Tower: React.FC<{ x: number; base: number; w: number; floors: number; p: number; op?: number }> = ({ x, base, w, floors, p, op = 1 }) => {
  const fh = 26, shown = floors * p, nW = Math.max(2, Math.floor(w / 26));
  return (
    <g opacity={op}>
      {Array.from({ length: Math.ceil(shown) }, (_, j) => {
        const a = Math.min(1, shown - j);
        return (
          <g key={j} opacity={a}>
            <rect x={x - w / 2} y={base - (j + 1) * fh} width={w} height={fh} fill="#E9E1D0" stroke={C.ink} strokeWidth={1.6} />
            {Array.from({ length: nW }, (_, c) => (
              <rect key={c} x={x - w / 2 + 8 + (c * (w - 16)) / nW} y={base - (j + 1) * fh + 7} width={(w - 16) / nW - 6} height={11} fill="none" stroke={C.ink} strokeWidth={1} opacity={0.5} />
            ))}
          </g>
        );
      })}
    </g>
  );
};
export const TowerLines: React.FC = () => {
  const frame = useCurrentFrame();
  const BASE = 720, CX = 960;
  const grow = interpolate(frame, [10, 110], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  const ground = interpolate(frame, [0, 30], [0, 1], clamp);
  const LINES: { k: string; label: string; col: string; y: number; dir: number; t: number; len: number; w: number }[] = [
    { k: "w", label: "WATER", col: C.water, y: BASE + 60, dir: -1, t: 130, len: 560, w: 5 },
    { k: "r", label: "ROAD", col: C.ink, y: BASE + 0, dir: 1, t: 200, len: 600, w: 7 },
    { k: "d", label: "DRAIN", col: C.mute, y: BASE + 110, dir: 1, t: 270, len: 500, w: 5 },
  ];
  const many = interpolate(frame, [420, 440], [0, 1], clamp);
  const OTHERS = [[-700, 90, 9], [-520, 110, 13], [-330, 80, 7], [330, 100, 11], [520, 80, 8], [710, 120, 14], [-860, 70, 6], [870, 80, 9]];
  const endText = interpolate(frame, [560, 586], [0, 1], clamp);
  return (
    <Paper>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={120} y1={BASE} x2={120 + 1680 * ground} y2={BASE} stroke={C.ink} strokeWidth={2} opacity={0.7} />
        {OTHERS.map(([dx, w, fl], i) => {
          const p = interpolate(frame, [430 + i * 14, 500 + i * 14], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
          const stub = interpolate(frame, [500 + i * 14, 530 + i * 14], [0, 1], clamp);
          return (
            <g key={i} opacity={many}>
              <Tower x={CX + dx} base={BASE} w={w} floors={fl} p={p} op={0.85} />
              <line x1={CX + dx} y1={BASE} x2={CX + dx} y2={BASE + 46 * stub} stroke={C.water} strokeWidth={3} strokeDasharray="5 6" opacity={0.8} />
              <line x1={CX + dx + 14} y1={BASE} x2={CX + dx + 14} y2={BASE + 70 * stub} stroke={C.mute} strokeWidth={3} strokeDasharray="5 6" opacity={0.8} />
            </g>
          );
        })}
        <Tower x={CX} base={BASE} w={150} floors={18} p={grow} />
        {LINES.map((l) => {
          const p = interpolate(frame, [l.t, l.t + 70], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const x0 = CX + l.dir * 75, x1 = x0 + l.dir * l.len * p;
          const solid = x0 + l.dir * l.len * p * 0.72;
          return (
            <g key={l.k} opacity={p > 0 ? 1 : 0}>
              {l.y !== BASE && <line x1={CX + l.dir * 40} y1={BASE} x2={CX + l.dir * 40} y2={l.y} stroke={l.col} strokeWidth={l.w} />}
              {l.y !== BASE && <line x1={CX + l.dir * 40} y1={l.y} x2={x0} y2={l.y} stroke={l.col} strokeWidth={l.w} />}
              <line x1={x0} y1={l.y} x2={solid} y2={l.y} stroke={l.col} strokeWidth={l.w} />
              <line x1={solid} y1={l.y} x2={x1} y2={l.y} stroke={l.col} strokeWidth={l.w} strokeDasharray="10 12" opacity={0.55} />
              <text x={x1 + l.dir * 22} y={l.y + 13} textAnchor={l.dir > 0 ? "start" : "end"} fontFamily={serif} fontWeight={700} fontSize={40} fill={C.rust} opacity={interpolate(frame, [l.t + 60, l.t + 78], [0, 1], clamp)}>?</text>
            </g>
          );
        })}
      </svg>
      {LINES.map((l) => {
        const o = interpolate(frame, [l.t + 30, l.t + 50], [0, 1], clamp);
        const x = CX + l.dir * 240;
        return <div key={l.k} style={{ position: "absolute", left: x - 100, width: 200, top: l.y + (l.k === "r" ? -46 : 14), textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.26em", color: l.col, opacity: o }}>{l.label}</div>;
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 930, textAlign: "center", fontFamily: sans, fontSize: 38, color: C.ink, opacity: endText }}>
        Every new tower needs all three. <span style={{ color: C.rust }}>The towers came first.</span>
      </div>
    </Paper>
  );
};
