// Review round 2 (2026-12-11). See V2_BRIEF.md.
//  CH07-S02-Kaveri3      the Kaveri route, version 3: Google aerial base, real river, state and district lines, the real pipe, the 450 m climb
//  CH07-S05a-DroughtMap  Karnataka, 2023: 236 taluk pins dry out in three waves (195, 216, 223)
// Data: public/v2water/*.json from ACV-CLAUDE-Tools\scripts\prep_v2water.py (OpenStreetMap). No source lines on screen.
import React, { useMemo } from "react";
import { AbsoluteFill, Composition, Easing, Img, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { mono, sans, serif } from "./theme";
import { clamp, useJson } from "./Ch1Maps";
import { fade } from "./Ch5";
import { AerialFinish, Callout, Cam, GStage, Proj, RingRoads, camMix, dOf, dOfMany, mkProj, ptsOf, useCityBase, useGMeta, worldSize } from "./GMap";

const io = Easing.inOut(Easing.cubic), ios = Easing.inOut(Easing.sin);
const ALARM = "#C4281C";
const CREAM = "#FBF7EE", INK = "#1E1B18", RUST = "#B4502F";
const WATER = "#4FB2F2", WATER_HI = "#D6EEFF", WATER_DEEP = "#1F6FA8";
const HALO = "rgba(18,16,12,0.78)";

// ------------------------------------------------------------ shared bits
// film grain for aerial shots (overlay, so it adds texture without darkening)
const Grain: React.FC<{ o?: number }> = ({ o = 0.1 }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`vw${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: o, mixBlendMode: "overlay" }}>
      <svg width="100%" height="100%">
        <filter id={`vwg${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="matrix" values="0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0 0 0 0 1" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#vwg${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

// soft cloud shadows drifting over the aerial, locked to the map (same camera transform as GStage)
const CloudShadows: React.FC<{ cam: Cam; W: number; H: number; o?: number; speed?: number; tile?: number }> = ({ cam, W, H, o = 0.34, speed = 0.55, tile = 1.5 }) => {
  const frame = useCurrentFrame();
  const tx = 960 - cam.cx * cam.s, ty = 540 - cam.cy * cam.s;
  const TW = W * tile, TH = TW * 0.625;
  const dx = (frame * speed) % TW, dy = (frame * speed * 0.24) % TH;
  const src = staticFile("v2water/cloud.png");
  return (
    <AbsoluteFill style={{ overflow: "hidden", mixBlendMode: "multiply", opacity: o }}>
      <Img src={src} style={{ position: "absolute", width: 2, height: 2, opacity: 0 }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${cam.s})`, backgroundImage: `url(${src})`, backgroundSize: `${TW}px ${TH}px`, backgroundPosition: `${dx}px ${dy}px`, backgroundRepeat: "repeat" }} />
    </AbsoluteFill>
  );
};

// paper for the cards and panels that sit on the aerial: cream, fibres, soft mottling
const PaperTex: React.FC<{ id: string; w: number; h: number }> = ({ id, w, h }) => (
  <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
    <defs>
      <filter id={`${id}f`} x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.012 0.55" numOctaves="2" seed="11" />
        <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.33  0 0 0 0 0.2  1.5 0 0 0 -0.62" />
      </filter>
      <filter id={`${id}m`} x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.006" numOctaves="3" seed="5" />
        <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.38  0 0 0 0 0.2  0 1.4 0 0 -0.55" />
      </filter>
      <filter id={`${id}g`} x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="23" />
        <feColorMatrix type="matrix" values="0 0 0 0 0.2  0 0 0 0 0.16  0 0 0 0 0.1  0 0 1.3 0 -0.5" />
      </filter>
    </defs>
    <rect width={w} height={h} filter={`url(#${id}m)`} opacity={0.5} />
    <rect width={w} height={h} filter={`url(#${id}f)`} opacity={0.55} />
    <rect width={w} height={h} filter={`url(#${id}g)`} opacity={0.5} />
  </svg>
);

const cumOf = (pts: [number, number][]) => { const c = [0]; for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return c; };
// the first share t of a polyline as a path, plus its head point
const cut = (pts: [number, number][], cum: number[], t: number) => {
  const L = cum[cum.length - 1] * Math.max(0, Math.min(1, t));
  let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`, head = pts[0];
  for (let i = 1; i < pts.length; i++) {
    if (cum[i] <= L) { d += `L${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)}`; head = pts[i]; }
    else { const f = (L - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]); head = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f]; d += `L${head[0].toFixed(1)} ${head[1].toFixed(1)}`; break; }
  }
  return { d, head };
};
// keep a camera inside the picture
const inside = (c: Cam, W: number, H: number, minS = 0.5): Cam => {
  const s = Math.max(c.s, minS, 1920 / W, 1080 / H), hw = 960 / s, hh = 540 / s;
  return { s, cx: Math.min(W - hw, Math.max(hw, c.cx)), cy: Math.min(H - hh, Math.max(hh, c.cy)) };
};
// a name written on the map itself (world space, constant size on screen)
const MapName: React.FC<{ x: number; y: number; k: number; text: string; size?: number; rot?: number; o?: number; col?: string; sp?: number; weight?: number; font?: string }> = ({ x, y, k, text, size = 22, rot = 0, o = 1, col = CREAM, sp = 0.32, weight = 500, font = sans }) => (
  <text x={x} y={y} transform={`rotate(${rot} ${x} ${y})`} textAnchor="middle" fontFamily={font} fontWeight={weight} fontSize={size * k} letterSpacing={size * sp * k} fill={col} opacity={o} stroke={HALO} strokeWidth={size * 0.2 * k} strokeLinejoin="round" paintOrder="stroke">{text}</text>
);

// ============================================================ 7.2 the Kaveri route, version 3
type KData = {
  river: { a: number; b: number; pts: number[] }[]; trib: number[][]; states: number[][]; districts: number[][]; krs: number[][]; dam: number[]; city: number[];
  intake: [number, number]; intake_t: number; pipe: number[]; stops: { n: string; sub: string; lon: number; lat: number; t: number }[]; pipe_km: number;
};
export const KAVERI3_FRAMES = 900;
const KBASE = "kaveri_sat_z11";
// names on the map: [text, lon, lat, rotation]
const STATE_NAMES: [string, number, number, number][] = [["KARNATAKA", 77.02, 12.9, 0], ["TAMIL NADU", 77.93, 12.42, 0], ["KERALA", 75.95, 11.86, 0]];
const DIST_NAMES: [string, number, number][] = [["MANDYA", 76.86, 12.66], ["MYSURU", 76.5, 12.14], ["BENGALURU SOUTH", 77.3, 12.62], ["BENGALURU URBAN", 77.69, 12.755], ["CHAMARAJANAGAR", 77.08, 12.02]];
// small pairs of names straddling a state line, like an atlas: [lon, lat, rotation, name on the near side, name on the far side]
const BORDER_TAGS: [number, number, number, string, string][] = [[77.607, 12.565, -90, "KARNATAKA", "TAMIL NADU"], [75.975, 11.945, 4, "KARNATAKA", "KERALA"], [77.66, 12.19, -4, "TAMIL NADU", "KARNATAKA"]];

// a little pump house: plinth, cream walls, tiled roof, door, a blue outlet pipe with a turning valve wheel
const PumpHouse: React.FC<{ x: number; y: number; k: number; o: number; frame: number; n: number }> = ({ x, y, k, o, frame, n }) => (
  <g transform={`translate(${x},${y}) scale(${k * (0.86 + 0.14 * o)})`} opacity={o}>
    <ellipse cx={2} cy={13} rx={26} ry={6} fill="rgba(0,0,0,0.45)" />
    <rect x={-19} y={7} width={38} height={5} fill="#5A5148" stroke={INK} strokeWidth={1.2} />
    <rect x={-15} y={-7} width={30} height={15} fill="#F6F0E2" stroke={INK} strokeWidth={1.6} />
    <path d="M-15,-7 h30 v4 h-30 Z" fill="rgba(60,45,25,0.18)" />
    <path d="M-19,-7 L0,-20 L19,-7 Z" fill={RUST} stroke={INK} strokeWidth={1.6} strokeLinejoin="round" />
    <path d="M-12,-9.5 L0,-17.5 M-6,-8 L5,-15.5 M2,-8 L11,-12.5" stroke="rgba(30,27,24,0.45)" strokeWidth={0.9} />
    <rect x={-3} y={-1} width={6} height={9} fill={INK} />
    <rect x={-11.5} y={-3} width={5} height={5} fill={WATER} stroke={INK} strokeWidth={1} />
    <rect x={6.5} y={-3} width={5} height={5} fill={WATER} stroke={INK} strokeWidth={1} />
    <path d="M15,4 h9 v-12" fill="none" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    <path d="M15,4 h9 v-12" fill="none" stroke="#3F8FC6" strokeWidth={3.4} strokeLinejoin="round" />
    <rect x={20} y={-11} width={8} height={3} fill={INK} />
    <g transform={`translate(24,-1) rotate(${frame * 5 + n * 40})`}>
      <circle r={4.6} fill="#F6F0E2" stroke={INK} strokeWidth={1.3} />
      <path d="M-4.6,0 H4.6 M0,-4.6 V4.6" stroke={INK} strokeWidth={1.1} />
    </g>
    <g transform="translate(-22,-16)">
      <circle r={8} fill={INK} stroke={CREAM} strokeWidth={1.4} />
      <text y={4.2} textAnchor="middle" fontFamily={mono} fontWeight={500} fontSize={12} fill={CREAM}>{n}</text>
    </g>
  </g>
);

// small dark name plate with two tones, world space
const Plate: React.FC<{ x: number; y: number; k: number; a: string; b?: string; o?: number; left?: boolean }> = ({ x, y, k, a, b, o = 1, left }) => {
  const size = 14, wa = a.length * size * 0.72 + 16, wb = b ? b.length * size * 0.72 + 14 : 0, h = size + 12, w = wa + wb;
  return (
    <g opacity={o} transform={`translate(${x},${y}) scale(${k}) translate(${left ? -w : 0},${-h / 2})`}>
      <rect x={0} y={0} width={w} height={h} rx={2.5} fill="rgba(24,22,19,0.86)" stroke="rgba(255,255,255,0.4)" strokeWidth={1} />
      {b && <rect x={wa} y={0} width={wb} height={h} rx={2.5} fill={CREAM} />}
      <text x={wa / 2} y={h / 2 + size * 0.35} textAnchor="middle" fontFamily={mono} fontWeight={500} fontSize={size} letterSpacing={1.4} fill={CREAM}>{a}</text>
      {b && <text x={wa + wb / 2} y={h / 2 + size * 0.35} textAnchor="middle" fontFamily={mono} fontWeight={500} fontSize={size} letterSpacing={1.2} fill={RUST}>{b}</text>}
    </g>
  );
};

export const Kaveri3: React.FC = () => {
  const frame = useCurrentFrame();
  const meta = useGMeta(KBASE), cb = useCityBase(), data = useJson<KData>("v2water/kaveri.json");
  const p: Proj | null = useMemo(() => (meta ? mkProj(meta) : null), [meta]);
  const G = useMemo(() => {
    if (!data || !p) return null;
    const pipePts = ptsOf(data.pipe, p);
    const dam = ptsOf(data.dam, p), d0 = dam[0], d1 = dam[dam.length - 1];
    return {
      river: data.river.map((r) => ({ a: r.a, b: r.b, d: dOf(r.pts, p) })),
      trib: dOfMany(data.trib, p), states: dOfMany(data.states, p), districts: dOfMany(data.districts, p),
      krs: data.krs.map((r) => dOf(r, p) + "Z").join(""), city: dOf(data.city, p) + "Z",
      pipePts, pipeCum: cumOf(pipePts), intake: p(data.intake[0], data.intake[1]),
      damMid: [(d0[0] + d1[0]) / 2, (d0[1] + d1[1]) / 2] as [number, number], damAng: (Math.atan2(d1[1] - d0[1], d1[0] - d0[0]) * 180) / Math.PI,
      // +1 if the lake lies on the wall's local -y side (so buttresses and spill go on +y), else -1
      damSide: (() => { const a = Math.atan2(d1[1] - d0[1], d1[0] - d0[0]), c = p(76.5, 12.44); return -Math.sin(a) * (c[0] - (d0[0] + d1[0]) / 2) + Math.cos(a) * (c[1] - (d0[1] + d1[1]) / 2) > 0 ? -1 : 1; })(),
      damTop: d0[1] < d1[1] ? d0 : d1,
      stops: data.stops.map((s) => ({ ...s, xy: p(s.lon, s.lat) })), blr: p(77.585, 12.965),
    };
  }, [data, p]);
  if (!meta || !cb || !data || !p || !G) return <AbsoluteFill style={{ backgroundColor: "#2B2A26" }} />;
  const [W, H] = worldSize(meta);

  // --- timing (same beats as v2: header 20, river label 160, KRS 176, intake 250, pipe 300-520, Bengaluru 510, panel 560, climb 590-760, 450 m at 740)
  const riverDraw = interpolate(frame, [18, 168], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const pipe = interpolate(frame, [300, 520], [0, 1], { ...clamp, easing: io });
  const prof = fade(frame, 560, 590);
  const climb = interpolate(frame, [590, 760], [0, 1], { ...clamp, easing: io });
  const krsIn = interpolate(frame, [172, 232], [0, 1], { ...clamp, easing: io });

  // --- camera: wide on the region, push to the river and the dam, follow the pipe to the city, settle above the climb panel
  const A: Cam = { cx: W / 2, cy: H / 2 + 60, s: 0.5 }, B: Cam = { cx: 1750, cy: 1440, s: 0.84 }, Cc: Cam = { cx: 2090, cy: 1065, s: 0.66 }, Dd: Cam = { cx: 2010, cy: 1172, s: 0.588 };
  const t1 = interpolate(frame, [0, 215], [0, 1], { ...clamp, easing: ios });
  const t2 = interpolate(frame, [270, 545], [0, 1], { ...clamp, easing: ios });
  const t3 = interpolate(frame, [540, 650], [0, 1], { ...clamp, easing: ios });
  let cam = camMix(camMix(camMix(A, B, t1), Cc, t2), Dd, t3);
  cam = inside({ ...cam, cx: cam.cx + Math.sin(frame / 170) * 14 + interpolate(frame, [650, 900], [0, 26], clamp), cy: cam.cy + Math.cos(frame / 210) * 8 }, W, H);
  const S = (x: number, y: number): [number, number] => [960 + (x - cam.cx) * cam.s, 540 + (y - cam.cy) * cam.s];

  const pc = cut(G.pipePts, G.pipeCum, pipe);
  const krsC = p(76.5, 12.44), krsS = S(G.damTop[0], G.damTop[1]), inS = S(G.intake[0], G.intake[1]), blrS = S(G.blr[0], G.blr[1]);
  const linesIn = fade(frame, 8, 60), namesIn = fade(frame, 36, 84), distIn = fade(frame, 60, 120);
  const wide = 1 - fade(frame, 120, 200) * 0.45; // state names ease back once the camera is in close
  const cityOn = 0.55 + 0.45 * fade(frame, 470, 520);

  // --- the climb panel
  const PT = 800, PX = 330, PW = 1080, BY = 206, PH = 150;
  const profPts: [number, number][] = [[0, 0], [0.04, 0.3], [0.5, 0.34], [0.54, 0.66], [0.78, 0.7], [0.82, 0.97], [1, 1]];
  const pp = profPts.map(([x, y]) => [PX + x * PW, BY - y * PH] as [number, number]);
  const ppc = cut(pp, cumOf(pp), climb);
  const headX = ppc.head[0];

  return (
    <AbsoluteFill style={{ backgroundColor: "#2B2A26" }}>
      <GStage name={KBASE} meta={meta} cam={cam} grade="day" dim={0.1}>
        {(k) => (
          <>
            {/* district lines: thin, quiet */}
            <g opacity={distIn * 0.95} fill="none" strokeLinejoin="round">
              <path d={G.districts} stroke="rgba(20,18,14,0.4)" strokeWidth={3 * k} />
              <path d={G.districts} stroke="rgba(255,248,230,0.78)" strokeWidth={1.4 * k} strokeDasharray={`${7 * k} ${5 * k}`} />
            </g>
            {/* state lines: dash-dot */}
            <g opacity={linesIn} fill="none" strokeLinejoin="round">
              <path d={G.states} stroke="rgba(16,14,10,0.62)" strokeWidth={7 * k} strokeLinecap="round" />
              <path d={G.states} stroke="#FFF3D6" strokeWidth={3 * k} strokeDasharray={`${18 * k} ${7 * k} ${3 * k} ${7 * k}`} />
            </g>
            {/* tributaries */}
            <path d={G.trib} fill="none" stroke={WATER} strokeWidth={1.5 * k} opacity={0.42 * fade(frame, 30, 110)} strokeLinejoin="round" />
            {/* the Kaveri: glow, body, bright core, drawn downstream; then a slow shimmer running with the flow */}
            {G.river.map((r, i) => {
              const t = Math.max(0, Math.min(1, (riverDraw - r.a) / Math.max(1e-4, r.b - r.a)));
              if (t <= 0) return null;
              const dash = { pathLength: 1, strokeDasharray: "1 1", strokeDashoffset: 1 - t };
              return (
                <g key={i} fill="none" strokeLinecap="round" strokeLinejoin="round">
                  <path d={r.d} stroke={WATER} strokeWidth={22 * k} opacity={0.13} {...dash} />
                  <path d={r.d} stroke={WATER} strokeWidth={12 * k} opacity={0.3} {...dash} />
                  <path d={r.d} stroke={WATER_DEEP} strokeWidth={6.8 * k} {...dash} />
                  <path d={r.d} stroke={WATER} strokeWidth={4.6 * k} {...dash} />
                  <path d={r.d} stroke={WATER_HI} strokeWidth={1.5 * k} opacity={0.9} {...dash} />
                  {t >= 1 && <path d={r.d} stroke="#FFFFFF" strokeWidth={2.2 * k} opacity={0.5 * fade(frame, 170, 200)} strokeDasharray={`${9 * k} ${52 * k}`} strokeDashoffset={-frame * 0.9 * k} />}
                </g>
              );
            })}
            {/* KRS: the reservoir fills behind the wall */}
            <g opacity={krsIn}>
              <path d={G.krs} fill={WATER} fillRule="evenodd" opacity={0.16} stroke={WATER} strokeWidth={14 * k} strokeLinejoin="round" />
              <defs><radialGradient id="krsG" gradientUnits="userSpaceOnUse" cx={krsC[0] + 40} cy={krsC[1]} r={190}><stop offset="0" stopColor="#2F8FD6" /><stop offset="0.55" stopColor={WATER} /><stop offset="1" stopColor="#7CCBFA" /></radialGradient></defs>
              <path d={G.krs} fill="url(#krsG)" fillRule="evenodd" opacity={0.15 + 0.7 * krsIn} stroke={WATER_DEEP} strokeWidth={2.4 * k} strokeLinejoin="round" />
              <path d={G.krs} fill="none" stroke={WATER_HI} strokeWidth={1 * k} opacity={0.8} strokeLinejoin="round" />
              {[0, 1, 2].map((i) => { const ph = ((frame / 70 + i / 3) % 1); return <ellipse key={i} cx={krsC[0] + 20 - i * 26} cy={krsC[1] + 2 + i * 9} rx={(14 + ph * 30)} ry={(3 + ph * 6)} fill="none" stroke="#FFFFFF" strokeWidth={1.4 * k} opacity={0.8 * (1 - ph) * krsIn} />; })}
            </g>
            {/* the dam wall as a small structure: wall, crest road, buttresses and spill streaks on the downstream side */}
            <g transform={`translate(${G.damMid[0]},${G.damMid[1]}) rotate(${G.damAng}) scale(${k},${k * G.damSide})`} opacity={fade(frame, 170, 196)}>
              {[-26, -17, -8, 1, 10, 19, 28].map((x) => <path key={x} d={`M${x},3 v11`} stroke={INK} strokeWidth={3.2} strokeLinecap="round" />)}
              {[-21.5, -12.5, -3.5, 5.5, 14.5, 23.5].map((x, i) => <path key={x} d={`M${x},7 v${12 + 5 * Math.sin(frame / 5 + i * 1.7)}`} stroke={WATER_HI} strokeWidth={2.2} strokeLinecap="round" opacity={0.85} />)}
              <path d="M-36,0 H36" stroke={INK} strokeWidth={12} strokeLinecap="butt" />
              <path d="M-34,0 H34" stroke="#EDE5D3" strokeWidth={7.5} />
              <path d="M-34,-1.2 H34" stroke="#FFFFFF" strokeWidth={1.4} opacity={0.9} />
              <path d="M-34,1.6 H34" stroke={INK} strokeWidth={0.9} strokeDasharray="4 3" />
              <rect x={-40} y={-7} width={7} height={14} fill="#EDE5D3" stroke={INK} strokeWidth={1.6} />
              <rect x={33} y={-7} width={7} height={14} fill="#EDE5D3" stroke={INK} strokeWidth={1.6} />
            </g>
            {/* Bengaluru: outline, the two ring roads, centre mark */}
            <g opacity={cityOn * fade(frame, 20, 70)}>
              <path d={G.city} fill="rgba(255,240,205,0.16)" stroke="rgba(18,16,12,0.7)" strokeWidth={5 * k} strokeLinejoin="round" />
              <RingRoads cb={cb} p={p} k={k} w={0.85} o={1} />
              <path d={G.city} fill="none" stroke="#FFFFFF" strokeWidth={2.2 * k} strokeLinejoin="round" strokeDasharray={`${9 * k} ${5 * k}`} />
            </g>
            {/* the pipe: casing, body, highlight, water moving inside */}
            {pipe > 0 && (
              <g fill="none" strokeLinecap="round" strokeLinejoin="round">
                <path d={pc.d} stroke="rgba(255,120,60,0.22)" strokeWidth={22 * k} />
                <path d={pc.d} stroke="rgba(18,14,10,0.9)" strokeWidth={11 * k} />
                <path d={pc.d} stroke="#E2622F" strokeWidth={7 * k} />
                <path d={pc.d} stroke="#FFD2B0" strokeWidth={1.8 * k} opacity={0.9} />
                <path d={pc.d} stroke="#FFFFFF" strokeWidth={3 * k} opacity={0.85} strokeDasharray={`${7 * k} ${30 * k}`} strokeDashoffset={-frame * 1.5 * k} strokeLinecap="butt" />
                <circle cx={pc.head[0]} cy={pc.head[1]} r={(9 + 3 * Math.sin(frame / 4)) * k} fill="#FFE2CC" stroke="rgba(18,14,10,0.9)" strokeWidth={2 * k} opacity={pipe < 1 ? 1 : 0} />
              </g>
            )}
            {/* intake mark on the river */}
            <g transform={`translate(${G.intake[0]},${G.intake[1]}) scale(${k})`} opacity={fade(frame, 246, 270)}>
              <circle r={15 + ((frame / 40) % 1) * 16} fill="none" stroke="#FFFFFF" strokeWidth={1.6} opacity={0.7 * (1 - ((frame / 40) % 1))} />
              <circle r={13} fill={CREAM} stroke={INK} strokeWidth={2.4} />
              <path d="M0,-8 C5,-2 6.5,1 6.5,3.5 A6.5,6.5 0 1 1 -6.5,3.5 C-6.5,1 -5,-2 0,-8 Z" fill={WATER_DEEP} />
              <path d="M-2.6,3.8 a3,3 0 0 0 2.4,2.6" fill="none" stroke="#FFFFFF" strokeWidth={1.2} strokeLinecap="round" />
            </g>
            {/* pumping stations */}
            {G.stops.map((s, i) => {
              const o = Math.max(0, Math.min(1, (pipe - s.t + 0.01) / 0.04));
              return (
                <g key={s.n}>
                  <PumpHouse x={s.xy[0]} y={s.xy[1] - 6 * k} k={k * 1.25} o={o} frame={frame} n={i + 1} />
                  <Plate x={s.xy[0] + (i === 0 ? -36 : 40) * k} y={s.xy[1] + (i === 0 ? 6 : 2) * k} k={k} a={s.n} b={s.sub} o={o} left={i === 0} />
                </g>
              );
            })}
            {/* where the pipe ends in the city */}
            <g transform={`translate(${G.pipePts[G.pipePts.length - 1][0]},${G.pipePts[G.pipePts.length - 1][1]}) scale(${k})`} opacity={fade(frame, 512, 530)}>
              <circle r={10 + ((frame / 36) % 1) * 18} fill="none" stroke="#FFFFFF" strokeWidth={1.6} opacity={0.75 * (1 - ((frame / 36) % 1))} />
              <circle r={10} fill={CREAM} stroke={INK} strokeWidth={2.6} />
              <circle r={4} fill="#E2622F" />
            </g>
            {/* names on the map */}
            {STATE_NAMES.map(([t, lon, lat, rot]) => { const [x, y] = p(lon, lat); return <MapName key={t} x={x} y={y} k={k} text={t} size={25} rot={rot} o={namesIn * wide} sp={0.42} />; })}
            {BORDER_TAGS.map(([lon, lat, rot, a, b], i) => { const [x, y] = p(lon, lat); return (
              <g key={i} transform={`translate(${x},${y}) rotate(${rot}) scale(${k})`} opacity={namesIn * 0.9}>
                <text y={-11} textAnchor="middle" fontFamily={mono} fontWeight={500} fontSize={12.5} letterSpacing={3.2} fill="#FFF3D6" stroke={HALO} strokeWidth={3} paintOrder="stroke">{a}</text>
                <text y={20} textAnchor="middle" fontFamily={mono} fontWeight={500} fontSize={12.5} letterSpacing={3.2} fill="#FFF3D6" stroke={HALO} strokeWidth={3} paintOrder="stroke">{b}</text>
              </g>); })}
            {DIST_NAMES.map(([t, lon, lat]) => { const [x, y] = p(lon, lat); return <MapName key={t} x={x} y={y} k={k} text={t} size={13.5} o={distIn * 0.82} sp={0.2} font={mono} weight={400} col="#F3EBDA" />; })}
          </>
        )}
      </GStage>
      <CloudShadows cam={cam} W={W} H={H} />
      {/* a little shade behind the header so the type reads on any ground */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 900px 420px at 0% 0%, rgba(14,12,9,0.62) 0%, rgba(14,12,9,0) 100%)", opacity: fade(frame, 10, 40) }} />
      <AerialFinish vignette={0.46} />

      <Callout x={krsS[0] + 2} y={krsS[1] - 22} bx={krsS[0] - 30} by={krsS[1] - 150} title="KRS DAM" sub="THE CITY'S RESERVOIR" o={fade(frame, 176, 200)} />
      <Callout x={inS[0]} y={inS[1]} bx={inS[0] + 96} by={inS[1] - 44} title="THE INTAKE" sub="THE WATER LEAVES THE RIVER" o={fade(frame, 250, 274)} />
      <Callout x={blrS[0]} y={blrS[1]} bx={blrS[0] + 150} by={blrS[1] - 96} title="BENGALURU" sub="ABOUT 100 KM OF PIPE" o={fade(frame, 510, 534)} />

      <div style={{ position: "absolute", left: 96, top: 72, opacity: fade(frame, 20, 44), textShadow: "0 2px 14px rgba(0,0,0,0.75)" }}>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, letterSpacing: "0.3em", color: CREAM }}>WHERE THE WATER COMES FROM</div>
        <div style={{ fontFamily: mono, fontSize: 16, letterSpacing: "0.22em", color: "rgba(251,247,238,0.78)", marginTop: 10 }}>KAVERI TO BENGALURU</div>
      </div>
      <div style={{ position: "absolute", left: 96, top: 150, display: "flex", alignItems: "center", gap: 12, opacity: fade(frame, 160, 184), textShadow: "0 2px 12px rgba(0,0,0,0.8)" }}>
        <svg width={44} height={12}><path d="M2,6 H42" stroke={WATER_DEEP} strokeWidth={7} strokeLinecap="round" /><path d="M2,6 H42" stroke={WATER} strokeWidth={4.6} strokeLinecap="round" /><path d="M2,6 H42" stroke={WATER_HI} strokeWidth={1.4} strokeLinecap="round" /></svg>
        <div style={{ fontFamily: mono, fontSize: 19, letterSpacing: "0.22em", color: "#BFE2F8" }}>RIVER KAVERI</div>
      </div>

      {/* the climb: a paper panel with an inked profile */}
      <div style={{ position: "absolute", left: 0, right: 0, top: PT + (1 - prof) * 60, height: 1080 - PT, opacity: prof, background: "#F4EDDD", borderTop: "2px solid rgba(30,27,24,0.85)", boxShadow: "0 -18px 46px rgba(0,0,0,0.42)", overflow: "hidden" }}>
        <PaperTex id="kp" w={1920} h={280} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 6, height: 1, background: "rgba(30,27,24,0.35)" }} />
        <svg width={1920} height={280} style={{ position: "absolute" }}>
          <defs>
            <pattern id="kpHatch" width={9} height={9} patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1={0} y1={0} x2={0} y2={9} stroke="#3D7598" strokeWidth={1.3} opacity={0.5} /></pattern>
            <pattern id="kpGround" width={7} height={7} patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1={0} y1={0} x2={0} y2={7} stroke={INK} strokeWidth={1} opacity={0.45} /></pattern>
            <filter id="kpInk" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="n" /><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" /></filter>
            <clipPath id="kpClip"><rect x={PX - 4} y={0} width={Math.max(0, headX - PX + 4)} height={280} /></clipPath>
          </defs>
          {/* ground under the baseline */}
          <rect x={PX - 26} y={BY} width={PW + 52} height={12} fill="url(#kpGround)" />
          <line x1={PX - 26} y1={BY} x2={PX + PW + 26} y2={BY} stroke={INK} strokeWidth={2} />
          <g filter="url(#kpInk)">
            <g clipPath="url(#kpClip)">
              <path d={`M${pp[0][0]},${BY} ${pp.map((q) => `L${q[0]},${q[1]}`).join(" ")} L${pp[pp.length - 1][0]},${BY} Z`} fill="rgba(109,158,191,0.34)" transform="translate(2.5,2)" />
              <path d={`M${pp[0][0]},${BY} ${pp.map((q) => `L${q[0]},${q[1]}`).join(" ")} L${pp[pp.length - 1][0]},${BY} Z`} fill="url(#kpHatch)" />
            </g>
            <path d={ppc.d} fill="none" stroke="#2F6588" strokeWidth={3.4} strokeLinejoin="round" strokeLinecap="round" />
          </g>
          {/* the three lifts: a pump mark and a dotted riser at each step */}
          {[0.02, 0.52, 0.8].map((x, i) => {
            const on = climb > x ? 1 : 0, sx = PX + x * PW, y0 = BY - profPts[i * 2][1] * PH, y1 = BY - profPts[i * 2 + 1][1] * PH;
            return (
              <g key={i} opacity={on}>
                <path d={`M${sx - 26},${y0} v${y1 - y0}`} stroke={RUST} strokeWidth={1.6} strokeDasharray="3 4" />
                <path d={`M${sx - 31},${y1 + 8} l5,-8 l5,8`} fill="none" stroke={RUST} strokeWidth={1.8} strokeLinejoin="round" />
                <g transform={`translate(${sx},${BY + 1})`}>
                  <rect x={-8} y={-11} width={16} height={11} fill="#F6F0E2" stroke={INK} strokeWidth={1.5} />
                  <path d="M-11,-11 L0,-19 L11,-11 Z" fill={RUST} stroke={INK} strokeWidth={1.5} strokeLinejoin="round" />
                  <rect x={-2} y={-6} width={4} height={6} fill={INK} />
                </g>
                <text x={sx} y={BY + 36} textAnchor="middle" fontFamily={mono} fontSize={17} letterSpacing={1.5} fill="#6B6257">PUMPS {i + 1}</text>
              </g>
            );
          })}
          {/* the drop of water riding the line */}
          <g transform={`translate(${ppc.head[0]},${ppc.head[1]})`} opacity={fade(frame, 586, 592) * (1 - fade(frame, 762, 790))}>
            <circle r={13} fill="rgba(79,178,242,0.28)" />
            <circle r={7} fill="#3D8FC8" stroke={INK} strokeWidth={1.6} />
            <circle cx={-2} cy={-2} r={2} fill="#FFFFFF" opacity={0.9} />
          </g>
          {/* river end and city end */}
          <g opacity={prof}>
            <path d={`M${PX - 70},${BY - 8} q7,-7 14,0 t14,0 t14,0`} fill="none" stroke="#3D7598" strokeWidth={2.4} strokeLinecap="round" />
            <path d={`M${PX - 70},${BY - 17} q7,-7 14,0 t14,0 t14,0`} fill="none" stroke="#3D7598" strokeWidth={1.6} strokeLinecap="round" opacity={0.6} />
          </g>
          <g opacity={fade(frame, 752, 772)} transform={`translate(${PX + PW + 6},${BY - PH})`}>
            {[[0, 26, 12], [14, 38, 10], [26, 18, 13], [41, 30, 9]].map(([x, h, w], i) => <rect key={i} x={x} y={-h} width={w} height={h} fill="#F6F0E2" stroke={INK} strokeWidth={1.4} />)}
            {[[3, -20], [3, -12], [17, -30], [17, -20], [17, -10], [30, -11], [44, -22], [44, -12]].map(([x, y], i) => <rect key={i} x={x} y={y} width={4} height={4} fill={INK} opacity={0.7} />)}
            <line x1={-6} y1={0} x2={58} y2={0} stroke={INK} strokeWidth={2} />
          </g>
          {/* height bracket */}
          <g opacity={fade(frame, 740, 764)} stroke={INK} strokeWidth={1.6} fill="none">
            <path d={`M${PX + PW + 92},${BY} V${BY - PH} M${PX + PW + 84},${BY} h16 M${PX + PW + 84},${BY - PH} h16`} />
            <path d={`M${PX + PW + 87},${BY - PH + 9} l5,-9 l5,9 M${PX + PW + 87},${BY - 9} l5,9 l5,-9`} />
            <path d={`M${PX + PW + 100},${BY - PH / 2} h16`} strokeDasharray="3 4" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: 96, top: 44, fontFamily: mono, fontSize: 19, letterSpacing: "0.2em", color: RUST }}>THE CLIMB</div>
        <div style={{ position: "absolute", left: 96, top: 80, fontFamily: sans, fontSize: 26, color: INK, width: 210, lineHeight: 1.25 }}>river level to city level</div>
        <div style={{ position: "absolute", right: 96, top: 62, textAlign: "right", opacity: fade(frame, 740, 764) }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 92, lineHeight: 1, color: INK }}>450 m</div>
          <div style={{ fontFamily: sans, fontSize: 25, color: INK, marginTop: 8 }}>uphill, every litre</div>
        </div>
      </div>
      <Grain o={0.11} />
    </AbsoluteFill>
  );
};

// ============================================================ 7.5a the drought map
type Taluk = { n: string; d: string; lon: number; lat: number; w: number; r: number };
type DData = { outline: number[][]; districts: number[][]; taluk_lines: number[][]; taluks: Taluk[]; kaveri: number[][]; krs: number[][]; box: [number, number, number, number]; counts: number[] };
export const DROUGHT_FRAMES = 528;
const DBASE = "karnataka_sat_z8";
// the three declarations: date, running total, when its pins start to dry and over how many frames, when the date appears
const WAVES = [
  { date: "14 SEP 2023", short: "14 SEP", total: 195, t0: 80, span: 166, show: 54 },
  { date: "13 OCT 2023", short: "13 OCT", total: 216, t0: 302, span: 40, show: 288 },
  { date: "4 NOV 2023", short: "4 NOV", total: 223, t0: 388, span: 24, show: 374 },
];
const DRY_LEN = 18, PR = 8.2;
const DRY_HI = "#DB4A2E", DRY_LO = "#9C2414", PIN_BLUE = "#3FA9F0";

// one taluk pin: a round head on a short point. d = 0 full of water ... 1 dry and cracked.
const PinHead: React.FC<{ d: number; pulse?: number; glow?: number; uid: string }> = ({ d, pulse = -1, glow = 0, uid }) => {
  const R = PR, yl = -R + 2 * R * Math.max(0, Math.min(1, d)), hw = Math.sqrt(Math.max(0, R * R - yl * yl));
  return (
    <>
      {glow > 0 && <circle r={R + 7} fill={PIN_BLUE} opacity={0.4 * glow} />}
      {pulse >= 0 && pulse < 1 && <circle r={R + 2 + pulse * 20} fill="none" stroke={ALARM} strokeWidth={2.4 * (1 - pulse) + 0.4} opacity={0.9 * (1 - pulse)} />}
      <path d={`M-4.6,${R - 2.4} L0,${R + 6.5} L4.6,${R - 2.4} Z`} fill="#14110E" />
      <circle r={R + 1.9} fill="#14110E" />
      <circle r={R} fill={`url(#${uid}dry)`} />
      <path d="M-5.6,-1.6 L-1.4,0.8 L-3.2,5.6 M-1.4,0.8 L3.6,-1.2 L5.8,2.8 M3.6,-1.2 L2.6,-6.2 M-1.4,0.8 L-2,-5" fill="none" stroke="#4A120A" strokeWidth={1.15} strokeLinecap="round" strokeLinejoin="round" opacity={Math.max(0, d * 1.6 - 0.6)} />
      {d < 1 && (d <= 0 ? <circle r={R} fill={`url(#${uid}wet)`} /> : <path d={`M${-hw},${yl} A${R},${R} 0 ${yl < 0 ? 1 : 0} 0 ${hw},${yl} Z`} fill={`url(#${uid}wet)`} />)}
      {d > 0 && d < 1 && <path d={`M${-hw},${yl} H${hw}`} stroke="#E8F6FF" strokeWidth={1.1} />}
      {d <= 0.2 && <path d={`M${-R * 0.55},${-R * 0.25} A${R * 0.62},${R * 0.62} 0 0 1 ${-R * 0.05},${-R * 0.62}`} fill="none" stroke="#FFFFFF" strokeWidth={1.4} strokeLinecap="round" opacity={0.85 * (1 - d * 5)} />}
      <circle r={R} fill="none" stroke={d >= 1 ? "#FFE3D8" : "#F4FBFF"} strokeWidth={1.3} opacity={0.95} />
    </>
  );
};
const PinDefs: React.FC<{ uid: string }> = ({ uid }) => (
  <defs>
    <radialGradient id={`${uid}dry`} cx="0.4" cy="0.35" r="0.75"><stop offset="0" stopColor={DRY_HI} /><stop offset="1" stopColor={DRY_LO} /></radialGradient>
    <linearGradient id={`${uid}wet`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6CC4FA" /><stop offset="1" stopColor="#1F7FC8" /></linearGradient>
    <radialGradient id={`${uid}wash`}><stop offset="0" stopColor="rgb(176,74,34)" stopOpacity={0.42} /><stop offset="0.55" stopColor="rgb(176,74,34)" stopOpacity={0.2} /><stop offset="1" stopColor="rgb(176,74,34)" stopOpacity={0} /></radialGradient>
  </defs>
);

export const DroughtMap: React.FC = () => {
  const frame = useCurrentFrame();
  const meta = useGMeta(DBASE), data = useJson<DData>("v2water/drought.json");
  const p: Proj | null = useMemo(() => (meta ? mkProj(meta) : null), [meta]);
  const G = useMemo(() => {
    if (!data || !p) return null;
    const [x0, y1] = p(data.box[0], data.box[1]), [x1, y0] = p(data.box[2], data.box[3]);
    const main = ptsOf(data.outline[0], p);
    return {
      outline: data.outline.map((r) => dOf(r, p) + "Z").join(""), main: dOf(data.outline[0], p) + "Z", mainLen: cumOf(main)[main.length - 1],
      districts: dOfMany(data.districts, p), talukLines: dOfMany(data.taluk_lines, p), kaveri: dOfMany(data.kaveri, p), krs: data.krs.map((r) => dOf(r, p) + "Z").join(""),
      pins: data.taluks.map((t, i) => ({ ...t, xy: p(t.lon, t.lat), t0: t.w > 0 ? WAVES[t.w - 1].t0 + t.r * WAVES[t.w - 1].span : 1e9, pop: 16 + random(`dp${i}`) * 36 })),
      x0, x1, y0, y1, blr: p(77.59, 12.97), krsP: p(76.565, 12.425), basin: p(76.75, 13.62), kavName: p(77.03, 12.18),
    };
  }, [data, p]);
  if (!meta || !data || !p || !G) return <AbsoluteFill style={{ backgroundColor: "#2B2A26" }} />;
  const [W, H] = worldSize(meta);

  // --- camera: the whole state on the right, a very slow push; at the end a push toward the Kaveri basin in the south
  const s0 = (1080 * 0.9) / (G.y1 - G.y0), MX = 1290;
  const A: Cam = { s: s0, cx: (G.x0 + G.x1) / 2 - (MX - 960) / s0, cy: (G.y0 + G.y1) / 2 };
  const s1 = s0 * 1.05, B: Cam = { s: s1, cx: (G.x0 + G.x1) / 2 - (MX - 960) / s1, cy: (G.y0 + G.y1) / 2 + 14 };
  const s2 = 0.5, Cc: Cam = { s: s2, cx: G.basin[0] - (MX - 20 - 960) / s2, cy: G.basin[1] };
  const cam = camMix(camMix(A, B, interpolate(frame, [0, 430], [0, 1], clamp)), Cc, interpolate(frame, [424, 528], [0, 1], { ...clamp, easing: ios }));
  const basinIn = fade(frame, 430, 480);

  // --- the count: a pin counts once it is half dry
  const dOfPin = (t0: number) => Math.max(0, Math.min(1, (frame - t0) / DRY_LEN));
  const count = G.pins.reduce((n, t) => n + (t.w > 0 && frame >= t.t0 + DRY_LEN / 2 ? 1 : 0), 0);
  const wi = frame >= WAVES[2].show ? 2 : frame >= WAVES[1].show ? 1 : 0;
  const veil = interpolate(frame, [0, 40], [0.4, 0.72], clamp);
  const lineIn = interpolate(frame, [4, 52], [0, 1], { ...clamp, easing: io });
  const endGlow = fade(frame, 420, 450);
  const CX = 96, CY = 268, CW = 600, CH = 496;

  return (
    <AbsoluteFill style={{ backgroundColor: "#2B2A26" }}>
      <GStage name={DBASE} meta={meta} cam={cam} grade="day">
        {(k) => (
          <>
            <PinDefs uid="dm" />
            <defs>
              <clipPath id="dmState"><path d={G.outline} /></clipPath>
              <linearGradient id="dmL" x1="0" x2="1"><stop offset="0" stopColor="#2B2A26" /><stop offset="1" stopColor="#2B2A26" stopOpacity={0} /></linearGradient>
              <linearGradient id="dmT" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#2B2A26" /><stop offset="1" stopColor="#2B2A26" stopOpacity={0} /></linearGradient>
            </defs>
            {/* the picture's edges melt into the backdrop */}
            <rect x={-2} y={-2} width={300} height={H + 4} fill="url(#dmL)" />
            <rect x={-2} y={-2} width={300} height={H + 4} fill="url(#dmL)" transform={`translate(${W},0) scale(-1,1)`} />
            <rect x={-2} y={-2} width={W + 4} height={300} fill="url(#dmT)" />
            <rect x={-2} y={-2} width={W + 4} height={300} fill="url(#dmT)" transform={`translate(0,${H}) scale(1,-1)`} />
            {/* everything outside Karnataka is dimmed */}
            <path d={`M${-6000},${-6000}H${W + 6000}V${H + 6000}H${-6000}Z ${G.outline}`} fill="#0F0E0C" fillRule="evenodd" opacity={veil} />
            {/* the land dries: a rust wash spreads from each dry pin, kept inside the state */}
            <g clipPath="url(#dmState)">
              {G.pins.map((t, i) => { const d = dOfPin(t.t0 - 4); return d > 0 ? <circle key={i} cx={t.xy[0]} cy={t.xy[1]} r={78} fill="url(#dmwash)" opacity={d} /> : null; })}
              <path d={G.talukLines} fill="none" stroke="rgba(255,248,230,0.2)" strokeWidth={0.7 * k} />
              <path d={G.districts} fill="none" stroke="rgba(20,18,14,0.45)" strokeWidth={2.6 * k} strokeLinejoin="round" opacity={fade(frame, 20, 60)} />
              <path d={G.districts} fill="none" stroke="rgba(255,248,230,0.7)" strokeWidth={1.1 * k} strokeLinejoin="round" opacity={fade(frame, 20, 60)} />
            </g>
            {/* the Kaveri and its reservoir, quiet until the end */}
            <defs>
              <linearGradient id="dmKavG" gradientUnits="userSpaceOnUse" x1={0} y1={p(77, 12.0)[1]} x2={0} y2={p(77, 11.55)[1]}><stop offset="0" stopColor="#fff" /><stop offset="1" stopColor="#000" /></linearGradient>
              <mask id="dmKavM" maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}><rect x={0} y={0} width={W} height={H} fill="url(#dmKavG)" /></mask>
            </defs>
            <g fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={fade(frame, 30, 70)} mask="url(#dmKavM)">
              <path d={G.kaveri} stroke={WATER} strokeWidth={(9 + 9 * basinIn) * k} opacity={0.16 + 0.14 * basinIn} />
              <path d={G.kaveri} stroke={WATER_DEEP} strokeWidth={(3.4 + 1.6 * basinIn) * k} />
              <path d={G.kaveri} stroke={WATER} strokeWidth={(2 + 1.2 * basinIn) * k} />
              <path d={G.kaveri} stroke={WATER_HI} strokeWidth={0.8 * k} opacity={0.5 + 0.5 * basinIn} />
              <path d={G.kaveri} stroke="#FFFFFF" strokeWidth={1.6 * k} opacity={0.6 * basinIn} strokeDasharray={`${6 * k} ${34 * k}`} strokeDashoffset={-frame * 0.7 * k} />
              <path d={G.krs} fill={WATER} stroke={WATER} strokeWidth={(5 + 6 * basinIn) * k} opacity={0.35} />
              <path d={G.krs} fill={WATER} stroke={WATER_HI} strokeWidth={0.9 * k} />
            </g>
            {/* Karnataka's outline, bright */}
            <path d={G.outline} fill="none" stroke="rgba(255,236,190,0.16)" strokeWidth={16 * k} strokeLinejoin="round" opacity={lineIn} />
            <path d={G.outline} fill="none" stroke="rgba(14,12,9,0.85)" strokeWidth={5.5 * k} strokeLinejoin="round" opacity={lineIn} />
            <path d={G.main} fill="none" stroke="#FFF6DC" strokeWidth={2.6 * k} strokeLinejoin="round" strokeDasharray={`${G.mainLen} ${G.mainLen}`} strokeDashoffset={G.mainLen * (1 - lineIn)} />
            {/* the taluk pins */}
            {G.pins.map((t, i) => {
              const pop = interpolate(frame, [t.pop, t.pop + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
              if (pop <= 0) return null;
              const d = dOfPin(t.t0), pulse = t.w > 0 ? (frame - t.t0 - DRY_LEN * 0.4) / 20 : -1;
              const glow = t.w === 0 ? endGlow * (0.55 + 0.45 * Math.sin(frame / 7 + i)) : 0;
              return (
                <g key={i} transform={`translate(${t.xy[0]},${t.xy[1] - (PR + 6.5) * k}) scale(${k * pop})`}>
                  <ellipse cx={2.5} cy={PR + 7} rx={5.5} ry={2} fill="rgba(0,0,0,0.5)" />
                  <PinHead d={d} pulse={pulse} glow={glow} uid="dm" />
                </g>
              );
            })}
            {/* where the city and its reservoir are */}
            <g opacity={fade(frame, 48, 76)}>
              <path d={`M${G.blr[0]},${G.blr[1]} l${64 * k},${58 * k}`} stroke={CREAM} strokeWidth={1.5 * k} />
              <rect x={G.blr[0] - 5 * k} y={G.blr[1] - 5 * k} width={10 * k} height={10 * k} fill={CREAM} stroke={INK} strokeWidth={2 * k} transform={`rotate(45 ${G.blr[0]} ${G.blr[1]})`} />
              <Plate x={G.blr[0] + 64 * k} y={G.blr[1] + 58 * k} k={k} a="BENGALURU" />
              <path d={`M${G.krsP[0]},${G.krsP[1]} l${-96 * k},${104 * k}`} stroke={CREAM} strokeWidth={1.5 * k} />
              <circle cx={G.krsP[0]} cy={G.krsP[1]} r={(5 + 2.5 * basinIn * (1 + Math.sin(frame / 6))) * k} fill={WATER} stroke={CREAM} strokeWidth={2 * k} />
              <Plate x={G.krsP[0] - 96 * k} y={G.krsP[1] + 104 * k} k={k} a="KRS RESERVOIR" left />
            </g>
            <MapName x={G.kavName[0]} y={G.kavName[1]} k={k} text="KAVERI" size={15} sp={0.42} font={mono} weight={500} col="#D9F0FF" o={basinIn} rot={-8} />
          </>
        )}
      </GStage>
      <CloudShadows cam={cam} W={W} H={H} o={0.3} speed={0.4} tile={1.2} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(12,11,9,0.6) 0%, rgba(12,11,9,0.35) 36%, rgba(12,11,9,0) 52%)" }} />
      <AerialFinish vignette={0.5} />

      <div style={{ position: "absolute", left: CX, top: 96, opacity: fade(frame, 14, 38) }}>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, letterSpacing: "0.3em", color: CREAM }}>KARNATAKA</div>
        <div style={{ fontFamily: mono, fontSize: 16, letterSpacing: "0.22em", color: "rgba(251,247,238,0.75)", marginTop: 10 }}>ONE PIN FOR EACH OF ITS 236 TALUKS</div>
      </div>

      {/* the counter card */}
      <div style={{ position: "absolute", left: CX, top: CY + (1 - fade(frame, 40, 62)) * 24, width: CW, height: CH, opacity: fade(frame, 40, 62), background: "#F4EDDD", border: "1.5px solid rgba(30,27,24,0.9)", boxShadow: "0 18px 50px rgba(0,0,0,0.5)", overflow: "hidden" }}>
        <PaperTex id="dc" w={CW} h={CH} />
        <div style={{ position: "absolute", left: 7, top: 7, right: 7, bottom: 7, border: "1px solid rgba(30,27,24,0.28)" }} />
        <div style={{ position: "absolute", left: 44, top: 40, height: 40, width: 400 }}>
          {WAVES.map((w, i) => {
            const o = i === wi ? fade(frame, w.show, w.show + 10) : i === wi - 1 ? 1 - fade(frame, WAVES[wi].show, WAVES[wi].show + 8) : 0;
            const dy = i === wi ? (1 - fade(frame, w.show, w.show + 10)) * 14 : i === wi - 1 ? -fade(frame, WAVES[wi].show, WAVES[wi].show + 8) * 14 : 0;
            return <div key={i} style={{ position: "absolute", left: 0, top: dy, opacity: o, fontFamily: mono, fontWeight: 500, fontSize: 30, letterSpacing: 4, color: RUST, whiteSpace: "nowrap" }}>{w.date}</div>;
          })}
        </div>
        <div style={{ position: "absolute", left: 44, right: 44, top: 92, height: 1.5, background: "rgba(30,27,24,0.55)" }} />
        <div style={{ position: "absolute", left: 40, top: 100, display: "flex", alignItems: "baseline", gap: 20 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 196, lineHeight: 1.08, color: count > 0 ? ALARM : INK, fontVariantNumeric: "tabular-nums", minWidth: 330 }}>{count}</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: INK, opacity: fade(frame, 420, 444) }}>of 236</div>
        </div>
        <div style={{ position: "absolute", left: 46, top: 318, fontFamily: mono, fontWeight: 500, fontSize: 21, letterSpacing: "0.17em", color: INK, whiteSpace: "nowrap" }}>TALUKS DECLARED DROUGHT-HIT</div>
        {/* the three declarations as a small strip */}
        <svg width={CW} height={150} style={{ position: "absolute", left: 0, top: 350 }}>
          <line x1={46} y1={42} x2={CW - 46} y2={42} stroke={INK} strokeWidth={1.4} opacity={0.5} />
          <line x1={46} y1={42} x2={46 + (CW - 92) * interpolate(count, [0, 195, 216, 223], [0, 0.36, 0.68, 1], clamp)} y2={42} stroke={ALARM} strokeWidth={4} />
          {WAVES.map((w, i) => {
            const x = 46 + (CW - 92) * [0.36, 0.68, 1][i], on = count >= w.total ? 1 : 0, act = frame >= w.show ? 1 : 0.35;
            return (
              <g key={i} opacity={act}>
                <line x1={x} y1={30} x2={x} y2={54} stroke={INK} strokeWidth={1.6} />
                <circle cx={x} cy={42} r={6.5} fill={on ? ALARM : "#F4EDDD"} stroke={INK} strokeWidth={1.6} />
                <text x={x} y={20} textAnchor={i === 2 ? "end" : "middle"} dx={i === 2 ? 8 : 0} fontFamily={mono} fontSize={15} letterSpacing={1.5} fill="#6B6257">{w.short}</text>
                <text x={x} y={78} textAnchor={i === 2 ? "end" : "middle"} dx={i === 2 ? 8 : 0} fontFamily={mono} fontWeight={500} fontSize={19} fill={on ? ALARM : INK}>{w.total}</text>
              </g>
            );
          })}
          <PinDefs uid="lg" />
          <g transform="translate(58,118)"><PinHead d={1} uid="lg" /></g>
          <text x={78} y={124} fontFamily={sans} fontSize={19} fill={INK}>declared drought-hit</text>
          <g transform="translate(330,118)"><PinHead d={0} uid="lg" /></g>
          <text x={350} y={124} fontFamily={sans} fontSize={19} fill={INK}>not declared</text>
        </svg>
      </div>
      <Grain o={0.11} />
    </AbsoluteFill>
  );
};

export const RegWater: React.FC = () => (
  <>
    <Composition id="CH07-S02-Kaveri3" component={Kaveri3} durationInFrames={KAVERI3_FRAMES} fps={24} width={1920} height={1080} />
    <Composition id="CH07-S05a-DroughtMap" component={DroughtMap} durationInFrames={DROUGHT_FRAMES} fps={24} width={1920} height={1080} />
  </>
);
