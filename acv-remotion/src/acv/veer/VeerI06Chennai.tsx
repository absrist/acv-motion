// Veerappan Chapter I, I-06 (Mac, 2026-12-20): morning, 31 Jul 2000. Krishna flies to Chennai with Parvathamma to meet
// M. Karunanidhi (research doc "Rajkumar Kidnap - How It Happened v1", step 9; Frontline). Built from the approved CH10
// locator v2 parts (VeerLocatorV2.tsx: night terrain, dotted borders, neon gold route, red beacons, one-box cards,
// neon date with no box), so it matches the film's other maps. Follows the newspaper page (HyperFrames acv_news).
// 16 s = 14 s + 1 s handles. No source numbers on screen.
import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { useFonts, camAt, toScreen, arc, PL, type Cam } from "./VeerLocator";
import { FPS, ramp, MapLayers, Town, NameBox, Beacon, Card, Shell, Journey, LayerCtx, LAYERS, GLOSS_WIDE, type Layer } from "./VeerLocatorV2";

const N = 16 * FPS;
const CAM: Cam[] = [
  { f: 0, c: [-40, -122], s: 1.55 }, { f: 60, c: [-30, -118], s: 1.53 },
  { f: 200, c: [500, -28], s: 0.98 }, { f: N, c: [528, -32], s: 1.02 },
];

export const VeerI06ChennaiMap: React.FC<{ v2?: boolean; layer?: Layer }> = ({ v2 = false, layer = "all" }) => {
  useFonts();
  const f = useCurrentFrame();
  const cam = camAt(CAM, f);
  const S = (k: string) => toScreen(cam, PL[k]);
  const fly = ramp(f, 72, 196);
  return (
    <LayerCtx.Provider value={layer}><Shell f={f} dates={[{ f: 0, text: "31 July 2000", day: "DAY 2 / 108" }]}>
      <MapLayers cam={cam} c0={CAM[0].c} f={f} zoneOp={0.45} solidBorders={v2} cityGlow={v2 ? 1 : 0} moon={v2 ? GLOSS_WIDE : 0} boxNames={v2} />
      {v2 ? <NameBox at={S("Mysuru")} name="Mysuru" dx={43 * cam.s} dy={6} /> : <Town at={S("Mysuru")} name="Mysuru" op={0.8} />}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <Journey pts={arc(PL.Bengaluru, PL.Chennai, -0.16)} cam={cam} prog={fly} kind="plane" />
        <Beacon at={S("Bengaluru")} f={f} t0={20} />
        <Beacon at={S("Chennai")} f={f} t0={194} />
      </svg>
      <Card at={S("Bengaluru")} f={f} t0={30} title="Bengaluru" sub="the morning after" dx={-60} dy={-70} />
      <Card at={S("Chennai")} f={f} t0={204} title="Chennai" sub="to meet M. Karunanidhi" dx={-60} dy={92} />
    </Shell></LayerCtx.Provider>
  );
};

export const RegVeerI06Chennai: React.FC = () => (
  <>
    <Composition id="VEER-CH01-I06-Chennai-v1" component={VeerI06ChennaiMap} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    {LAYERS.map((l) => <Composition key={l} id={`VEER-CH01-I06-Chennai-v2-${l}`} component={VeerI06ChennaiMap} defaultProps={{ v2: true, layer: l }} durationInFrames={N} fps={FPS} width={1920} height={1080} />)}
  </>
);
