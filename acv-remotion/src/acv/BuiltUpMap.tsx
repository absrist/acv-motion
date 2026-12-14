// CH00 built-up graphic: Bengaluru's real outline (OSM), today's lakes (stay blue),
// concrete spreading from the old pete. The concrete share on the map matches the number.
// Data: public/bengaluru/map.json + timemap.png, made by ACV-CLAUDE-Tools\scripts\prep_bengaluru_map.py
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Easing, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, DateStamp, Paper, mono, sans, serif } from "./theme";
import { InkRoads } from "./GMap";

type MapData = { box: number; outline: string; lakes: { d: string; ha: number }[]; city_km2: number };
type Grid = { level: Uint8Array; inside: Uint8Array; grain: Uint8Array; cdf: Float64Array; n: number };

const LAND = [124, 146, 102];
const CONC = [184, 176, 164];
const EDGE = [150, 132, 112];

// Measured built-up share of BBMP (Landsat, Random Forest): Ramachandra, Mondal, Setturu, Aithal 2023,
// Adv. Environ. Eng. Res. 4(4), doi:10.21926/aeer.2304052, Table 5. The press "93.3% in 2023" is not in the paper.
const MEASURED: [number, number][] = [
  [1973, 8.05],
  [1999, 35.51],
  [2005, 48.52],
  [2014, 69.42],
  [2022, 86.63],
];

// timing (frames at 24 fps)
const DRAW = [0, 30];
const FILL_IN = [18, 42];
const CHANGE = [48, 192];
export const BUILTUP_MAP_FRAMES = 240;

const MAP_PX = 900; // shown size of the 1000 px map box
const MAP_X = 150;
const MAP_Y = 100;

function hexToRgb(rgb: number[]) {
  return rgb;
}

export const BuiltUpMap: React.FC = () => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [map, setMap] = useState<MapData | null>(null);
  const [grid, setGrid] = useState<Grid | null>(null);
  const [handle] = useState(() => delayRender("Loading Bengaluru map"));

  useEffect(() => {
    Promise.all([
      fetch(staticFile("bengaluru/map.json")).then((r) => r.json()),
      new Promise<HTMLImageElement>((res, rej) => {
        const img = new Image();
        img.onload = () => res(img);
        img.onerror = rej;
        img.src = staticFile("bengaluru/timemap.png");
      }),
    ])
      .then(([m, img]) => {
        const box = (m as MapData).box;
        const cv = document.createElement("canvas");
        cv.width = box;
        cv.height = box;
        const cx = cv.getContext("2d")!;
        cx.drawImage(img, 0, 0);
        const px = cx.getImageData(0, 0, box, box).data;
        const n = box * box;
        const level = new Uint8Array(n);
        const inside = new Uint8Array(n);
        const grain = new Uint8Array(n);
        const hist = new Float64Array(256);
        let count = 0;
        let s = 1234567;
        for (let i = 0; i < n; i++) {
          level[i] = px[i * 4];
          inside[i] = px[i * 4 + 3] > 127 ? 1 : 0;
          s = (s * 1103515245 + 12345) & 0x7fffffff;
          grain[i] = s & 0xff;
          if (inside[i]) {
            hist[level[i]]++;
            count++;
          }
        }
        const cdf = new Float64Array(256);
        let acc = 0;
        for (let l = 0; l < 256; l++) {
          acc += hist[l];
          cdf[l] = acc / count;
        }
        setMap(m as MapData);
        setGrid({ level, inside, grain, cdf, n: box });
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [handle]);

  // years run evenly; the share follows IISc's measured values (straight lines between them)
  const p = interpolate(frame, CHANGE, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const yearF = MEASURED[0][0] + p * (MEASURED[MEASURED.length - 1][0] - MEASURED[0][0]);
  const pct = interpolate(yearF, MEASURED.map((m) => m[0]), MEASURED.map((m) => m[1]));
  const year = Math.round(yearF);

  useLayoutEffect(() => {
    if (!grid || !canvasRef.current) return;
    const { level, inside, grain, cdf, n } = grid;
    // threshold level whose share of the city equals the number on screen
    let thr = 0;
    while (thr < 255 && cdf[thr] < pct / 100) thr++;
    const ctx = canvasRef.current.getContext("2d")!;
    const img = ctx.createImageData(n, n);
    const d = img.data;
    for (let i = 0; i < n * n; i++) {
      if (!inside[i]) continue;
      const l = level[i];
      const g = (grain[i] - 128) / 128;
      let c: number[];
      let k: number;
      if (l <= thr) {
        c = thr - l < 3 && p > 0 && p < 1 ? EDGE : CONC; // a darker fresh edge while it grows
        k = 10;
      } else {
        c = LAND;
        k = 6;
      }
      const o = i * 4;
      d[o] = c[0] + g * k;
      d[o + 1] = c[1] + g * k;
      d[o + 2] = c[2] + g * k;
      d[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }, [grid, pct, p]);

  const draw = interpolate(frame, DRAW, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) });
  const fillIn = interpolate(frame, FILL_IN, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const textIn = interpolate(frame, [26, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const box = map?.box ?? 1000;
  const sc = MAP_PX / box;

  return (
    <Paper>
      <DateStamp text={String(year)} />
      {/* map */}
      <div style={{ position: "absolute", left: MAP_X, top: MAP_Y, width: MAP_PX, height: MAP_PX }}>
        <canvas ref={canvasRef} width={box} height={box} style={{ width: MAP_PX, height: MAP_PX, opacity: fillIn }} />
        {map && (
          <svg width={MAP_PX} height={MAP_PX} viewBox={`0 0 ${box} ${box}`} style={{ position: "absolute", left: 0, top: 0 }}>
            <g opacity={fillIn}>
              {map.lakes.map((l, i) => (
                <path key={i} d={l.d} fill={C.water} />
              ))}
            </g>
            <InkRoads o={fillIn} mains={fillIn} orr={(yearF - 1996) / 6} nice={(yearF - 2006) / 6} clipD={map.outline} k={1 / sc} halo="#EFE6D6" />
            <path d={map.outline} fill="none" stroke={C.ink} strokeWidth={3 / sc} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </svg>
        )}
      </div>
      {/* number and words */}
      <div style={{ position: "absolute", left: 1150, top: 300, opacity: textIn }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 240, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{Math.round(pct)}%</div>
        <div style={{ fontFamily: sans, fontSize: 44, color: C.ink, marginTop: 26 }}>of Bengaluru built over</div>
        <div style={{ display: "flex", gap: 30, marginTop: 44, fontFamily: mono, fontSize: 22, color: C.mute }}>
          <Chip rgb={LAND} label="green land" />
          <Chip rgb={CONC} label="built over" />
          <Chip hex={C.water} label="lakes today" />
        </div>
        <Timeline yearF={yearF} />
      </div>
    </Paper>
  );
};

// thin 1973–2022 line; a dot for each measured year fills in when the count passes it
const Timeline: React.FC<{ yearF: number }> = ({ yearF }) => {
  const W = 620;
  const y0 = MEASURED[0][0];
  const y1 = MEASURED[MEASURED.length - 1][0];
  const x = (y: number) => ((y - y0) / (y1 - y0)) * W;
  return (
    <div style={{ position: "relative", width: W, height: 70, marginTop: 56 }}>
      <div style={{ position: "absolute", left: 0, top: 9, width: W, height: 2, background: "rgba(30,27,24,0.15)" }} />
      <div style={{ position: "absolute", left: 0, top: 9, width: x(yearF), height: 2, background: C.rust }} />
      {MEASURED.map(([y]) => {
        const on = yearF >= y - 0.01;
        return (
          <div key={y} style={{ position: "absolute", left: x(y) - 7, top: 3 }}>
            <div style={{ width: 14, height: 14, borderRadius: 7, boxSizing: "border-box", border: `2px solid ${on ? C.rust : "rgba(30,27,24,0.35)"}`, background: on ? C.rust : C.paper }} />
            <div style={{ position: "absolute", top: 24, left: -20, width: 54, textAlign: "center", fontFamily: mono, fontSize: 18, color: on ? C.ink : C.mute }}>{y}</div>
          </div>
        );
      })}
    </div>
  );
};

const Chip: React.FC<{ rgb?: number[]; hex?: string; label: string }> = ({ rgb, hex, label }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
    <div style={{ width: 22, height: 22, borderRadius: 3, background: hex ?? `rgb(${hexToRgb(rgb!).join(",")})` }} />
    {label}
  </div>
);
