// Veerappan Chapter II, S14 (PC, 24 Dec 2026): the 2 states and the forest on their border, the night of 31 July 2000.
// For "He was too scared, he said later. And he didn't trust the police of either state." (0:52-1:01), between the 2 telephone shots.
// Same night map as I-06 and S15 (VeerLocatorV2's parts). No zone and no pin: on 31 July nobody knew where they were. 12 s = about 9 s + spare. Layers: plate, routes (the state line lights up), places, dates.
import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import MAP from "./south_india.json";
import { useFonts, camAt, toScreen, PL, type Cam, type P } from "./VeerLocator";
import { FPS, ramp, clamp01, useOn, MapLayers, NameBox, Beacon, Shell, LayerCtx, LAYERS, GLOSS_WIDE, type Layer } from "./VeerLocatorV2";

const N = 12 * FPS;
const CAM: Cam[] = [{ f: 0, c: [400, -100], s: 0.94 }, { f: N, c: [-150, 235], s: 1.9 }];

export const Border: React.FC<{ cam: Cam; op: number }> = ({ cam, op }) => !useOn("routes") ? null : (
  <g transform={`translate(960 540) scale(${cam.s}) translate(${-cam.c[0]} ${-cam.c[1]})`} opacity={op}>
    {MAP.borders.map((d, i) => <path key={i} d={d} fill="none" stroke="#F2F0E9" strokeOpacity={0.62} strokeWidth={1.8} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />)}
  </g>
);

export const VeerCh2TwoStates: React.FC<{ layer?: Layer }> = ({ layer = "all" }) => {
  useFonts();
  const f = useCurrentFrame();
  const cam = camAt(CAM, f);
  const at = (p: P) => toScreen(cam, p);
  const box = (t0: number) => clamp01((f - t0) / 8);
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "31 July 2000", day: "DAY 2 / 108" }]}>
      <MapLayers cam={cam} c0={CAM[0].c} f={f} zoneOp={0} solidBorders cityGlow={1} moon={GLOSS_WIDE} names={false} />
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}><Border cam={cam} op={ramp(f, 104, 134)} /><Beacon at={at(PL.Chennai)} f={f} t0={12} /></svg>
      <NameBox at={at(PL.Chennai)} name="Chennai" dx={-46} dy={34} op={box(18) * (1 - clamp01((f - 84) / 12))} />
      <NameBox at={at([-172, 182])} name="The forest" dx={0} op={box(72)} />
      <NameBox at={at([-300, 126])} name="Karnataka police" dx={0} op={box(118)} />
      <NameBox at={at([-128, 366])} name="Tamil Nadu police" dx={0} op={box(134)} />
    </Shell></LayerCtx.Provider>
  );
};

export const RegVeerCh2TwoStates: React.FC = () => (
  <>{LAYERS.map((l) => <Composition key={l} id={`VEER-CH02-S14-TwoStates-v1-${l}`} component={VeerCh2TwoStates} defaultProps={{ layer: l }} durationInFrames={N} fps={FPS} width={1920} height={1080} />)}</>
);
