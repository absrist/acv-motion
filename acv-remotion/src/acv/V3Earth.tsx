// Google Earth HD close-ups (2026-12-12, user said yes): one still box, the years dissolve one into the next, a year scale under it.
//   CH03-S02b-BellandurEarth  25 s  Bellandur lake and the Outer Ring Road, 2009 to 2026 (10 years)
//   CH03-S02c-VarthurEarth    19 s  Varthur lake, fields turning into city, 2009 to 2025 (7 years)
// Stills: Google Earth web historical imagery, straight down, labels off (ACV-CLAUDE-Tools\scripts\earth_history.mjs),
// colour-matched across years (scripts\timelapse\tl_earth_grade.py). Google's own faint marks stay on the imagery.
// Credit in the description: Imagery (c) Google and its providers. Nothing moves inside the box; the frame carries the motion.
import React from "react";
import { Composition, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ARC, ArchiveBox, ArchiveStage } from "./V2Archive";
import { mono } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ioSine = Easing.inOut(Easing.sin);
const FIRST = 72, STEP = 48, XF = 16, HOLD = 96;
const framesFor = (n: number) => FIRST + (n - 1) * STEP + HOLD;

type Spec = { dir: string; years: number[]; place: string };
const at = (f: number, n: number) => {
  const k = Math.floor((f - FIRST) / STEP);
  if (f < FIRST || k < 0) return { i: 0, mix: 0 };
  if (k >= n - 1) return { i: n - 1, mix: 0 };
  return { i: k, mix: ioSine(Math.min(1, (f - FIRST - k * STEP) / XF)) };
};

const Stills: React.FC<{ s: Spec; w: number; h: number }> = ({ s, w, h }) => {
  const f = useCurrentFrame();
  const { i, mix } = at(f, s.years.length);
  const st: React.CSSProperties = { position: "absolute", left: 1, top: 1, width: w, height: h };
  const src = (k: number) => staticFile(`archive/${s.dir}/${s.years[k]}.png`);
  return (
    <>
      <Img src={src(i)} style={st} />
      {mix > 0 && mix < 1 && <Img src={src(i + 1)} style={{ ...st, opacity: mix }} />}
      {mix >= 1 && <Img src={src(i + 1)} style={st} />}
    </>
  );
};

const Scale: React.FC<{ s: Spec; x: number; y: number; w: number; start: number }> = ({ s, x, y, w, start }) => {
  const f = useCurrentFrame();
  const t = f - start;
  if (t < 0) return null;
  const Y = s.years, y0 = Y[0], y1 = Y[Y.length - 1];
  const draw = Easing.inOut(Easing.cubic)(interpolate(t, [10, 40], [0, 1], clamp));
  const lab = ioSine(interpolate(t, [30, 46], [0, 1], clamp));
  const X = (yr: number) => x + ((yr - y0) / (y1 - y0)) * w;
  const { i, mix } = at(f, Y.length);
  const yNow = Y[i] + (i < Y.length - 1 ? (Y[i + 1] - Y[i]) * mix : 0);
  const shownUpTo = Y[i + (mix >= 0.5 ? 1 : 0)] ?? y1;
  const all = Array.from({ length: y1 - y0 + 1 }, (_, k) => y0 + k);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <line x1={x} y1={y} x2={x + w * draw} y2={y} stroke={ARC.white} strokeOpacity={0.3} strokeWidth={1.1} />
      <line x1={x} y1={y} x2={X(yNow)} y2={y} stroke={ARC.white} strokeOpacity={0.75 * lab} strokeWidth={1.6} />
      {all.map((yr) => {
        const key = Y.includes(yr);
        if (X(yr) > x + w * draw + 0.5) return null;
        const passed = yr <= shownUpTo;
        return <line key={yr} x1={X(yr)} y1={y - (key ? 7 : 3.5)} x2={X(yr)} y2={y + (key ? 7 : 3.5)} stroke={ARC.white} strokeOpacity={(key ? (passed ? 0.85 : 0.45) : 0.28) * Math.max(lab, 0.6)} strokeWidth={key ? 1.6 : 1} />;
      })}
      <g opacity={lab}>
        <path d={`M${X(yNow) - 6},${y - 17}L${X(yNow) + 6},${y - 17}L${X(yNow)},${y - 9}Z`} fill={ARC.white} />
        <text x={x} y={y + 30} fill={ARC.dim} fontFamily={mono} fontSize={15} letterSpacing="0.2em">{y0}</text>
        <text x={x + w} y={y + 30} fill={ARC.dim} fontFamily={mono} fontSize={15} letterSpacing="0.2em" textAnchor="end">{y1}</text>
      </g>
    </svg>
  );
};

const EarthBox: React.FC<{ s: Spec }> = ({ s }) => {
  const f = useCurrentFrame();
  const start = 8;
  const B = 14, PW = 1600, PH = 900;
  const W = PW + 2 * B, H = PH + 2 * B;
  const X = (1920 - W) / 2, Y = 40;
  const { i, mix } = at(f, s.years.length);
  const year = s.years[i + (mix >= 0.5 ? 1 : 0)] ?? s.years[s.years.length - 1];
  return (
    <ArchiveStage light="230,236,255">
      <ArchiveBox id={s.dir} x={X} y={Y} w={W} h={H} at={start} border={B} grade="none" grain={0.05} content={<Stills s={s} w={PW} h={PH} />} label={{ place: s.place, date: String(year) }} fontSize={19} />
      <Scale s={s} x={X + 120} y={Y + H + 52} w={W - 240} start={start} />
    </ArchiveStage>
  );
};

const BELLANDUR: Spec = { dir: "earth_bellandur", years: [2009, 2012, 2014, 2016, 2017, 2018, 2020, 2022, 2024, 2026], place: "BELLANDUR LAKE, BENGALURU" };
const VARTHUR: Spec = { dir: "earth_varthur", years: [2009, 2011, 2013, 2015, 2017, 2023, 2025], place: "VARTHUR LAKE, BENGALURU" };
export const BellandurEarth: React.FC = () => <EarthBox s={BELLANDUR} />;
export const VarthurEarth: React.FC = () => <EarthBox s={VARTHUR} />;

const size = { fps: 24, width: 1920, height: 1080 };
export const RegEarth: React.FC = () => (
  <>
    <Composition id="CH03-S02b-BellandurEarth" component={BellandurEarth} durationInFrames={framesFor(BELLANDUR.years.length)} {...size} />
    <Composition id="CH03-S02c-VarthurEarth" component={VarthurEarth} durationInFrames={framesFor(VARTHUR.years.length)} {...size} />
  </>
);
