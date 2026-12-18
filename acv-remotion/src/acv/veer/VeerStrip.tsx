// Veerappan CH10 S09: the 108-day strip, the clock of the kidnap (overnight 2026-12-19). It comes back four times,
// 8 s each; every return slides along the strip from where the last one stopped. Same look as the S05/S15 locator
// (ChatGPT's palette: amber lit spans, white-hot red pins, typewriter tags, the boxed amber date).
//   VEER-CH10-S09a  30 Jul - 24 Aug: the kidnap, missions 1 and 2
//   VEER-CH10-S09b  29 Aug - 28 Sep: the court's stay, the 31 Aug deal, the radio news that ends it, mission 4, Nagappa
//   VEER-CH10-S09c  14 - 16 Oct: mission 5, Govindaraj freed
//   VEER-CH10-S09d   7 - 14 Nov: the Supreme Court's ruling, mission 6, day 108
// Day 1 = 30 Jul 2000; 16 Oct = day 79 (Rediff's count), 14 Nov = day 108. Dates and missions: the research doc
// "Rajkumar Kidnap - How It Happened v1" (The emissaries' trips; The release). Missions span from leaving Chennai to
// coming back out, as reported.
import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, useCurrentFrame } from "remotion";
import { useFonts, Pin, Tag, DateBox, Frame } from "./VeerLocator";

const FPS = 24;
const N = 192; // 8 s
const CELL = 34; // px per day
const SY = 640; // the strip's centre line
const ANCHOR = 1440; // where the current day sits on screen (a whole return's days stay in frame)
type P = [number, number];

const MONTHS: [number, string][] = [[1, "JULY"], [3, "AUGUST"], [34, "SEPTEMBER"], [64, "OCTOBER"], [95, "NOVEMBER"]];
const MISSIONS: [number, number, number][] = [[1, 4, 13], [2, 18, 26], [3, 31, 39], [4, 53, 63], [5, 77, 79], [6, 105, 108]];
type Ev = { d: number; text: string; sub: string; dy: number; seg: number };
const EVENTS: Ev[] = [
  { d: 1, text: "The kidnap", sub: "30 July, Gajanur", dy: -250, seg: 0 },
  { d: 31, text: "The Supreme Court stays the release", sub: "29 August", dy: -262, seg: 1 },
  { d: 33, text: "A deal, in the forest", sub: "31 August", dy: 52, seg: 1 },
  { d: 34, text: "He hears of the stay on the radio", sub: "1 September: the deal dies", dy: 150, seg: 1 },
  { d: 60.5, text: "Nagappa escapes", sub: "the night of 27-28 September", dy: -262, seg: 1 },
  { d: 79, text: "Govindaraj is freed", sub: "16 October", dy: -262, seg: 2 },
  { d: 101, text: "The Supreme Court rules", sub: "7 November: no release for the detainees", dy: -262, seg: 3 },
  { d: 108, text: "Rajkumar is freed", sub: "the night of 14 November", dy: 52, seg: 3 },
];
// camera: the current day over time, per return (frame, day)
const KEYS: [number, number][][] = [
  [[0, 1], [30, 1], [150, 26], [191, 26]],
  [[0, 26], [24, 26], [96, 34], [168, 61], [191, 61]],
  [[0, 61], [24, 61], [150, 79], [191, 79]],
  [[0, 79], [20, 79], [100, 101], [170, 108], [191, 108]],
];
const DATES: { d: number; text: string; day: string }[][] = [
  [{ d: 1, text: "30 July 2000", day: "DAY 1 OF 108" }, { d: 4, text: "2 August 2000", day: "DAY 4 OF 108" },
   { d: 18, text: "16 August 2000", day: "DAY 18 OF 108" }, { d: 26, text: "24 August 2000", day: "DAY 26 OF 108" }],
  [{ d: 26, text: "24 August 2000", day: "DAY 26 OF 108" }, { d: 31, text: "29 August 2000", day: "DAY 31 OF 108" },
   { d: 34, text: "1 September 2000", day: "DAY 34 OF 108" }, { d: 53, text: "20 September 2000", day: "DAY 53 OF 108" },
   { d: 60.5, text: "28 September 2000", day: "DAY 61 OF 108" }],
  [{ d: 61, text: "28 September 2000", day: "DAY 61 OF 108" }, { d: 77, text: "14 October 2000", day: "DAY 77 OF 108" },
   { d: 79, text: "16 October 2000", day: "DAY 79 OF 108" }],
  [{ d: 79, text: "16 October 2000", day: "DAY 79 OF 108" }, { d: 101, text: "7 November 2000", day: "DAY 101 OF 108" },
   { d: 105, text: "11 November 2000", day: "DAY 105 OF 108" }, { d: 108, text: "14 November 2000", day: "DAY 108 OF 108" }],
];

const dayAt = (seg: number, f: number) => {
  const K = KEYS[seg];
  return interpolate(f, K.map((k) => k[0]), K.map((k) => k[1]), {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic),
  });
};
// the first frame at which the camera's day reaches d (0 if it already has at the start)
const crossing = (seg: number, d: number) => {
  for (let f = 0; f < N; f++) if (dayAt(seg, f) >= d - 0.5) return f;
  return N + 1;
};

const Strip: React.FC<{ seg: number }> = ({ seg }) => {
  const f = useCurrentFrame();
  const day = dayAt(seg, f);
  const X = (d: number) => ANCHOR + (d - day) * CELL;
  const cells = [];
  for (let d = 1; d <= 108; d++) {
    const x = X(d);
    if (x < -60 || x > 1980) continue;
    const past = d <= day + 0.5;
    const now = Math.abs(d - day) < 0.5;
    cells.push(
      <rect key={d} x={x - 13} y={SY - 28} width={26} height={56} rx={3}
        fill={past ? (now ? "rgba(255,181,71,.55)" : "rgba(244,163,64,.16)") : "rgba(232,229,220,.025)"}
        stroke={past ? "rgba(244,163,64,.62)" : "rgba(232,229,220,.2)"} strokeWidth={1.4}
        style={now ? { filter: "drop-shadow(0 0 6px rgba(255,170,70,.8))" } : undefined} />
    );
    if (d % 10 === 0 || d === 108 || d === 1) {
      cells.push(
        <text key={`n${d}`} x={x} y={SY + 62} textAnchor="middle" fill="rgba(232,229,220,.55)" fontFamily="Courier Prime" fontWeight={700} fontSize={19}>{d}</text>
      );
    }
  }
  const months = MONTHS.map(([d, name], i) => {
    const x = X(d) - CELL / 2;
    if (x < -400 || x > 1980) return null;
    const short = i === 0; // July has only two days here: its name goes left of the August line
    const tx = short ? X(MONTHS[1][0]) - CELL / 2 - 12 : x + 12;
    return (
      <g key={name}>
        <line x1={x} y1={SY - 120} x2={x} y2={SY + 40} stroke="rgba(232,229,220,.28)" strokeWidth={1.2} strokeDasharray="4 5" />
        <text x={tx} y={SY - 98} textAnchor={short ? "end" : "start"} fill="rgba(232,229,220,.62)" fontFamily="Special Elite" fontSize={26} letterSpacing=".3em">{name}</text>
      </g>
    );
  });
  // missions: a lit amber span above the cells, drawn as the camera's day passes it
  const spans = MISSIONS.map(([m, a, b]) => {
    const prog = Math.max(0, Math.min(1, (day + 0.5 - a) / Math.max(1, b - a + 0.5)));
    if (prog <= 0) return null;
    const x0 = X(a) - 13, x1 = x0 + (X(b) + 13 - x0) * prog;
    return (
      <g key={m}>
        <line x1={x0} y1={SY - 50} x2={x1} y2={SY - 50} stroke="rgba(244,163,64,.35)" strokeWidth={14} strokeLinecap="round" style={{ filter: "blur(6px)" }} />
        <line x1={x0} y1={SY - 50} x2={x1} y2={SY - 50} stroke="#ffcf8a" strokeWidth={3.2} strokeLinecap="round"
          style={{ filter: "drop-shadow(0 0 2px rgba(244,163,64,.95)) drop-shadow(0 0 7px rgba(244,163,64,.55))" }} />
        <text x={x0} y={SY - 66} fill="#ffb547" fontFamily="Courier Prime" fontWeight={700} fontSize={20} letterSpacing=".08em"
          style={{ filter: "drop-shadow(0 0 4px rgba(244,140,40,.6))" }}>MISSION {m}</text>
      </g>
    );
  });
  // events: this return's events get a pulsing pin and a tag; earlier ones stay as small quiet dots
  const evs = EVENTS.map((e, i) => {
    const at: P = [X(e.d), SY];
    if (at[0] < -40 || at[0] > 1960) return null;
    if (e.seg < seg) return <circle key={i} cx={at[0]} cy={at[1]} r={4} fill="#ff5a46" opacity={0.75} style={{ filter: "drop-shadow(0 0 4px rgba(255,40,25,.8))" }} />;
    if (e.seg > seg) return null;
    return <Pin key={i} at={at} f={f} start={crossing(seg, e.d)} />;
  });
  // a tag starts just right of its dot, but stays inside the frame: a long one parks at the right edge until its dot
  // has slid under it (widths measured on the stills: Special Elite 30 px ~16.5 px a letter, Courier Prime 22 px ~13.7)
  const tags = EVENTS.filter((e) => e.seg === seg).map((e, i) => {
    const w = Math.max(e.text.length * 17.5 + 30, 26 + 24 + e.sub.length * 14);
    const left = Math.max(40, Math.min(X(e.d) + 18, 1880 - w));
    return <Tag key={i} at={[left - 26, SY]} f={f} start={crossing(seg, e.d) + 4} text={e.text} sub={e.sub} dy={e.dy} />;
  });
  const dates = DATES[seg].map((d, i) => ({ f: i === 0 ? 0 : crossing(seg, d.d), text: d.text, day: d.day }));
  return (
    <Frame f={f} total={N} top={<DateBox f={f} dates={dates} />}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 55% 55%, #0f241f 0%, #081310 70%, #050a09 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <radialGradient id="whitehot" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#ffffff" /><stop offset="20%" stopColor="#fff3ec" /><stop offset="40%" stopColor="#ff9a80" />
            <stop offset="64%" stopColor="#ff3a26" /><stop offset="100%" stopColor="#d8160c" />
          </radialGradient>
        </defs>
        {months}
        {cells}
        {spans}
        {evs}
      </svg>
      {tags}
    </Frame>
  );
};

const mk = (seg: number): React.FC => () => {
  useFonts();
  return <Strip seg={seg} />;
};
export const VeerS09a = mk(0);
export const VeerS09b = mk(1);
export const VeerS09c = mk(2);
export const VeerS09d = mk(3);

export const RegVeerStrip: React.FC = () => (
  <>
    <Composition id="VEER-CH10-S09a" component={VeerS09a} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09b" component={VeerS09b} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09c" component={VeerS09c} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-CH10-S09d" component={VeerS09d} durationInFrames={N} fps={FPS} width={1920} height={1080} />
  </>
);
