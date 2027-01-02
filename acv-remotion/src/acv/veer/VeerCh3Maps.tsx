// Veerappan Chapter III's 4 maps (Mac, 24 Dec 2026), shot list "Chapter III - The Jail - shot list v1".
//   S01  19 May 1992, night: the 2 states, 1 point of light at the foot of the hills, Ramapura.
//   S03m 9 April 1993, by day: from Palar bridge about 4 km along the forest road to Gopinatham. The spot itself is a zone, never a pin.
//   S05  the villages between Ramapura and M.M. Hills, no village named: the dark comes in from the forest, headlights along the road.
//   S15  India at night: a gold line from Mysuru to Delhi. His real way there isn't on record, so it's a plain line, not a road.
// S01 = the wide night map (VeerLocatorV2). S03m and S05 = its close-up (scripts/prep_veer_hills_v1.py), S15 = scripts/prep_veer_india_v1.py. Google Maps checks: 01 Research/Images/Google Maps checks 2026-12-24.
import React from "react";
import { Composition, Img as Pic, staticFile, useCurrentFrame } from "remotion";
import HL from "./hills.json";
import IN from "./india.json";
import { useFonts, camAt, toScreen, dPath, partial, type Cam, type P } from "./VeerLocator";
import { FPS, ramp, clamp01, useOn, MapLayers, NameBox, Beacon, Card, Shell, Journey, LayerCtx, LAYERS, GLOSS_WIDE, type Layer } from "./VeerLocatorV2";

const CX = Math.cos((12.4 * Math.PI) / 180);
const ll = (lat: number, lon: number): P => [(lon - 77.6) * 420 * CX, (12.4 - lat) * 420];
const RAMAPURA = ll(12.00367, 77.39789), MMHILLS = ll(12.0307, 77.5914), PALAR = ll(11.9538, 77.6496);
type Img = { src: string; op?: number; screen?: boolean };
export const Ground: React.FC<{ cam: Cam; ext: number[]; imgs: Img[] }> = ({ cam, ext, imgs }) => !useOn("plate") ? null : (
  <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: `translate(960px, 540px) scale(${cam.s}) translate(${-cam.c[0]}px, ${-cam.c[1]}px)` }}>
    {imgs.map((i) => <Pic key={i.src} src={staticFile(`veer/${i.src}`)} style={{ position: "absolute", left: ext[0], top: ext[1], width: ext[2] - ext[0], height: ext[3] - ext[1], opacity: i.op ?? 1, mixBlendMode: i.screen ? "screen" : undefined }} />)}
  </div>
);
export const Lines: React.FC<{ cam: Cam; lines: P[][]; op: number; w?: number; closed?: boolean }> = ({ cam, lines, op, w = 1.4, closed }) => !useOn("plate") ? null : (
  <g opacity={op}>{lines.map((l, i) => <path key={i} d={dPath(l.map((p) => toScreen(cam, p))) + (closed ? "Z" : "")} fill="none" stroke="#F2F0E9" strokeWidth={w} strokeLinejoin="round" />)}</g>
);
export const SVG: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;

// ---------------------------------------------------------------- S01
const N1 = 9 * FPS, C1: Cam[] = [{ f: 0, c: [-20, 60], s: 1.22 }, { f: N1, c: [-78, 150], s: 2.0 }];
export const VeerCh3S01: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(C1, f), at = toScreen(cam, RAMAPURA), lit = ramp(f, 24, 60);
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "19 May 1992" }]}>
      <MapLayers cam={cam} c0={C1[0].c} f={f} zoneOp={0} solidBorders cityGlow={0.85} moon={GLOSS_WIDE} names={false} />
      {layer === "all" || layer === "plate" ? <div style={{ position: "absolute", left: at[0] - 60, top: at[1] - 60, width: 120, height: 120, opacity: lit, mixBlendMode: "screen", background: "radial-gradient(circle, rgba(255,226,180,.85) 0%, rgba(255,170,84,.42) 14%, rgba(224,138,53,.16) 38%, rgba(224,138,53,0) 70%)" }} /> : null}
      <SVG><Beacon at={at} f={f} t0={52} /></SVG>
      <NameBox at={toScreen(cam, [-236, 14])} name="Karnataka" op={ramp(f, 10, 20) * 0.85} />
      <NameBox at={toScreen(cam, [118, 292])} name="Tamil Nadu" op={ramp(f, 10, 20) * 0.85} />
      <Card at={at} f={f} t0={64} title="Ramapura" sub="at the foot of the hills" dx={-62} dy={-84} />
    </Shell></LayerCtx.Provider>
  );
};

// ---------------------------------------------------------------- S03m
const N3 = 13 * FPS, C3: Cam[] = [{ f: 0, c: [27, 181], s: 35 }, { f: N3, c: [26, 184], s: 45 }];
const R4 = HL.forest_4km as P[], ALL = HL.forest_road as P[], END = R4[R4.length - 1];
export const VeerCh3S03: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(C3, f), S = (p: P) => toScreen(cam, p), e = S(END), z = ramp(f, 176, 206), r = 2.05 * cam.s;   // about 540 m either way
  const on = layer === "all" || layer === "routes";
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "9 April 1993" }]}>
      <Ground cam={cam} ext={HL.ext} imgs={[{ src: "hills_day_v3.jpg" }]} />
      <SVG>
        <Lines cam={cam} lines={HL.borders as P[][]} op={0.34} w={1.4} />
        {on ? <path d={dPath(ALL.map(S))} fill="none" stroke="#F2F0E9" strokeOpacity={0.5} strokeWidth={2.4} strokeLinejoin="round" /> : null}
        <defs><pattern id="c3h" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform={`translate(${e[0]} ${e[1]}) rotate(-38)`}><line x1="0" y1="0" x2="0" y2="12" stroke="#8fd6ca" strokeWidth="1.3" opacity="0.5" /></pattern></defs>
        {on ? <g opacity={z}><circle cx={e[0]} cy={e[1]} r={r} fill="rgba(20,60,56,.30)" /><circle cx={e[0]} cy={e[1]} r={r} fill="url(#c3h)" /><circle cx={e[0]} cy={e[1]} r={r} fill="none" stroke="#8fd6ca" strokeWidth={1.8} /></g> : null}
        {on ? <path d={dPath(partial(R4.map(S), ramp(f, 40, 190)))} fill="none" stroke="rgba(10,16,14,.55)" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" style={{ filter: "blur(3px)" }} opacity={f > 40 ? 1 : 0} /> : null}
        <Journey pts={R4} cam={cam} prog={ramp(f, 40, 190)} kind="road" />
        <Beacon at={S(PALAR)} f={f} t0={16} />
      </SVG>
      <Card at={S(PALAR)} f={f} t0={26} title="Palar bridge" sub="the forest road starts here" dx={-60} dy={86} />
      <Card at={[e[0], e[1] - r + 9]} f={f} t0={206} title="About 4 km in" sub="our reading" dx={-70} dy={-70} />
      <NameBox at={S([30.6, 178.6])} name="Kaveri" op={ramp(f, 20, 30)} dx={26} />
    </Shell></LayerCtx.Provider>
  );
};

// ---------------------------------------------------------------- S05
const N5 = 37 * FPS, C5: Cam[] = [{ f: 0, c: [-44, 158], s: 17.4 }, { f: N5, c: [-42, 156.5], s: 20.6 }];
const HR = HL.hill_road as P[], CUM = HR.reduce<number[]>((a, p, i) => (a.push(i ? a[i - 1] + Math.hypot(p[0] - HR[i - 1][0], p[1] - HR[i - 1][1]) : 0), a), []);
const on5 = (d: number): [P, number] => { let i = 1; while (i < HR.length - 1 && CUM[i] < d) i++; const k = (d - CUM[i - 1]) / (CUM[i] - CUM[i - 1] || 1), a = HR[i - 1], b = HR[i]; return [[a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], Math.atan2(b[1] - a[1], b[0] - a[0])]; };
export const VeerCh3S05: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(C5, f), S = (p: P) => toScreen(cam, p), dark = ramp(f, 96, 640), go = clamp01((f - 130) / (N5 - 130));
  const plate = layer === "all" || layer === "plate", routes = layer === "all" || layer === "routes";
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[]}>
      <Ground cam={cam} ext={HL.ext} imgs={[{ src: "hills_night_v1.jpg" }, { src: "hills_lights_v1.jpg", op: 1, screen: true }]} />
      <SVG><Lines cam={cam} lines={HL.borders as P[][]} op={0.3} /></SVG>
      {plate ? <div style={{ position: "absolute", left: -200, top: 1080 - 770 * dark, width: 2320, height: 1500, background: "linear-gradient(to bottom, rgba(4,8,7,0) 0px, rgba(4,8,7,.55) 230px, rgba(4,8,7,.90) 480px, rgba(4,8,7,.95) 100%)", transform: "rotate(-5deg)" }} /> : null}
      {routes ? <SVG>
        <defs><radialGradient id="c3l"><stop offset="0%" stopColor="#FFF6E4" stopOpacity="1" /><stop offset="22%" stopColor="#FFE2B4" stopOpacity=".75" /><stop offset="100%" stopColor="#FFB466" stopOpacity="0" /></radialGradient>
          <linearGradient id="c3b" x1="0" x2="1"><stop offset="0%" stopColor="#FFEBCB" stopOpacity=".60" /><stop offset="100%" stopColor="#FFEBCB" stopOpacity="0" /></linearGradient></defs>
        {[0, 1, 2, 3, 4, 5].map((i) => { const d = 6 + go * 58 - i * 2.3 - (i > 2 ? 3.5 : 0); if (f < 130 || d < 0.2 || d > CUM[CUM.length - 1] - 0.2) return null; const [p, a] = on5(d), s = S(p); return (
          <g key={i} transform={`translate(${s[0]} ${s[1]}) rotate(${(a * 180) / Math.PI})`} opacity={clamp01(d * 1.5)}><path d="M3 -2.5 L62 -17 L62 17 L3 2.5 Z" fill="url(#c3b)" style={{ filter: "blur(2px)" }} /><circle cx={0} cy={0} r={13} fill="url(#c3l)" opacity={.7} /><circle cx={2} cy={-2.6} r={2} fill="#FFF8EA" /><circle cx={2} cy={2.6} r={2} fill="#FFF8EA" /></g>); })}
      </SVG> : null}
      <NameBox at={S(RAMAPURA)} name="Ramapura" dx={0} dy={46} op={ramp(f, 16, 28)} />
      <NameBox at={S(MMHILLS)} name="M.M. Hills" dx={0} dy={66} op={ramp(f, 26, 38)} />
    </Shell></LayerCtx.Provider>
  );
};

// ---------------------------------------------------------------- S15
const N15 = 8 * FPS, C15: Cam[] = [{ f: 0, c: [-205, 520], s: 0.6 }, { f: N15, c: [-170, -42], s: 0.365 }];
const MY = IN.Mysuru as P, DL = IN.Delhi as P, WAY: P[] = Array.from({ length: 61 }, (_, i) => { const t = i / 60, b = 130 * 4 * t * (1 - t); return [MY[0] + (DL[0] - MY[0]) * t + b, MY[1] + (DL[1] - MY[1]) * t]; });
export const VeerCh3S15: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(C15, f), S = (p: P) => toScreen(cam, p), go = ramp(f, 22, 128);
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[]}>
      <Ground cam={cam} ext={IN.ext} imgs={[{ src: "india_night_v1.jpg" }, { src: "india_lights_v1.jpg", screen: true }]} />
      <SVG><Lines cam={cam} lines={IN.outline as P[][]} op={0.34} closed /><Journey pts={WAY} cam={cam} prog={go} kind="road" /><Beacon at={S(MY)} f={f} t0={6} /><Beacon at={S(DL)} f={f} t0={126} /></SVG>
      <NameBox at={S(MY)} name="Mysuru" dx={-24} op={ramp(f, 8, 18)} />
      <NameBox at={S(DL)} name="Delhi" dx={-24} op={ramp(f, 128, 138)} />
    </Shell></LayerCtx.Provider>
  );
};

export const RegVeerCh3Maps: React.FC = () => (
  <>{([["S01-Ramapura", VeerCh3S01, N1], ["S03m-ForestRoad", VeerCh3S03, N3], ["S05-Villages", VeerCh3S05, N5], ["S15-Delhi", VeerCh3S15, N15]] as [string, React.FC<{ layer?: Layer }>, number][]).map(([id, C, n]) =>
    LAYERS.map((l) => <Composition key={id + l} id={`VEER-CH03-${id}-v1-${l}`} component={C} defaultProps={{ layer: l }} durationInFrames={n} fps={FPS} width={1920} height={1080} />))}</>
);
