// Scene 3.3 rebuilt on the Bengaluru map (user, 2026-12-16): instead of 100 squares, the city itself fills in.
//  CH03-S03-BuiltMap  the 1973 paper map; concrete spreads year by year at exactly the share on screen, small
//                     houses, blocks and towers pop up, roads draw in as their areas are built, lost lakes go.
// Texts and numbers are the same as CH03-S03-BuiltSteps. Drawing shared with HyperFrames: growthDraw.js.
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { Easing, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "../theme";
import { InkRoads } from "../GMap";
import { clamp, useJson } from "../Ch1Maps";
import { Bld, Road, TM, TOWER, drawBuildings, drawRoads, drawTowerScene, landImage, levelForShare, prepTimemap, prepTowerScene, towerLabels, towerNames } from "./growthDraw";

const io = Easing.inOut(Easing.cubic);
const STEPS: [number, number][] = [[1973, 8.05], [1999, 35.51], [2005, 48.52], [2014, 69.42], [2022, 86.63]];
const STEP_T = [40, 190, 330, 470, 610];
export const BUILTMAP_FRAMES = 840;
type MapData = { box: number; outline: string; lakes: { d: string }[] };
type Lakes = { lakes: { x: number; y: number; ha: number; lost: number; k: number }[] };
type Growth = { roads: Road[]; bld: Bld[]; east?: { bld: Bld[]; trees: number[][]; plots: number[][] } };

const useTM = () => {
  const [tm, setTm] = useState<TM | null>(null);
  const [handle] = useState(() => delayRender("Loading timemap"));
  useEffect(() => {
    const im = new Image();
    im.onload = () => { setTm(prepTimemap(im)); continueRender(handle); };
    im.onerror = (e) => cancelRender(e);
    im.src = staticFile("bengaluru/timemap.png");
  }, [handle]);
  return tm;
};

export const BuiltMap: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const lk = useJson<Lakes>("ch3/ch3.json");
  const gr = useJson<Growth>("ch3/growth.json");
  const tm = useTM();
  // ---- the numbers, exactly as in BuiltSteps
  let pct = 0, year = 1973;
  for (let i = 0; i < STEPS.length; i++) {
    const prev = i === 0 ? 0 : STEPS[i - 1][1];
    const u = interpolate(frame, [STEP_T[i], STEP_T[i] + 60], [0, 1], { ...clamp, easing: io });
    if (u > 0) (pct = prev + (STEPS[i][1] - prev) * u, year = STEPS[i][0]);
  }
  // continuous year for the ring roads (roads follow the year)
  let yearF = 1973;
  for (let i = 1; i < STEPS.length; i++) if (pct > STEPS[i - 1][1]) yearF = STEPS[i - 1][0] + ((Math.min(pct, STEPS[i][1]) - STEPS[i - 1][1]) / (STEPS[i][1] - STEPS[i - 1][1])) * (STEPS[i][0] - STEPS[i - 1][0]);
  const orr = interpolate(yearF, [1996, 2003], [0, 1], clamp);
  const nice = interpolate(yearF, [2004, 2012], [0, 1], clamp);
  const textIn = interpolate(frame, [0, 30], [0, 1], clamp);
  const draw = interpolate(frame, [0, 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillIn = interpolate(frame, [12, 40], [0, 1], clamp);
  const W = 620, tx = (y: number) => ((y - 1973) / (2022 - 1973)) * W;
  const end = interpolate(frame, [700, 726], [0, 1], clamp);

  const MAP_PX = 900, MAP_X = 150, MAP_Y = 100, box = map?.box ?? 1000, sc = MAP_PX / box;
  const thr = tm ? levelForShare(tm.cum, Math.max(0.0001, pct / 100)) : 0;
  const landRef = useRef<HTMLCanvasElement>(null);
  const topRef = useRef<HTMLCanvasElement>(null);
  const roadRef = useRef<HTMLCanvasElement>(null);
  const R = 2; // buildings and roads drawn at 2x, shown at 900 px
  useLayoutEffect(() => {
    if (!tm || !landRef.current) return;
    const ctx = landRef.current.getContext("2d")!;
    ctx.putImageData(landImage(tm, thr, ctx.createImageData(tm.n, tm.n)), 0, 0);
  }, [tm, thr]);
  useLayoutEffect(() => {
    if (!gr || !topRef.current || !roadRef.current) return;
    const T = { s: sc * R, ox: 0, oy: 0, lw: R, bs: R };
    const rc = roadRef.current.getContext("2d")!;
    rc.clearRect(0, 0, MAP_PX * R, MAP_PX * R);
    rc.save();
    if (map) { rc.setTransform(T.s, 0, 0, T.s, 0, 0); rc.clip(new Path2D(map.outline)); rc.setTransform(1, 0, 0, 1, 0, 0); }
    drawRoads(rc, gr.roads, thr, T);
    rc.restore();
    const ctx = topRef.current.getContext("2d")!;
    ctx.clearRect(0, 0, MAP_PX * R, MAP_PX * R);
    drawBuildings(ctx, gr.bld, thr, T, { px: 1.25 });
  }, [gr, thr, sc, map]);
  // lakes: the 114 lost ones go when the concrete reaches them (all gone by 2022)
  const lakeLv = useMemo(() => {
    if (!tm || !lk) return [];
    const cap = levelForShare(tm.cum, 0.84);
    return lk.lakes.map((l) => (l.lost ? Math.min(tm.lvl[Math.round(l.y) * tm.n + Math.round(l.x)] || cap, cap) : 999));
  }, [tm, lk]);

  return (
    <Paper>
      <DateStamp text={String(year)} />
      <div style={{ position: "absolute", left: MAP_X, top: MAP_Y, width: MAP_PX, height: MAP_PX }}>
        <canvas ref={landRef} width={tm?.n ?? 1000} height={tm?.n ?? 1000} style={{ position: "absolute", width: MAP_PX, height: MAP_PX, opacity: fillIn }} />
        <canvas ref={roadRef} width={MAP_PX * R} height={MAP_PX * R} style={{ position: "absolute", width: MAP_PX, height: MAP_PX, opacity: fillIn }} />
        <canvas ref={topRef} width={MAP_PX * R} height={MAP_PX * R} style={{ position: "absolute", width: MAP_PX, height: MAP_PX, opacity: fillIn }} />
        {map && lk && (
          <svg width={MAP_PX} height={MAP_PX} viewBox={`0 0 ${box} ${box}`} style={{ position: "absolute", left: 0, top: 0 }}>
            <InkRoads o={fillIn} mains={fillIn} orr={orr} nice={nice} labels niceAt={[77.54, 12.858]} clipD={map.outline} k={1 / sc} halo="#E3D9C5" id="inkroadsBM" />
            {lk.lakes.map((l, i) => {
              const a = Math.max(0, Math.min(1, (thr - lakeLv[i]) / 6)); // 0 water, 1 gone
              if (a >= 1) return null;
              const r = (3.6 + Math.min(4.5, Math.sqrt(l.ha) * 0.42)) / sc;
              return (
                <g key={i} opacity={fillIn * (1 - a)}>
                  <circle cx={l.x} cy={l.y} r={r + 3 / sc} fill="#DDEBF2" opacity={0.55} />
                  <circle cx={l.x} cy={l.y} r={r * (1 - 0.3 * a)} fill={C.water} stroke="#274C63" strokeWidth={1 / sc} />
                </g>
              );
            })}
            <path d={map.outline} fill="none" stroke={C.ink} strokeWidth={3 / sc} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </svg>
        )}
      </div>
      <div style={{ position: "absolute", left: 1130, top: 240, opacity: textIn }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>BUILT OVER</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 14, marginTop: 6 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 230, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{pct < 10 ? pct.toFixed(0) : pct.toFixed(1)}</div>
          <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 110, color: C.ink }}>%</div>
        </div>
        <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 20 }}>of the city&apos;s land</div>
        <div style={{ display: "flex", alignItems: "center", gap: 22, marginTop: 26, fontFamily: mono, fontSize: 20, color: C.mute }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, background: `rgb(178,171,160)`, border: "1px solid rgba(30,27,24,0.35)", boxSizing: "border-box", display: "inline-block" }} />built</span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}><span style={{ width: 18, height: 18, background: "rgb(124,146,102)", border: "1px solid rgba(30,27,24,0.35)", boxSizing: "border-box", display: "inline-block" }} />everything else</span>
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

// ---------------------------------------------------------------- scene 3.10 on the map
//  CH03-S10-TowerMap  close on east Bengaluru (between Bellandur and Varthur): a tower rises on an empty plot,
//                     water, road and drain reach out from it and stop short; the camera pulls back and more towers
//                     come, each with its stubs. Labels and end line as in CH03-S10-TowerLines.
export const TOWERMAP_FRAMES = TOWER.frames;
const LABEL_OFF: Record<string, [number, number]> = { w: [-70, 0], r: [-70, 0], d: [20, 34] };
export const TowerMap: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<MapData>("bengaluru/map.json");
  const gr = useJson<Growth>("ch3/growth.json");
  const scene = useMemo(() => (map && gr ? prepTowerScene(map, gr) : null), [map, gr]);
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    if (!scene || !ref.current) return;
    const ctx = ref.current.getContext("2d")!;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    drawTowerScene(ctx, scene, frame);
  }, [scene, frame]);
  const endText = interpolate(frame, [560, 586], [0, 1], clamp);
  return (
    <Paper>
      <canvas ref={ref} width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }} />
      {towerNames(frame).map((a) => (
        <div key={a.n} style={{ position: "absolute", left: a.x - 150, top: a.y - 11, width: 300, textAlign: "center", fontFamily: mono, fontSize: 17, letterSpacing: "0.22em", color: "#6B6257", opacity: a.o, textShadow: "0 0 4px #EFE6D6, 0 0 8px #EFE6D6" }}>{a.n}</div>
      ))}
      {towerLabels(frame).map((l) =>
        l.text === "?" ? (
          <div key={l.k} style={{ position: "absolute", left: l.x - 30, top: l.y - 30, width: 60, textAlign: "center", fontFamily: serif, fontWeight: 700, fontSize: 40, lineHeight: "60px", color: C.rust, opacity: l.o }}>?</div>
        ) : (
          <div key={l.k} style={{ position: "absolute", left: l.x - 100 + LABEL_OFF[l.side!][0], top: l.y - 12 + LABEL_OFF[l.side!][1], width: 200, textAlign: "center", fontFamily: mono, fontSize: 20, letterSpacing: "0.26em", color: l.col, opacity: l.o, textShadow: "0 0 4px #EFE6D6, 0 0 10px #EFE6D6" }}>{l.text}</div>
        ),
      )}
      <div style={{ position: "absolute", left: 0, right: 0, top: 880, height: 200, background: "linear-gradient(rgba(239,230,214,0), rgba(239,230,214,0.92) 45%)", opacity: endText }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 930, textAlign: "center", fontFamily: sans, fontSize: 38, color: C.ink, opacity: endText }}>
        Every new tower needs all three. <span style={{ color: C.rust }}>The towers came first.</span>
      </div>
    </Paper>
  );
};
