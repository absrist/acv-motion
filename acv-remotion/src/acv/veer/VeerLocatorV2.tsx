// Veerappan CH10 S05 / S15 locator v2 (2026-12-20, PC), the film's final look (CH10 redo brief v2, 5.1).
//   VEER-CH10-S05-Locator-v2  30-31 Jul 2000: Parvathamma driven about 200 km to Bengaluru that night; next morning, Chennai by air.
//   VEER-CH10-S15-Heli-v2     16 Nov 2000: two helicopters from Singampettai, HAL first, then Jakkur at 12.25 pm.
// User's notes on first cut v1: "S05 no map background", "S15 maps need a background, some routes, some textures".
// Background: scripts/prep_veer_terrain_v2.py -> public/veer/south_india_terrain_v2.jpg (real terrain hillshade, rugged
// forested hills, rivers in one flat blue, muted roads, sparse warm city lights on urban areas only, print grain).
// On top: pre-2019 state borders (DataMeet), faint state names, the gang's forest as a soft teal zone, routes in the
// approved neon golden-orange (road solid, flight dashed with a plane, helicopters twin dashed), red beacons, one-box
// cards, the neon date with no box. Labels stay fixed in screen space; the terrain moves with a little parallax.
// The S05 road = Google Maps' first route (NH 948 via Chamarajanagar, Yelandur, Malavalli, Kanakapura); the car's real
// road is not on record, so the card says "about 200 km".
import React from "react";
import { Img as Pic, AbsoluteFill, Composition, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import MAP from "./south_india.json";
import { glowDefs } from "./veerFinal";
import { useFonts, camAt, toScreen, arc, partial, dPath, PL, type P, type Cam } from "./VeerLocator";

export const FPS = 24;
export const EXT = { x0: -820, y0: -700, x1: 1640, y1: 650 }; // the terrain image's extent in map px (public/veer/south_india_terrain_v2.json)
const N = 360; // 15 s
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });

// ---------- layers (user, 22 Dec: "keep the dates layer as different ... another layer for showing map routes, another for showing
// places/name cards ... you can keep the pointers in this layer") ----------
// plate = land, water, borders, city lights, gloss, vignette, grain (MP4). dates, routes (+ the teal zone), places (names, pins,
// cards) = transparent MOVs (ProRes 4444). all = everything in one picture, for a preview. Order in Premiere: plate, routes, places, dates.
export type Layer = "all" | "plate" | "dates" | "routes" | "places";
export const LayerCtx = React.createContext<Layer>("all");
export const useOn = (k: Layer) => { const l = React.useContext(LayerCtx); return l === "all" || l === k; };
// the wide maps' gloss: a touch under the 0.58 of the zoomed ones (user, 22 Dec: "lower the gloss a little(very less) for wide shots")
export const GLOSS_WIDE = 0.48;
export const LAYERS: Layer[] = ["all", "plate", "dates", "routes", "places"];

export const NEON: React.CSSProperties = {
  position: "absolute", fontFamily: "Courier Prime", fontWeight: 700, lineHeight: 1, textTransform: "uppercase",
  color: "#FFD49A", WebkitTextStroke: "1.3px #FFA238", whiteSpace: "nowrap",
};

// ---------- the map layers (terrain image + vectors), one camera ----------
// solidBorders: plain state lines (user, 22 Dec: the dashes flicker while the map zooms). cityGlow: the towns lit like the
// Gopinatham night shot (public/veer/south_india_citylights_v1.jpg). moon: a soft moonlit gloss on the
// land and water (user, 22 Dec), a wide pool of light that slides slowly. All off by default, so the finished CH10 maps don't
// change (and 30 July 2000 had no moon).
export const MapLayers: React.FC<{ cam: Cam; c0: P; f: number; zoneOp: number; solidBorders?: boolean; cityGlow?: number; moon?: number; boxNames?: boolean; names?: boolean }> = ({ cam, c0, f, zoneOp, solidBorders = false, cityGlow = 0, moon = 0, boxNames = false, names = true }) => {
  const plate = useOn("plate"), routes = useOn("routes"), places = useOn("places");
  // parallax: the far terrain moves a few px less than the vectors (2-4 px over a whole move)
  const par: P = [Math.max(-4, Math.min(4, (cam.c[0] - c0[0]) * cam.s * 0.006)), Math.max(-4, Math.min(4, (cam.c[1] - c0[1]) * cam.s * 0.006))];
  const tIn = ramp(f, 0, 24);
  const T = (dx = 0, dy = 0) => `translate(${960 + dx}px, ${540 + dy}px) scale(${cam.s}) translate(${-cam.c[0]}px, ${-cam.c[1]}px)`;
  return (
    <>
      {plate ? <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: T(par[0], par[1]), opacity: tIn }}>
        <Pic src={staticFile("veer/south_india_terrain_v2.jpg")} style={{ position: "absolute", left: EXT.x0, top: EXT.y0, width: EXT.x1 - EXT.x0, height: EXT.y1 - EXT.y0 }} />
        {cityGlow > 0 ? <Pic src={staticFile("veer/south_india_citylights_v1.jpg")} style={{ position: "absolute", left: EXT.x0, top: EXT.y0, width: EXT.x1 - EXT.x0, height: EXT.y1 - EXT.y0, mixBlendMode: "screen", opacity: cityGlow }} /> : null}
      </div> : null}
      {plate && moon > 0 ? (() => {
        const mx = 700 + f * 0.40, my = 360 + f * 0.10; // the moon's reflection drifts across the map, about 10 px a second
        const m = `radial-gradient(ellipse 1150px 760px at ${mx}px ${my}px, rgba(0,0,0,1) 0%, rgba(0,0,0,.72) 30%, rgba(0,0,0,.34) 65%, rgba(0,0,0,.16) 100%)`;
        return (
          <>
            <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, overflow: "hidden", mixBlendMode: "screen", opacity: tIn * moon, WebkitMaskImage: m, maskImage: m }}>
              <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: T(par[0], par[1]) }}>
                <Pic src={staticFile("veer/south_india_moonsheen_v1.jpg")} style={{ position: "absolute", left: EXT.x0, top: EXT.y0, width: EXT.x1 - EXT.x0, height: EXT.y1 - EXT.y0 }} />
              </div>
            </div>
            <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, mixBlendMode: "screen", opacity: tIn * moon, background: `radial-gradient(ellipse 1000px 640px at ${mx}px ${my}px, rgba(204,237,235,.030) 0%, rgba(204,237,235,.014) 45%, rgba(204,237,235,0) 100%)` }} />
          </>
        );
      })() : null}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: tIn }}>
        <defs>
          <pattern id="v2hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)">
            <line x1="0" y1="0" x2="0" y2="12" stroke="#397F78" strokeWidth="1.2" opacity="0.45" />
          </pattern>
        </defs>
        <g transform={`translate(960 540) scale(${cam.s}) translate(${-cam.c[0]} ${-cam.c[1]})`}>
          {plate && MAP.borders.map((d, i) => <path key={`b${i}`} d={d} fill="none" stroke="#D8D7D1" strokeOpacity={0.30} strokeWidth={solidBorders ? 1.4 : 1.2} strokeDasharray={solidBorders ? undefined : "6 5"} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />)}
          {routes && MAP.zone.map((d, i) => (
            <g key={`z${i}`} opacity={zoneOp}>
              <path d={d} fill="rgba(57,127,120,.14)" />
              <path d={d} fill="url(#v2hatch)" />
              <path d={d} fill="none" stroke="#5fb3a7" strokeOpacity={0.8} strokeWidth={1.3} vectorEffect="non-scaling-stroke" />
            </g>
          ))}
        </g>
      </svg>
      {places && names && Object.entries(MAP.labels as unknown as Record<string, P>).map(([k, p]) => {
        const s = toScreen(cam, p);
        const sea = k.includes("SEA") || k.includes("BAY");
        if (boxNames) return <NameBox key={k} at={s} name={k.toLowerCase().replace(/\b[a-z]/g, (c) => c.toUpperCase()).replace(" Of ", " of ")} op={tIn * 0.8 * clamp01((s[1] - 135) / 45)} />;   // never in the date row
        return (
          <div key={k} style={{ position: "absolute", left: s[0], top: s[1], transform: "translate(-50%,-50%)", opacity: tIn * 0.9,
            fontFamily: "Courier Prime", fontWeight: 700, fontSize: sea ? 20 : 22, letterSpacing: ".38em", whiteSpace: "nowrap",
            color: sea ? "rgba(120,160,190,.40)" : "rgba(216,215,209,.34)", textShadow: "0 0 8px rgba(0,0,0,.8)" }}>{k}</div>
        );
      })}
    </>
  );
};

// ---------- a name in a small box (20 Dec: names never bare over the map). dx 0 = centred on the point (states, seas);
// otherwise beside a town's lights, never on them ----------
export const NameBox: React.FC<{ at: P; name: string; dx?: number; dy?: number; op?: number }> = ({ at, name, dx = 0, dy = 0, op = 1 }) =>
  useOn("places") ? (
    <div style={{ position: "absolute", opacity: op, left: dx >= 0 ? at[0] + dx : undefined, right: dx < 0 ? 1920 - at[0] - dx : undefined, top: at[1] + dy - 15,
      transform: dx === 0 ? "translateX(-50%)" : undefined, padding: "5px 10px 4px", borderRadius: 3, background: "rgba(17,25,23,.86)", border: "1.2px solid rgba(242,240,233,.26)",
      fontFamily: "Special Elite", fontSize: 20, lineHeight: 1, color: "#D8D7D1", whiteSpace: "nowrap" }}>{name}</div>
  ) : null;

// ---------- a town for context: a small soft dot and a quiet name ----------
export const Town: React.FC<{ at: P; name: string; op: number; dy?: number }> = ({ at, name, op, dy = -12 }) => !useOn("places") ? null : (
  <div style={{ position: "absolute", left: at[0], top: at[1], opacity: op }}>
    <div style={{ position: "absolute", left: -3, top: -3, width: 6, height: 6, borderRadius: 3, background: "#D8D7D1", boxShadow: "0 0 6px rgba(216,215,209,.6)" }} />
    <div style={{ position: "absolute", left: 10, top: dy - 11, fontFamily: "Courier Prime", fontWeight: 700, fontSize: 19, color: "rgba(216,215,209,.72)",
      letterSpacing: ".06em", whiteSpace: "nowrap", textShadow: "0 0 6px rgba(0,0,0,.95)" }}>{name}</div>
  </div>
);

// ---------- the red place beacon (as the calendar's) ----------
export const Beacon: React.FC<{ at: P; f: number; t0: number }> = ({ at, f, t0 }) => {
  const on = useOn("places");
  if (!on || f < t0) return null;
  const a = clamp01((f - t0) / 8);
  const per = 2.8 * FPS;
  const rings = [0, 1].map((i) => {
    const tt = f - t0 - 10 - (i * per) / 2;
    if (tt < 0) return null;
    const u = (tt % per) / per;
    const r = 5 + 17 * Math.sin((u * Math.PI) / 2);
    const o = (u < 0.1 ? u / 0.1 : 1 - (u - 0.1) / 0.9) * 0.95;
    return <circle key={i} cx={at[0]} cy={at[1]} r={r} fill="none" stroke="#ff3a2a" strokeWidth={1.6} opacity={o * a} />;
  });
  return (
    <g style={{ filter: "drop-shadow(0 0 3px rgba(255,40,25,.85))" }}>
      {rings}
      <circle cx={at[0]} cy={at[1]} r={5.5} fill="url(#v2Beacon)" opacity={a} />
    </g>
  );
};

// ---------- one-box card with an L leader from the place ----------
export const Card: React.FC<{ at: P; f: number; t0: number; title: string; sub: string; dx: number; dy: number; tOut?: number }> = ({ at, f, t0, title, sub, dx, dy, tOut }) => {
  const on = useOn("places");
  // tOut: the frame the card starts to fade (10 frames), for a card the camera would push off the picture
  const a = clamp01((f - t0) / 8) * (tOut === undefined ? 1 : 1 - clamp01((f - tOut) / 10));
  if (!on || a <= 0) return null;
  const [px, py] = at;
  const bx = px + dx, by = py + dy;
  const left = dx < 0;
  const down = dy > 0;
  const lead = `M${px.toFixed(1)} ${(py + (down ? 9 : -9)).toFixed(1)}L${px.toFixed(1)} ${by.toFixed(1)}L${(bx + (left ? 2 : -2)).toFixed(1)} ${by.toFixed(1)}`;
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: a }}>
        <path d={lead} stroke="rgba(242,240,233,.55)" strokeWidth={1.2} fill="none" />
      </svg>
      <div style={{ position: "absolute", left: left ? undefined : bx, right: left ? 1920 - bx : undefined, top: by - 30, opacity: a,
        transform: `translateY(${(1 - a) * 6}px)`, padding: "11px 18px 10px", borderRadius: 4,
        background: "rgba(17,25,23,.92)", border: "1.5px solid rgba(242,240,233,.42)", boxShadow: "0 4px 18px rgba(0,0,0,.45)" }}>
        <div style={{ fontFamily: "Special Elite", fontSize: 30, lineHeight: 1.1, whiteSpace: "nowrap", color: "#F2F0E9" }}>{title}</div>
        <div style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 18, letterSpacing: ".09em", textTransform: "uppercase", color: "#A8AAA5", marginTop: 7, whiteSpace: "nowrap" }}>{sub}</div>
      </div>
    </>
  );
};

// ---------- journeys in the approved neon golden-orange ----------
type Kind = "road" | "plane" | "heli";
export const Journey: React.FC<{ pts: P[]; cam: Cam; prog: number; kind: Kind; fade?: number }> = ({ pts, cam, prog, kind, fade = 1 }) => {
  const fr = useCurrentFrame();
  const on = useOn("routes");
  const sp = partial(pts.map((p) => toScreen(cam, p)), prog);
  if (!on || sp.length < 2) return null;
  const tip = sp[sp.length - 1], pre = sp[Math.max(0, sp.length - 3)];
  const ang = (Math.atan2(tip[1] - pre[1], tip[0] - pre[0]) * 180) / Math.PI;
  const dash = kind === "road" ? undefined : kind === "plane" ? "7 7" : "6 5";
  const w = kind === "road" ? 2.4 : kind === "plane" ? 2.0 : 2.2;
  const op = (kind === "plane" ? 0.82 : 1) * fade;
  const moving = prog > 0 && prog < 1;
  return (
    <g opacity={op}>
      <g style={{ filter: "url(#acvGlowLine)" }}>
        <rect x={0} y={0} width={1920} height={1080} fill="none" />
        <path d={dPath(sp)} fill="none" stroke="#FFD69A" strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dash} />
      </g>
      {kind === "road" && moving ? <circle cx={tip[0]} cy={tip[1]} r={3.4} fill="#FFF1D8" style={{ filter: "drop-shadow(0 0 5px rgba(255,170,70,1))" }} /> : null}
      {kind === "plane" && prog > 0 ? (
        <g transform={`translate(${tip[0]} ${tip[1]}) rotate(${ang}) scale(1.6)`} style={{ filter: "drop-shadow(0 0 4px rgba(255,170,70,.9))" }}>
          <path d="M9,0 L1,-1.6 L-3,-8.5 L-5,-8.5 L-2.4,-1.6 L-7,-1.4 L-8.8,-4 L-10,-4 L-9,0 L-10,4 L-8.8,4 L-7,1.4 L-2.4,1.6 L-5,8.5 L-3,8.5 L1,1.6 Z" fill="#FFE2B4" />
        </g>
      ) : null}
      {kind === "heli" && prog > 0 ? (
        <g transform={`translate(${tip[0]} ${tip[1]}) rotate(${ang}) scale(1.6)`} style={{ filter: "drop-shadow(0 0 4px rgba(255,170,70,.9))" }}>
          <ellipse cx={1} cy={0} rx={5} ry={3} fill="#FFE2B4" />
          <rect x={-11} y={-0.9} width={8} height={1.8} fill="#FFE2B4" />
          <rect x={-12} y={-3} width={1.6} height={6} fill="#FFE2B4" />
          <g transform={`rotate(${(fr * 47) % 360})`}>
            <rect x={-9} y={-0.6} width={18} height={1.2} fill="#FFF1D8" opacity={0.85} />
            <rect x={-0.6} y={-9} width={1.2} height={18} fill="#FFF1D8" opacity={0.85} />
          </g>
        </g>
      ) : null}
    </g>
  );
};

// ---------- frame: background, vignette, date and day (no box), moving grain ----------
export const Shell: React.FC<{ f: number; dates: { f: number; text: string; day?: string }[]; children: React.ReactNode }> = ({ f, dates, children }) => {
  const fadeIn = clamp01(f / 12);
  const plate = useOn("plate"), showDates = useOn("dates");
  return (
    <AbsoluteFill style={{ background: plate ? "#071C1A" : "transparent", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: 0, height: 0 }} dangerouslySetInnerHTML={{ __html: glowDefs(f) }} />
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="v2Beacon"><stop offset="0%" stopColor="#ffffff" /><stop offset="20%" stopColor="#fff3ec" /><stop offset="40%" stopColor="#ff9a80" /><stop offset="64%" stopColor="#ff3a26" /><stop offset="100%" stopColor="#d8160c" /></radialGradient>
        </defs>
      </svg>
      <AbsoluteFill style={{ opacity: fadeIn }}>{children}</AbsoluteFill>
      {plate ? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)" }} /> : null}
      {plate ? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 13% 9%, rgba(5,9,8,.55) 0%, rgba(5,9,8,.22) 22%, rgba(0,0,0,0) 40%)" }} /> : null}
      <AbsoluteFill style={{ opacity: fadeIn }}>
        {showDates && dates.map((d, i) => {
          const next = dates[i + 1];
          const op = (i === 0 ? 1 : clamp01((f - d.f) / 6)) * (next ? 1 - clamp01((f - next.f + 6) / 6) : 1);
          if (op <= 0) return null;
          return (
            <React.Fragment key={i}>
              <div style={{ ...NEON, left: 70, top: 52, fontSize: 50, letterSpacing: ".06em", filter: "url(#acvGlowDate)", opacity: op }}>{d.text}</div>
              {d.day ? <div style={{ ...NEON, right: 72, top: 62, fontSize: 30, letterSpacing: ".10em", WebkitTextStroke: "1.0px #FFA238", filter: "url(#acvGlowDay)", opacity: op }}>{d.day}</div> : null}
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      {plate ? <AbsoluteFill style={{ backgroundImage: `url(${staticFile("veer/grain.png")})`, backgroundPosition: `${(f * 37) % 256}px ${(f * 61) % 256}px`, opacity: 0.10, mixBlendMode: "overlay" }} /> : null}
    </AbsoluteFill>
  );
};

// ---------- S05: the night drive to Bengaluru, then Chennai ----------
const ROAD: P[] = (MAP as unknown as { routes: Record<string, P[]> }).routes.gaj_blr;
const S05_CAM: Cam[] = [
  { f: 0, c: [-150, 90], s: 1.45 }, { f: 72, c: [-215, 215], s: 1.85 }, { f: 96, c: [-212, 208], s: 1.85 },
  { f: 200, c: [-115, 15], s: 1.38 }, { f: 236, c: [-108, 10], s: 1.40 }, { f: 300, c: [520, -30], s: 0.95 }, { f: 360, c: [528, -32], s: 0.97 },
];
export const VeerS05LocatorV2: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  const cam = camAt(S05_CAM, f);
  const S = (k: string) => toScreen(cam, PL[k]);
  const road = ramp(f, 96, 196);
  const fly = ramp(f, 240, 300);
  return (
    <Shell f={f} dates={[{ f: 0, text: "30 July 2000", day: "DAY 1 / 108" }, { f: 232, text: "31 July 2000", day: "DAY 2 / 108" }]}>
      <MapLayers cam={cam} c0={S05_CAM[0].c} f={f} zoneOp={0.55} />
      <Town at={S("Mysuru")} name="Mysuru" op={0.85} />
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <Journey pts={ROAD} cam={cam} prog={road} kind="road" />
        <Journey pts={arc(PL.Bengaluru, PL.Chennai, -0.16)} cam={cam} prog={fly} kind="plane" />
        <Beacon at={S("Gajanur")} f={f} t0={30} />
        <Beacon at={S("Bengaluru")} f={f} t0={194} />
        <Beacon at={S("Chennai")} f={f} t0={298} />
      </svg>
      <Card at={S("Gajanur")} f={f} t0={44} title="Gajanur" sub="the farm" dx={60} dy={86} />
      <Card at={S("Bengaluru")} f={f} t0={200} title="Bengaluru" sub="about 200 km, that night" dx={-60} dy={-70} />
      <Card at={S("Chennai")} f={f} t0={304} title="Chennai" sub="the next morning, by air" dx={-60} dy={92} />
    </Shell>
  );
};

// ---------- S15: two helicopters home, 16 Nov ----------
const S15_CAM: Cam[] = [
  { f: 0, c: [40, 250], s: 1.75 }, { f: 40, c: [40, 252], s: 1.9 }, { f: 170, c: [30, 40], s: 1.3 },
  { f: 230, c: [28, 30], s: 1.32 }, { f: 330, c: [15, -215], s: 2.0 }, { f: 360, c: [15, -218], s: 2.04 },
];
export const VeerS15HeliV2: React.FC<{ v3?: boolean; layer?: Layer }> = ({ v3 = false, layer = "all" }) => {
  useFonts();
  const f = useCurrentFrame();
  const cam = camAt(S15_CAM, f);
  const S = (k: string) => toScreen(cam, PL[k]);
  const h1 = ramp(f, 40, 200), h2 = ramp(f, 52, 212), hop = ramp(f, 236, 284);
  const twinOff = 6 / cam.s; // the two helicopters fly side by side, about 6 px apart on screen
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "16 November 2000" }]}>
      <MapLayers cam={cam} c0={S15_CAM[0].c} f={f} zoneOp={0.5} solidBorders={v3} cityGlow={v3 ? 1 : 0} moon={v3 ? GLOSS_WIDE : 0} boxNames={v3} />
      {v3 ? <><NameBox at={S("Erode")} name="Erode" dx={-34 * cam.s} dy={6} op={clamp01((1030 - S("Erode")[1]) / 45)} /><NameBox at={S("Mettur")} name="Mettur" dx={-27 * cam.s} dy={2} /></>
        : <><Town at={S("Erode")} name="Erode" op={0.8} dy={16} /><Town at={S("Mettur")} name="Mettur" op={0.8} /></>}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <Journey pts={arc(PL.Singampettai, PL.HAL, 0.10, twinOff)} cam={cam} prog={h1} kind="heli" fade={1 - ramp(f, 236, 262) * 0.35} />
        <Journey pts={arc(PL.Singampettai, PL.HAL, 0.10, -twinOff)} cam={cam} prog={h2} kind="heli" fade={1 - ramp(f, 236, 262) * 0.35} />
        <Journey pts={arc(PL.HAL, PL.Jakkur, 0.25)} cam={cam} prog={hop} kind="heli" />
        <Beacon at={S("Singampettai")} f={f} t0={8} />
        <Beacon at={S("HAL")} f={f} t0={204} />
        <Beacon at={S("Jakkur")} f={f} t0={284} />
      </svg>
      <Card at={S("Singampettai")} f={f} t0={18} title="Singampettai" sub="the school ground" dx={60} dy={80} tOut={190} />
      <Card at={S("HAL")} f={f} t0={208} title="HAL airport" sub="Bengaluru, first" dx={70} dy={64} />
      <Card at={S("Jakkur")} f={f} t0={288} title="Jakkur aerodrome" sub="12.25 pm" dx={-70} dy={-58} />
    </Shell></LayerCtx.Provider>
  );
};

export const RegVeerLocatorV2: React.FC = () => (
  <>
    <Composition id="VEER-CH10-S05-Locator-v2" component={VeerS05LocatorV2} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S15-Heli-v2" component={VeerS15HeliV2} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    {LAYERS.map((l) => <Composition key={l} id={`VEER-CH10-S15-Heli-v3-${l}`} component={VeerS15HeliV2} defaultProps={{ v3: true, layer: l }} durationInFrames={N} fps={FPS} width={1920} height={1080} />)}
  </>
);
