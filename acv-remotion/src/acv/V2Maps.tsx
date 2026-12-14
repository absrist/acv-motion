// Review round 2 (2026-12-11): Bengaluru map shots rebuilt on the Google Maps aerial base (see GMap.tsx).
//  CH04-S05-ORR-v2        push in from the whole city to the 17 km ORR tech stretch; traffic colours crawl to a stop
//  CH04-S08-Metro-v2      Namma Metro draws in on its real track, 6.7 km (2011) to 103.6 km (2026)
//  CH06-S03-ManyHands-v2  one city, six bodies: each draws its own layer on the same map
// User rule: every Bengaluru map shows the Outer Ring Road, NICE Road and the main roads. No source lines on screen.
import React, { useMemo } from "react";
import { AbsoluteFill, Composition, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, mono, sans, serif } from "./theme";
import { Finish, clamp } from "./Ch1Maps";
import { fade } from "./Ch5";
import { AerialFinish, Callout, Cam, CityLimit, GStage, Proj, RingRoads, RoadLabels, RoadNet, along, camMix, dOf, inside, mkProj, ptsOf, trafficCol, useCityBase, useGMeta, worldSize, AreaNames } from "./GMap";

const io = Easing.inOut(Easing.cubic);
const CREAM = "rgba(250,247,241,0.97)";
const Plate: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", background: CREAM, border: "1.5px solid rgba(30,27,24,0.9)", boxShadow: "0 12px 30px rgba(60,45,20,0.22)", ...style }}>
    <div style={{ position: "absolute", inset: 0, opacity: 0.5, background: "repeating-linear-gradient(0deg, rgba(120,95,60,0.05) 0 1px, transparent 1px 3px)" }} />
    <div style={{ position: "relative" }}>{children}</div>
  </div>
);
// place name on the aerial: white text with a dark halo, anchored at a point (world space)
const Stop: React.FC<{ x: number; y: number; k: number; text: string; o: number; left?: boolean }> = ({ x, y, k, text, o, left }) => (
  <g opacity={o}>
    <circle cx={x} cy={y} r={4.5 * k} fill="#FBF7EE" stroke="#1E1B18" strokeWidth={1.6 * k} />
    <text x={x + (left ? -12 : 12) * k} y={y + 5 * k} textAnchor={left ? "end" : "start"} fontFamily={mono} fontSize={15 * k} letterSpacing={1.4 * k} fill="#1E1B18" stroke="#E3D9C5" strokeWidth={4.5 * k} paintOrder="stroke" strokeLinejoin="round" fontWeight={500}>{text}</text>
  </g>
);

// ============================================================ 4.5 the ORR stretch
export const ORR2_FRAMES = 840;
export const OrrStretch2: React.FC = () => {
  const frame = useCurrentFrame();
  const meta = useGMeta("blr_sat_wide"), dmeta = useGMeta("orr_sat_z14"), cb = useCityBase();
  const p = useMemo(() => (meta ? mkProj(meta) : null), [meta]);
  const geo = useMemo(() => {
    if (!cb || !p) return null;
    const st = ptsOf(cb.orr_stretch, p), al = along(st), N = 72;
    const segs = Array.from({ length: N }, (_, i) => { const a = al.at(i / N), b = al.at((i + 1) / N); return { a, b, n: random(`jam${i}`) }; });
    const offices = Array.from({ length: 150 }, (_, i) => {
      const u = random(`ou${i}`), q = al.at(u), side = random(`os${i}`) > 0.5 ? 1 : -1, off = (6 + random(`oo${i}`) * 34) * side, r = ((q.ang + 90) * Math.PI) / 180;
      return { x: q.x + Math.cos(r) * off, y: q.y + Math.sin(r) * off, u, s: 1.6 + random(`oz${i}`) * 2.6, rot: q.ang + (random(`or${i}`) - 0.5) * 20 };
    });
    return { st, al, segs, offices, d: dOf(cb.orr_stretch, p) };
  }, [cb, p]);
  if (!meta || !dmeta || !cb || !p || !geo) return <AbsoluteFill style={{ backgroundColor: "#2B2A26" }} />;
  const [W, H] = worldSize(meta);
  const zoom = interpolate(frame, [70, 250], [0, 1], { ...clamp, easing: io });
  const c0 = p(77.6, 12.965), c1 = p(77.672, 12.9625), s1 = 1.42;
  const cam: Cam = camMix({ cx: c0[0], cy: c0[1], s: 0.4 }, { cx: c1[0] - 300 / s1, cy: c1[1], s: s1 }, zoom);
  cam.s *= 1 + 0.035 * interpolate(frame, [250, 840], [0, 1], clamp);
  const scr = (x: number, y: number): [number, number] => [(x - cam.cx) * cam.s + 960, (y - cam.cy) * cam.s + 540];
  const ringDraw = interpolate(frame, [14, 70], [0, 1], { ...clamp, easing: io });
  const draw = interpolate(frame, [250, 370], [0, 1], { ...clamp, easing: io });
  const lit = interpolate(frame, [380, 560], [0, 1], clamp);
  const jam = interpolate(frame, [380, 660], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const numIn = interpolate(frame, [560, 586], [0, 1], clamp);
  // vehicles as moving dashes: they slow as the jam builds and stop
  let flow = 0; for (let f = 250; f < frame; f++) { const j = interpolate(f, [380, 660], [0, 1], clamp); flow += 0.9 * Math.pow(1 - j, 1.6) + 0.02; }
  const sb = geo.st[0], kr = geo.st[geo.st.length - 1], sbS = scr(sb[0], sb[1]), krS = scr(kr[0], kr[1]);
  return (
    <AbsoluteFill>
      <GStage name="blr_sat_wide" meta={meta} cam={cam} grade="day" inset={{ name: "orr_sat_z14", meta: dmeta, o: interpolate(zoom, [0.45, 0.85], [0, 1], clamp) }}>
        {(k) => (<>
          <CityLimit cb={cb} p={p} k={k} W={W} H={H} veil={0.42 * (1 - zoom * 0.75)} line={1 - zoom} />
          <RoadNet cb={cb} p={p} k={k} level={2} o={fade(frame, 4, 40) * (1 - zoom * 0.4)} w={0.8} />
          <RoadNet cb={cb} p={p} k={k} level={4} o={interpolate(zoom, [0.5, 1], [0, 0.7], clamp)} w={0.9} />
          <RingRoads cb={cb} p={p} k={k} draw={ringDraw} o={1 - zoom * 0.35} />
          <AreaNames p={p} k={k} o={fade(frame, 56, 84) * (1 - interpolate(zoom, [0.15, 0.5], [0, 1], clamp)) * 0.9} size={13} />
          <RoadLabels cb={cb} p={p} k={k} o={fade(frame, 48, 76) * (1 - interpolate(zoom, [0.15, 0.5], [0, 1], clamp))} />
          {/* tech parks lighting up along the road */}
          <g>{geo.offices.map((o, i) => {
            const on = Math.min(1, Math.max(0, lit * 1.35 - o.u * 0.9 - random(`ol${i}`) * 0.35) * 5);
            return on <= 0 ? null : (
              <g key={i} opacity={on} transform={`translate(${o.x},${o.y}) rotate(${o.rot})`}>
                <circle r={o.s * 3.2} fill="#E9A93C" opacity={0.22} />
                <rect x={-o.s} y={-o.s * 0.7} width={o.s * 2} height={o.s * 1.4} fill="#EDB44C" stroke="rgba(40,28,8,0.85)" strokeWidth={0.6 * k} />
              </g>
            );
          })}</g>
          {/* the stretch: dark bed, then traffic colour per piece, then the moving vehicles */}
          <path d={geo.d} fill="none" stroke="rgba(18,15,12,0.9)" strokeWidth={15 * k} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          {geo.segs.map((s, i) => {
            const shown = draw * geo.segs.length > i;
            const t = Math.max(0, Math.min(1, jam * 1.5 - s.n * 0.5 - (frame < 380 ? 1 : 0)));
            return shown ? <line key={i} x1={s.a.x} y1={s.a.y} x2={s.b.x} y2={s.b.y} stroke={trafficCol(t)} strokeWidth={9.5 * k} strokeLinecap="round" /> : null;
          })}
          <path d={geo.d} fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={2.2 * k} strokeDasharray={`${3.5 * k} ${7.5 * k}`} strokeDashoffset={-flow * k} opacity={draw >= 1 ? 0.9 : 0} transform={`translate(${-1.8 * k},0)`} />
          <path d={geo.d} fill="none" stroke="rgba(255,255,255,0.7)" strokeWidth={2.2 * k} strokeDasharray={`${3 * k} ${9 * k}`} strokeDashoffset={flow * 0.85 * k} opacity={draw >= 1 ? 0.9 : 0} transform={`translate(${1.8 * k},0)`} />
          {cb.orr_stops.slice(1, -1).map(([n, lon, lat], i) => { const [x, y] = p(lon, lat); return <Stop key={n} x={x} y={y} k={k} text={n} o={fade(frame, 330 + i * 10, 350 + i * 10)} left={i < 2} />; })}
        </>)}
      </GStage>
      <AerialFinish />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(237,229,212,0.9) 0%, rgba(237,229,212,0.5) 30%, rgba(237,229,212,0) 46%)", opacity: zoom }} />
      <Callout x={sbS[0]} y={sbS[1]} bx={sbS[0] + 150} by={sbS[1] + 40} title="SILK BOARD" sub="SOUTH END" o={fade(frame, 256, 276)} />
      <Callout x={krS[0]} y={krS[1]} bx={krS[0] + 130} by={krS[1] - 30} title="K.R. PURAM" sub="NORTH END" o={fade(frame, 356, 376)} />
      <Plate style={{ left: 96, top: 70, padding: "16px 26px 14px", opacity: fade(frame, 230, 254) }}>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 24, letterSpacing: "0.3em", color: "#1E1B18" }}>OUTER RING ROAD</div>
        <div style={{ fontFamily: mono, fontSize: 16, letterSpacing: "0.22em", color: "#6B6257", marginTop: 8 }}>THE TECH PARK STRETCH</div>
      </Plate>
      <Plate style={{ left: 96, top: 350, padding: "30px 40px 30px", width: 600, opacity: numIn, transform: `translateY(${(1 - numIn) * 14}px)` }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: "#B4502F" }}>17 KM OF ROAD</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 160, lineHeight: 1, color: "#1E1B18", whiteSpace: "nowrap" }}>6–8</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 76, color: "#1E1B18" }}>lakh</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 36, color: "#1E1B18", marginTop: 10 }}>people work along it</div>
        <div style={{ fontFamily: mono, fontSize: 22, color: "#6B6257", marginTop: 8 }}>about 0.6 to 0.8 million</div>
      </Plate>
      {/* the road-map traffic key */}
      <div style={{ position: "absolute", left: 96, top: 962, display: "flex", alignItems: "center", gap: 14, opacity: fade(frame, 384, 410), background: "rgba(20,18,15,0.78)", padding: "10px 18px", border: "1px solid rgba(255,255,255,0.3)" }}>
        <div style={{ fontFamily: mono, fontSize: 15, letterSpacing: "0.2em", color: "#F5F1E8" }}>FAST</div>
        {[0, 0.34, 0.67, 1].map((t) => <div key={t} style={{ width: 46, height: 9, background: trafficCol(t) }} />)}
        <div style={{ fontFamily: mono, fontSize: 15, letterSpacing: "0.2em", color: "#F5F1E8" }}>SLOW</div>
      </div>
      <Finish grain={0.06} />
    </AbsoluteFill>
  );
};

// ============================================================ 4.8 the metro
export const METRO2_FRAMES = 840;
const MILE: [number, number, number][] = [[60, 2011, 0], [130, 2011, 6.7], [330, 2017, 42.3], [560, 2025, 96.1], [660, 2026, 103.6]]; // frame, year, km open
const MWIN: [number, number][] = [[60, 130], [150, 330], [340, 400], [410, 480], [490, 560], [580, 660]];
const MCOL: Record<string, string> = { PURPLE: "#B07BD6", GREEN: "#5FC272", YELLOW: "#F4C534", PINK: "#F2709E" };
export const Metro2: React.FC = () => {
  const frame = useCurrentFrame();
  const meta = useGMeta("blr_sat_wide"), cb = useCityBase();
  const p = useMemo(() => (meta ? mkProj(meta) : null), [meta]);
  const lines = useMemo(() => (cb && p ? cb.metro.map((m) => { const pts = ptsOf(m.pts, p); return { ...m, d: dOf(m.pts, p), al: along(pts) }; }) : []), [cb, p]);
  if (!meta || !cb || !p) return <AbsoluteFill style={{ backgroundColor: "#2B2A26" }} />;
  const [W, H] = worldSize(meta);
  const c = p(77.6, 12.945), s = 0.535 * (1 + 0.04 * interpolate(frame, [0, 840], [0, 1], clamp));
  const cam: Cam = { cx: c[0] + 335 / s, cy: c[1], s };
  const scr = (x: number, y: number): [number, number] => [(x - cam.cx) * cam.s + 960, (y - cam.cy) * cam.s + 540];
  const fs = MILE.map((m) => m[0]);
  const year = Math.round(interpolate(frame, fs, MILE.map((m) => m[1]), clamp));
  const km = interpolate(frame, fs, MILE.map((m) => m[2]), clamp);
  const mjW = p(cb.majestic[0], cb.majestic[1]), mj = scr(mjW[0], mjW[1]);
  const end = interpolate(frame, [700, 726], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <GStage name="blr_sat_wide" meta={meta} cam={cam} grade="day" dim={0.12}>
        {(k) => (<>
          <CityLimit cb={cb} p={p} k={k} W={W} H={H} veil={0.46} />
          <RoadNet cb={cb} p={p} k={k} level={2} o={fade(frame, 6, 46) * 0.5} w={0.75} />
          <RingRoads cb={cb} p={p} k={k} o={fade(frame, 6, 46) * 0.9} orrCol="#EFE7D2" niceCol="#D8D0BA" w={0.7} />
          <defs><filter id="mglow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={5 * k} /></filter></defs>
          {lines.map((m, i) => {
            const t = interpolate(frame, MWIN[m.t], [0, 1], { ...clamp, easing: io });
            if (t <= 0) return null;
            const col = MCOL[m.name] || m.col, head = m.al.at(t), dash = { pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - t };
            return (
              <g key={i} fill="none" strokeLinecap="round" strokeLinejoin="round">
                <path d={m.d} stroke={col} strokeWidth={16 * k} opacity={0.55} filter="url(#mglow)" {...dash} />
                <path d={m.d} stroke="rgba(18,15,12,0.9)" strokeWidth={10.5 * k} {...dash} />
                <path d={m.d} stroke={col} strokeWidth={6.5 * k} {...dash} />
                {t < 1 && <circle cx={head.x} cy={head.y} r={7 * k} fill="#FFFFFF" stroke="rgba(18,15,12,0.9)" strokeWidth={2 * k} />}
              </g>
            );
          })}
          <AreaNames p={p} k={k} o={fade(frame, 36, 66) * 0.85} size={13} skip={["MAJESTIC"]} />
          <RoadLabels cb={cb} p={p} k={k} o={fade(frame, 30, 60) * 0.95} size={14} />
          <circle cx={mjW[0]} cy={mjW[1]} r={9 * k} fill="#FBF7EE" stroke="#1E1B18" strokeWidth={2.5 * k} opacity={fade(frame, 150, 170)} />
        </>)}
      </GStage>
      <AerialFinish />
      <Callout x={mj[0]} y={mj[1]} bx={mj[0] + 70} by={mj[1] - 130} title="MAJESTIC" sub="WHERE THE LINES CROSS" o={fade(frame, 160, 184)} />
      <Plate style={{ left: 1218, top: 150, width: 610, padding: "34px 42px 36px", opacity: fade(frame, 40, 64) }}>
        <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.26em", color: "#B4502F" }}>NAMMA METRO · {year}</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 4 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 176, lineHeight: 1.05, color: "#1E1B18", fontVariantNumeric: "tabular-nums" }}>{km.toFixed(1)}</div>
          <div style={{ fontFamily: sans, fontSize: 44, color: "#1E1B18" }}>km</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 34, color: "#1E1B18", marginTop: 6 }}>of line open</div>
        <div style={{ marginTop: 30, display: "flex", flexDirection: "column", gap: 10 }}>
          {([["PURPLE", 0], ["GREEN", 1], ["YELLOW", 4], ["PINK", 5]] as [string, number][]).map(([n, t]) => (
            <div key={n} style={{ display: "flex", alignItems: "center", gap: 14, opacity: fade(frame, MWIN[t][0], MWIN[t][0] + 20) }}>
              <div style={{ width: 54, height: 9, borderRadius: 5, background: MCOL[n], border: "1.5px solid #1E1B18" }} />
              <div style={{ fontFamily: mono, fontSize: 19, letterSpacing: "0.18em", color: "#1E1B18" }}>{n} LINE</div>
            </div>
          ))}
        </div>
        <div style={{ marginTop: 30, fontFamily: sans, fontSize: 31, color: "#B4502F", opacity: end, lineHeight: 1.3 }}>The first train ran in October 2011, on 6.7 km of line.</div>
      </Plate>
      <Finish grain={0.06} />
    </AbsoluteFill>
  );
};

// ============================================================ 6.3 one city, many hands
export const HANDS2_FRAMES = 720;
const BG = "#F6F4EE";
const HANDS: [string, string, number, number, string][] = [
  ["DEVELOPMENT AUTHORITY", "plans the land", 300, 250, "#E8D9A6"], ["CITY CORPORATIONS", "roads, drains, waste", 300, 520, "#FFFFFF"], ["WATER BOARD", "water and sewage", 300, 790, "#58C4F2"],
  ["METRO COMPANY", "metro lines", 1620, 250, "#B07BD6"], ["BUS CORPORATION", "city buses", 1620, 520, "#FF7A45"], ["POWER COMPANY", "electricity", 1620, 790, "#FFD95A"],
];
// small ink icons, one per body, 44 px box
const ICONS: React.ReactNode[] = [
  <g key="da"><rect x={6} y={8} width={32} height={28} /><path d="M6 20H38M18 8V36M28 20V36" /></g>,
  <g key="cc"><path d="M14 40L19 4M30 40L25 4" /><path d="M22 8V14M22 20V26M22 32V38" /></g>,
  <g key="wb"><path d="M22 5C22 5 9 20 9 28A13 13 0 0 0 35 28C35 20 22 5 22 5Z" /><path d="M15 29A7 7 0 0 0 22 35" /></g>,
  <g key="mc"><rect x={10} y={5} width={24} height={28} rx={6} /><path d="M10 21H34M15 39L18 33M29 39L26 33" /><circle cx={16} cy={27} r={1.6} /><circle cx={28} cy={27} r={1.6} /></g>,
  <g key="bc"><rect x={5} y={10} width={34} height={22} rx={4} /><path d="M5 22H39M14 10V22M24 10V22M33 10V22" /><circle cx={13} cy={34} r={3} /><circle cx={31} cy={34} r={3} /></g>,
  <g key="pc"><path d="M25 4L11 25H21L18 40L33 18H23Z" /></g>,
];
export const ManyHands2: React.FC = () => {
  const frame = useCurrentFrame();
  const meta = useGMeta("blr_sat_wide"), cb = useCityBase();
  const p = useMemo(() => (meta ? mkProj(meta) : null), [meta]) as Proj | null;
  const geo = useMemo(() => {
    if (!cb || !p) return null;
    const out = ptsOf(cb.outline, p), c = p(77.595, 12.978);
    const pick = (n: number, key: string, rmin: number, rmax: number) => {
      const res: { x: number; y: number; r: number }[] = [];
      for (let i = 0; res.length < n && i < n * 40; i++) {
        const a = random(`${key}a${i}`) * Math.PI * 2, r = rmin + random(`${key}r${i}`) * (rmax - rmin), x = c[0] + Math.cos(a) * r, y = c[1] + Math.sin(a) * r * 0.9;
        if (inside(out, x, y)) res.push({ x, y, r });
      }
      return res;
    };
    const routes = [...cb.radials.map((r) => along(ptsOf(r.pts, p))), along(ptsOf(cb.orr_loop, p)), along(ptsOf(cb.orr_loop, p))];
    const mains: [number, number][][] = [
      [[77.455, 12.862], [77.5, 12.905], [77.54, 12.94], [77.575, 12.975], [77.6, 13.03], [77.62, 13.08]],
      [[77.54, 12.94], [77.6, 12.93], [77.66, 12.925], [77.72, 12.96]],
      [[77.575, 12.975], [77.63, 12.99], [77.7, 13.01], [77.75, 12.99]],
      [[77.5, 12.905], [77.56, 12.88], [77.61, 12.86]],
      [[77.575, 12.975], [77.53, 13.01], [77.5, 13.05]],
    ];
    return { out, c, d: dOf(cb.outline, p) + "Z", parcels: pick(54, "pa", 560, 1150), lights: pick(190, "li", 0, 1000), routes, mains: mains.map((m) => dOf(m.flat(), p)), metro: cb.metro.map((m) => ({ d: dOf(m.pts, p), col: MCOL[m.name] || m.col })) };
  }, [cb, p]);
  if (!meta || !cb || !p || !geo) return <AbsoluteFill style={{ backgroundColor: BG }} />;
  const [W, H] = worldSize(meta);
  const s = 0.385 * (1 + 0.045 * interpolate(frame, [0, 720], [0, 1], clamp)), k = 1 / s;
  const tx = 960 - geo.c[0] * s, ty = 540 - geo.c[1] * s;
  const T = (i: number) => 90 + i * 60;
  const on = (i: number, len = 70) => interpolate(frame, [T(i), T(i) + len], [0, 1], { ...clamp, easing: io });
  const mapIn = fade(frame, 10, 50);
  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <AbsoluteFill style={{ opacity: 0.5, background: "repeating-linear-gradient(180deg, transparent 0 53px, rgba(63,110,140,0.16) 53px 54px)" }} />
      <div style={{ position: "absolute", left: 120, top: 0, bottom: 0, width: 1.5, background: "rgba(155,59,36,0.28)" }} />
      <div style={{ position: "absolute", left: 170, top: 96, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: fade(frame, 6, 30) }}>ONE CITY, MANY HANDS</div>
      {/* shadow of the map piece on the paper */}
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: mapIn * 0.5, filter: "blur(14px)" }}>
        <path d={geo.d} fill="rgba(40,30,15,0.9)" transform={`translate(${tx + 6},${ty + 16}) scale(${s})`} />
      </svg>
      {/* the city, cut out of the Google aerial along its limit */}
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${s})`, opacity: mapIn, clipPath: `path('${geo.d}')` }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, background: "#E3D9C5" }} />
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0 }}>
          <RoadNet cb={cb} p={p} k={k} level={2} o={0.7} w={0.9} />
          <RingRoads cb={cb} p={p} k={k} o={0.95} w={0.75} draw={interpolate(frame, [30, 84], [0, 1], { ...clamp, easing: io })} />
          {/* 1 development authority: layouts ruled out on the open land */}
          <g>{geo.parcels.map((q, i) => {
            const a = Math.min(1, Math.max(0, on(0, 90) * 1.6 - i / geo.parcels.length)), w = 46 + random(`pw${i}`) * 60, h = 34 + random(`ph${i}`) * 44;
            return a <= 0 ? null : (
              <g key={i} transform={`translate(${q.x},${q.y}) rotate(${(random(`pr${i}`) - 0.5) * 50})`} opacity={Math.min(1, a * 3)}>
                <rect x={-w / 2} y={-h / 2} width={w} height={h} fill="rgba(169,143,78,0.14)" stroke="#9A7F3E" strokeWidth={1.6 * k} strokeDasharray={`${5 * k} ${3 * k}`} />
                {[1, 2, 3].map((j) => <line key={j} x1={-w / 2 + (w * j) / 4} y1={-h / 2} x2={-w / 2 + (w * j) / 4} y2={h / 2} stroke="#9A7F3E" strokeWidth={0.8 * k} opacity={0.7} />)}
                <line x1={-w / 2} y1={0} x2={w / 2} y2={0} stroke="#9A7F3E" strokeWidth={0.8 * k} opacity={0.7} />
              </g>
            );
          })}</g>
          {/* 2 city corporations: the street net */}
          <RoadNet cb={cb} p={p} k={k} level={4} o={on(1) * 0.95} w={0.8} />
          {/* 3 water board: trunk mains coming up from the south-west */}
          <g fill="none" strokeLinecap="round" strokeLinejoin="round">{geo.mains.map((d, i) => {
            const t = interpolate(frame, [T(2) + i * 10, T(2) + 60 + i * 10], [0, 1], { ...clamp, easing: io });
            return t <= 0 ? null : (<g key={i}>
              <path d={d} stroke="#0E2A3A" strokeWidth={10 * k} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} />
              <path d={d} stroke="#58C4F2" strokeWidth={5.5 * k} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} />
              <path d={d} stroke="#E6F7FF" strokeWidth={1.6 * k} strokeDasharray={`${6 * k} ${14 * k}`} strokeDashoffset={-frame * 0.9 * k} opacity={t >= 1 ? 0.9 : 0} />
            </g>);
          })}</g>
          {/* 4 metro company */}
          <g fill="none" strokeLinecap="round" strokeLinejoin="round">{geo.metro.map((m, i) => { const t = on(3, 80); return t <= 0 ? null : (<g key={i}>
            <path d={m.d} stroke="rgba(18,15,12,0.9)" strokeWidth={11 * k} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} />
            <path d={m.d} stroke={m.col} strokeWidth={6.5 * k} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} />
          </g>); })}</g>
          {/* 5 bus corporation: buses running the main roads and the ring */}
          <g opacity={on(4, 30)}>{Array.from({ length: 64 }, (_, i) => {
            const r = geo.routes[i % geo.routes.length], sp = 0.0009 + random(`bs${i}`) * 0.0012, u0 = random(`bu${i}`), ph = (u0 + frame * sp * (2400 / Math.max(600, r.L))) % 2, u = ph > 1 ? 2 - ph : ph, q = r.at(u);
            return <g key={i} transform={`translate(${q.x},${q.y}) rotate(${q.ang})`}><rect x={-7 * k} y={-3.2 * k} width={14 * k} height={6.4 * k} rx={1.6 * k} fill="#FF7A45" stroke="#2A1206" strokeWidth={1.2 * k} /></g>;
          })}</g>
          {/* 6 power company: lights coming on across the grid */}
          <g>{geo.lights.map((q, i) => {
            const a = Math.min(1, Math.max(0, on(5, 110) * 1.5 - q.r / 2200 - random(`lo${i}`) * 0.3) * 6), tw = 0.75 + 0.25 * Math.sin(frame * 0.21 + i * 1.7);
            return a <= 0 ? null : <g key={i} opacity={a * tw}><circle cx={q.x} cy={q.y} r={11 * k} fill="#FFD95A" opacity={0.22} /><circle cx={q.x} cy={q.y} r={2.6 * k} fill="#FFF4C2" /></g>;
          })}</g>
        </svg>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: mapIn }}>
        <path d={geo.d} fill="none" stroke={C.ink} strokeWidth={3 / s} strokeLinejoin="round" transform={`translate(${tx},${ty}) scale(${s})`} />
        {HANDS.map(([n, , x, y, col], i) => {
          const kk = interpolate(frame, [T(i), T(i) + 40], [0, 1], { ...clamp, easing: io });
          const x1 = x < 960 ? x + 190 : x - 190, x2 = x < 960 ? 720 : 1200, y2 = 540 + (y - 540) * 0.5;
          return (<g key={n} opacity={kk > 0 ? 1 : 0}>
            <line x1={x1} y1={y} x2={x1 + (x2 - x1) * kk} y2={y + (y2 - y) * kk} stroke={C.ink} strokeWidth={2} />
            <circle cx={x1 + (x2 - x1) * kk} cy={y + (y2 - y) * kk} r={8} fill={col} stroke={C.ink} strokeWidth={2.5} />
          </g>);
        })}
      </svg>
      {HANDS.map(([n, job, x, y, col], i) => {
        const t = T(i), a = fade(frame, t - 10, t + 12), pulse = interpolate(frame, [t, t + 14, t + 50], [0, 1, 0], clamp);
        return (
          <div key={n} style={{ position: "absolute", left: x - 190, top: y - 60, width: 380, height: 120, boxSizing: "border-box", border: `2px solid ${C.ink}`, background: "#FCFBF7", opacity: a, transform: `translateY(${(1 - a) * 10}px) scale(${1 + pulse * 0.025})`, boxShadow: `0 ${8 + pulse * 8}px ${22 + pulse * 14}px rgba(40,30,15,${0.16 + pulse * 0.12})`, display: "flex", alignItems: "center", overflow: "hidden" }}>
            <div style={{ position: "absolute", inset: 0, opacity: 0.6, background: "repeating-linear-gradient(0deg, rgba(120,95,60,0.05) 0 1px, transparent 1px 3px)" }} />
            <div style={{ width: 12, alignSelf: "stretch", background: col, borderRight: `2px solid ${C.ink}` }} />
            <svg width={44} height={44} viewBox="0 0 44 44" style={{ marginLeft: 16, flexShrink: 0 }} fill="none" stroke={C.ink} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round">{ICONS[i]}</svg>
            <div style={{ marginLeft: 14, position: "relative" }}>
              <div style={{ fontFamily: mono, fontSize: 18.5, letterSpacing: "0.12em", color: C.ink, whiteSpace: "nowrap" }}>{n}</div>
              <div style={{ fontFamily: sans, fontSize: 26, color: C.rust, marginTop: 7 }}>{job}</div>
            </div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 968, textAlign: "center", fontFamily: sans, fontSize: 34, color: C.ink, opacity: fade(frame, 520, 546) }}>Six bodies. <span style={{ color: C.rust }}>Each with its own budget, its own map and its own plan.</span></div>
      <Finish grain={0.05} />
    </AbsoluteFill>
  );
};

// registration test: whole city with every base layer
export const GMapTest: React.FC = () => {
  const meta = useGMeta("blr_sat_wide"), cb = useCityBase();
  const p = useMemo(() => (meta ? mkProj(meta) : null), [meta]);
  if (!meta || !cb || !p) return null;
  const [W, H] = worldSize(meta);
  return (
    <AbsoluteFill>
      <GStage name="blr_sat_wide" meta={meta} cam={{ cx: W / 2, cy: H / 2, s: 0.42 }} grade="day">
        {(k) => (<><CityLimit cb={cb} p={p} k={k} W={W} H={H} /><RoadNet cb={cb} p={p} k={k} level={2} /><RingRoads cb={cb} p={p} k={k} /><RoadLabels cb={cb} p={p} k={k} /></>)}
      </GStage>
      <AerialFinish />
    </AbsoluteFill>
  );
};

export const RegMaps: React.FC = () => (
  <>
    <Composition id="GMAP-Test" component={GMapTest} durationInFrames={24} fps={24} width={1920} height={1080} />
    <Composition id="CH04-S05-ORR-v2" component={OrrStretch2} durationInFrames={ORR2_FRAMES} fps={24} width={1920} height={1080} />
    <Composition id="CH04-S08-Metro-v2" component={Metro2} durationInFrames={METRO2_FRAMES} fps={24} width={1920} height={1080} />
    <Composition id="CH06-S03-ManyHands-v2" component={ManyHands2} durationInFrames={HANDS2_FRAMES} fps={24} width={1920} height={1080} />
  </>
);
