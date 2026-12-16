// Google Maps aerial base + our own road, ring-road and label layers on top (user's choice 2026-12-11).
// Bases are captured by ACV-CLAUDE-Tools\scripts\gmap_capture.mjs into public\gmap\<name>.jpg + <name>.json;
// vector layers come from ACV-CLAUDE-Tools\scripts\prep_citybase.py (public\gmap\citybase.json, OSM data, lon/lat).
// Everything inside <GStage> is drawn in the base picture's own pixel space ("world"), so a camera is just {cx, cy, s}.
import React, { useMemo } from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { mono, sans } from "./theme";
import { useJson } from "./Ch1Maps";

export type GMeta = { lat: number; lon: number; zoom: number; cssW: number; cssH: number; dsf: number };
export type Proj = (lon: number, lat: number) => [number, number];
export type CityBase = {
  roads: Record<"mw" | "trunk" | "primary" | "secondary" | "tertiary", number[][]>;
  radials: { name: string; pts: number[] }[]; orr: number[][]; nice: number[][]; orr_loop: number[]; nice_loop: number[]; orr_stretch: number[]; orr_km: number; rail: number[][]; outline: number[];
  metro: { name: string; col: string; t: number; pts: number[] }[];
  box: { kx: number; minx: number; miny: number; sc: number; ox: number; oy: number };
  labels: [string, number, number][]; orr_stops: [string, number, number][]; majestic: [number, number];
};

const mx = (lon: number) => (lon + 180) / 360;
const my = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
// lon/lat -> pixel in the captured picture (Web Mercator around the capture centre)
export const mkProj = (m: GMeta): Proj => {
  const S = 256 * 2 ** m.zoom * m.dsf, W = m.cssW * m.dsf, H = m.cssH * m.dsf, x0 = mx(m.lon), y0 = my(m.lat);
  return (lon, lat) => [W / 2 + (mx(lon) - x0) * S, H / 2 + (my(lat) - y0) * S];
};
export const worldSize = (m: GMeta) => [m.cssW * m.dsf, m.cssH * m.dsf] as const;
// metres per world pixel at the capture centre
export const mPerPx = (m: GMeta) => (156543.03392 * Math.cos((m.lat * Math.PI) / 180)) / 2 ** m.zoom / m.dsf;
// old 1000 px "box" coordinates (bengaluru/map.json, ch4.json ...) -> lon/lat
export const boxToLonLat = (b: CityBase["box"], x: number, y: number): [number, number] => [((x - b.ox) / b.sc + b.minx) / b.kx, -((y - b.oy) / b.sc + b.miny)];

export const dOf = (flat: number[], p: Proj) => {
  let d = "";
  for (let i = 0; i < flat.length; i += 2) { const [x, y] = p(flat[i], flat[i + 1]); d += (i ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1); }
  return d;
};
export const dOfMany = (lines: number[][], p: Proj) => lines.map((l) => dOf(l, p)).join("");
export const ptsOf = (flat: number[], p: Proj) => { const o: [number, number][] = []; for (let i = 0; i < flat.length; i += 2) o.push(p(flat[i], flat[i + 1])); return o; };
// length-parametrised polyline helper: point and heading at a share t (0..1) of the line
export const along = (pts: [number, number][]) => {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = cum[cum.length - 1];
  return { L, at: (t: number) => {
    const s = Math.max(0, Math.min(1, t)) * L; let i = 1;
    while (i < cum.length - 1 && cum[i] < s) i++;
    const f = (s - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]); const a = pts[i - 1], b = pts[i];
    return { x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f, ang: (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI };
  } };
};

export function useGMeta(name: string) { return useJson<GMeta>(`gmap/${name}.json`); }
export function useCityBase() { return useJson<CityBase>("gmap/citybase.json"); }

export type Cam = { cx: number; cy: number; s: number }; // world point at screen centre, and screen px per world px
export const camMix = (a: Cam, b: Cam, t: number): Cam => {
  // zoom is mixed in log space so a push-in feels even
  const s = Math.exp(Math.log(a.s) + (Math.log(b.s) - Math.log(a.s)) * t);
  return { cx: a.cx + (b.cx - a.cx) * t, cy: a.cy + (b.cy - a.cy) * t, s };
};
// camera that fits a world rectangle on screen
export const camFit = (x0: number, y0: number, x1: number, y1: number, pad = 1): Cam => ({ cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, s: Math.min(1920 / (x1 - x0), 1080 / (y1 - y0)) * pad });

// The stage: the Google aerial, graded to sit in the ACV day look, with an SVG layer in the same space.
// grade: "day" keeps the colour (a little softer and warmer); "paper" washes it toward cream for chart-like shots; "dusk" cools and darkens.
// children(k): k = world units per screen pixel, so strokeWidth={2 * k} is always 2 px on screen.
// House map look (user, 2026-12-11): a clean paper map, city outline + road lines + area names in ink, no aerial photo.
// It is the default. Wrap a comp in <InkCtx.Provider value={false}> to get the old aerial look back.
export const InkCtx = React.createContext(true);
const INK = "#1E1B18", PAPER = "#EFE6D6", RUST = "#B4502F";
export const GStage: React.FC<{ name: string; meta: GMeta; cam: Cam; grade?: "day" | "light" | "paper" | "dusk" | "raw"; dim?: number; inset?: { name: string; meta: GMeta; o: number }; children?: (k: number) => React.ReactNode }> = ({ name, meta, cam, grade = "day", dim = 0, inset, children }) => {
  const [W, H] = worldSize(meta);
  const tx = 960 - cam.cx * cam.s, ty = 540 - cam.cy * cam.s, ink = React.useContext(InkCtx);
  const filter = grade === "raw" ? undefined : grade === "light" ? "saturate(0.62) brightness(1.42) contrast(0.86) sepia(0.16)" : grade === "day" ? "saturate(0.82) brightness(1.3) contrast(1.0) sepia(0.1)" : grade === "paper" ? "saturate(0.3) brightness(1.32) contrast(0.78) sepia(0.3)" : "saturate(0.5) brightness(0.62) contrast(1.05) hue-rotate(-8deg)";
  return (
    <AbsoluteFill style={{ background: ink ? "radial-gradient(ellipse at 50% 45%, #F3ECDD 0%, #EBE2D0 65%, #DDD1BB 100%)" : "#2B2A26", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${cam.s})`, willChange: "transform" }}>
        {!ink && <Img src={staticFile(`gmap/${name}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, filter }} />}
        {!ink && inset && inset.o > 0 && (() => {
          // a sharper, closer capture laid exactly over the same ground (both are Web Mercator), edges feathered
          const f = (2 ** (meta.zoom - inset.meta.zoom) * meta.dsf) / inset.meta.dsf, [iw, ih] = worldSize(inset.meta), [x, y] = mkProj(meta)(inset.meta.lon, inset.meta.lat);
          return <Img src={staticFile(`gmap/${inset.name}.jpg`)} style={{ position: "absolute", left: x - (iw * f) / 2, top: y - (ih * f) / 2, width: iw * f, height: ih * f, filter, opacity: inset.o, WebkitMaskImage: "linear-gradient(90deg, transparent, #000 5%, #000 95%, transparent), linear-gradient(0deg, transparent, #000 5%, #000 95%, transparent)", WebkitMaskComposite: "source-in", maskComposite: "intersect" } as React.CSSProperties} />;
        })()}
        {!ink && grade === "paper" && <div style={{ position: "absolute", inset: 0, background: "#EFE6D6", opacity: 0.38, mixBlendMode: "multiply" }} />}
        {!ink && dim > 0 && <div style={{ position: "absolute", inset: 0, background: "#14120F", opacity: dim }} />}
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          {children ? children(1 / cam.s) : null}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// Road network in the familiar road-map colours: white streets, pale yellow highways, thin dark casing.
// level: how deep to draw (1 = highways only ... 4 = down to tertiary streets). o = opacity.
export const RoadNet: React.FC<{ cb: CityBase; p: Proj; k: number; level?: 1 | 2 | 3 | 4; o?: number; w?: number }> = ({ cb, p, k, level = 3, o = 1, w = 1 }) => {
  const d = useMemo(() => ({ t: dOfMany(cb.roads.tertiary, p), s: dOfMany(cb.roads.secondary, p), pr: dOfMany(cb.roads.primary, p), tr: dOfMany(cb.roads.trunk, p), mw: dOfMany(cb.roads.mw, p) }), [cb, p]);
  const L = (dd: string, width: number, col: string, key: string, op = 1) => <path key={key} d={dd} fill="none" stroke={col} strokeWidth={width * k * w} strokeLinecap="round" strokeLinejoin="round" opacity={op} />;
  const ink = React.useContext(InkCtx);
  if (ink) return (
    <g opacity={o}>
      {level >= 4 && L(d.t, 0.9, INK, "t", 0.2)}
      {level >= 3 && L(d.s, 1.3, INK, "s", 0.34)}
      {level >= 2 && L(d.pr, 1.9, INK, "p", 0.5)}
      {L(d.tr, 2.7, INK, "tr", 0.72)}
      {L(d.mw, 2.7, INK, "mw", 0.72)}
    </g>
  );
  return (
    <g opacity={o}>
      {level >= 4 && L(d.t, 1.1, "#FFFFFF", "t", 0.5)}
      {level >= 3 && L(d.s, 3.2, "rgba(40,36,30,0.55)", "sc")}
      {level >= 3 && L(d.s, 1.9, "#FBF8F1", "s")}
      {level >= 2 && L(d.pr, 4.4, "rgba(40,36,30,0.6)", "pc")}
      {level >= 2 && L(d.pr, 2.8, "#FFFDF6", "p")}
      {L(d.tr, 5.6, "rgba(70,50,10,0.7)", "tc")}
      {L(d.mw, 5.6, "rgba(70,50,10,0.7)", "mc")}
      {L(d.tr, 3.6, "#FBE08C", "tr")}
      {L(d.mw, 3.6, "#F6CE6B", "mw")}
    </g>
  );
};

// The two rings every Bengaluru map shows: Outer Ring Road and NICE Road. draw = 0..1 draws them on.
export const RingRoads: React.FC<{ cb: CityBase; p: Proj; k: number; o?: number; orrCol?: string; niceCol?: string; w?: number; draw?: number }> = ({ cb, p, k, o = 1, orrCol = "#F2A93B", niceCol = "#E9D27A", w = 1, draw = 1 }) => {
  const d = useMemo(() => ({ orr: dOf(cb.orr_loop, p), nice: dOf(cb.nice_loop, p) }), [cb, p]);
  const ink = React.useContext(InkCtx);
  if (ink) return (
    <g opacity={o} fill="none" strokeLinecap="round" strokeLinejoin="round">
      {[[d.nice, 3.4, 0.8], [d.orr, 4.6, 1]].map(([dd, wd, op], i) => (
        <g key={i} opacity={op as number}>
          <path d={dd as string} stroke={PAPER} strokeWidth={((wd as number) + 4) * k * w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          <path d={dd as string} stroke={RUST} strokeWidth={(wd as number) * k * w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        </g>
      ))}
    </g>
  );
  return (
    <g opacity={o} fill="none" strokeLinecap="round" strokeLinejoin="round">
      {[[d.nice, niceCol, 5], [d.orr, orrCol, 6]].map(([dd, col, wd], i) => (
        <g key={i}>
          <path d={dd as string} stroke="rgba(30,24,10,0.8)" strokeWidth={((wd as number) + 3.5) * k * w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          <path d={dd as string} stroke={col as string} strokeWidth={(wd as number) * k * w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        </g>
      ))}
    </g>
  );
};

// Small dark road-name plate in world space (stays the same size on screen).
export const RoadName: React.FC<{ x: number; y: number; k: number; text: string; o?: number; size?: number; accent?: boolean }> = ({ x, y, k, text, o = 1, size = 15, accent }) => {
  const wpx = (text.length * size * 0.74 + 22) * k, hpx = (size + 13) * k;
  const ink = React.useContext(InkCtx);
  if (ink) return <text opacity={o} x={x} y={y + size * 0.36 * k} textAnchor="middle" fontFamily={mono} fontSize={size * k} letterSpacing={1.6 * k} fill={accent ? RUST : "#4A433B"} stroke={PAPER} strokeWidth={5 * k} paintOrder="stroke" strokeLinejoin="round" fontWeight={accent ? 600 : 500}>{text}</text>;
  return (
    <g opacity={o} transform={`translate(${x},${y})`}>
      <rect x={-wpx / 2} y={-hpx / 2} width={wpx} height={hpx} rx={3 * k} fill={accent ? "#F2A93B" : "rgba(24,22,19,0.82)"} stroke={accent ? "rgba(24,22,19,0.9)" : "rgba(255,255,255,0.35)"} strokeWidth={1 * k} />
      <text x={0} y={size * 0.36 * k} textAnchor="middle" fontFamily={mono} fontSize={size * k} letterSpacing={1.6 * k} fill={accent ? "#1E1B18" : "#F5F1E8"} fontWeight={500}>{text}</text>
    </g>
  );
};

// ring-road and main-road names, placed by hand (lon/lat)
export const RING_LABELS: [string, number, number][] = [["OUTER RING ROAD", 77.546, 13.036], ["OUTER RING ROAD", 77.681, 12.9305], ["NICE ROAD", 77.487, 13.025], ["NICE ROAD", 77.573, 12.846]];
export const RoadLabels: React.FC<{ cb: CityBase; p: Proj; k: number; o?: number; rings?: boolean; mains?: boolean; size?: number }> = ({ cb, p, k, o = 1, rings = true, mains = true, size = 15 }) => (
  <g opacity={o}>
    {mains && cb.labels.map(([t, lon, lat]) => { const [x, y] = p(lon, lat); return <RoadName key={t} x={x} y={y} k={k} text={t} size={size - 2} />; })}
    {rings && RING_LABELS.map(([t, lon, lat], i) => { const [x, y] = p(lon, lat); return <RoadName key={i} x={x} y={y} k={k} text={t} size={size} accent={t.startsWith("OUTER")} />; })}
  </g>
);

// City limit: a soft dark veil outside the outline plus a crisp line, so the city shape reads on the aerial.
export const CityLimit: React.FC<{ cb: CityBase; p: Proj; k: number; W: number; H: number; veil?: number; line?: number; col?: string }> = ({ cb, p, k, W, H, veil = 0.38, line = 1, col = "#FFFFFF" }) => {
  const d = useMemo(() => dOf(cb.outline, p) + "Z", [cb, p]);
  const ink = React.useContext(InkCtx);
  if (ink) return (
    <g>
      <path d={d} fill="rgba(60,45,20,0.16)" transform={`translate(${5 * k},${9 * k})`} opacity={line} />
      <path d={d} fill="#E3D9C5" />
      <path d={d} fill="none" stroke={INK} strokeWidth={3.2 * k} opacity={0.25 + 0.75 * line} strokeLinejoin="round" />
    </g>
  );
  return (
    <g>
      <path d={`M${-W} ${-H}H${2 * W}V${2 * H}H${-W}Z ${d}`} fill="#15130F" fillRule="evenodd" opacity={veil} />
      <path d={d} fill="none" stroke="rgba(20,18,14,0.7)" strokeWidth={5 * k} opacity={line} strokeLinejoin="round" />
      <path d={d} fill="none" stroke={col} strokeWidth={2.4 * k} opacity={line} strokeLinejoin="round" strokeDasharray={`${10 * k} ${6 * k}`} />
    </g>
  );
};

// Screen-space finish for aerial shots: soft vignette and a light warm haze at the top, like a camera looking down through air.
export const AerialFinish: React.FC<{ vignette?: number }> = ({ vignette = 0.42 }) => {
  const ink = React.useContext(InkCtx);
  if (ink) return <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(90,70,40,0.22) 100%)" }} />;
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 52%, rgba(12,10,8,${vignette}) 100%)` }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,244,225,0.10) 0%, rgba(255,244,225,0) 30%)" }} />
    </>
  );
};

// Main area names, like the names on a road map (lon/lat by hand). Quiet spaced capitals with a paper halo.
export const AREAS: [string, number, number][] = [["YELAHANKA", 77.596, 13.122], ["HEBBAL", 77.612, 13.048], ["PEENYA", 77.513, 13.012], ["MALLESHWARAM", 77.566, 13.006], ["RAJAJINAGAR", 77.548, 12.986], ["MAJESTIC", 77.572, 12.9695],
  ["INDIRANAGAR", 77.641, 12.979], ["K.R. PURAM", 77.688, 12.998], ["WHITEFIELD", 77.75, 12.972], ["MARATHAHALLI", 77.712, 12.951], ["BELLANDUR", 77.697, 12.913], ["KORAMANGALA", 77.622, 12.941], ["HSR LAYOUT", 77.646, 12.905],
  ["JAYANAGAR", 77.583, 12.932], ["BANASHANKARI", 77.553, 12.914], ["KENGERI", 77.492, 12.916], ["ELECTRONIC CITY", 77.672, 12.836], ["VIJAYANAGAR", 77.531, 12.966], ["J.P. NAGAR", 77.588, 12.896]];
export const AreaNames: React.FC<{ p: Proj; k: number; o?: number; size?: number; skip?: string[] }> = ({ p, k, o = 1, size = 14, skip = [] }) => {
  const ink = React.useContext(InkCtx);
  return (
    <g opacity={o}>
      {AREAS.filter(([t]) => !skip.includes(t)).map(([t, lon, lat]) => { const [x, y] = p(lon, lat); return <text key={t} x={x} y={y} textAnchor="middle" fontFamily={sans} fontSize={size * k} letterSpacing={3.2 * k} fontWeight={500} fill={ink ? "#6B6257" : "#FBF7EE"} stroke={ink ? "#E3D9C5" : "rgba(15,13,10,0.8)"} strokeWidth={4.5 * k} paintOrder="stroke" strokeLinejoin="round">{t}</text>; })}
    </g>
  );
};

// Cream callout used over aerials (screen space): title, optional sub line, leader to a point.
export const Callout: React.FC<{ x: number; y: number; bx: number; by: number; title: string; sub?: string; o?: number; right?: boolean; big?: boolean }> = ({ x, y, bx, by, title, sub, o = 1, right, big }) => (
  <div style={{ position: "absolute", inset: 0, opacity: o }}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <line x1={x} y1={y} x2={bx} y2={by} stroke={React.useContext(InkCtx) ? "#1E1B18" : "#FBF7EE"} strokeWidth={2} />
      <circle cx={x} cy={y} r={8} fill="#FBF7EE" stroke="#1E1B18" strokeWidth={2.5} />
    </svg>
    <div style={{ position: "absolute", left: right ? undefined : bx, right: right ? 1920 - bx : undefined, top: by, transform: "translateY(-50%)", background: "rgba(250,247,241,0.97)", border: "1.5px solid rgba(30,27,24,0.9)", boxShadow: "0 10px 30px rgba(0,0,0,0.35)", padding: big ? "16px 26px 14px" : "12px 20px 11px", whiteSpace: "nowrap" }}>
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: big ? 32 : 25, letterSpacing: "0.18em", color: "#1E1B18" }}>{title}</div>
      {sub && <div style={{ fontFamily: mono, fontSize: big ? 20 : 17, letterSpacing: "0.12em", color: "#B4502F", marginTop: 5 }}>{sub}</div>}
    </div>
  </div>
);

// Road-map traffic colours (the familiar green / orange / red / dark red), t = 0 free-flowing ... 1 standstill
export const TRAFFIC = ["#3CCB7F", "#F5A340", "#E5483B", "#8E1F1F"];
export const trafficCol = (t: number) => {
  const x = Math.max(0, Math.min(0.9999, t)) * 3, i = Math.floor(x), f = x - i;
  const h = (c: string, o: number) => parseInt(c.slice(o, o + 2), 16), a = TRAFFIC[i], b = TRAFFIC[i + 1];
  return `rgb(${[1, 3, 5].map((o) => Math.round(h(a, o) + (h(b, o) - h(a, o)) * f)).join(",")})`;
};
// point-in-polygon for a projected outline (array of [x,y])
export const inside = (pts: [number, number][], x: number, y: number) => {
  let c = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [xi, yi] = pts[i], [xj, yj] = pts[j]; if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c; }
  return c;
};

// ---------------------------------------------------------------- roads for the flat maps
// The older paper/day maps are drawn in a 1000 px "box" (bengaluru/map.json). This puts the ring roads and the main
// roads on them as ink lines, so every Bengaluru map carries the same landmarks (user rule, 2026-12-11).
// Use inside an <svg>/<g> that is in box units. orr / nice / mains are 0..1 reveals (draw-on), so a history map can
// bring each road in when it was built (ORR 1996-2002, NICE from 2006).
export const lonLatToBox = (b: CityBase["box"], lon: number, lat: number): [number, number] => [(lon * b.kx - b.minx) * b.sc + b.ox, (-lat - b.miny) * b.sc + b.oy];
export const InkRoads: React.FC<{ o?: number; orr?: number; nice?: number; mains?: number; labels?: boolean; k?: number; col?: string; ring?: string; halo?: string; clipD?: string; id?: string; orrAt?: [number, number]; niceAt?: [number, number] }> = ({ o = 1, orr = 1, nice = 1, mains = 1, labels = true, k = 1, col = "rgba(30,27,24,0.5)", ring = "#B4502F", halo = "#EFE6D6", clipD, id = "inkroads", orrAt = [77.546, 13.036], niceAt = [77.487, 12.99] }) => {
  const cb = useCityBase();
  const g = useMemo(() => {
    if (!cb) return null;
    const p: Proj = (lon, lat) => lonLatToBox(cb.box, lon, lat);
    return { orr: dOf(cb.orr_loop, p) + "Z", nice: dOf(cb.nice_loop, p), rad: cb.radials.map((r) => dOf(r.pts, p)), lo: p(orrAt[0], orrAt[1]), ln: p(niceAt[0], niceAt[1]) };
  }, [cb, orrAt[0], orrAt[1], niceAt[0], niceAt[1]]);
  if (!cb || !g) return null;
  const dash = (t: number) => ({ pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - Math.max(0, Math.min(1, t)) });
  const lab = (x: number, y: number, t: string, a: number, c: string) => (
    <text x={x} y={y} textAnchor="middle" fontFamily={mono} fontSize={13 * k} letterSpacing={1.6 * k} fontWeight={500} fill={c} stroke={halo} strokeWidth={4 * k} paintOrder="stroke" opacity={a}>{t}</text>
  );
  return (
    <g opacity={o} fill="none" strokeLinecap="round" strokeLinejoin="round">
      {clipD && <clipPath id={id}><path d={clipD} /></clipPath>}
      <g clipPath={clipD ? `url(#${id})` : undefined}>
        {mains > 0 && g.rad.map((d, i) => <path key={i} d={d} stroke={col} strokeWidth={1.5 * k} {...dash(mains)} />)}
        {nice > 0 && <path d={g.nice} stroke={ring} strokeWidth={2.2 * k} opacity={0.75} {...dash(nice)} />}
        {orr > 0 && <path d={g.orr} stroke={halo} strokeWidth={5.5 * k} opacity={0.7} {...dash(orr)} />}
        {orr > 0 && <path d={g.orr} stroke={ring} strokeWidth={2.8 * k} {...dash(orr)} />}
      </g>
      {labels && lab(g.lo[0], g.lo[1] - 9 * k, "OUTER RING ROAD", Math.max(0, Math.min(1, orr * 3 - 2)), ring)}
      {labels && lab(g.ln[0], g.ln[1], "NICE ROAD", Math.max(0, Math.min(1, nice * 3 - 2)), ring)}
    </g>
  );
};
