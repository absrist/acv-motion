// Veerappan, version 9 (PC, 2 Jan 2027): the 2 maps the user asked for in the answers of 2 January. Same night map as I-06, II S14 and III S15 (VeerLocatorV2, VeerCh3Maps).
//   VI   "119 people. 64 of them were from Tamil Nadu." (was: 119 dots; user: "lets show something better than dots")   11 s
//   IX   Karnataka's Chief Minister flies to Delhi and asks for commandos; Tamil Nadu's: "if necessary" (was: a telephone, then lorries)   17 s
// Sources: task force's count, 1997. Krishna in New Delhi, 27 Nov 2000 (The Tribune, 28 Nov 2000; no direct quote, so no quotation marks). Karunanidhi, Chennai, 20 Nov 2000 (The Tribune, 21 Nov 2000; only "if necessary" is a quote).
// His real way to Delhi isn't on record, so it's a plain curved line, not a road. Layers: plate, routes, places, dates.
import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import IN from "./india.json";
import TN from "./tamil_nadu.json";
import { useFonts, camAt, toScreen, type Cam, type P } from "./VeerLocator";
import { FPS, ramp, useOn, MapLayers, NameBox, Beacon, Shell, Journey, LayerCtx, LAYERS, GLOSS_WIDE, type Layer } from "./VeerLocatorV2";
import { Ground, Lines, SVG } from "./VeerCh3Maps";

const SHADOW = "0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55)";
const Big: React.FC<{ x: number; y: number; n: string; lines: string[]; op: number; size?: number }> = ({ x, y, n, lines, op, size = 190 }) => !useOn("places") || op <= 0 ? null : (
  <div style={{ position: "absolute", left: x, top: y, opacity: op, transform: `translateY(${(1 - op) * 8}px)` }}>
    <div style={{ fontFamily: "Special Elite", fontSize: size, lineHeight: 0.92, color: "#F2F0E9", textShadow: SHADOW }}>{n}</div>
    {lines.map((l, i) => <div key={i} style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 30, lineHeight: 1.28, letterSpacing: ".09em", textTransform: "uppercase", whiteSpace: "nowrap", color: i ? "#C3C5BF" : "#F2F0E9", textShadow: SHADOW, marginTop: i ? 0 : 12 }}>{l}</div>)}
  </div>
);
const Said: React.FC<{ x: number; y: number; words: string[]; who: string; rows: string[]; op: number }> = ({ x, y, words, who, rows, op }) => !useOn("places") || op <= 0 ? null : (
  <div style={{ position: "absolute", left: x, top: y, opacity: op, transform: `translateY(${(1 - op) * 8}px)`, padding: "22px 32px 18px", borderRadius: 4, background: "rgba(17,25,23,.90)", border: "1.5px solid rgba(242,240,233,.42)", boxShadow: "0 4px 18px rgba(0,0,0,.42)" }}>
    {words.map((w, i) => <div key={i} style={{ fontFamily: "Special Elite", fontSize: 50, lineHeight: 1.2, color: "#F2F0E9", whiteSpace: "nowrap" }}>{w}</div>)}
    <div style={{ width: 64, height: 3, background: "#F2F0E9", opacity: 0.75, borderRadius: 2, margin: "14px 0 13px" }} />
    <div style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 27, letterSpacing: ".09em", textTransform: "uppercase", color: "#F2F0E9", whiteSpace: "nowrap" }}>{who}</div>
    {rows.map((w, i) => <div key={i} style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 24, lineHeight: 1.3, letterSpacing: ".085em", textTransform: "uppercase", color: "#B9BBB5", whiteSpace: "nowrap", marginTop: i ? 0 : 5 }}>{w}</div>)}
  </div>
);

// ---------------------------------------------------------------- VI: 119 and 64
const NA = 11 * FPS, CA: Cam[] = [{ f: 0, c: [170, 92], s: 0.985 }, { f: NA, c: [118, 108], s: 1.05 }];
export const VeerV9Count: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(CA, f), lit = ramp(f, 118, 150);
  const plate = layer === "all" || layer === "plate", g = `translate(960 540) scale(${cam.s}) translate(${-cam.c[0]} ${-cam.c[1]})`;
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "1997" }]}>
      <MapLayers cam={cam} c0={CA[0].c} f={f} zoneOp={0} solidBorders cityGlow={0.9} moon={GLOSS_WIDE} names={false} />
      {plate ? <div style={{ position: "absolute", inset: 0, background: "linear-gradient(90deg, rgba(4,9,8,.80) 0%, rgba(4,9,8,.62) 20%, rgba(4,9,8,.22) 38%, rgba(4,9,8,0) 52%)", opacity: ramp(f, 40, 66) }} /> : null}
      <SVG>
        {plate ? <g transform={g} opacity={lit}>{TN.tn.map((d, i) => <g key={i}>
          <path d={d} fill="rgba(255,190,118,.17)" />
          <path d={d} fill="none" stroke="#FFC98A" strokeOpacity={0.28} strokeWidth={9} strokeLinejoin="round" vectorEffect="non-scaling-stroke" style={{ filter: "blur(4px)" }} />
          <path d={d} fill="none" stroke="#FFE3BC" strokeOpacity={0.85} strokeWidth={2} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
        </g>)}</g> : null}
      </SVG>
      <NameBox at={toScreen(cam, [-150, -330])} name="Karnataka" op={ramp(f, 14, 26) * 0.9} />
      <NameBox at={toScreen(cam, [520, 60])} name="Tamil Nadu" op={ramp(f, 14, 26) * 0.9 * (1 - ramp(f, 118, 130))} />
      <Big x={120} y={430} n="119" lines={["people killed by his gang", "the task force’s count"]} op={ramp(f, 60, 72)} />
      <Big x={1130} y={462} n="64" lines={["of them from Tamil Nadu"]} op={ramp(f, 132, 144)} size={170} />
    </Shell></LayerCtx.Provider>
  );
};

// ---------------------------------------------------------------- IX: the 2 Chief Ministers
const q = (lat: number, lon: number): P => [(lon - 79) * 100 * Math.cos((22 * Math.PI) / 180), (22 - lat) * 100];      // the projection of india.json
const BLR = q(12.9716, 77.5946), MAS = q(13.0827, 80.2707), DEL = IN.Delhi as P;
const WAY: P[] = Array.from({ length: 61 }, (_, i) => { const t = i / 60, b = -120 * 4 * t * (1 - t); return [BLR[0] + (DEL[0] - BLR[0]) * t + b, BLR[1] + (DEL[1] - BLR[1]) * t]; });
const NB = 17 * FPS, CB: Cam[] = [{ f: 0, c: [-60, 700], s: 0.74 }, { f: 84, c: [-62, 690], s: 0.72 }, { f: 190, c: [96, 110], s: 0.415 }, { f: NB, c: [100, 104], s: 0.428 }];
export const VeerV9Delhi: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts(); const f = useCurrentFrame(), cam = camAt(CB, f), S = (p: P) => toScreen(cam, p), go = ramp(f, 104, 184), two = ramp(f, 244, 256);
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "November 2000" }]}>
      <Ground cam={cam} ext={IN.ext} imgs={[{ src: "india_night_v1.jpg" }, { src: "india_lights_v1.jpg", screen: true }]} />
      <SVG><Lines cam={cam} lines={IN.outline as P[][]} op={0.34} closed /><Journey pts={WAY} cam={cam} prog={go} kind="road" /><Beacon at={S(BLR)} f={f} t0={20} /><Beacon at={S(DEL)} f={f} t0={182} /><Beacon at={S(MAS)} f={f} t0={236} /></SVG>
      <NameBox at={S(BLR)} name="Bengaluru" dx={-24} op={ramp(f, 24, 34)} />
      <NameBox at={S(DEL)} name="New Delhi" dx={-24} op={ramp(f, 184, 194)} />
      <NameBox at={S(MAS)} name="Chennai" dx={24} op={ramp(f, 238, 248)} />
      <Said x={1150} y={176} words={["Asks Delhi for commandos"]} who="S. M. Krishna" rows={["Chief Minister of Karnataka", "27 November 2000"]} op={ramp(f, 196, 208)} />
      <Said x={1150} y={700} words={["“…if necessary”"]} who="M. Karunanidhi" rows={["Chief Minister of Tamil Nadu", "on help from Delhi, 20 November 2000"]} op={two} />
    </Shell></LayerCtx.Provider>
  );
};

export const RegVeerV9Maps: React.FC = () => (
  <>{([["VEER-V9-CH06-Count", VeerV9Count, NA], ["VEER-V9-CH09-Delhi", VeerV9Delhi, NB]] as [string, React.FC<{ layer?: Layer }>, number][]).map(([id, C, n]) =>
    LAYERS.map((l) => <Composition key={id + l} id={`${id}-v1-${l}`} component={C} defaultProps={{ layer: l }} durationInFrames={n} fps={FPS} width={1920} height={1080} />))}</>
);
