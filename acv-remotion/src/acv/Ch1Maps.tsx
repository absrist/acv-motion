// Chapter 1 "The Garden" graphics.
//  CH01-S01-ChapterCard  cream chapter card, a hand-drawn plateau line rises
//  CH01-S02-NoRiver      India's rivers, then the push to Bengaluru: no river (flat day look)
//  CH01-S04-TankChain    tanks light up, overflow channels draw downhill, three valleys (flat day look)
//  CH01-S09-City1973     the 1973 city: green, 207 water bodies counted up (paper look)
// Data: public/ch1/*.json from ACV-Tools\scripts\prep_ch1_maps.py. No source lines on screen (user rule).
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Easing, cancelRender, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { InkRoads } from "./GMap";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
// day-look palette, flat
export const D = { sea: "#CDD8DA", land: "#E9E4DA", india: "#F4F0E8", ground: "#DCD5C7", water: "#6D9EBF", shore: "#3D7598", glow: "#A8CDE4", accent: "#B4502F", ink: "#1E1B18", mute: "#6B6257", card: "rgba(250,247,241,0.96)" };

export function useJson<T>(file: string): T | null {
  const [data, setData] = useState<T | null>(null);
  const [handle] = useState(() => delayRender("Loading " + file));
  useEffect(() => {
    fetch(staticFile(file))
      .then((r) => r.json())
      .then((j) => {
        setData(j as T);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [file, handle]);
  return data;
}

export const Finish: React.FC<{ grain?: number }> = ({ grain = 0.07 }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`m${frame}`) * 1000);
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(60,45,25,0.26) 100%)" }} />
      <AbsoluteFill style={{ opacity: grain, mixBlendMode: "multiply" }}>
        <svg width="100%" height="100%">
          <filter id={`mg${seed}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#mg${seed})`} />
        </svg>
      </AbsoluteFill>
    </>
  );
};

// cream label card with a leader line to a point, same family as the 3D day-look callouts
export const Tag: React.FC<{ x: number; y: number; bx: number; by: number; title: string; sub?: string; o: number; right?: boolean }> = ({ x, y, bx, by, title, sub, o, right }) => (
  <div style={{ position: "absolute", inset: 0, opacity: o }}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <line x1={x} y1={y} x2={bx} y2={by} stroke={D.ink} strokeWidth={1.5} />
      <circle cx={x} cy={y} r={7} fill={D.card} stroke={D.ink} strokeWidth={2} />
    </svg>
    <div style={{ position: "absolute", left: right ? undefined : bx, right: right ? 1920 - bx : undefined, top: by, transform: "translateY(-50%)", background: D.card, border: "1.5px solid rgba(30,27,24,0.85)", boxShadow: "0 8px 26px rgba(40,30,15,0.2)", padding: "13px 22px 12px", whiteSpace: "nowrap" }}>
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 27, letterSpacing: "0.2em", color: D.ink }}>{title}</div>
      {sub && <div style={{ fontFamily: mono, fontSize: 18, letterSpacing: "0.14em", color: D.accent, marginTop: 5 }}>{sub}</div>}
    </div>
  </div>
);

export const Header: React.FC<{ name: string; sub: string; o: number }> = ({ name, sub, o }) => (
  <div style={{ position: "absolute", left: 96, top: 72, opacity: o }}>
    <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 22, letterSpacing: "0.3em", color: D.ink }}>{name}</div>
    <div style={{ fontFamily: mono, fontSize: 16, letterSpacing: "0.22em", color: D.mute, marginTop: 10 }}>{sub}</div>
  </div>
);

// ============================================================ 1.1 chapter card
export const CH1_CARD_FRAMES = 240;
export const ChapterCardPaper: React.FC<{ n?: string; name?: string }> = ({ n = "1", name = "The Garden" }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [14, 34], [0, 1], clamp);
  const b = interpolate(frame, [30, 58], [0, 1], clamp);
  const draw = interpolate(frame, [40, 170], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const lab = interpolate(frame, [150, 176], [0, 1], clamp);
  const out = interpolate(frame, [CH1_CARD_FRAMES - 16, CH1_CARD_FRAMES - 2], [1, 0], clamp);
  // a profile across the peninsula, west coast to east coast: sea, the Ghats, the high plateau, the slow fall east
  const prof: [number, number][] = [[0, 0], [0.06, 0], [0.1, 0.02], [0.14, 0.55], [0.17, 0.82], [0.2, 0.7], [0.26, 0.74], [0.34, 0.8], [0.42, 0.86], [0.5, 0.9], [0.56, 0.86], [0.63, 0.78], [0.7, 0.6], [0.77, 0.42], [0.84, 0.24], [0.9, 0.1], [0.95, 0.02], [1, 0]];
  const X0 = 260, W = 1400, Y0 = 880, H = 150;
  const pts: string[] = [];
  for (let i = 0; i <= 280; i++) {
    const t = i / 280;
    let k = 0;
    while (k < prof.length - 2 && prof[k + 1][0] < t) k++;
    const u = (t - prof[k][0]) / (prof[k + 1][0] - prof[k][0]);
    const s = u * u * (3 - 2 * u);
    const h = prof[k][1] + (prof[k + 1][1] - prof[k][1]) * s;
    const wob = (Math.sin(i * 0.9) * 0.9 + Math.sin(i * 0.37 + 2) * 1.6) * (h > 0.03 ? 1 : 0.25); // hand wobble
    pts.push(`${(X0 + t * W).toFixed(1)},${(Y0 - h * H + wob).toFixed(1)}`);
  }
  return (
    <Paper>
      <AbsoluteFill style={{ opacity: out }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: a, marginRight: "-0.34em" }}>CHAPTER {n}</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 132, color: C.ink, marginTop: 22, opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>{name}</div>
        </div>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={X0 - 60} y1={Y0 + 3} x2={X0 + W + 60} y2={Y0 + 3} stroke={C.water} strokeWidth={1.5} strokeDasharray="2 9" opacity={0.7 * a} />
          <path d={"M" + pts.join("L")} fill="none" stroke={C.ink} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          <g opacity={lab}>
            <line x1={X0 + 0.5 * W} y1={Y0 - 0.9 * H - 12} x2={X0 + 0.5 * W} y2={Y0 - 0.9 * H - 44} stroke={C.rust} strokeWidth={2} />
            <circle cx={X0 + 0.5 * W} cy={Y0 - 0.9 * H - 2} r={5} fill={C.rust} />
          </g>
        </svg>
        <div style={{ position: "absolute", left: X0 + 0.5 * W - 200, width: 400, top: Y0 - 0.9 * H - 84, textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.2em", color: C.rust, opacity: lab }}>BENGALURU</div>
        <div style={{ position: "absolute", left: X0 + 0.5 * W - 300, width: 600, top: Y0 + 26, textAlign: "center", fontFamily: mono, fontSize: 17, letterSpacing: "0.3em", color: C.mute, opacity: lab }}>THE DECCAN PLATEAU</div>
      </AbsoluteFill>
    </Paper>
  );
};

// ============================================================ 1.2 no river
type India = { countries: { n: string; d: string }[]; rivers: { n: string; r: number; d: string }[]; cities: Record<string, [number, number]>; kaveri: [number, number]; kaveri_km: number; px_per_deg: number };
export const NORIVER_FRAMES = 720;
export const NoRiverMap: React.FC<{ kaveriText?: string; heightText?: string }> = ({ kaveriText = "ABOUT 80 KM AWAY", heightText = "ABOUT 900 M ABOVE THE SEA" }) => {
  const frame = useCurrentFrame();
  const m = useJson<India>("ch1/india.json");
  if (!m) return <AbsoluteFill style={{ backgroundColor: D.sea }} />;
  const S = m.px_per_deg;
  const ll = (lon: number, lat: number): [number, number] => [(lon - 80) * Math.cos((20 * Math.PI) / 180) * S, -(lat - 20) * S];
  // camera: all India -> the south -> Bengaluru and the Kaveri
  const kA = ll(81, 21.3), kB = ll(78.3, 13.6), kC = ll(77.35, 12.62);
  const p1 = interpolate(frame, [205, 400], [0, 1], { ...clamp, easing: io });
  const p2 = interpolate(frame, [400, 720], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  const z = Math.exp(Math.log(0.86) + (Math.log(4.2) - Math.log(0.86)) * p1 + (Math.log(6.6) - Math.log(4.2)) * p2) * (1 + interpolate(frame, [0, 205], [0, 0.03], clamp));
  const cx = kA[0] + (kB[0] - kA[0]) * p1 + (kC[0] - kB[0]) * p2;
  const cy = kA[1] + (kB[1] - kA[1]) * p1 + (kC[1] - kB[1]) * p2;
  const scr = (p: [number, number]): [number, number] => [(p[0] - cx) * z + 960, (p[1] - cy) * z + 540];

  const riversIn = interpolate(frame, [8, 96], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const hl = (name: string) => {
    if (name === "Yamuna") return interpolate(frame, [78, 96, 200, 230], [0, 1, 1, 0], clamp);
    if (name === "Hooghly" || name === "Ganges") return interpolate(frame, [128, 146, 200, 230], [0, name === "Ganges" ? 0.45 : 1, name === "Ganges" ? 0.45 : 1, 0], clamp);
    if (name === "Cauvery") return interpolate(frame, [500, 530], [0, 1], clamp);
    return 0;
  };
  const delhi = scr(m.cities.DELHI), kol = scr(m.cities.KOLKATA), blr = scr(m.cities.BENGALURU), kav = scr(m.kaveri);
  const oDelhi = interpolate(frame, [84, 100, 215, 245], [0, 1, 1, 0], clamp);
  const oKol = interpolate(frame, [134, 150, 215, 245], [0, 1, 1, 0], clamp);
  const oBlr = interpolate(frame, [184, 202], [0, 1], clamp);
  const oBlrTag = interpolate(frame, [190, 206, 372, 396], [0, 1, 1, 0], clamp);
  const oHigh = interpolate(frame, [404, 426, 500, 520], [0, 1, 1, 0], clamp);
  const oKav = interpolate(frame, [520, 546], [0, 1], clamp);
  const dash = interpolate(frame, [536, 590], [0, 1], { ...clamp, easing: io });
  const oPlateau = interpolate(frame, [330, 400, 600, 680], [0, 0.34, 0.34, 0.16], clamp);
  const pulse = (frame % 72) / 72;
  const plat = ll(77.9, 16.9);
  return (
    <AbsoluteFill style={{ backgroundColor: D.sea }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${960 - cx * z},${540 - cy * z}) scale(${z})`}>
          <g style={{ filter: `drop-shadow(0 ${2 / z}px ${5 / z}px rgba(50,60,70,0.28))` }}>
            {m.countries.map((c, i) => (
              <path key={i} d={c.d} fill={c.n === "India" ? D.india : D.land} stroke="rgba(30,27,24,0.22)" strokeWidth={1} vectorEffect="non-scaling-stroke" />
            ))}
          </g>
          <text x={plat[0]} y={plat[1]} textAnchor="middle" fontFamily={sans} fontWeight={500} fontSize={9.5} letterSpacing={5.2} fill={D.ink} opacity={oPlateau}>
            DECCAN PLATEAU
          </text>
          {m.rivers.map((r, i) => {
            const h = hl(r.n);
            const w = Math.max(0.9, 3.4 - r.r * 0.3) * (0.75 + 0.25 * Math.min(z, 3));
            return (
              <g key={i}>
                {h > 0 && <path d={r.d} fill="none" stroke={D.glow} strokeWidth={w + 9} strokeLinecap="round" strokeLinejoin="round" opacity={0.55 * h} vectorEffect="non-scaling-stroke" />}
                <path d={r.d} fill="none" stroke={h > 0.5 ? D.shore : D.water} strokeWidth={w + h * 2.2} strokeLinecap="round" strokeLinejoin="round" opacity={(0.55 + 0.45 * h) * (r.r >= 8 && h === 0 ? 1 - 0.9 * p1 : 1)} pathLength={1} strokeDasharray={riversIn < 1 ? "1 3" : undefined} strokeDashoffset={riversIn < 1 ? 1 - riversIn : undefined} vectorEffect="non-scaling-stroke" />
              </g>
            );
          })}
        </g>
        {/* the gap between the city and its nearest big river */}
        <line x1={blr[0]} y1={blr[1]} x2={blr[0] + (kav[0] - blr[0]) * dash} y2={blr[1] + (kav[1] - blr[1]) * dash} stroke={D.accent} strokeWidth={3} strokeDasharray="10 9" opacity={oKav} />
        <circle cx={kav[0]} cy={kav[1]} r={6} fill={D.card} stroke={D.shore} strokeWidth={2.5} opacity={oKav * (dash > 0.98 ? 1 : 0)} />
        {/* city dots */}
        {[[delhi, oDelhi], [kol, oKol]].map(([p, o], i) => (
          <circle key={i} cx={(p as number[])[0]} cy={(p as number[])[1]} r={7} fill={D.ink} opacity={o as number} />
        ))}
        <g opacity={oBlr}>
          <circle cx={blr[0]} cy={blr[1]} r={10 + pulse * 34} fill="none" stroke={D.accent} strokeWidth={2} opacity={(1 - pulse) * 0.7} />
          <circle cx={blr[0]} cy={blr[1]} r={10} fill={D.accent} stroke={D.card} strokeWidth={3} />
        </g>
      </svg>
      <Tag x={delhi[0]} y={delhi[1]} bx={delhi[0] + 120} by={delhi[1] - 70} title="DELHI" sub="ON THE YAMUNA" o={oDelhi} />
      <Tag x={kol[0]} y={kol[1]} bx={kol[0] + 90} by={kol[1] + 96} title="KOLKATA" sub="ON THE HOOGHLY" o={oKol} />
      <Tag x={blr[0]} y={blr[1]} bx={blr[0] + 130} by={blr[1] + 70} title="BENGALURU" sub="NO RIVER" o={oBlrTag} />
      <Tag x={blr[0]} y={blr[1]} bx={blr[0] + 150} by={blr[1] - 96} title="BENGALURU" sub={heightText} o={oHigh} />
      <Tag x={blr[0]} y={blr[1]} bx={blr[0] + 150} by={blr[1] - 96} title="BENGALURU" o={interpolate(frame, [520, 540], [0, 1], clamp)} />
      <Tag x={kav[0]} y={kav[1]} bx={kav[0] - 150} by={kav[1] + 60} title="THE KAVERI" sub={kaveriText} o={oKav * (dash > 0.98 ? 1 : dash)} right />
      <Header name="SOUTH INDIA" sub="THE CITY WITH NO RIVER" o={interpolate(frame, [396, 420], [0, 1], clamp)} />
      <Header name="INDIA" sub="CITIES AND THEIR RIVERS" o={interpolate(frame, [10, 30, 200, 224], [0, 1, 1, 0], clamp)} />
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 1.4 tank chain
type Tanks = { lakes: { d: string; x: number; y: number; ha: number; t: number }[]; chans: { d: string; t: number; l: number; w: number; v: string | null }[]; ridge: [number, number]; cent: Record<string, [number, number]>; tmax: number };
export const TANKS_FRAMES = 840;
export const TankChain: React.FC = () => {
  const frame = useCurrentFrame();
  const m = useJson<Tanks>("ch1/tanks.json");
  if (!m) return <AbsoluteFill style={{ backgroundColor: D.ground }} />;
  const z = interpolate(frame, [0, TANKS_FRAMES], [1.0, 1.12], clamp);
  const ox = 960 + 40, oy = 540 + 6;
  const scr = (x: number, y: number): [number, number] => [x * z + ox, y * z + oy];
  const remember = interpolate(frame, [690, 730], [0, 1], clamp); // "remember these channels": they brighten
  const R = scr(m.ridge[0], m.ridge[1]);
  const val = (k: string, mul: number) => scr(m.cent[k][0] * mul, m.cent[k][1] * mul);
  const heb = val("hebbal", 1.9), kc = val("kc", 2.3), vr = val("vrish", 1.25);
  return (
    <AbsoluteFill style={{ backgroundColor: D.ground }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 62% 70% at 52% 50%, #EDE8DE 0%, #E4DDD0 55%, #D6CDBC 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute", WebkitMaskImage: "radial-gradient(ellipse 50% 62% at 52% 50%, black 62%, transparent 100%)", maskImage: "radial-gradient(ellipse 50% 62% at 52% 50%, black 62%, transparent 100%)" }}>
        <g transform={`translate(${ox},${oy}) scale(${z})`}>
          {/* channels: drawn outward from the ridge, which is downhill */}
          {m.chans.map((c, i) => {
            const t0 = 170 + (c.t / m.tmax) * 440;
            const p = interpolate(frame, [t0, t0 + 24 + c.l * 0.35], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
            if (p <= 0) return null;
            return (
              <g key={i}>
                {c.w >= 1.4 && <path d={c.d} fill="none" stroke={D.glow} strokeWidth={c.w + 4 + remember * 3} strokeLinecap="round" opacity={(0.28 + remember * 0.3) * p} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />}
                <path d={c.d} fill="none" stroke={c.w >= 2 ? D.shore : D.water} strokeWidth={c.w * (1 + remember * 0.25)} strokeLinecap="round" strokeLinejoin="round" opacity={c.w < 1 ? 0.6 : 0.95} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
              </g>
            );
          })}
          {/* tanks: pale shapes first, then they fill blue, nearest the ridge first */}
          {m.lakes.map((l, i) => {
            const t0 = 26 + (l.t / m.tmax) * 150;
            const a = interpolate(frame, [t0, t0 + 16], [0, 1], clamp);
            const pop = interpolate(frame, [t0, t0 + 10, t0 + 30], [0, 1, 0], clamp);
            const r = 3.2 + Math.sqrt(l.ha) * 0.55;
            return (
              <g key={i} opacity={a}>
                <circle cx={l.x} cy={l.y} r={r + 5 + pop * 9} fill={D.glow} opacity={0.4 + pop * 0.3} />
                <path d={l.d} fill={D.water} stroke={D.shore} strokeWidth={0.8} />
                <circle cx={l.x} cy={l.y} r={r} fill={D.water} stroke={D.shore} strokeWidth={1} opacity={l.ha < 12 ? 1 : 0} />
              </g>
            );
          })}
        </g>
        <g opacity={interpolate(frame, [150, 176], [0, 1], clamp)}>
          <circle cx={R[0]} cy={R[1]} r={46} fill="none" stroke={D.ink} strokeWidth={1.5} strokeDasharray="3 7" opacity={0.6} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: R[0] - 150, width: 300, top: R[1] - 80, textAlign: "center", fontFamily: mono, fontSize: 16, letterSpacing: "0.26em", color: D.ink, opacity: interpolate(frame, [150, 176], [0, 0.8], clamp) }}>THE RIDGE</div>
      <Tag x={heb[0]} y={heb[1]} bx={heb[0] - 250} by={heb[1] - 60} title="HEBBAL VALLEY" sub="RUNS NORTH" o={interpolate(frame, [330, 356], [0, 1], clamp)} right />
      <Tag x={kc[0]} y={kc[1]} bx={1330} by={950} title="KORAMANGALA VALLEY" sub="WITH CHALLAGHATTA · RUNS SOUTH-EAST" o={interpolate(frame, [420, 446], [0, 1], clamp)} />
      <Tag x={vr[0]} y={vr[1]} bx={vr[0] - 170} by={vr[1] + 150} title="VRISHABHAVATHI VALLEY" sub="RUNS SOUTH-WEST" o={interpolate(frame, [510, 536], [0, 1], clamp)} right />
      <Header name="BENGALURU" sub="RAIN, PASSED FROM TANK TO TANK" o={interpolate(frame, [10, 34], [0, 1], clamp)} />
      <Finish />
    </AbsoluteFill>
  );
};

// ============================================================ 1.9 the 1973 city
type MapData = { box: number; outline: string };
type Dots = { dots: { x: number; y: number; ha: number }[] };
const GREEN = [124, 146, 102], OPEN = [205, 192, 152], BUILT = [184, 176, 164];
export const CITY1973_FRAMES = 480;
export const City1973: React.FC<{ green?: number; built?: number; lakes?: number }> = ({ green = 68, built = 8, lakes = 207 }) => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const dots = useJson<Dots>("ch1/city1973.json");
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [img, setImg] = useState<HTMLImageElement | null>(null);
  const [handle] = useState(() => delayRender("Loading timemap"));
  useEffect(() => {
    const im = new Image();
    im.onload = () => {
      setImg(im);
      continueRender(handle);
    };
    im.onerror = (e) => cancelRender(e);
    im.src = staticFile("bengaluru/timemap.png");
  }, [handle]);
  const MAP_PX = 900, MAP_X = 150, MAP_Y = 100;
  const box = map?.box ?? 1000;

  // land cover: the old core is built, soft patches are open land, the rest is green. Shares match the numbers on screen.
  useLayoutEffect(() => {
    if (!img || !canvasRef.current) return;
    const n = box;
    const cv = document.createElement("canvas");
    cv.width = n;
    cv.height = n;
    const cx = cv.getContext("2d")!;
    cx.drawImage(img, 0, 0);
    const px = cx.getImageData(0, 0, n, n).data;
    const hist = new Float64Array(256);
    let count = 0;
    for (let i = 0; i < n * n; i++) if (px[i * 4 + 3] > 127) (hist[px[i * 4]]++, count++);
    let thr = 0, acc = 0;
    while (thr < 255 && (acc + hist[thr]) / count < built / 100) acc += hist[thr++];
    const noise = (x: number, y: number) => Math.sin(x * 0.021 + 1.3) * Math.sin(y * 0.017 + 0.4) + 0.6 * Math.sin((x + y) * 0.045) + 0.4 * Math.sin((x - 1.7 * y) * 0.03) + 0.25 * Math.sin(x * 0.11) * Math.sin(y * 0.13);
    const bins = new Float64Array(400);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const i = y * n + x;
      if (px[i * 4 + 3] > 127 && px[i * 4] > thr) bins[Math.min(399, Math.floor(((noise(x, y) + 2.3) / 4.6) * 400))]++;
    }
    const want = ((100 - built - green) / 100) * count;
    let b = 399, sum = 0;
    while (b > 0 && sum + bins[b] < want) sum += bins[b--];
    const cut = (b / 400) * 4.6 - 2.3;
    const ctx = canvasRef.current.getContext("2d")!;
    const out = ctx.createImageData(n, n);
    let s = 1234567;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const i = y * n + x;
      s = (s * 1103515245 + 12345) & 0x7fffffff;
      if (px[i * 4 + 3] <= 127) continue;
      const g = ((s & 0xff) - 128) / 128;
      const c = px[i * 4] <= thr ? BUILT : noise(x, y) > cut ? OPEN : GREEN;
      out.data[i * 4] = c[0] + g * 7;
      out.data[i * 4 + 1] = c[1] + g * 7;
      out.data[i * 4 + 2] = c[2] + g * 7;
      out.data[i * 4 + 3] = 255;
    }
    ctx.putImageData(out, 0, 0);
  }, [img, box, built, green]);

  const draw = interpolate(frame, [0, 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillIn = interpolate(frame, [18, 46], [0, 1], clamp);
  const n = dots ? Math.min(lakes, dots.dots.length) : 0;
  const counted = Math.round(interpolate(frame, [70, 300], [0, lakes], { ...clamp, easing: Easing.inOut(Easing.sin) }));
  const order = React.useMemo(() => (dots ? dots.dots.map((_, i) => i).sort((a, b) => random(`o${a}`) - random(`o${b}`)) : []), [dots]);
  const rank = React.useMemo(() => {
    const r: number[] = [];
    order.forEach((idx, k) => (r[idx] = k));
    return r;
  }, [order]);
  const numIn = interpolate(frame, [56, 74], [0, 1], clamp);
  const greenIn = interpolate(frame, [318, 344], [0, 1], clamp);
  const gCount = Math.round(interpolate(frame, [318, 356], [0, green], { ...clamp, easing: Easing.out(Easing.quad) }));
  const sc = MAP_PX / box;
  return (
    <Paper>
      <DateStamp text="1973" />
      <div style={{ position: "absolute", left: MAP_X, top: MAP_Y, width: MAP_PX, height: MAP_PX }}>
        <canvas ref={canvasRef} width={box} height={box} style={{ width: MAP_PX, height: MAP_PX, opacity: fillIn }} />
        {map && (
          <svg width={MAP_PX} height={MAP_PX} viewBox={`0 0 ${box} ${box}`} style={{ position: "absolute", left: 0, top: 0 }}>
            {dots && dots.dots.slice(0, n).map((d, i) => {
              const k = rank[i] * (lakes / n);
              if (k >= counted) return null;
              const fresh = Math.max(0, 1 - (counted - k) / 9);
              const r = (3.6 + Math.min(4.5, Math.sqrt(d.ha) * 0.42)) / sc;
              return (
                <g key={i}>
                  <circle cx={d.x} cy={d.y} r={r + (4 + fresh * 9) / sc} fill="#DDEBF2" opacity={0.55} />
                  <circle cx={d.x} cy={d.y} r={r} fill={C.water} stroke="#274C63" strokeWidth={1 / sc} />
                </g>
              );
            })}
            <InkRoads o={fillIn} mains={fillIn} orr={0} nice={0} labels={false} clipD={map.outline} k={1 / sc} id="inkroads73" />
            <path d={map.outline} fill="none" stroke={C.ink} strokeWidth={3 / sc} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </svg>
        )}
      </div>
      <div style={{ position: "absolute", left: 1150, top: 250 }}>
        <div style={{ opacity: numIn }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 240, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{counted}</div>
          <div style={{ fontFamily: sans, fontSize: 44, color: C.ink, marginTop: 22 }}>lakes and ponds</div>
        </div>
        <div style={{ opacity: greenIn, marginTop: 54, display: "flex", alignItems: "baseline", gap: 24 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 120, lineHeight: 1, color: C.green, fontVariantNumeric: "tabular-nums" }}>{gCount}%</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: C.ink }}>of the city green</div>
        </div>
        <div style={{ display: "flex", gap: 28, marginTop: 56, fontFamily: mono, fontSize: 21, color: C.mute, opacity: fillIn }}>
          {[[GREEN, "green"], [OPEN, "open land"], [BUILT, "built over"]].map(([c, label]) => (
            <div key={label as string} style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div style={{ width: 22, height: 22, borderRadius: 3, background: `rgb(${(c as number[]).join(",")})` }} />
              {label as string}
            </div>
          ))}
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{ width: 18, height: 18, borderRadius: 9, background: C.water }} />
            water
          </div>
        </div>
      </div>
    </Paper>
  );
};
