// Review round 2 (2026-12-11). See V2_BRIEF.md.
// Illustrated paper-look shots, drawn in SVG: ink line with a slight wobble, flat fills printed a little off-register, paper grain.
//  CH07-S03-UnderCity-v2   cross-section under a drawn city: rain soaks in, then concrete, run-off, a falling water table, deeper wells
//  CH07-S06-Borewells-v2   one borewell in cross-section (pump runs dry), then 139 small wellheads, 69 turn dry
//  CH08-S01-Monsoon-v2     a rain cloud over the city thins out month by month beside two rain gauges: 55 cm normal, 31 cm in 2026
import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, mono, sans, serif } from "./theme";
import { clamp } from "./Ch1Maps";
import { fade } from "./Ch5";

const io = Easing.inOut(Easing.cubic);
const ios = Easing.inOut(Easing.sin);
const ALARM = "#C4281C";
const INK = C.ink;
const WATER = "#6D9EBF";
const WLINE = "#2F6A90";
const GLASS = "#B4C6CB";
const LIT = "#F4C552";
const CONC = "#CFC8BA";
const rr = (k: string, a: number, b: number) => a + random(k) * (b - a);
const ip = (f: number, a: number, b: number, from = 0, to = 1, easing: (n: number) => number = io) => interpolate(f, [a, b], [from, to], { ...clamp, easing });
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const n1 = (v: number) => Math.round(v * 10) / 10;
const ptsD = (pts: [number, number][], close = false) => pts.map((p, i) => `${i ? "L" : "M"}${n1(p[0])},${n1(p[1])}`).join("") + (close ? "Z" : "");
// a rectangle drawn as four pen strokes that overshoot the corners a little
const skRectD = (x: number, y: number, w: number, h: number, k: string, o = 3) => {
  const r = (i: number) => n1(rr(k + i, 0.2, 1) * o), j = (i: number) => n1(rr(k + "j" + i, -0.6, 0.6));
  return `M${x - r(0)},${y + j(0)}L${x + w + r(1)},${y + j(1)}M${x + w + j(2)},${y - r(2)}L${x + w + j(3)},${y + h + r(3)}M${x + w + r(4)},${y + h}L${x - r(5)},${y + h}M${x + j(4)},${y + h + r(6)}L${x + j(5)},${y - r(7)}`;
};
const mk = () => {
  const els: React.ReactNode[] = [];
  const push = (e: React.ReactElement) => { els.push(React.cloneElement(e, { key: els.length })); };
  return { els, push };
};

// ---------------------------------------------------------------- paper, patterns, filters
const Defs: React.FC = () => (
  <defs>
    <filter id="wob" filterUnits="userSpaceOnUse" x={-400} y={-200} width={2800} height={1600}>
      <feTurbulence type="fractalNoise" baseFrequency="0.013" numOctaves={2} seed={7} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={5.5} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="wobS" filterUnits="userSpaceOnUse" x={-400} y={-200} width={2800} height={1600}>
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={2} seed={3} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={3} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="wobT" filterUnits="userSpaceOnUse" x={-400} y={-200} width={2800} height={1600}>
      <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves={2} seed={5} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={1.7} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="speck" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves={2} seed={4} />
      <feColorMatrix type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.12  0 0 0 0 0.09  9 0 0 0 -5.4" />
    </filter>
    <filter id="speckL" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.3" numOctaves={2} seed={9} />
      <feColorMatrix type="matrix" values="0 0 0 0 0.96  0 0 0 0 0.92  0 0 0 0 0.84  0 9 0 0 -5.5" />
    </filter>
    <filter id="blotch" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.012 0.02" numOctaves={3} seed={21} />
      <feColorMatrix type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.17  0 0 0 0 0.1  2.4 0 0 0 -1.05" />
    </filter>
    <pattern id="h45" width={5.5} height={5.5} patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1={0} y1={2.7} x2={5.5} y2={2.7} stroke={INK} strokeWidth={0.85} /></pattern>
    <pattern id="h45w" width={9} height={9} patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><line x1={0} y1={4.5} x2={9} y2={4.5} stroke={INK} strokeWidth={0.8} /></pattern>
    <pattern id="h135" width={6} height={6} patternUnits="userSpaceOnUse" patternTransform="rotate(-42)"><line x1={0} y1={3} x2={6} y2={3} stroke={INK} strokeWidth={0.8} /></pattern>
    <pattern id="hred" width={9} height={9} patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1={0} y1={4.5} x2={9} y2={4.5} stroke={ALARM} strokeWidth={2.6} opacity={0.55} /></pattern>
    <pattern id="hv" width={4} height={4} patternUnits="userSpaceOnUse"><line x1={2} y1={0} x2={2} y2={4} stroke={INK} strokeWidth={0.7} /></pattern>
    <pattern id="dots" width={5} height={5} patternUnits="userSpaceOnUse" patternTransform="rotate(22)"><circle cx={2.5} cy={2.5} r={0.95} fill={INK} /></pattern>
    <pattern id="tile" width={6} height={7} patternUnits="userSpaceOnUse"><path d="M0,0V7M0,6.5Q3,8.5 6,6.5" stroke={INK} strokeWidth={0.7} fill="none" /></pattern>
    <pattern id="brick" width={10} height={6} patternUnits="userSpaceOnUse"><path d="M0,0H10M0,3H10M2,0V3M7,3V6" stroke={INK} strokeWidth={0.55} fill="none" /></pattern>
    <pattern id="grid" width={11} height={15} patternUnits="userSpaceOnUse"><path d="M0.5,0V15M0,0.5H11" stroke={INK} strokeWidth={0.8} fill="none" /></pattern>
  </defs>
);

const PaperX: React.FC<{ children?: React.ReactNode; wash?: React.ReactNode }> = ({ children, wash }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`pg${Math.floor(frame / 2)}`) * 1000);
  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <filter id="pxMot" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.003 0.0045" numOctaves={3} seed={11} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.36  0 0 0 0 0.2  1.8 0 0 0 -0.72" />
        </filter>
        <rect width={1920} height={1080} filter="url(#pxMot)" opacity={0.4} />
      </svg>
      {wash}
      {children}
      {/* paper fibres and a light "dry ink" break-up over everything, then vignette and grain */}
      <svg width={1920} height={1080} style={{ position: "absolute", mixBlendMode: "multiply" }}>
        <filter id="pxFib" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.01 0.75" numOctaves={2} seed={5} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.33  0 0 0 0 0.22  0 2.6 0 0 -1.12" />
        </filter>
        <rect width={1920} height={1080} filter="url(#pxFib)" opacity={0.16} />
      </svg>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <filter id="pxDry" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves={3} seed={17} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.94  0 0 0 0 0.9  0 0 0 0 0.84  0 0 3.2 0 -1.75" />
        </filter>
        <rect width={1920} height={1080} filter="url(#pxDry)" opacity={0.13} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 56%, rgba(40,25,10,0.3) 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.11, mixBlendMode: "multiply" }}>
        <svg width="100%" height="100%">
          <filter id={`gx${seed}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#gx${seed})`} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Stamp: React.FC<{ text: string; chip?: number }> = ({ text, chip = 0 }) => (
  <div style={{ position: "absolute", left: 96, top: 80, fontFamily: mono, fontSize: 30, letterSpacing: 4, color: C.rust }}>
    <div style={{ position: "absolute", left: -18, top: -10, right: -16, bottom: -10, background: "rgba(244,237,224,0.94)", border: "1.5px solid rgba(30,27,24,0.7)", opacity: chip }} />
    <span style={{ position: "relative" }}>{text}</span>
  </div>
);

// ---------------------------------------------------------------- city kit (each piece is drawn with its base at y = 0, x from 0)
type Lt = { x: number; y: number; w: number; h: number; k: string; plain?: boolean };
type Piece = { art: React.ReactNode; lights: Lt[]; w: number; h: number };

const winEl = (x: number, y: number, w: number, h: number, shut = false) => (
  <g>
    <rect x={x + 1.6} y={y + 1.2} width={w} height={h} fill={GLASS} />
    {shut && <rect x={x + 1.6} y={y + 1.2} width={w} height={h} fill="#A58A68" />}
    <rect x={x} y={y} width={w} height={h} fill="none" stroke={INK} strokeWidth={1.2} />
    <path d={shut ? `M${x + w / 2},${y}v${h}M${x + 2},${y + 3}h${w / 2 - 4}m4,0h${w / 2 - 4}M${x + 2},${y + 6}h${w / 2 - 4}m4,0h${w / 2 - 4}` : `M${x + w / 2},${y}v${h}M${x},${n1(y + h * 0.38)}h${w}M${x + 2},${y + h - 3}l3,-3`} stroke={INK} strokeWidth={0.7} fill="none" />
    <path d={`M${x - 2},${y + h + 1.6}h${w + 4}`} stroke={INK} strokeWidth={1.5} />
  </g>
);
const roofTank = (x: number, y: number, col = "#3B3733") => (
  <g>
    <path d={`M${x},${y}v-5M${x + 12},${y}v-5M${x - 1},${y - 5}h14`} stroke={INK} strokeWidth={1.1} fill="none" />
    <rect x={x - 1} y={y - 20} width={14} height={15} rx={3} fill={col} stroke={INK} strokeWidth={1.2} />
    <path d={`M${x},${y - 15}h12M${x},${y - 11}h12`} stroke="#EFE6D6" strokeWidth={0.7} opacity={0.45} fill="none" />
    <path d={`M${x + 2},${y - 20}q4,-4 8,0`} stroke={INK} strokeWidth={1.1} fill={col} />
  </g>
);
const roofDish = (x: number, y: number) => (
  <g>
    <path d={`M${x},${y}v-6`} stroke={INK} strokeWidth={1.2} />
    <path d={`M${x - 7},${y - 12}q8,10 12,-3z`} fill="#DADDD9" stroke={INK} strokeWidth={1.1} strokeLinejoin="round" />
    <path d={`M${x - 1},${y - 9}l5,-8`} stroke={INK} strokeWidth={0.8} />
  </g>
);
const roofSolar = (x: number, y: number) => (
  <g>
    <path d={`M${x},${y}l16,-9v-2l-16,9z`} fill="#56646E" stroke={INK} strokeWidth={1} strokeLinejoin="round" />
    <rect x={x + 10} y={y - 17} width={12} height={5} rx={2.5} fill="#D9DCD9" stroke={INK} strokeWidth={1} />
    <path d={`M${x + 3},${y}v-3M${x + 14},${y}v-8`} stroke={INK} strokeWidth={0.9} />
  </g>
);

const pcApartment = (k: string, w: number, floors: number, fh: number, col: string, opt: { balc?: boolean; shop?: boolean; stilt?: boolean; roof?: number } = {}): Piece => {
  const h = floors * fh, { els, push } = mk(), lights: Lt[] = [];
  const sw = Math.round(w * 0.15), fw = w - sw;
  push(<rect x={3} y={-h + 2.5} width={w} height={h} fill={col} />);
  push(<rect x={fw} y={-h} width={sw} height={h} fill="url(#h45)" opacity={0.5} />);
  for (let i = 0; i < 8; i++) { const sx = rr(k + "st" + i, 4, fw - 4); push(<line x1={sx} y1={-h + 2} x2={sx + rr(k + "sx" + i, -1, 1)} y2={-h + rr(k + "sy" + i, 12, 60)} stroke="#6B6257" strokeWidth={1.8} opacity={0.15} />); }
  const cols = Math.max(2, Math.round((fw - 8) / 25)), cw = (fw - 8) / cols;
  for (let f = 0; f < floors; f++) {
    const fy = -h + f * fh, ground = f === floors - 1;
    if (f > 0) push(<line x1={0} y1={fy} x2={fw} y2={fy} stroke={INK} strokeWidth={0.7} opacity={0.5} />);
    for (let c = 0; c < cols; c++) {
      const cx = n1(4 + c * cw + cw / 2), id = `${k}w${f}_${c}`;
      if (ground && opt.shop) {
        const sx = n1(cx - cw / 2 + 2), sW = n1(cw - 4);
        push(<g>
          <rect x={sx + 1.5} y={fy + 10} width={sW} height={fh - 10} fill={c % 2 ? "#9FB0A8" : "#BBA98E"} />
          <rect x={sx} y={fy + 9} width={sW} height={fh - 9} fill="none" stroke={INK} strokeWidth={1.1} />
          <path d={Array.from({ length: Math.floor((fh - 11) / 3) }, (_, i) => `M${sx},${fy + 12 + i * 3}h${sW}`).join("")} stroke={INK} strokeWidth={0.5} opacity={0.6} fill="none" />
          <path d={`M${sx - 1},${fy + 9}l-3,6h${sW + 8}l-3,-6z`} fill={c % 2 ? "#B4502F" : "#E4CC96"} stroke={INK} strokeWidth={1} strokeLinejoin="round" />
        </g>);
        continue;
      }
      if (ground && opt.stilt) {
        push(<g>
          <rect x={n1(cx - cw / 2 + 3)} y={fy + 5} width={n1(cw - 6)} height={fh - 5} fill="#5B544C" opacity={0.75} />
          <rect x={n1(cx - cw / 2 + 3)} y={fy + 5} width={n1(cw - 6)} height={fh - 5} fill="url(#h45)" opacity={0.5} />
          <path d={`M${n1(cx - cw / 2 + 3)},${fy + 5}h${n1(cw - 6)}`} stroke={INK} strokeWidth={1.2} />
        </g>);
        continue;
      }
      const balc = !!opt.balc && c % 3 === 1;
      if (balc) {
        const dy = n1(fy + fh * 0.2), dh = n1(fh * 0.64), by = n1(fy + fh * 0.84), ry = n1(fy + fh * 0.5);
        push(<g>
          <rect x={cx - 6 + 1.5} y={dy + 1} width={12} height={dh} fill={GLASS} />
          <rect x={cx - 6} y={dy} width={12} height={dh} fill="none" stroke={INK} strokeWidth={1.1} />
          <path d={`M${cx},${dy}v${dh}`} stroke={INK} strokeWidth={0.7} />
          <rect x={cx - 11} y={by} width={22} height={2.6} fill={INK} />
          <rect x={cx - 10} y={ry} width={20} height={n1(by - ry)} fill={col} opacity={0.55} />
          <path d={`M${cx - 10},${by}V${ry}H${cx + 10}V${by}` + Array.from({ length: 6 }, (_, i) => `M${n1(cx - 7 + i * 2.9)},${ry}V${by}`).join("")} stroke={INK} strokeWidth={0.8} fill="none" />
          {random(id + "cl") < 0.4 && <g>
            <rect x={cx - 8} y={ry + 0.5} width={4.5} height={6} fill={["#B4502F", "#3F6E8C", "#E4CC96"][Math.floor(random(id + "c1") * 3)]} stroke={INK} strokeWidth={0.5} />
            <rect x={cx - 2} y={ry + 0.5} width={5} height={7.5} fill={["#E8DCC6", "#6F8455", "#9B3B24"][Math.floor(random(id + "c2") * 3)]} stroke={INK} strokeWidth={0.5} />
          </g>}
        </g>);
        if (random(id + "l") < 0.2) lights.push({ x: cx - 6, y: dy, w: 12, h: dh, k: id });
      } else {
        const wy = n1(fy + fh * 0.24), wh = n1(fh * 0.46), shut = random(id + "s") < 0.12;
        push(winEl(cx - 6.5, wy, 13, wh, shut));
        if (!shut && random(id + "l") < 0.16) lights.push({ x: cx - 6.5, y: wy, w: 13, h: wh, k: id });
        if (random(id + "ac") < 0.2) push(<g><rect x={cx + 7.5} y={wy + wh - 2} width={7} height={5.5} fill="#D9DCD9" stroke={INK} strokeWidth={0.8} /><circle cx={cx + 11} cy={wy + wh + 0.8} r={1.6} fill="none" stroke={INK} strokeWidth={0.5} /></g>);
      }
    }
  }
  // drain pipe, side-face slit windows, parapet and the roof clutter
  push(<path d={`M3.5,${-h}V0` + Array.from({ length: floors }, (_, i) => `M2,${-h + i * fh + 8}h3.5`).join("")} stroke={INK} strokeWidth={0.9} fill="none" opacity={0.7} />);
  for (let f = 0; f < floors - 1; f++) push(<rect x={fw + sw / 2 - 2.5} y={-h + f * fh + fh * 0.3} width={5} height={fh * 0.34} fill={C.paper} stroke={INK} strokeWidth={0.8} />);
  push(<line x1={fw} y1={-h} x2={fw} y2={0} stroke={INK} strokeWidth={1} />);
  push(<path d={skRectD(0, -h, w, h, k)} stroke={INK} strokeWidth={2.2} fill="none" strokeLinecap="round" />);
  push(<rect x={-2 + 2.5} y={-h - 5 + 1.5} width={w + 4} height={5} fill={col} />);
  push(<rect x={-2} y={-h - 5} width={w + 4} height={5} fill="none" stroke={INK} strokeWidth={1.4} />);
  const v = opt.roof ?? 0;
  push(roofTank(8 + v * 4, -h - 5, v % 2 ? "#4E7A99" : "#3B3733"));
  push(<g><rect x={fw * 0.42 + 2} y={-h - 21 + 1.5} width={22} height={16} fill={col} /><rect x={fw * 0.42} y={-h - 21} width={22} height={16} fill="none" stroke={INK} strokeWidth={1.3} /><rect x={fw * 0.42 + 13} y={-h - 16} width={6} height={11} fill="#8C6A4A" stroke={INK} strokeWidth={0.8} /><path d={`M${fw * 0.42 - 2},${-h - 21}h26`} stroke={INK} strokeWidth={2} /></g>);
  push(roofTank(fw * 0.42 + 5, -h - 22));
  push(v % 2 ? roofSolar(w - 40, -h - 5) : roofDish(w - 22, -h - 5));
  push(<path d={`M${fw * 0.42 + 30},${-h - 5}v-11M${w - 8},${-h - 5}v-11M${fw * 0.42 + 30},${-h - 15}Q${(fw * 0.42 + 22 + w) / 2},${-h - 11} ${w - 8},${-h - 15}`} stroke={INK} strokeWidth={0.8} fill="none" />);
  if (w > 130) push(roofDish(w - 12, -h - 5));
  return { art: <g>{els}</g>, lights, w, h };
};

const pcOffice = (k: string, w: number, h: number, tone = 0): Piece => {
  const { els, push } = mk(), lights: Lt[] = [];
  const core = 18, pod = 30, gx = core, gw = w - core, gh = h - pod;
  const glass = ["#A9C1CB", "#B5C6C0"][tone % 2];
  push(<rect x={gx + 3} y={-h + 2.5} width={gw} height={gh} fill={glass} />);
  // sky reflections: two slanted lighter bands
  [0.18, 0.55].forEach((t, i) => { const y1 = -h + gh * t + gw * 0.5, th = gh * (i ? 0.1 : 0.16); if (y1 + th < -pod) push(<path d={`M${gx + 3},${n1(y1)}L${gx + gw + 3},${n1(y1 - gw * 0.5)}v${n1(th)}L${gx + 3},${n1(y1 + th)}z`} fill="#D6E3E4" opacity={0.75} />); });
  push(<rect x={gx} y={-h} width={gw} height={gh} fill="url(#grid)" opacity={0.75} />);
  for (let y = -h + 45; y < -pod - 4; y += 45) push(<path d={`M${gx},${y}h${gw}M${gx},${y + 2.4}h${gw}`} stroke={INK} strokeWidth={0.9} fill="none" />);
  // lit panes
  for (let i = 0; i < 13; i++) { const c = Math.floor(rr(k + "lx" + i, 0, gw / 11 - 1)), r = Math.floor(rr(k + "ly" + i, 1, gh / 15 - 1)); lights.push({ x: gx + c * 11 + 0.5, y: -h + r * 15 + 0.5, w: 11, h: 15, k: k + "l" + i, plain: true }); }
  // concrete core on the left with slit windows
  push(<rect x={3} y={-h - 8 + 2.5} width={core} height={h + 8} fill="#DAD4C8" />);
  push(<rect x={0} y={-h - 8} width={core} height={h + 8} fill="url(#h45w)" opacity={0.35} />);
  for (let y = -h + 6; y < -pod - 10; y += 15) push(<rect x={6} y={y} width={5} height={8} fill="#5B544C" opacity={0.7} />);
  push(<path d={skRectD(0, -h - 8, core, h + 8, k + "c", 2)} stroke={INK} strokeWidth={1.8} fill="none" strokeLinecap="round" />);
  push(<path d={skRectD(gx, -h, gw, gh, k + "g")} stroke={INK} strokeWidth={2.2} fill="none" strokeLinecap="round" />);
  // podium: canopy, columns, glass lobby
  push(<rect x={gx + 3} y={-pod + 2} width={gw + 10} height={pod} fill="#E3DCCB" />);
  push(<rect x={gx + 6} y={-pod + 9} width={gw - 2} height={pod - 9} fill={GLASS} opacity={0.9} />);
  push(<path d={skRectD(gx, -pod, gw + 10, pod, k + "p", 2)} stroke={INK} strokeWidth={1.8} fill="none" />);
  push(<path d={Array.from({ length: Math.floor(gw / 22) }, (_, i) => `M${gx + 12 + i * 22},${-pod + 8}V0`).join("") + `M${gx},${-pod + 8}h${gw + 10}`} stroke={INK} strokeWidth={1.3} fill="none" />);
  push(<path d={`M${gx + gw * 0.4},${-pod - 1}h${gw * 0.42}l8,5h${-gw * 0.42 - 16}z`} fill="#B4502F" stroke={INK} strokeWidth={1} strokeLinejoin="round" opacity={0.9} />);
  // roof plant: louvred box, fans, mast with a red light
  push(<g><rect x={gx + 14 + 2} y={-h - 16 + 1.5} width={40} height={16} fill="#C9CDC9" /><rect x={gx + 14} y={-h - 16} width={40} height={16} fill="none" stroke={INK} strokeWidth={1.3} /><path d={`M${gx + 16},${-h - 12}h36M${gx + 16},${-h - 8}h36M${gx + 16},${-h - 4}h36`} stroke={INK} strokeWidth={0.6} fill="none" /></g>);
  push(<g><rect x={gx + 64} y={-h - 9} width={26} height={9} fill="#DADDD9" stroke={INK} strokeWidth={1.1} /><circle cx={gx + 71} cy={-h - 4.5} r={3} fill="none" stroke={INK} strokeWidth={0.8} /><circle cx={gx + 83} cy={-h - 4.5} r={3} fill="none" stroke={INK} strokeWidth={0.8} /></g>);
  push(<path d={`M${w - 22},${-h}v-34M${w - 26},${-h - 20}h8M${w - 25},${-h - 26}h6`} stroke={INK} strokeWidth={1.2} fill="none" />);
  push(<path d={`M${gx - 1},${-h}h${gw + 2}`} stroke={INK} strokeWidth={3} />);
  return { art: <g>{els}</g>, lights, w: w + 10, h };
};

const potD = "M-5,0C-10,-2 -10,-11 -4,-13L-3,-16L-5,-18L5,-18L3,-16L4,-13C10,-11 10,-2 5,0Z";
const potEl = (x: number, y: number, col: string, s = 1) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <path d={potD} fill={col} transform="translate(1.3,1)" />
    <path d={potD} fill="none" stroke={INK} strokeWidth={1.1 / s} strokeLinejoin="round" />
    <path d="M-6,-7q6,2.5 12,0" stroke={INK} strokeWidth={0.6 / s} fill="none" opacity={0.6} />
  </g>
);

const pcHouse = (k: string, w: number, h: number, col: string, storeys = 1): Piece => {
  const { els, push } = mk(), lights: Lt[] = [];
  const rh = 34, ov = 10;
  push(<rect x={3} y={-h + 2} width={w} height={h} fill={col} />);
  push(<rect x={0} y={-7} width={w} height={7} fill="#B9A98C" opacity={0.8} />);
  push(<rect x={0} y={-7} width={w} height={7} fill="url(#brick)" opacity={0.6} />);
  push(<rect x={0} y={-h} width={w} height={9} fill="url(#h45)" opacity={0.45} />);
  const fl = h / storeys;
  for (let s = 0; s < storeys; s++) {
    const fy = -h + s * fl, ground = s === storeys - 1;
    const n = Math.max(3, Math.round(w / 38));
    for (let i = 0; i < n; i++) {
      const cx = n1((w / n) * (i + 0.5)), id = `${k}h${s}_${i}`;
      if (ground && i === Math.floor(n / 2)) {
        push(<g>
          <rect x={cx - 8 + 1.5} y={-33 + 1} width={16} height={26} fill="#8C6A4A" />
          <rect x={cx - 8} y={-33} width={16} height={26} fill="none" stroke={INK} strokeWidth={1.3} />
          <path d={`M${cx},-33v26M${cx - 6},-29h4v8h-4zM${cx + 2},-29h4v8h-4zM${cx - 6},-18h4v8h-4zM${cx + 2},-18h4v8h-4z`} stroke={INK} strokeWidth={0.6} fill="none" />
          <path d={`M${cx - 13},-7h26M${cx - 16},-3.5h32`} stroke={INK} strokeWidth={1.2} />
          <path d={`M${cx - 11},-36h22`} stroke={INK} strokeWidth={2} />
        </g>);
        continue;
      }
      const wy = n1(fy + fl * 0.3), wh = Math.min(22, n1(fl * 0.36));
      push(<g>
        <rect x={cx - 6 + 1.5} y={wy + 1} width={12} height={wh} fill="#5F574E" opacity={0.8} />
        <rect x={cx - 6} y={wy} width={12} height={wh} fill="none" stroke={INK} strokeWidth={1.2} />
        <path d={`M${cx - 3},${wy}v${wh}M${cx},${wy}v${wh}M${cx + 3},${wy}v${wh}`} stroke={C.paper} strokeWidth={0.8} opacity={0.8} />
        <rect x={cx - 12.5} y={wy} width={6} height={wh} fill="#6F8F7F" stroke={INK} strokeWidth={0.9} />
        <rect x={cx + 6.5} y={wy} width={6} height={wh} fill="#6F8F7F" stroke={INK} strokeWidth={0.9} />
        <path d={`M${cx - 11.5},${wy + 4}h4M${cx - 11.5},${wy + 8}h4M${cx - 11.5},${wy + 12}h4M${cx + 7.5},${wy + 4}h4M${cx + 7.5},${wy + 8}h4M${cx + 7.5},${wy + 12}h4`} stroke={INK} strokeWidth={0.5} />
        <path d={`M${cx - 14},${wy + wh + 1.5}h28`} stroke={INK} strokeWidth={1.4} />
      </g>);
      if (random(id + "l") < 0.3) lights.push({ x: cx - 6, y: wy, w: 12, h: wh, k: id });
    }
    if (!ground) {
      // wooden balcony across the upper floor
      const by = n1(fy + fl - 3);
      push(<g>
        <rect x={-6} y={by} width={w + 12} height={3} fill={INK} />
        <path d={`M-5,${by}v-13h${w + 10}v13` + Array.from({ length: Math.floor((w + 6) / 5) }, (_, i) => `M${-2 + i * 5},${by - 13}v13`).join("")} stroke="#5E4632" strokeWidth={1} fill="none" />
        <path d={`M4,${by + 3}V${0}M${w - 4},${by + 3}V0`} stroke={INK} strokeWidth={2.2} />
      </g>);
    }
  }
  push(<path d={skRectD(0, -h, w, h, k)} stroke={INK} strokeWidth={2.2} fill="none" strokeLinecap="round" />);
  // tiled roof seen from the eave side
  const roof = `M${-ov},${-h}L${w + ov},${-h}L${w - 6},${-h - rh}L6,${-h - rh}Z`;
  push(<path d={roof} fill="#B8623F" transform="translate(3,2)" />);
  push(<path d={roof} fill="url(#tile)" opacity={0.75} />);
  push(<path d={`M${w * 0.55},${-h - rh}L${w - 6},${-h - rh}L${w + ov},${-h}L${w * 0.7},${-h}z`} fill="url(#h45)" opacity={0.35} />);
  push(<path d={roof} fill="none" stroke={INK} strokeWidth={2} strokeLinejoin="round" />);
  push(<path d={`M4,${-h - rh - 1.5}H${w - 4}` + Array.from({ length: Math.floor((w - 12) / 7) }, (_, i) => `M${8 + i * 7},${-h - rh - 4}v3`).join("")} stroke={INK} strokeWidth={2.2} fill="none" strokeLinecap="round" />);
  push(<path d={`M${-ov - 1},${-h + 1.5}H${w + ov + 1}`} stroke={INK} strokeWidth={2.6} />);
  // chimney, a pot plant and water pots by the door
  push(<g><rect x={w * 0.72 + 1.5} y={-h - rh - 14 + 1} width={9} height={18} fill="#C9B79A" /><rect x={w * 0.72} y={-h - rh - 14} width={9} height={18} fill="none" stroke={INK} strokeWidth={1.2} /><path d={`M${w * 0.72 - 2},${-h - rh - 14}h13`} stroke={INK} strokeWidth={2} /></g>);
  push(potEl(w * 0.2, 0, "#D9823B", 0.62));
  push(potEl(w * 0.2 + 11, 0, "#6F9B6B", 0.5));
  push(<g><path d={`M${w - 20},0l1.5,-8h8l1.5,8z`} fill="#B4502F" stroke={INK} strokeWidth={0.9} /><path d={`M${w - 14.5},-8q-7,-10 -2,-17M${w - 14.5},-8q6,-9 3,-15M${w - 14.5},-8q0,-10 -1,-20`} stroke="#5F7A4C" strokeWidth={1.4} fill="none" /></g>);
  return { art: <g>{els}</g>, lights, w, h: h + rh };
};

// overhead water tank on stilts
const pcTower = (k: string, h: number): Piece => {
  const { els, push } = mk();
  const w = 64, th = 46, lh = h - th;
  push(<path d={`M12,0L16,${-lh}M52,0L48,${-lh}`} stroke="#8F8779" strokeWidth={4} fill="none" opacity={0.7} />);
  const lev = [0.3, 0.62, 0.9];
  push(<path d={`M4,0L11,${-lh}M60,0L53,${-lh}M24,0L26,${-lh}M40,0L38,${-lh}`} stroke={CONC} strokeWidth={5.5} fill="none" transform="translate(1.5,1)" />);
  push(<path d={`M1.5,0L8.5,${-lh}M6.5,0L13.5,${-lh}M57.5,0L50.5,${-lh}M62.5,0L55.5,${-lh}M21.5,0L23.5,${-lh}M26.5,0L28.5,${-lh}M37.5,0L35.5,${-lh}M42.5,0L40.5,${-lh}`} stroke={INK} strokeWidth={1.2} fill="none" />);
  lev.forEach((t, i) => { const y = n1(-lh * t), xl = 4 + 7 * t, xr = 60 - 7 * t; push(<g><path d={`M${xl - 3},${y}H${xr + 3}`} stroke={CONC} strokeWidth={5} /><path d={`M${xl - 3},${y - 2.5}H${xr + 3}M${xl - 3},${y + 2.5}H${xr + 3}`} stroke={INK} strokeWidth={1.1} fill="none" />{i < 2 && <path d={`M${xl},${y - 3}L${60 - 7 * lev[i + 1]},${n1(-lh * lev[i + 1] + 3)}M${xr},${y - 3}L${4 + 7 * lev[i + 1]},${n1(-lh * lev[i + 1] + 3)}`} stroke={INK} strokeWidth={0.7} opacity={0.6} fill="none" />}</g>); });
  // pipes down the middle with a valve
  push(<path d={`M32,${-lh}V0`} stroke={INK} strokeWidth={4} />);
  push(<path d={`M32,${-lh}V0`} stroke="#8FA3AD" strokeWidth={2} />);
  push(<g><path d="M27,-20l10,6v-6l-10,6z" fill={C.rust} stroke={INK} strokeWidth={0.9} strokeLinejoin="round" /><path d="M32,-17h8M40,-21v8" stroke={INK} strokeWidth={1.2} /></g>);
  // the tank: ring beam, drum, shallow dome, railing, ladder
  const ty = -lh, tw = 76, tx = (w - tw) / 2;
  const drum = `M${tx},${ty}L${tx + 6},${ty - th + 10}Q${w / 2},${ty - th - 12} ${tx + tw - 6},${ty - th + 10}L${tx + tw},${ty}Z`;
  push(<path d={drum} fill="#DAD4C8" transform="translate(3,2)" />);
  push(<path d={`M${w / 2 + 12},${ty}L${w / 2 + 12},${ty - th + 4}Q${tx + tw - 14},${ty - th + 4} ${tx + tw - 6},${ty - th + 10}L${tx + tw},${ty}Z`} fill="url(#h45)" opacity={0.5} />);
  for (let i = 0; i < 7; i++) { const sx = tx + 10 + i * 9; push(<line x1={sx} y1={ty - th + 12} x2={sx + rr(k + i, -1, 1)} y2={ty - rr(k + "s" + i, 4, 26)} stroke="#6B6257" strokeWidth={1.6} opacity={0.18} />); }
  push(<path d={drum} fill="none" stroke={INK} strokeWidth={2.1} strokeLinejoin="round" />);
  push(<path d={`M${tx + 6},${ty - th + 10}H${tx + tw - 6}M${tx + 2},${ty - 12}H${tx + tw - 2}`} stroke={INK} strokeWidth={1} opacity={0.7} fill="none" />);
  push(<rect x={tx - 5} y={ty - 3} width={tw + 10} height={6} fill={CONC} stroke={INK} strokeWidth={1.4} />);
  push(<path d={`M${tx - 5},${ty - 3}v-10h${tw + 10}v10` + Array.from({ length: 13 }, (_, i) => `M${tx - 5 + (i + 1) * ((tw + 10) / 14)},${ty - 13}v10`).join("")} stroke={INK} strokeWidth={0.75} fill="none" />);
  push(<path d={`M${w / 2 - 3},${ty - th - 1}v-7h6v7`} stroke={INK} strokeWidth={1.2} fill="#DAD4C8" />);
  push(<path d={`M63,0L55.5,${-lh - 8}M69,0L61,${-lh - 8}` + Array.from({ length: Math.floor(lh / 8) }, (_, i) => { const t = (i + 0.5) / Math.floor(lh / 8); return `M${n1(63 - 7.5 * t)},${n1(-(lh + 8) * t)}L${n1(69 - 8 * t)},${n1(-(lh + 8) * t)}`; }).join("")} stroke={INK} strokeWidth={0.9} fill="none" />);
  push(<rect x={-4} y={-4} width={72} height={4} fill={CONC} stroke={INK} strokeWidth={1.2} />);
  return { art: <g>{els}</g>, lights: [], w, h };
};

// tower crane; x = 0 is the mast centre, the jib reaches left
const pcCrane = (k: string, h: number, jib: number): Piece => {
  const { els, push } = mk();
  const Y = "#D8A93A";
  const zig = (x0: number, y0: number, x1: number, y1: number, n: number, wdt: number, vert: boolean) => Array.from({ length: n }, (_, i) => { const a = i / n, b = (i + 1) / n; return vert ? `M${x0 + (i % 2 ? wdt : 0)},${n1(lerp(y0, y1, a))}L${x0 + (i % 2 ? 0 : wdt)},${n1(lerp(y0, y1, b))}` : `M${n1(lerp(x0, x1, a))},${y0 + (i % 2 ? wdt : 0)}L${n1(lerp(x0, x1, b))},${y0 + (i % 2 ? 0 : wdt)}`; }).join("");
  push(<rect x={-13} y={-7} width={26} height={7} fill={CONC} stroke={INK} strokeWidth={1.2} />);
  push(<rect x={-5 + 1.5} y={-h + 1} width={10} height={h - 7} fill={Y} opacity={0.85} />);
  push(<path d={`M-5,-7V${-h}M5,-7V${-h}` + zig(-5, -7, -5, -h, Math.round(h / 11), 10, true)} stroke={INK} strokeWidth={1.1} fill="none" />);
  // slewing unit, cab, apex
  push(<rect x={-8} y={-h - 5} width={16} height={5} fill={INK} />);
  push(<g><rect x={-18 + 1.5} y={-h - 19 + 1} width={12} height={13} fill="#E8DCC6" /><rect x={-18} y={-h - 19} width={12} height={13} fill="none" stroke={INK} strokeWidth={1.2} /><rect x={-16.5} y={-h - 17} width={7} height={6} fill={GLASS} stroke={INK} strokeWidth={0.7} /></g>);
  push(<path d={`M-4,${-h - 5}L0,${-h - 46}L4,${-h - 5}M-2.5,${-h - 20}h5M-1.5,${-h - 32}h3`} stroke={INK} strokeWidth={1.3} fill="none" />);
  // jib and counter-jib
  push(<rect x={-jib + 1.5} y={-h - 16 + 1} width={jib - 6} height={8} fill={Y} opacity={0.85} />);
  push(<path d={`M${-jib},${-h - 8}H-6M${-jib + 6},${-h - 16}H-6M${-jib},${-h - 8}l6,-8` + zig(-jib + 6, -h - 16, -6, -h - 16, Math.round(jib / 11), 8, false)} stroke={INK} strokeWidth={1.1} fill="none" />);
  push(<rect x={6 + 1.5} y={-h - 13 + 1} width={52} height={5} fill={Y} opacity={0.85} />);
  push(<path d={`M6,${-h - 8}H60M6,${-h - 13}H60` + zig(6, -h - 13, 60, -h - 13, 6, 5, false)} stroke={INK} strokeWidth={1} fill="none" />);
  push(<g><rect x={40} y={-h - 8} width={18} height={15} fill="#8F8779" stroke={INK} strokeWidth={1.2} /><rect x={40} y={-h - 8} width={18} height={15} fill="url(#h45)" opacity={0.6} /></g>);
  push(<path d={`M0,${-h - 46}L${-jib * 0.72},${-h - 16}M0,${-h - 46}L${-jib * 0.34},${-h - 16}M0,${-h - 46}L50,${-h - 13}`} stroke={INK} strokeWidth={0.8} fill="none" />);
  push(<circle cx={0} cy={-h - 48} r={2.4} fill={ALARM} />);
  return { art: <g>{els}</g>, lights: [], w: 26, h: h + 50 };
};

// a half-built concrete frame with bamboo scaffolding and a green net
const pcSite = (k: string, w: number, floors: number, fh = 30): Piece => {
  const { els, push } = mk();
  const h = floors * fh, colX = [2, Math.round(w / 3), Math.round((2 * w) / 3), w - 7];
  for (let f = 0; f < floors; f++) {
    const y = -f * fh;
    colX.forEach((x) => push(<g><rect x={x + 1.2} y={y - fh + 1} width={5} height={fh - 4} fill={CONC} /><rect x={x} y={y - fh} width={5} height={fh - 4} fill="none" stroke={INK} strokeWidth={1} /></g>));
    push(<g><rect x={-3 + 1.5} y={y - fh - 4 + 1.2} width={w + 6} height={4.5} fill="#BDB5A6" /><rect x={-3} y={y - fh - 4} width={w + 6} height={4.5} fill="none" stroke={INK} strokeWidth={1.2} /></g>);
    // things left on the open floors
    if (f < floors - 1) {
      const bx = rr(k + "b" + f, 12, w * 0.4);
      push(<g><rect x={bx} y={y - 9} width={14} height={9} fill="#B4502F" opacity={0.85} /><rect x={bx} y={y - 9} width={14} height={9} fill="url(#brick)" /><rect x={bx} y={y - 9} width={14} height={9} fill="none" stroke={INK} strokeWidth={0.8} /></g>);
      push(<path d={`M${bx + 24},${y}v-${fh - 6}M${bx + 31},${y}v-${fh - 6}`} stroke="#8C6A4A" strokeWidth={1.3} />);
    }
  }
  push(<rect x={0} y={-fh + 2} width={w} height={fh - 2} fill="url(#h45w)" opacity={0.3} />);
  colX.forEach((x, i) => push(<path d={`M${x + 1},${-h - 4}v-${8 + (i % 2) * 3}M${x + 2.5},${-h - 4}v-${11 - (i % 2) * 2}M${x + 4},${-h - 4}v-9`} stroke={INK} strokeWidth={0.8} fill="none" />));
  // scaffolding over the right half
  const sx = Math.round(w * 0.48), sw2 = w + 9 - sx;
  push(<rect x={sx} y={-h * 0.92} width={sw2} height={h * 0.62} fill="#9DB58F" opacity={0.5} />);
  push(<rect x={sx} y={-h * 0.92} width={sw2} height={h * 0.62} fill="url(#h135)" opacity={0.3} />);
  push(<path d={Array.from({ length: Math.floor(sw2 / 13) + 1 }, (_, i) => `M${sx + i * 13 + rr(k + "p" + i, -1, 1)},0L${sx + i * 13 + rr(k + "q" + i, -1.5, 1.5)},${-h - 6 + rr(k + "t" + i, -5, 5)}`).join("") + Array.from({ length: Math.floor(h / 15) }, (_, i) => `M${sx - 3},${-(i + 1) * 15 + rr(k + "y" + i, -1, 1)}L${w + 12},${-(i + 1) * 15 + rr(k + "z" + i, -1, 1)}`).join("") + `M${sx},0L${w + 9},${-h * 0.5}M${w + 9},${-h * 0.5}L${sx},${-h}`} stroke="#7A5C43" strokeWidth={1.1} fill="none" />);
  // sand heap and a stack of blocks at the foot
  push(<g><path d="M-34,0q14,-20 30,0z" fill="#E4CC96" stroke={INK} strokeWidth={1.1} strokeLinejoin="round" /><path d="M-34,0q14,-20 30,0z" fill="url(#dots)" opacity={0.35} /></g>);
  return { art: <g>{els}</g>, lights: [], w: w + 12, h: h + 12 };
};

const GREENS = ["#7E9462", "#6F8455", "#93A873"];
// a broad rain tree: outline of the union of the lobes, colour printed a little off
const treeEl = (k: string, r: number, tone = 0): React.ReactNode => {
  const lobes: [number, number, number][] = [[0, -r * 1.62, r * 0.66]];
  const n = 9;
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + rr(k + "a" + i, -0.2, 0.2), d = r * rr(k + "d" + i, 0.5, 0.72); lobes.push([n1(Math.cos(a) * d * 1.3), n1(-r * 1.62 + Math.sin(a) * d * 0.72), n1(r * rr(k + "r" + i, 0.4, 0.58))]); }
  const g = GREENS[tone % 3], tw = Math.max(3, r * 0.11);
  const scrib: string[] = [], hat: string[] = [];
  for (let i = 0; i < Math.round(r * 0.55); i++) { const x = rr(k + "sx" + i, -r * 1.25, r * 1.25), y = -r * 1.62 + rr(k + "sy" + i, -r * 0.7, r * 0.6); if ((x * x) / (r * r * 1.7) + ((y + r * 1.62) * (y + r * 1.62)) / (r * r * 0.62) < 1) scrib.push(`M${n1(x)},${n1(y)}q${n1(r * 0.07)},${n1(-r * 0.1)} ${n1(r * 0.15)},0`); }
  for (let i = 0; i < Math.round(r * 0.35); i++) { const x = rr(k + "hx" + i, r * 0.1, r * 1.2), y = -r * 1.62 + rr(k + "hy" + i, 0, r * 0.62); if ((x * x) / (r * r * 1.6) + ((y + r * 1.62) * (y + r * 1.62)) / (r * r * 0.5) < 1) hat.push(`M${n1(x)},${n1(y)}l${n1(r * 0.14)},${n1(-r * 0.12)}`); }
  return (
    <g>
      <path d={`M${-tw},0C${-tw * 0.8},${-r * 0.5} ${-tw * 1.2},${-r * 0.8} ${-r * 0.42},${-r * 1.25}L${-r * 0.3},${-r * 1.3}C${-tw * 0.4},${-r * 0.95} 0,${-r * 0.8} 0,${-r * 1.4}C${tw * 0.3},${-r * 0.8} ${tw},${-r} ${r * 0.4},${-r * 1.3}L${r * 0.46},${-r * 1.2}C${tw * 1.6},${-r * 0.8} ${tw},${-r * 0.5} ${tw * 1.3},0Z`} fill="#7A5C43" stroke={INK} strokeWidth={1.3} strokeLinejoin="round" />
      <path d={`M${-tw * 0.2},${-r * 0.1}v${-r * 0.4}M${tw * 0.5},${-r * 0.2}v${-r * 0.3}`} stroke={INK} strokeWidth={0.7} opacity={0.6} />
      {lobes.map((l, i) => <circle key={"o" + i} cx={l[0]} cy={l[1]} r={l[2]} fill="none" stroke={INK} strokeWidth={2.2} />)}
      {lobes.map((l, i) => <circle key={"e" + i} cx={l[0]} cy={l[1]} r={l[2] - 0.4} fill={C.paper} />)}
      {lobes.map((l, i) => <circle key={"f" + i} cx={l[0] + 3} cy={l[1] + 2.2} r={l[2] - 1.6} fill={g} />)}
      <path d={scrib.join("")} stroke={INK} strokeWidth={0.9} fill="none" opacity={0.75} strokeLinecap="round" />
      <path d={hat.join("")} stroke={INK} strokeWidth={0.8} fill="none" opacity={0.55} />
    </g>
  );
};
const palmEl = (k: string, h: number): React.ReactNode => {
  const lean = rr(k + "l", -14, 14), tx = lean, ty = -h;
  const fr: React.ReactNode[] = [];
  for (let i = 0; i < 8; i++) {
    const a = -Math.PI * (0.06 + (i / 7) * 0.88), L = h * rr(k + "f" + i, 0.3, 0.4), ex = tx + Math.cos(a) * L, ey = ty + Math.sin(a) * L * 0.55 + L * 0.34, mx = tx + Math.cos(a) * L * 0.5, my = ty + Math.sin(a) * L * 0.75 - 3;
    const leaf: string[] = [];
    for (let j = 1; j < 8; j++) { const t = j / 8, px = (1 - t) * (1 - t) * tx + 2 * t * (1 - t) * mx + t * t * ex, py = (1 - t) * (1 - t) * ty + 2 * t * (1 - t) * my + t * t * ey; leaf.push(`M${n1(px)},${n1(py)}l${n1(-3 * Math.sign(Math.cos(a)) - 1)},${n1(6 + 2 * (1 - t))}`); }
    fr.push(<g key={i}><path d={`M${n1(tx)},${n1(ty)}Q${n1(mx)},${n1(my)} ${n1(ex)},${n1(ey)}`} stroke="#5F7A4C" strokeWidth={3.2} fill="none" strokeLinecap="round" transform="translate(1.5,1.2)" /><path d={`M${n1(tx)},${n1(ty)}Q${n1(mx)},${n1(my)} ${n1(ex)},${n1(ey)}`} stroke={INK} strokeWidth={1.1} fill="none" /><path d={leaf.join("")} stroke={INK} strokeWidth={0.8} fill="none" opacity={0.8} /></g>);
  }
  return (
    <g>
      <path d={`M0,0Q${lean * 0.2},${-h * 0.5} ${tx},${ty}`} stroke="#9A8468" strokeWidth={5.5} fill="none" transform="translate(1.2,0.8)" />
      <path d={`M-2.6,0Q${lean * 0.2 - 2.6},${-h * 0.5} ${tx - 2},${ty}M2.6,0Q${lean * 0.2 + 2.6},${-h * 0.5} ${tx + 2},${ty}` + Array.from({ length: Math.floor(h / 7) }, (_, i) => { const t = (i + 0.5) / Math.floor(h / 7), px = 2 * t * (1 - t) * lean * 0.2 + t * t * tx, py = -2 * t * (1 - t) * h * 0.5 - t * t * h; return `M${n1(px - 2.4)},${n1(py)}h4.8`; }).join("")} stroke={INK} strokeWidth={0.9} fill="none" />
      {fr}
      <circle cx={tx - 2} cy={ty + 3} r={2.6} fill="#6F8455" stroke={INK} strokeWidth={0.8} /><circle cx={tx + 3} cy={ty + 4} r={2.6} fill="#8C6A4A" stroke={INK} strokeWidth={0.8} />
    </g>
  );
};

// small vehicles, wheels on y = 0, nose at +x
const wheel = (x: number, r: number) => <g><circle cx={x} cy={-r} r={r} fill="#2B2723" /><circle cx={x} cy={-r} r={r * 0.38} fill="#CFC8BB" /></g>;
const CAR_D = "M1,-5L2,-11L11,-12.5L16,-19L31,-19L37,-12.5L45,-11L46,-5Z";
const carEl = (col: string): React.ReactNode => (
  <g>
    <path d={CAR_D} fill={col} transform="translate(1.5,1.2)" />
    <path d={CAR_D} fill="none" stroke={INK} strokeWidth={1.3} strokeLinejoin="round" />
    <path d="M14,-12.5L17.5,-17.5L23,-17.5L23,-12.5ZM25,-12.5L25,-17.5L30,-17.5L34.5,-12.5Z" fill={GLASS} stroke={INK} strokeWidth={0.8} strokeLinejoin="round" />
    <path d="M2.5,-8.5h43M24,-12.5v7" stroke={INK} strokeWidth={0.6} opacity={0.6} fill="none" />
    <rect x={43.5} y={-10.5} width={2.5} height={2} fill={LIT} /><rect x={1.5} y={-10.5} width={2} height={2} fill={ALARM} />
    {wheel(11, 4.4)}{wheel(36, 4.4)}
  </g>
);
const busEl = (col: string): React.ReactNode => (
  <g>
    <rect x={1.5} y={-27 + 1.2} width={78} height={23} rx={3} fill={col} />
    <rect x={0} y={-27} width={78} height={23} rx={3} fill="none" stroke={INK} strokeWidth={1.4} />
    {Array.from({ length: 7 }, (_, i) => <rect key={i} x={5 + i * 8.6} y={-23.5} width={7} height={8} fill={GLASS} stroke={INK} strokeWidth={0.7} />)}
    <rect x={66} y={-23.5} width={8} height={17} fill={GLASS} stroke={INK} strokeWidth={0.8} />
    <path d="M1,-12h64M20,-30h34v3" stroke={INK} strokeWidth={0.9} fill="none" /><rect x={1} y={-11.5} width={64} height={3} fill={C.paper} opacity={0.7} />
    <rect x={75.5} y={-9} width={2.5} height={2.5} fill={LIT} />
    {wheel(15, 5)}{wheel(58, 5)}
  </g>
);
const autoEl = (): React.ReactNode => (
  <g>
    <path d="M2,-4L2,-12L28,-12L31,-8L31,-4Z" fill="#5F7A4C" transform="translate(1.2,1)" />
    <path d="M3,-12Q4,-22 13,-23L22,-23Q27,-22 28,-12Z" fill="#E2B93B" transform="translate(1.2,1)" />
    <path d="M2,-4L2,-12L28,-12L31,-8L31,-4ZM3,-12Q4,-22 13,-23L22,-23Q27,-22 28,-12" fill="none" stroke={INK} strokeWidth={1.2} strokeLinejoin="round" />
    <path d="M21,-21L26,-12M12,-12v-10" stroke={INK} strokeWidth={0.7} fill="none" />
    <circle cx={17} cy={-15} r={2.6} fill={INK} opacity={0.75} />
    {wheel(8, 3.6)}{wheel(26, 3.6)}
  </g>
);
const tankerEl = (): React.ReactNode => (
  <g>
    <rect x={2} y={-9} width={62} height={4} fill="#3B3733" />
    <rect x={4 + 1.5} y={-27 + 1.2} width={42} height={18} rx={8} fill="#8FA9B8" />
    <rect x={4} y={-27} width={42} height={18} rx={8} fill="none" stroke={INK} strokeWidth={1.4} />
    <path d="M14,-27v18M25,-27v18M36,-27v18M21,-29h8v2" stroke={INK} strokeWidth={0.8} fill="none" />
    <rect x={30} y={-22} width={14} height={11} fill="url(#h45)" opacity={0.45} />
    <path d="M4,-12q-5,1 -4,8" stroke={INK} strokeWidth={1.6} fill="none" />
    <path d="M49,-9V-24L58,-24L64,-16L64,-9Z" fill="#D9C08A" transform="translate(1.3,1)" /><path d="M49,-9V-24L58,-24L64,-16L64,-9Z" fill="none" stroke={INK} strokeWidth={1.3} strokeLinejoin="round" />
    <path d="M52,-16V-21.5L57,-21.5L61,-16Z" fill={GLASS} stroke={INK} strokeWidth={0.7} />
    {wheel(13, 4.6)}{wheel(24, 4.6)}{wheel(56, 4.6)}
  </g>
);
const scooterEl = (): React.ReactNode => (
  <g>
    <path d="M3,-4L8,-9L14,-9L15,-5L18,-4M17,-4L16,-13L19,-14" stroke={INK} strokeWidth={1.8} fill="none" strokeLinejoin="round" />
    <path d="M8,-9L9,-17L13,-18L15,-12L12,-9Z" fill={INK} opacity={0.85} /><circle cx={11.5} cy={-20.5} r={2.6} fill={INK} opacity={0.85} />
    <path d="M12,-16L17,-13.5" stroke={INK} strokeWidth={1.3} />
    {wheel(3.5, 3.3)}{wheel(18, 3.3)}
  </g>
);

// lit windows that flick on one by one
const flick = (d: number) => (d < 0 ? 0 : d < 2 ? 0.9 : d < 4 ? 0.2 : d < 6 ? 0.8 : 1);
const lightsEl = (lights: Lt[], frame: number, t0: number, span: number) => lights.map((l) => {
  const o = flick(frame - (t0 + random(l.k + "t") * span));
  if (o <= 0) return null;
  return (
    <g key={l.k} opacity={o}>
      <rect x={l.x - 1.5} y={l.y - 1.5} width={l.w + 3} height={l.h + 3} fill={LIT} opacity={0.28} />
      <rect x={l.x + 0.8} y={l.y + 0.8} width={l.w - 1} height={l.h - 1} fill={LIT} />
      {l.plain ? <rect x={l.x} y={l.y} width={l.w} height={l.h} fill="none" stroke={INK} strokeWidth={0.8} /> : <path d={`M${l.x + l.w / 2},${l.y}v${l.h}M${l.x},${n1(l.y + l.h * 0.38)}h${l.w}`} stroke={INK} strokeWidth={0.7} fill="none" />}
    </g>
  );
});

// ---------------------------------------------------------------- ground kit
// four layers: topsoil, red soil, weathered rock, granite; b = the three boundaries between them
const SOIL = ["#8A6D50", "#C99C76", "#D3BE9A", "#BFB4AA"];
const soilArt = (k: string, x0: number, x1: number, top: number, bottom: number, b: ((x: number) => number)[], dens = 1): React.ReactNode => {
  const xs: number[] = [];
  for (let x = x0; x < x1; x += 24) xs.push(x);
  xs.push(x1);
  const tops = [() => top, ...b], bots = [...b, () => bottom];
  const line = (f: (x: number) => number) => xs.map((x) => [x, f(x)] as [number, number]);
  const poly = (i: number) => ptsD([...line(tops[i]), ...line(bots[i]).reverse()], true);
  const layerAt = (x: number, y: number) => { for (let i = 0; i < 3; i++) if (y < b[i](x)) return i; return 3; };
  const { els, push } = mk();
  for (let i = 0; i < 4; i++) push(<path d={poly(i)} fill={SOIL[i]} />);
  push(<clipPath id={k + "c1"}><path d={poly(1)} /></clipPath>);
  push(<clipPath id={k + "c2"}><path d={poly(2)} /></clipPath>);
  push(<clipPath id={k + "c3"}><path d={poly(3)} /></clipPath>);
  push(<rect x={x0} y={top} width={x1 - x0} height={bottom - top} filter="url(#blotch)" opacity={0.55} />);
  push(<g clipPath={`url(#${k}c1)`}><rect x={x0} y={top} width={x1 - x0} height={b[1](0) - top + 40} filter="url(#speck)" opacity={0.75} /></g>);
  push(<g clipPath={`url(#${k}c3)`}><rect x={x0} y={b[2](0) - 40} width={x1 - x0} height={bottom - b[2](0) + 40} filter="url(#speck)" opacity={0.5} /><rect x={x0} y={b[2](0) - 40} width={x1 - x0} height={bottom - b[2](0) + 40} filter="url(#speckL)" opacity={0.7} /></g>);
  const W = x1 - x0, A = W * (bottom - top), N = Math.round((A / 1500) * dens);
  const peb: React.ReactNode[] = [], frag: React.ReactNode[] = [];
  let fleck = "", fleckL = "", hair = "", crack = "";
  for (let i = 0; i < N; i++) {
    const x = rr(k + "x" + i, x0, x1), y = rr(k + "y" + i, top + 3, bottom), L = layerAt(x, y), q = random(k + "q" + i);
    if (L === 0) { hair += `M${n1(x)},${n1(top + 1)}q${n1(rr(k + "h" + i, -3, 3))},${n1((y - top) * 0.6)} ${n1(rr(k + "g" + i, -4, 4))},${n1(y - top)}`; }
    else if (L === 1) {
      if (q < 0.5) peb.push(<ellipse key={i} cx={n1(x)} cy={n1(y)} rx={n1(rr(k + "a" + i, 2, 6.5))} ry={n1(rr(k + "b" + i, 1.6, 4))} transform={`rotate(${Math.round(rr(k + "r" + i, -30, 30))} ${n1(x)} ${n1(y)})`} fill={q < 0.2 ? "#E8D9BE" : "#B9906C"} stroke={INK} strokeWidth={0.8} opacity={0.9} />);
      else fleck += `M${n1(x)},${n1(y)}h${n1(rr(k + "d" + i, 1, 3))}`;
    } else if (L === 2) {
      if (q < 0.42) {
        const depth = (y - b[1](x)) / Math.max(1, b[2](x) - b[1](x)), R = rr(k + "R" + i, 5, 9 + depth * 12), m = 5 + Math.floor(q * 10) % 3, pts: [number, number][] = [];
        for (let j = 0; j < m; j++) { const a = (j / m) * Math.PI * 2 + rr(k + "fa" + i + j, -0.3, 0.3), d = R * rr(k + "fd" + i + j, 0.65, 1); pts.push([x + Math.cos(a) * d * 1.3, y + Math.sin(a) * d * 0.8]); }
        frag.push(<g key={i}><path d={ptsD(pts, true)} fill="#E3D6BC" transform="translate(1.5,1.2)" /><path d={ptsD(pts, true)} fill="none" stroke={INK} strokeWidth={0.9} strokeLinejoin="round" opacity={0.85} /></g>);
      } else if (q < 0.6) crack += `M${n1(x)},${n1(y)}l${n1(rr(k + "c" + i, -10, 10))},${n1(rr(k + "e" + i, 6, 16))}l${n1(rr(k + "f" + i, -8, 8))},${n1(rr(k + "g" + i, 5, 14))}`;
      else fleck += `M${n1(x)},${n1(y)}h${n1(rr(k + "d" + i, 1, 3))}`;
    } else {
      if (q < 0.45) fleck += `M${n1(x)},${n1(y)}l${n1(rr(k + "d" + i, 2, 6))},${n1(rr(k + "e" + i, -2, 2))}`;
      else if (q < 0.7) fleckL += `M${n1(x)},${n1(y)}l${n1(rr(k + "d" + i, 2, 7))},${n1(rr(k + "e" + i, -2.5, 2.5))}`;
      else if (q < 0.76) frag.push(<ellipse key={i} cx={n1(x)} cy={n1(y)} rx={n1(rr(k + "a" + i, 5, 13))} ry={n1(rr(k + "b" + i, 3, 6))} transform={`rotate(${Math.round(rr(k + "r" + i, -25, 25))} ${n1(x)} ${n1(y)})`} fill="#C9A696" opacity={0.5} />);
    }
  }
  // granite joints: long flat ones and steep ones that link them
  let joint = "";
  const gTop = (x: number) => b[2](x) + 14, nJ = Math.max(4, Math.round(((bottom - b[2](0)) / 46) * (W / 1920) * 4 * dens));
  for (let i = 0; i < nJ; i++) {
    let x = rr(k + "jx" + i, x0 - 100, x1 - 100), y = rr(k + "jy" + i, gTop(x), bottom - 6);
    const segs = 5 + Math.floor(random(k + "jn" + i) * 9), sl = rr(k + "js" + i, -0.12, 0.12);
    joint += `M${n1(x)},${n1(y)}`;
    for (let s = 0; s < segs; s++) { x += rr(k + "ja" + i + s, 28, 64); y += sl * 40 + rr(k + "jb" + i + s, -5, 5); joint += `L${n1(x)},${n1(y)}`; if (random(k + "jv" + i + s) < 0.4 && y > gTop(x)) { const dy = rr(k + "jd" + i + s, 26, 90) * (random(k + "ju" + i + s) < 0.5 ? -1 : 1), y2 = Math.max(gTop(x), Math.min(bottom, y + dy)); crack += `M${n1(x)},${n1(y)}L${n1(x + (y2 - y) * rr(k + "jl" + i + s, -0.3, 0.3))},${n1(y2)}`; } }
  }
  push(<path d={hair} stroke="#3E2F22" strokeWidth={0.8} fill="none" opacity={0.6} />);
  push(<g>{peb}</g>);
  push(<g>{frag}</g>);
  push(<path d={fleck} stroke={INK} strokeWidth={1.3} fill="none" opacity={0.5} strokeLinecap="round" />);
  push(<path d={fleckL} stroke="#EFE6D6" strokeWidth={1.5} fill="none" opacity={0.75} strokeLinecap="round" />);
  push(<path d={joint} stroke={INK} strokeWidth={1.2} fill="none" opacity={0.6} strokeLinejoin="round" />);
  push(<path d={crack} stroke={INK} strokeWidth={0.9} fill="none" opacity={0.55} strokeLinejoin="round" />);
  // boundaries, each with a few shading ticks under it
  b.forEach((f, i) => {
    let tick = "";
    for (let x = x0; x < x1; x += 9) if (random(k + "bt" + i + x) < 0.55) tick += `M${x},${n1(f(x) + 2)}v${n1(rr(k + "bl" + i + x, 3, 9))}`;
    push(<g><path d={ptsD(line(f))} stroke={INK} strokeWidth={1.7} fill="none" opacity={0.85} /><path d={tick} stroke={INK} strokeWidth={0.7} fill="none" opacity={0.45} /></g>);
  });
  return <g>{els}</g>;
};

const rootsD = (k: string, depth: number, spread: number) => {
  let d = "";
  for (let i = 0; i < 5; i++) {
    let x = rr(k + "x" + i, -3, 3), y = 0;
    const dir = (i - 2) / 2;
    d += `M${n1(x)},0`;
    for (let s = 0; s < 5; s++) { x += dir * spread * 0.2 + rr(k + "a" + i + s, -5, 5); y += (depth / 5) * rr(k + "b" + i + s, 0.6, 1.2); d += `L${n1(x)},${n1(y)}`; if (s > 0 && random(k + "c" + i + s) < 0.6) d += `l${n1(rr(k + "d" + i + s, -12, 12))},${n1(rr(k + "e" + i + s, 5, 12))}M${n1(x)},${n1(y)}`; }
  }
  return d;
};

// a pipe drawn along x with flanged joints
const pipeEl = (x0: number, x1: number, y: number, t: number, col: string, k: string, every = 150) => (
  <g>
    <rect x={x0} y={y - t / 2 + 1.5} width={x1 - x0} height={t} fill={col} />
    <path d={`M${x0},${y - t * 0.18}H${x1}`} stroke="#F4EDE0" strokeWidth={Math.max(1, t * 0.16)} opacity={0.55} />
    <path d={`M${x0},${y - t / 2}H${x1}M${x0},${y + t / 2}H${x1}`} stroke={INK} strokeWidth={1.3} fill="none" />
    {Array.from({ length: Math.floor((x1 - x0) / every) }, (_, i) => { const x = x0 + (i + 0.5) * every + rr(k + i, -20, 20); return <g key={i}><rect x={x - 2.5} y={y - t / 2 - 2.5} width={5} height={t + 5} fill={col} stroke={INK} strokeWidth={1.1} /><path d={`M${x - 2.5},${y - t / 2 - 0.5}h5M${x - 2.5},${y + t / 2 + 0.5}h5`} stroke={INK} strokeWidth={0.6} /></g>; })}
  </g>
);

// rain: slanted ink dashes that end in a splash where they land
type Drop = { x: number; sp: number; per: number; off: number; len: number; o: number };
const mkRain = (k: string, n: number, xa: number, xb: number): Drop[] => Array.from({ length: n }, (_, i) => ({ x: rr(k + "x" + i, xa, xb), sp: rr(k + "s" + i, 24, 34), per: rr(k + "p" + i, 30, 62), off: rr(k + "o" + i, 0, 200), len: rr(k + "l" + i, 20, 40), o: rr(k + "a" + i, 0.5, 0.95) }));
const SLANT = 0.24;
const rainEl = (drops: Drop[], frame: number, y0: number, landY: (x: number) => number, amount: number, col = WLINE, w = 2): React.ReactNode => {
  let d = "", sp = "";
  const rings: React.ReactNode[] = [];
  drops.forEach((p, i) => {
    if (i / drops.length >= amount) return;
    const t = (frame + p.off) % p.per, y = y0 + t * p.sp;
    const xg = p.x - (landY(p.x - (700 - y0) * SLANT) - y0) * SLANT, land = landY(xg);
    if (y < land) {
      const ya = Math.max(y0, y - p.len), xa = p.x - (ya - y0) * SLANT, xb = p.x - (y - y0) * SLANT, m = 0.55;
      d += `M${n1(xa)},${n1(ya)}L${n1(lerp(xa, xb, m))},${n1(lerp(ya, y, m))}M${n1(lerp(xa, xb, m + 0.12))},${n1(lerp(ya, y, m + 0.12))}L${n1(xb)},${n1(y)}`;
    } else {
      const a = (y - land) / p.sp;
      if (a < 4) {
        const e = 2 + a * 2.2;
        sp += `M${n1(xg - e)},${n1(land - 1.5)}l${n1(-2 - a)},${n1(-4 + a * 0.5)}M${n1(xg + e)},${n1(land - 1.5)}l${n1(2 + a)},${n1(-4 + a * 0.5)}M${n1(xg)},${n1(land - 2 - a)}v-3`;
        rings.push(<ellipse key={i} cx={n1(xg)} cy={land} rx={n1(3 + a * 3)} ry={n1(0.8 + a * 0.5)} fill="none" stroke={col} strokeWidth={1} opacity={0.7 * (1 - a / 4)} />);
      }
    }
  });
  return <g><path d={d} stroke={col} strokeWidth={w} fill="none" opacity={0.8} strokeLinecap="round" /><path d={sp} stroke={col} strokeWidth={1.3} fill="none" opacity={0.85} strokeLinecap="round" />{rings}</g>;
};

// a drawn cloud from lobes [x, y, r]: union outline, paper knock-out, flat fill a little off-register, hatched belly
const cloudEl = (lobes: [number, number, number][], fill: string, k: string, hatch = 0.4, lw = 2.2): React.ReactNode => {
  const L = lobes.filter((l) => l[2] > 1.5);
  if (!L.length) return null;
  const base = Math.max(...L.map((l) => l[1] + l[2] * 0.55));
  return (
    <g>
      <clipPath id={k}>{L.map((l, i) => <circle key={i} cx={l[0]} cy={l[1]} r={l[2]} />)}</clipPath>
      {L.map((l, i) => <circle key={"o" + i} cx={l[0]} cy={l[1]} r={l[2]} fill="none" stroke={INK} strokeWidth={lw} />)}
      {L.map((l, i) => <circle key={"e" + i} cx={l[0]} cy={l[1]} r={Math.max(0, l[2] - 0.4)} fill={C.paper} />)}
      {L.map((l, i) => <circle key={"f" + i} cx={l[0] + 3.5} cy={l[1] + 2.5} r={Math.max(0, l[2] - 1.8)} fill={fill} />)}
      <g clipPath={`url(#${k})`}>
        <rect x={-3000} y={base - 46} width={6000} height={200} fill="url(#h45w)" opacity={hatch} />
        <rect x={-3000} y={base - 22} width={6000} height={200} fill="url(#h135)" opacity={hatch * 0.8} />
        {L.map((l, i) => l[2] > 20 && <path key={"a" + i} d={`M${n1(l[0] - l[2] * 0.62)},${n1(l[1] - l[2] * 0.32)}A${n1(l[2] * 0.72)},${n1(l[2] * 0.72)} 0 0 1 ${n1(l[0] + l[2] * 0.2)},${n1(l[1] - l[2] * 0.7)}`} stroke={INK} strokeWidth={1} fill="none" opacity={0.45} />)}
      </g>
    </g>
  );
};

// ================================================================ 7.3 under the city, v2
export const UNDER2_FRAMES = 840;
const UG = 440;
const UW = [500, 960, 1400];
const ub = [
  (x: number) => UG + 30 + 5 * Math.sin(x / 170 + 1) + 3 * Math.sin(x / 61),
  (x: number) => UG + 150 + 12 * Math.sin(x / 260 + 2) + 5 * Math.sin(x / 83),
  (x: number) => UG + 330 + 16 * Math.sin(x / 310 + 0.5) + 6 * Math.sin(x / 97 + 1),
];
type Slot = { k: string; x: number; late: boolean; p: Piece; found: "stone" | "pad" | "pile" | "none" };
const buildUnder = () => {
  const slots: Slot[] = [
    { k: "h1", x: 30, late: false, p: pcHouse("uh1", 150, 62, "#EADFC8"), found: "stone" },
    { k: "a1", x: 208, late: true, p: pcApartment("ua1", 118, 6, 31, "#DDBCA4", { balc: true, shop: true, roof: 0 }), found: "pad" },
    { k: "t1", x: 346, late: false, p: pcTower("ut1", 196), found: "pad" },
    { k: "o1", x: 552, late: true, p: pcOffice("uo1", 168, 250), found: "pile" },
    { k: "h2", x: 744, late: false, p: pcHouse("uh2", 146, 104, "#DCE2D0", 2), found: "stone" },
    { k: "a2", x: 1040, late: true, p: pcApartment("ua2", 150, 7, 31, "#E4CC96", { balc: true, stilt: true, roof: 1 }), found: "pad" },
    { k: "s1", x: 1212, late: true, p: pcSite("us1", 104, 5), found: "pad" },
    { k: "c1", x: 1340, late: true, p: pcCrane("uc1", 222, 168), found: "none" },
    { k: "h3", x: 1444, late: false, p: pcHouse("uh3", 138, 66, "#E7D3B6"), found: "stone" },
    { k: "a3", x: 1606, late: true, p: pcApartment("ua3", 142, 6, 31, "#C9D3C3", { balc: true, shop: true, roof: 3 }), found: "pad" },
  ];
  // trees: [x, radius, tone, felled]
  const trees: [number, number, number, boolean][] = [[262, 46, 0, true], [618, 58, 1, true], [690, 40, 2, true], [1100, 52, 0, true], [1262, 44, 1, true], [1672, 54, 2, true], [918, 30, 1, false], [1826, 44, 0, false], [1760, 30, 2, true]];
  const palms: [number, number][] = [[438, 120], [1884, 138], [1010, 96]];
  const soil = soilArt("us", -40, 1960, UG, 1100, ub);
  // far skyline, low at first
  const far: [number, number][] = [];
  for (let x = -20; x <= 1940; x += 20) far.push([x, UG - 34 - 22 * Math.abs(Math.sin(x / 130 + 1)) - 12 * Math.abs(Math.sin(x / 47))]);
  const farTowers = Array.from({ length: 15 }, (_, i) => ({ x: 20 + i * 128 + rr("ft" + i, -30, 30), w: rr("fw" + i, 44, 80), h: rr("fh" + i, 120, 250) }));
  const rainA = mkRain("ura", 96, -40, 2100), rainB = mkRain("urb", 30, -40, 2100);
  // spots where rain can soak in: open ground only
  const open: number[] = [];
  for (let i = 0; open.length < 44 && i < 400; i++) {
    const x = rr("uo" + i, 10, 1780);
    if (slots.some((s) => !s.late && x > s.x - 14 && x < s.x + s.p.w + 14)) continue;
    if (UW.some((wx) => Math.abs(x - wx) < 26)) continue;
    open.push(x);
  }
  return { slots, trees, palms, soil, far, farTowers, rainA, rainB, open };
};

// wellhead kits, origin = where the bore meets the ground
const handPump = (wet: number, frame: number): React.ReactNode => (
  <g>
    <rect x={-26} y={-4} width={52} height={5} fill={CONC} stroke={INK} strokeWidth={1.2} />
    <rect x={-4 + 1.2} y={-30 + 1} width={8} height={26} fill="#6F8F9E" /><rect x={-4} y={-30} width={8} height={26} fill="none" stroke={INK} strokeWidth={1.2} />
    <rect x={-7} y={-7} width={14} height={3} fill={INK} />
    <path d="M-7,-37h-13v6" stroke={INK} strokeWidth={5} fill="none" strokeLinejoin="round" /><path d="M-7,-37h-13v5" stroke="#6F8F9E" strokeWidth={2.4} fill="none" strokeLinejoin="round" />
    <rect x={-7 + 1.2} y={-44 + 1} width={14} height={14} fill="#6F8F9E" /><rect x={-7} y={-44} width={14} height={14} fill="none" stroke={INK} strokeWidth={1.3} />
    <rect x={-6 + 1.2} y={-55 + 1} width={12} height={11} fill="#86A3B0" /><rect x={-6} y={-55} width={12} height={11} fill="none" stroke={INK} strokeWidth={1.3} />
    <path d="M-7,-55h14" stroke={INK} strokeWidth={2.2} />
    <path d="M1,-50L38,-40" stroke={INK} strokeWidth={3.4} strokeLinecap="round" /><path d="M32,-41.5L39,-39.6" stroke={C.rust} strokeWidth={5} strokeLinecap="round" />
    <circle cx={1} cy={-50} r={1.6} fill={C.paper} />
    {wet > 0 && <path d={`M-20,-30q${n1(Math.sin(frame / 3) * 0.8)},9 0,${17}`} stroke={WATER} strokeWidth={3} fill="none" opacity={wet} />}
    {wet > 0 && <path d={`M-21,-30v17`} stroke="#EAF2F4" strokeWidth={0.9} fill="none" opacity={wet * 0.8} />}
    {potEl(-20, -4, "#D9823B", 0.78)}
    {potEl(-38, -4, "#6F9B6B", 0.7)}
    {potEl(-52, -4, "#4E7A99", 0.62)}
  </g>
);
const motorHead = (tank: string, pots: boolean, wet: number, frame: number): React.ReactNode => (
  <g>
    <rect x={-14} y={-4} width={72} height={5} fill={CONC} stroke={INK} strokeWidth={1.2} />
    {/* starter box on a post, cable to the cap */}
    <path d="M-12,-4v-46" stroke={INK} strokeWidth={2.2} />
    <rect x={-19 + 1.2} y={-50 + 1} width={13} height={15} fill="#C9CDC9" /><rect x={-19} y={-50} width={13} height={15} fill="none" stroke={INK} strokeWidth={1.2} />
    <circle cx={-15} cy={-45} r={1.4} fill={wet > 0.5 ? "#5F9B5A" : "#7B746A"} /><circle cx={-10.5} cy={-45} r={1.4} fill={wet > 0.5 ? "#7B746A" : ALARM} /><path d="M-17,-40h9" stroke={INK} strokeWidth={0.7} />
    <path d="M-12,-35q2,14 10,16" stroke={INK} strokeWidth={1} fill="none" />
    {/* casing stub with cap, riser, bend, gate valve */}
    <rect x={-5 + 1.2} y={-16 + 1} width={10} height={12} fill="#A9B4B8" /><rect x={-5} y={-16} width={10} height={12} fill="none" stroke={INK} strokeWidth={1.3} />
    <rect x={-8} y={-19.5} width={16} height={3.5} fill={INK} />
    <path d="M0,-19V-31H24V-37" stroke={INK} strokeWidth={5.4} fill="none" strokeLinejoin="round" /><path d="M0,-19V-31H24V-37" stroke="#8FA3AD" strokeWidth={2.8} fill="none" strokeLinejoin="round" />
    <path d="M8,-34.5l8,7v-7l-8,7z" fill={C.rust} stroke={INK} strokeWidth={0.9} strokeLinejoin="round" /><path d="M12,-31v-8M7.5,-39h9" stroke={INK} strokeWidth={1.4} />
    {/* plastic tank on a stand, a tap and pots */}
    <path d="M21,-4v-12M49,-4v-12M19,-16h32M21,-4l28,-12M49,-4l-28,-12" stroke={INK} strokeWidth={1.2} fill="none" />
    <rect x={19 + 1.5} y={-52 + 1.2} width={32} height={36} rx={6} fill={tank} /><rect x={19} y={-52} width={32} height={36} rx={6} fill="none" stroke={INK} strokeWidth={1.4} />
    <path d="M20,-42h30M20,-34h30M20,-26h30" stroke="#EFE6D6" strokeWidth={0.8} opacity={0.5} /><path d="M27,-52q8,-7 16,0" stroke={INK} strokeWidth={1.3} fill={tank} />
    <path d="M51,-20h6v3" stroke={INK} strokeWidth={2.2} fill="none" />
    {wet > 0 && <path d={`M57,-17q${n1(Math.sin(frame / 3) * 0.6)},5 0,9`} stroke={WATER} strokeWidth={2.2} fill="none" opacity={wet} />}
    {pots && potEl(57, 1, "#D9823B", 0.62)}
    {pots && potEl(70, 1, "#E2B93B", 0.55)}
  </g>
);
const rigEl = (frame: number, raise: number, drilling: boolean): React.ReactNode => {
  const head = drilling ? ((frame * 0.7) % 64) : 30;
  return (
    <g>
      <rect x={-78} y={-13} width={76} height={5} fill="#3B3733" />
      <path d="M-78,-13V-27L-72,-34H-60V-13Z" fill="#D6A741" transform="translate(1.4,1)" /><path d="M-78,-13V-27L-72,-34H-60V-13Z" fill="none" stroke={INK} strokeWidth={1.4} strokeLinejoin="round" />
      <path d="M-76,-24V-27.5L-72,-31.5H-66V-24Z" fill={GLASS} stroke={INK} strokeWidth={0.8} />
      <rect x={-56 + 1.4} y={-31 + 1} width={26} height={18} fill="#8C9BA3" /><rect x={-56} y={-31} width={26} height={18} fill="none" stroke={INK} strokeWidth={1.3} />
      <path d="M-53,-27h20M-53,-23h20M-53,-19h20M-44,-31v-6h5" stroke={INK} strokeWidth={0.7} fill="none" />
      <path d="M-28,-15h22M-28,-17.5h22M-28,-20h20" stroke="#6B6257" strokeWidth={1.6} />
      {wheel(-68, 6)}{wheel(-36, 6)}{wheel(-22, 6)}
      <path d="M-4,-8v8M-8,0h8" stroke={INK} strokeWidth={2} />
      <g transform={`rotate(${n1(-84 * (1 - raise))} -5 -15)`}>
        <rect x={-6 + 1.4} y={-132 + 1} width={11} height={118} fill="#B4502F" opacity={0.9} />
        <path d={"M-6,-14V-132H5V-14" + Array.from({ length: 12 }, (_, i) => `M${i % 2 ? 5 : -6},${-14 - i * 9.8}L${i % 2 ? -6 : 5},${-14 - (i + 1) * 9.8}`).join("")} stroke={INK} strokeWidth={1.1} fill="none" />
        <rect x={-8} y={-137} width={15} height={6} fill={INK} />
        {raise > 0.98 && <g><path d={`M-0.5,-126V0`} stroke="#4A4541" strokeWidth={2.6} /><rect x={-5} y={-124 + head} width={9} height={12} fill="#D6A741" stroke={INK} strokeWidth={1} /></g>}
      </g>
      {raise > 0.98 && drilling && [0, 1, 2].map((i) => <circle key={i} cx={6 + i * 7 + Math.sin(frame / 5 + i) * 2} cy={-5 - i * 3 - ((frame + i * 9) % 18) * 0.4} r={3 + i + ((frame + i * 9) % 18) * 0.15} fill="none" stroke="#8F8779" strokeWidth={1} opacity={0.7 - ((frame + i * 9) % 18) / 30} />)}
    </g>
  );
};

export const UnderCity2: React.FC = () => {
  const frame = useCurrentFrame();
  const st = React.useMemo(buildUnder, []);
  const G = UG;
  const coverAt = (f: number) => ip(f, 250, 400);
  const cover = coverAt(frame), front = cover <= 0 ? -60 : -60 + 2040 * cover;
  const rise = (x: number) => ip(frame, 258 + (x / 1920) * 112, 322 + (x / 1920) * 112);
  const table = frame < 400 ? ip(frame, 50, 240, 584, 560, ios) : ip(frame, 400, 700, 560, 900, ios);
  const depth = [606, Math.max(606, table + 60), Math.max(606, Math.min(table + 30, 760))];
  const wetK = depth.map((d) => interpolate(table, [d - 26, d - 12], [1, 0], clamp));
  const dip = (x: number) => UW.reduce((a, wx, i) => a + 15 * wetK[i] * Math.exp(-(((x - wx) / 80) ** 2)), 0);
  const surf = (x: number) => table + dip(x) + 2 * Math.sin(x / 38 + frame / 9) + 1.4 * Math.sin(x / 91 - frame / 15);
  const sp: [number, number][] = [];
  for (let x = -40; x <= 1960; x += 16) sp.push([x, surf(x)]);
  const waterD = ptsD(sp) + "L1960,1100L-40,1100Z";
  const roofAt = (x: number) => { for (const s of st.slots) { if (s.k === "c1") continue; if (x > s.x && x < s.x + s.p.w) { const k = s.late ? rise(s.x) : 1; if (k > 0.05) return G - (s.k === "t1" || s.k[0] === "h" ? s.p.h : s.p.h + 5) * k; } } return x < front ? G - 6 : G; };
  const cam = 1 + 0.03 * (frame / UNDER2_FRAMES);
  const rigIn = ip(frame, 404, 452), rigUp = ip(frame, 452, 486);
  const drainO = fade(frame, 330, 360), drainFill = ip(frame, 352, 470, 0, 1, ios);
  const veh: [number, number, number, React.ReactNode][] = [[300, 2.3, 1, carEl("#B4502F")], [372, 1.7, 1, busEl("#C9D3C3")], [436, 2.0, 1, autoEl()], [424, 2.5, -1, carEl("#D6DADB")], [510, 1.5, 1, tankerEl()], [560, 2.6, -1, scooterEl()], [604, 2.2, 1, carEl("#E4CC96")], [650, 2.4, -1, autoEl()], [700, 1.8, -1, busEl("#DDBCA4")], [742, 2.3, 1, carEl("#8FA9B8")]];
  return (
    <PaperX wash={<AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(120,140,150,0.30) 0%, rgba(140,155,160,0.12) 30%, rgba(0,0,0,0) 41%)" }} />}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${cam})`, transformOrigin: "960px 640px" }}>
        <svg width={1920} height={1080} style={{ position: "absolute", overflow: "visible" }}>
          <Defs />
          <g filter="url(#wob)">
            {/* clouds */}
            {[[640, 96, 1.1, 0], [1130, 70, 0.8, 1], [240, 180, 0.7, 2], [1640, 190, 0.75, 3]].map(([cx, cy, s, i]) => {
              const x = cx + frame * 0.1 * (1 + i * 0.2);
              return <g key={i} opacity={0.6}>{cloudEl([[x - 90 * s, cy + 12, 40 * s], [x - 40 * s, cy - 14, 52 * s], [x + 24 * s, cy - 6, 58 * s], [x + 86 * s, cy + 14, 38 * s], [x - 6 * s, cy + 22, 44 * s], [x + 130 * s, cy + 24, 24 * s], [x - 134 * s, cy + 26, 22 * s]], "#C3CCCF", "ucl" + i, 0.3, 1.6)}</g>;
            })}
            {/* far skyline: a low tree line, then towers */}
            {st.farTowers.map((t, i) => { const k = rise(t.x) * fade(frame, 250, 260); return k > 0 && <g key={i} opacity={0.5}><rect x={t.x} y={G - t.h * k} width={t.w} height={t.h * k} fill="#C5CBC9" /><rect x={t.x} y={G - t.h * k} width={t.w} height={t.h * k} fill="url(#grid)" opacity={0.3} /><path d={`M${t.x},${G}V${G - t.h * k}H${t.x + t.w}V${G}`} stroke={INK} strokeWidth={1} fill="none" opacity={0.6} /></g>; })}
            <path d={ptsD(st.far) + `L1940,${G}L-20,${G}Z`} fill="#B9C4A8" opacity={0.55 - 0.3 * cover} />
            <path d={ptsD(st.far)} stroke={INK} strokeWidth={1} fill="none" opacity={0.35} />
            {rainEl(st.rainA, frame, -30, roofAt, 1)}
            {/* trees behind the houses */}
            {st.trees.map(([x, r, tone, felled], i) => { const k = felled ? 1 - rise(x - 40) : 1; return k > 0.02 && <g key={i} transform={`translate(${x},${G}) scale(${n1(0.6 + 0.4 * k)})`} opacity={Math.min(1, k * 1.6)}>{treeEl("ut" + i, r, tone)}</g>; })}
            {st.palms.map(([x, h], i) => <g key={i} transform={`translate(${x},${G}) rotate(${n1(Math.sin(frame / 22 + i) * 1.2)})`}>{palmEl("up" + i, h)}</g>)}
            {/* buildings */}
            {st.slots.map((s) => {
              const k = s.late ? rise(s.x) : 1;
              if (k <= 0) return null;
              const H = s.p.h + 60;
              return (
                <g key={s.k} transform={`translate(${s.x},${G})`}>
                  <clipPath id={"ucp" + s.k}><rect x={-240} y={-H * k} width={s.p.w + 480} height={H * k + 2} /></clipPath>
                  <g clipPath={`url(#ucp${s.k})`}>
                    {s.p.art}
                    {lightsEl(s.p.lights, frame, s.late ? 340 + (s.x / 1920) * 112 : 130, s.late ? 440 : 600)}
                    {s.k === "c1" && <g transform={`translate(${-168 * (0.5 + 0.18 * Math.sin(frame / 90))},-230)`}><rect x={-4} y={0} width={8} height={4} fill={INK} /><path d={`M0,4v${n1(54 + 10 * Math.sin(frame / 60))}`} stroke={INK} strokeWidth={0.9} /><path d={`M-9,${n1(60 + 10 * Math.sin(frame / 60))}h18v4h-18z`} fill="#8F8779" stroke={INK} strokeWidth={0.8} /></g>}
                    {s.k === "c1" && Math.floor(frame / 18) % 2 === 0 && <circle cx={0} cy={-270} r={5} fill={ALARM} opacity={0.35} />}
                  </g>
                </g>
              );
            })}
            {/* the ground */}
            {st.soil}
            {st.trees.map(([x, r, , felled], i) => <path key={i} transform={`translate(${x},${G + 2})`} d={rootsD("urt" + i, r * 1.3, r * 1.5)} stroke="#4A3626" strokeWidth={1.5} fill="none" opacity={felled ? 0.75 - 0.4 * rise(x - 40) : 0.75} strokeLinecap="round" />)}
            {/* foundations */}
            {st.slots.map((s) => {
              const k = s.late ? rise(s.x) : 1;
              if (k <= 0 || s.found === "none") return null;
              const w = s.k === "o1" ? 168 : s.k === "t1" ? 64 : s.p.w - (s.k === "s1" ? 12 : 0), dpt = s.found === "pile" ? 170 : s.found === "pad" ? 40 : 16;
              return (
                <g key={s.k} transform={`translate(${s.x},${G})`}>
                  <clipPath id={"ufp" + s.k}><rect x={-20} y={0} width={w + 40} height={dpt * k + 1} /></clipPath>
                  <g clipPath={`url(#ufp${s.k})`}>
                    {s.found === "stone" && Array.from({ length: Math.floor(w / 15) }, (_, i) => <rect key={i} x={i * 15 + rr(s.k + "sx" + i, -1, 2)} y={1 + (i % 2) * 2} width={13} height={rr(s.k + "sh" + i, 8, 13)} rx={3} fill="#BDB2A8" stroke={INK} strokeWidth={1} />)}
                    {s.found === "pad" && [0.06, 0.36, 0.66, 0.94].map((t, i) => <g key={i}><rect x={w * t - 3} y={0} width={6} height={26} fill={CONC} stroke={INK} strokeWidth={1} /><path d={`M${w * t - 13},36l4,-10h18l4,10z`} fill={CONC} stroke={INK} strokeWidth={1.1} strokeLinejoin="round" /><path d={`M${w * t - 13},36l4,-10h18l4,10z`} fill="url(#dots)" opacity={0.3} /></g>)}
                    {s.found === "pile" && <g>
                      <rect x={18 + 2} y={1.5} width={w - 18} height={46} fill="#E3DCCB" />
                      <rect x={18} y={0} width={w - 18} height={46} fill="url(#h45w)" opacity={0.18} />
                      <path d={`M18,0V46H${w}V0M18,23H${w}` + Array.from({ length: 5 }, (_, i) => `M${18 + (i + 1) * ((w - 18) / 6)},0V46`).join("")} stroke={INK} strokeWidth={1.3} fill="none" />
                      <g transform="translate(34,21) scale(0.7)">{carEl("#B4502F")}</g><g transform="translate(96,21) scale(0.7)">{carEl("#D6DADB")}</g><g transform="translate(62,44) scale(0.7)">{carEl("#8FA9B8")}</g><g transform="translate(124,44) scale(0.7)">{carEl("#E4CC96")}</g>
                      {[0.14, 0.38, 0.62, 0.86].map((t, i) => <g key={i}><rect x={18 + (w - 18) * t - 5} y={46} width={10} height={120 - i * 8} fill={CONC} stroke={INK} strokeWidth={1.1} /><rect x={18 + (w - 18) * t - 5} y={46} width={10} height={120 - i * 8} fill="url(#h45)" opacity={0.35} /></g>)}
                    </g>}
                  </g>
                </g>
              );
            })}
            {/* buried services, laid with the road */}
            <clipPath id="ufront"><rect x={-60} y={G - 40} width={Math.max(0, front + 60)} height={160} /></clipPath>
            <g clipPath="url(#ufront)">
              <path d={`M-40,${G + 17}H1960`} stroke="#3B3733" strokeWidth={3} /><path d={`M-40,${G + 12.5}H1960`} stroke="#D9823B" strokeWidth={1.4} strokeDasharray="7 5" />
              {pipeEl(-40, 1960, G + 58, 10, "#9FB3BD", "uwm", 170)}
              {pipeEl(-40, 1786, G + 94, 15, "#B98567", "usw", 120)}
              {[318, 1262].map((x) => <g key={x}><rect x={x - 11 + 1.5} y={G - 3} width={22} height={90} fill="#D5CDBF" /><path d={`M${x - 11},${G - 4}V${G + 87}M${x + 11},${G - 4}V${G + 87}` + Array.from({ length: 9 }, (_, i) => `M${x - 4},${G + 8 + i * 9}h8`).join("")} stroke={INK} strokeWidth={1.2} fill="none" /><rect x={x - 14} y={G - 7} width={28} height={4} fill={INK} /></g>)}
              <g transform={`translate(1128,${G + 58})`}><path d="M-8,-7l16,14v-14l-16,14z" fill={C.rust} stroke={INK} strokeWidth={1.1} strokeLinejoin="round" /><path d="M0,0v-16M-7,-16h14" stroke={INK} strokeWidth={1.8} /></g>
            </g>
            {/* storm drain on the right */}
            <g opacity={drainO}>
              <rect x={1794} y={G + 4} width={170} height={74} fill="#E9E2D3" />
              <rect x={1794} y={G + 78 - 52 * drainFill} width={170} height={52 * drainFill} fill={WATER} opacity={0.85} />
              <path d={`M1794,${G + 78 - 52 * drainFill}` + Array.from({ length: 12 }, (_, i) => `L${1794 + i * 15},${n1(G + 78 - 52 * drainFill + Math.sin(i * 1.4 + frame / 4) * 1.6)}`).join("")} stroke={WLINE} strokeWidth={2} fill="none" />
              <path d={`M1800,${G + 78 - 30 * drainFill}H1960`} stroke="#EAF2F4" strokeWidth={1.4} strokeDasharray="14 22" strokeDashoffset={-frame * 4} opacity={0.8 * drainFill} />
              <path d={`M1786,${G - 4}V${G + 86}H1964V${G + 78}H1794V${G - 4}Z`} fill={CONC} stroke={INK} strokeWidth={1.5} strokeLinejoin="round" />
              <path d={`M1786,${G - 4}V${G + 86}H1964V${G + 78}H1794V${G - 4}Z`} fill="url(#h45)" opacity={0.5} />
              {cover > 0.9 && [0, 1, 2].map((i) => <path key={i} d={`M${1802 + i * 8},${G}q${n1(Math.sin(frame / 3 + i) * 2)},${20} 0,${n1(78 - 52 * drainFill)}`} stroke={WATER} strokeWidth={2.4} fill="none" opacity={0.9} />)}
            </g>
            {/* ground water */}
            <rect x={-40} y={560} width={2000} height={Math.max(0, table - 560)} fill={WATER} opacity={0.13 * fade(frame, 400, 430)} style={{ mixBlendMode: "multiply" }} />
            <path d={waterD} fill="#5C93BA" opacity={0.6} style={{ mixBlendMode: "multiply" }} />
            <path d={waterD} fill="url(#h135)" opacity={0.08} />
            {[12, 27, 46, 70].map((dy, i) => <path key={i} d={ptsD(sp.map((p) => [p[0], p[1] + dy + Math.sin(p[0] / 50 + i * 2 + frame / 12) * 1.5] as [number, number]))} stroke="#EAF2F4" strokeWidth={1.4} fill="none" strokeDasharray={`${26 - i * 4} ${30 + i * 16}`} strokeDashoffset={frame * (0.5 + i * 0.2) * (i % 2 ? 1 : -1)} opacity={0.6 - i * 0.11} />)}
            <path d={Array.from({ length: 110 }, (_, i) => { const x = rr("cf" + i, -20, 1940); return `M${n1(x)},${n1(surf(x) - 3)}v${-n1(rr("ch" + i, 3, 11))}`; }).join("")} stroke={WLINE} strokeWidth={1.1} opacity={0.4} fill="none" />
            <path d={ptsD(sp)} stroke={WLINE} strokeWidth={3.2} fill="none" strokeLinecap="round" />
            <line x1={0} y1={560} x2={1920} y2={560} stroke={WLINE} strokeWidth={1.8} strokeDasharray="12 10" opacity={fade(frame, 420, 450) * 0.8} />
            {/* soaking drops */}
            {st.open.map((x, i) => {
              const per = 64 + rr("op" + i, 0, 60), vel = rr("ov" + i, 2.5, 3.4), t = (frame + rr("oo" + i, 0, 120)) % per, start = frame - t;
              if (start < 20 || x < -60 + 2040 * coverAt(start) + 12) return null;
              const y = G + 5 + t * vel, sy = surf(x);
              if (y < sy - 2) { const xx = x + Math.sin(y / 15 + i) * 3; return <g key={i} opacity={Math.min(1, t / 4)}><path d={`M${n1(xx)},${n1(y)}q${n1(Math.sin((y - 8) / 15 + i) * 3 - Math.sin(y / 15 + i) * 3)},-6 ${n1(Math.sin((y - 14) / 15 + i) * 3 - Math.sin(y / 15 + i) * 3)},-14`} stroke={WLINE} strokeWidth={1.5} fill="none" opacity={0.55} strokeLinecap="round" /><circle cx={n1(xx)} cy={n1(y)} r={3} fill={WLINE} /></g>; }
              const a = (y - sy) / vel;
              return a < 12 ? <ellipse key={i} cx={x} cy={sy} rx={4 + a * 1.6} ry={1.2 + a * 0.2} fill="none" stroke="#EAF2F4" strokeWidth={1.5} opacity={0.9 * (1 - a / 12)} /> : null;
            })}
            {/* open ground: grass tufts and puddles; then the road is laid from the left */}
            <path d={Array.from({ length: 150 }, (_, i) => { const x = rr("gt" + i, Math.max(0, front), 1920); return x > front + 6 ? `M${n1(x)},${G}l-2.5,-6M${n1(x)},${G}l0.5,-8M${n1(x)},${G}l3,-5.5` : ""; }).join("")} stroke="#5F7A4C" strokeWidth={1.2} fill="none" strokeLinecap="round" />
            <path d={`M${Math.max(-40, front)},${G}H1960`} stroke={INK} strokeWidth={2.4} />
            {[130 + 60, 660, 1168, 1560, 1730].map((x, i) => x > front + 30 && frame > 40 && <g key={i} opacity={fade(frame, 40 + i * 12, 90 + i * 12)}><ellipse cx={x} cy={G + 1} rx={22 + i * 2} ry={3} fill={WATER} stroke={WLINE} strokeWidth={1} /><ellipse cx={x + Math.sin(i) * 8} cy={G + 1} rx={((frame + i * 7) % 20) * 0.8} ry={((frame + i * 7) % 20) * 0.12} fill="none" stroke="#EAF2F4" strokeWidth={1} opacity={1 - ((frame + i * 7) % 20) / 20} /></g>)}
            {cover > 0 && <g>
              <rect x={-40} y={G - 5} width={front + 40} height={8} fill="#45403B" />
              <rect x={-40} y={G + 3} width={front + 40} height={8} fill="#BDB5A6" />
              <rect x={-40} y={G + 3} width={front + 40} height={8} fill="url(#dots)" opacity={0.5} />
              <path d={`M-40,${G - 5}H${front}v16H-40M-40,${G + 3}H${front}`} stroke={INK} strokeWidth={1.4} fill="none" />
              <path d={`M-40,${G - 1}H${front}`} stroke="#EFE6D6" strokeWidth={1} strokeDasharray="12 14" opacity={0.7} />
              {/* run-off: a sheet of water sliding along the top */}
              <path d={`M-40,${G - 7}H${Math.min(front, 1802)}`} stroke={WATER} strokeWidth={3.4} opacity={0.95} />
              <path d={`M-40,${G - 8}H${Math.min(front, 1802)}`} stroke="#EAF2F4" strokeWidth={1.3} strokeDasharray="16 26" strokeDashoffset={-frame * 5} opacity={0.9} />
              <path d={Array.from({ length: 26 }, (_, i) => { const x = ((i * 83 + frame * 5) % 1900) - 20; return x < Math.min(front, 1790) - 10 ? `M${n1(x)},${G - 9}q5,-4 10,0` : ""; }).join("")} stroke={WLINE} strokeWidth={1.3} fill="none" opacity={0.8} />
            </g>}
            {/* traffic */}
            {veh.map(([t0, v, dir, el], i) => { if (frame < t0) return null; const x = dir > 0 ? -90 + (frame - t0) * v : 2010 - (frame - t0) * v; if (x < -100 || x > 2020) return null; return <g key={i} transform={`translate(${n1(x)},${n1(G - 5 + (dir > 0 ? 0 : 0))}) scale(${dir},1)`}>{el}</g>; })}
            {/* the wells */}
            {UW.map((x, i) => {
              const d = depth[i], cas = G + 178, dry = wetK[i] < 0.5, lvl = Math.min(d, surf(x));
              const o = fade(frame, 60 + i * 20, 80 + i * 20);
              const bub = wetK[i] > 0.02 && wetK[i] < 0.98;
              return (
                <g key={i} opacity={o}>
                  <rect x={x - 4} y={cas} width={8} height={d - cas} fill="#F1EADC" />
                  <rect x={x - 6} y={G} width={12} height={cas - G} fill="#F1EADC" />
                  <rect x={x - 4} y={Math.max(lvl, cas)} width={8} height={Math.max(0, d - Math.max(lvl, cas))} fill={WATER} />
                  {lvl < cas && <rect x={x - 6} y={lvl} width={12} height={cas - lvl} fill={WATER} />}
                  <path d={`M${x - 6},${G}V${cas}h2V${d}q4,5 8,0V${cas}h2V${G}`} stroke={INK} strokeWidth={1.6} fill="none" strokeLinejoin="round" />
                  <path d={Array.from({ length: 4 }, (_, j) => `M${x - 8},${G + 36 + j * 40}h16`).join("")} stroke={INK} strokeWidth={2} />
                  <path d={`M${x},${G - 16}V${d - 24}`} stroke="#4A4541" strokeWidth={1.6} />
                  <rect x={x - 3} y={d - 25} width={6} height={19} rx={2.5} fill={dry ? "#C98B7E" : "#8FA3AD"} stroke={dry ? ALARM : INK} strokeWidth={1.2} />
                  <path d={`M${x - 3},${d - 13}h6M${x - 3},${d - 10.5}h6`} stroke={dry ? ALARM : INK} strokeWidth={0.7} />
                  <circle cx={x} cy={d - 15} r={15} fill="none" stroke={dry ? ALARM : WLINE} strokeWidth={2.6} strokeDasharray={dry ? "5 4" : undefined} />
                  {bub && [0, 1, 2].map((j) => <circle key={j} cx={x + (j - 1) * 2} cy={d - 26 - ((frame * 2 + j * 11) % 34)} r={1.6} fill="none" stroke={WLINE} strokeWidth={1} />)}
                  {i === 1 && frame > 404 && <g transform={`translate(${x - 260 * (1 - rigIn)},${G - 5})`}>{rigEl(frame, rigUp, frame < 700)}</g>}
                  <g transform={`translate(${x},${G - (cover > 0 && x < front ? 5 : 0)})`}>{i === 0 ? handPump(wetK[0], frame) : motorHead(i === 1 ? "#3B3733" : "#4E7A99", i === 2, wetK[i], frame)}</g>
                </g>
              );
            })}
            {rainEl(st.rainB, frame, -60, () => G - 2, 1, "#5E8CAB", 2.6)}
          </g>
        </svg>
        <div style={{ position: "absolute", left: 1436, top: 568, fontFamily: mono, fontSize: 19, letterSpacing: "0.16em", color: "#2F5F80", background: "rgba(239,230,214,0.9)", border: "1px solid rgba(47,95,128,0.5)", padding: "4px 10px", opacity: fade(frame, 440, 464) }}>WHERE THE WATER USED TO BE</div>
        <div style={{ position: "absolute", left: UW[1] + 30, top: 936, fontFamily: sans, fontSize: 30, color: C.paper, background: "rgba(30,27,24,0.86)", padding: "8px 16px", opacity: fade(frame, 700, 724) }}>Some wells now go down 1,500 feet.</div>
        <div style={{ position: "absolute", left: UW[0] - 96, top: 570, fontFamily: mono, fontSize: 20, letterSpacing: "0.14em", color: ALARM, background: "rgba(239,230,214,0.94)", border: `1.5px solid ${ALARM}`, padding: "3px 10px", opacity: fade(frame, 620, 644) }}>DRY</div>
        <div style={{ position: "absolute", left: UW[2] + 30, top: 724, fontFamily: mono, fontSize: 20, letterSpacing: "0.14em", color: ALARM, background: "rgba(239,230,214,0.94)", border: `1.5px solid ${ALARM}`, padding: "3px 10px", opacity: fade(frame, 636, 660) }}>DRY</div>
      </div>
      <div style={{ position: "absolute", left: 96, top: 80, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: fade(frame, 6, 30) }}>UNDER THE CITY</div>
      <div style={{ position: "absolute", right: 110, top: 80, textAlign: "right", fontFamily: sans, fontSize: 36, color: C.ink }}>
        <div style={{ opacity: fade(frame, 90, 114) * (1 - fade(frame, 250, 280)) }}>Rain soaks in. The ground fills.</div>
        <div style={{ opacity: fade(frame, 300, 324), marginTop: -46 }}>On concrete, rain runs off.</div>
      </div>
    </PaperX>
  );
};

// ================================================================ 7.6 borewells, v2
export const BORE2_FRAMES = 720;
const BG = 250, BX = 330, FT = 0.6; // ground line, bore centre, pixels per foot
const bb = [
  (x: number) => BG + 24 + 4 * Math.sin(x / 90 + 1),
  (x: number) => BG + 96 + 9 * Math.sin(x / 150 + 2) + 4 * Math.sin(x / 47),
  (x: number) => BG + 236 + 12 * Math.sin(x / 190 + 0.5) + 5 * Math.sin(x / 61 + 1),
];
const buildBore = () => {
  const N = 139;
  const order = Array.from({ length: N }, (_, i) => [random(`bo${i}`), i] as [number, number]).sort((a, b) => a[0] - b[0]).map((p) => p[1]);
  const rank: number[] = [];
  order.forEach((idx, k) => (rank[idx] = k));
  let wall = "";
  for (let y = 4; y < 1000 - 505; y += 18) wall += `L${n1(-9 + rr("bwl" + y, -1.6, 1.6))},${505 + y}`;
  let wallR = "";
  for (let y = 4; y < 1000 - 505; y += 18) wallR += `L${n1(9 + rr("bwr" + y, -1.6, 1.6))},${505 + y}`;
  return { rank, soil: soilArt("bs", -280, 1040, BG, 1240, bb, 1.2), house: pcHouse("bh", 150, 66, "#E7D3B6"), apt: pcApartment("ba", 118, 5, 31, "#DDBCA4", { balc: true, shop: true, roof: 1 }), tree: treeEl("bt", 54, 0), tree2: treeEl("bt2", 46, 2), palm: palmEl("bp", 150), wall, wallR };
};
// the wellhead at full size: capped casing, riser with a gauge and a gate valve, starter box, plastic tank on a stand, a tap and a row of pots
const heroHead = (wet: number, frame: number): React.ReactNode => {
  const pipe = (d: string, col = "#8FA3AD", w = 9) => <g><path d={d} stroke={INK} strokeWidth={w + 2.6} fill="none" strokeLinejoin="round" /><path d={d} stroke={col} strokeWidth={w - 0.6} fill="none" strokeLinejoin="round" /><path d={d} stroke="#F4EDE0" strokeWidth={1.4} fill="none" strokeLinejoin="round" opacity={0.55} transform="translate(-1.6,-1.6)" /></g>;
  const run = wet > 0.5;
  return (
    <g>
      {/* concrete apron */}
      <rect x={-64} y={-8} width={330} height={10} fill={CONC} stroke={INK} strokeWidth={1.4} />
      <rect x={-64} y={-8} width={330} height={10} fill="url(#dots)" opacity={0.35} />
      {/* starter panel on a post */}
      <path d="M-44,-8v-108" stroke={INK} strokeWidth={4} /><path d="M-44,-8v-108" stroke="#9A8468" strokeWidth={1.6} />
      <path d="M-64,-120l20,-9l20,9z" fill="#B4502F" stroke={INK} strokeWidth={1.2} strokeLinejoin="round" />
      <rect x={-60 + 2} y={-118 + 1.5} width={32} height={40} fill="#C9CDC9" /><rect x={-60} y={-118} width={32} height={40} fill="none" stroke={INK} strokeWidth={1.5} />
      <circle cx={-52} cy={-109} r={3} fill={run ? "#5F9B5A" : "#7B746A"} stroke={INK} strokeWidth={0.8} /><circle cx={-42} cy={-109} r={3} fill={run ? "#7B746A" : ALARM} stroke={INK} strokeWidth={0.8} />
      <circle cx={-44} cy={-95} r={6.5} fill={C.paper} stroke={INK} strokeWidth={1} /><path d={`M-44,-95l${run ? "3.5,-4.5" : "-5,2"}`} stroke={INK} strokeWidth={1} />
      <rect x={-56} y={-86} width={8} height={5} fill={INK} /><rect x={-42} y={-86} width={8} height={5} fill={C.rust} stroke={INK} strokeWidth={0.6} />
      <path d="M-44,-78C-40,-40 -26,-44 -12,-40" stroke={INK} strokeWidth={1.8} fill="none" />
      {/* casing stub and cap */}
      <rect x={-12 + 2} y={-36 + 1.5} width={24} height={28} fill="#A9B4B8" /><rect x={-12} y={-36} width={24} height={28} fill="none" stroke={INK} strokeWidth={1.6} />
      <rect x={4} y={-36} width={8} height={28} fill="url(#h45)" opacity={0.5} />
      <path d="M-12,-27h24M-12,-17h24" stroke={INK} strokeWidth={0.7} opacity={0.6} />
      <rect x={-18} y={-44} width={36} height={8} fill="#3B3733" stroke={INK} strokeWidth={1.2} />
      {[-13, -5, 5, 13].map((x) => <circle key={x} cx={x} cy={-40} r={1.5} fill="#CFC8BB" />)}
      {/* tank on a stand */}
      <path d="M52,-8v-34M112,-8v-34M48,-42h68M52,-8l60,-34M112,-8l-60,-34M52,-25h60" stroke={INK} strokeWidth={1.8} fill="none" />
      <rect x={46 + 3} y={-128 + 2} width={72} height={86} rx={13} fill="#3B3733" /><rect x={46} y={-128} width={72} height={86} rx={13} fill="none" stroke={INK} strokeWidth={1.8} />
      <path d="M47,-108h70M47,-96h70M47,-76h70M47,-64h70" stroke="#EFE6D6" strokeWidth={1} opacity={0.4} /><path d="M56,-120v70" stroke="#EFE6D6" strokeWidth={3} opacity={0.18} />
      <path d="M62,-128q20,-16 40,0z" fill="#3B3733" stroke={INK} strokeWidth={1.6} strokeLinejoin="round" /><rect x={76} y={-142} width={12} height={5} fill={INK} />
      {/* riser: up from the cap, over, and down into the tank */}
      {pipe("M0,-44V-156H82V-138")}
      <rect x={-7} y={-64} width={14} height={6} fill="#6F8590" stroke={INK} strokeWidth={1} /><rect x={-7} y={-134} width={14} height={6} fill="#6F8590" stroke={INK} strokeWidth={1} />
      <path d="M-5,-100h-12" stroke={INK} strokeWidth={2} /><circle cx={-22} cy={-100} r={8} fill={C.paper} stroke={INK} strokeWidth={1.4} /><path d={`M-22,-100l${run ? n1(4 + Math.sin(frame / 2) * 0.7) + ",-4" : "-5,3"}`} stroke={ALARM} strokeWidth={1.2} />
      <path d="M26,-165l24,18v-18l-24,18z" fill={C.rust} stroke={INK} strokeWidth={1.3} strokeLinejoin="round" /><path d="M38,-156v-18" stroke={INK} strokeWidth={2.4} /><ellipse cx={38} cy={-176} rx={13} ry={3.6} fill="none" stroke={INK} strokeWidth={2.2} />
      {/* tap and the queue of pots */}
      {pipe("M118,-54H136V-46", "#B98A3E", 5)}
      <path d="M130,-58v-7M125,-65h10" stroke={INK} strokeWidth={1.8} />
      {wet > 0.02 && <g opacity={Math.min(1, wet * (wet < 0.98 ? 0.6 + 0.4 * Math.sin(frame * 1.7) : 1))}><path d={`M136,-43q${n1(Math.sin(frame / 3) * 0.8)},10 0,18`} stroke={WATER} strokeWidth={4.5} fill="none" /><path d="M134.6,-43v17" stroke="#EAF2F4" strokeWidth={1.1} /></g>}
      {potEl(136, -8, "#D9823B", 1.45)}
      {potEl(168, -8, "#6F9B6B", 1.3)}{potEl(194, -8, "#4E7A99", 1.4)}{potEl(221, -8, "#E2B93B", 1.2)}{potEl(244, -8, "#D9823B", 1.3)}
      <path d="M130,-36q6,-5 12,0" stroke={INK} strokeWidth={0.8} fill="none" opacity={0.6} />
    </g>
  );
};
const wellIcon = (d: number, frame: number, i: number): React.ReactNode => {
  const part = (col: string, body: string, wet: boolean) => (
    <g>
      <path d="M-18,0H19" stroke={col} strokeWidth={1.5} strokeLinecap="round" /><path d="M0,1v10" stroke={col} strokeWidth={1.4} strokeDasharray="3 2.4" />
      <rect x={-9} y={-3.2} width={18} height={3.2} fill={col} />
      <rect x={-4 + 1} y={-17 + 0.8} width={8} height={14} fill={body} /><rect x={-4} y={-17} width={8} height={14} fill="none" stroke={col} strokeWidth={1.3} />
      <rect x={-6.5} y={-20.5} width={13} height={3.6} fill={col} />
      <path d="M0,-20V-31Q0,-38 7,-38H9Q15,-38 15,-32V-28" stroke={col} strokeWidth={5.2} fill="none" /><path d="M0,-20V-31Q0,-38 7,-38H9Q15,-38 15,-32V-28" stroke={body} strokeWidth={2.4} fill="none" />
      <path d="M5,-40.5v-5M0.5,-46h9" stroke={col} strokeWidth={1.7} strokeLinecap="round" />
      {wet ? <ellipse cx={15} cy={-0.8} rx={6} ry={1.5} fill={WATER} opacity={0.9} /> : <path d="M10,0.5l3,3.5l-2,3M17,0.5l-1,3l2.5,2.5" stroke={col} strokeWidth={1} fill="none" />}
    </g>
  );
  const bob = Math.sin(frame / 9 + i * 1.7) * 0.8;
  return (
    <g>
      {d < 1 && <g opacity={1 - d}>{part(INK, "#A9B9C0", true)}</g>}
      {d > 0 && <g opacity={d}>{part(ALARM, "#E9C9BD", false)}</g>}
      {d < 1 && <path d="M15,-25.5q-4,5.6 0,8.4q4,-2.8 0,-8.4z" fill={WATER} stroke={WLINE} strokeWidth={1} transform={`translate(0,${n1(bob + d * 16)})`} opacity={1 - d} />}
    </g>
  );
};

export const Borewells2: React.FC = () => {
  const frame = useCurrentFrame();
  const st = React.useMemo(buildBore, []);
  const N = 139, DRY = 69, COLS = 20, IX = 826, IY = 500, CW = 52, CH = 62;
  // camera: close on the wellhead, travel down the shaft to the pump, then pull back to the full section on the left
  const down = ip(frame, 70, 200), back = ip(frame, 268, 336);
  const s = lerp(1.75, 1, back), fx = lerp(lerp(385, 405, down), 960, back), fy = lerp(lerp(205, 872, down), 540, back);
  const level = ip(frame, 80, 262, 540, 985, ios);
  const cas = 505, bot = 1000, pT = 905, intake = 939;
  const wet = interpolate(level, [intake - 12, intake + 6], [1, 0], clamp);
  const surf = (x: number) => level + 18 * wet * Math.exp(-(((x - BX) / 95) ** 2)) + 1.8 * Math.sin(x / 30 + frame / 9) + 1.2 * Math.sin(x / 71 - frame / 14);
  const sp: [number, number][] = [];
  for (let x = -280; x <= 1040; x += 15) sp.push([x, surf(x)]);
  const waterD = ptsD(sp) + "L1040,1240L-280,1240Z";
  const lv = Math.min(bot, surf(BX));
  const dry = interpolate(frame, [420, 600], [0, DRY], { ...clamp, easing: ios });
  const edge = lerp(2300, 610, back);
  const mask = `linear-gradient(90deg, #000 0px, #000 ${Math.round(edge)}px, transparent ${Math.round(edge + 100)}px)`;
  const pumpDry = wet < 0.5;
  return (
    <PaperX wash={<AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(226,185,59,0.16) 0%, rgba(226,185,59,0.05) 30%, rgba(0,0,0,0) 45%)" }} />}>
      <div style={{ position: "absolute", inset: 0, WebkitMaskImage: mask, maskImage: mask }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <Defs />
          <g transform={`translate(${n1(960 - fx * s)},${n1(540 - fy * s)}) scale(${s})`}>
            <g filter="url(#wob)">
              {/* behind: palm, trees, a house, a block of flats, a compound wall */}
              <g transform={`translate(-96,${BG}) rotate(${n1(Math.sin(frame / 24) * 1)})`}>{st.palm}</g>
              <g transform={`translate(168,${BG})`}>{st.tree}</g>
              <g transform={`translate(742,${BG}) scale(1.5)`}>{st.apt.art}</g>
              <g transform={`translate(676,${BG})`}>{st.tree2}</g>
              <g transform={`translate(470,${BG}) scale(1.45)`}>{st.house.art}</g>
              <g>
                <rect x={-280} y={BG - 34 + 1.5} width={1320} height={34} fill="#D9C7A8" />
                <rect x={-280} y={BG - 34} width={1320} height={34} fill="url(#brick)" opacity={0.55} />
                <path d={`M-280,${BG - 34}H1040M-280,${BG - 38}H1040`} stroke={INK} strokeWidth={1.5} />
                {Array.from({ length: 12 }, (_, i) => <rect key={i} x={-270 + i * 112} y={BG - 42} width={12} height={42} fill="#C9B79A" stroke={INK} strokeWidth={1.1} />)}
              </g>
              {/* service pole and wire */}
              <path d={`M250,${BG}V${BG - 118}`} stroke={INK} strokeWidth={5} /><path d={`M250,${BG}V${BG - 118}`} stroke="#9A8468" strokeWidth={2.2} />
              <path d={`M236,${BG - 108}h28M240,${BG - 108}v-6M260,${BG - 108}v-6`} stroke={INK} strokeWidth={2.2} />
              <path d={`M-280,${BG - 100}Q0,${BG - 78} 240,${BG - 114}M260,${BG - 114}Q270,${BG - 100} 286,${BG - 112}`} stroke={INK} strokeWidth={1} fill="none" />
              {/* the ground */}
              {st.soil}
              <path transform={`translate(168,${BG + 2})`} d={rootsD("brt", 78, 84)} stroke="#4A3626" strokeWidth={1.6} fill="none" opacity={0.75} strokeLinecap="round" />
              <path transform={`translate(676,${BG + 2})`} d={rootsD("brt2", 66, 70)} stroke="#4A3626" strokeWidth={1.6} fill="none" opacity={0.75} strokeLinecap="round" />
              <path d={Array.from({ length: 90 }, (_, i) => { const x = rr("bg" + i, -280, 1040); return x > BX - 70 && x < BX + 270 ? "" : `M${n1(x)},${BG}l-2.5,-6M${n1(x)},${BG}l0.5,-8M${n1(x)},${BG}l3,-5.5`; }).join("")} stroke="#8A8A52" strokeWidth={1.2} fill="none" strokeLinecap="round" />
              <path d={`M-280,${BG}H1040`} stroke={INK} strokeWidth={2.4} />
              {/* ground water */}
              <path d={waterD} fill="#5C93BA" opacity={0.6} style={{ mixBlendMode: "multiply" }} />
              {[10, 24, 42, 66].map((dy, i) => <path key={i} d={ptsD(sp.map((p) => [p[0], p[1] + dy + Math.sin(p[0] / 50 + i * 2 + frame / 12) * 1.5] as [number, number]))} stroke="#EAF2F4" strokeWidth={1.3} fill="none" strokeDasharray={`${24 - i * 4} ${28 + i * 16}`} strokeDashoffset={frame * (0.5 + i * 0.2) * (i % 2 ? 1 : -1)} opacity={0.6 - i * 0.11} />)}
              <path d={Array.from({ length: 80 }, (_, i) => { const x = rr("bcf" + i, -270, 1030); return `M${n1(x)},${n1(surf(x) - 3)}v${-n1(rr("bch" + i, 3, 10))}`; }).join("")} stroke={WLINE} strokeWidth={1} opacity={0.4} fill="none" />
              <path d={ptsD(sp)} stroke={WLINE} strokeWidth={3} fill="none" strokeLinecap="round" />
              {/* the bore: steel casing through the loose ground, then a bare hole in rock */}
              <rect x={BX - 13} y={BG} width={26} height={cas - BG} fill="#F1EADC" />
              <path d={`M${BX - 9},${cas}` + st.wall.replace(/L(-?[\d.]+),/g, (_m, a) => `L${n1(BX + parseFloat(a))},`) + `L${BX - 7},${bot}Q${BX},${bot + 9} ${BX + 7},${bot}` + st.wallR.split("L").filter(Boolean).reverse().map((q) => { const [a, b] = q.split(","); return `L${n1(BX + parseFloat(a))},${b}`; }).join("") + `L${BX + 9},${cas}Z`} fill="#F1EADC" stroke={INK} strokeWidth={1.6} strokeLinejoin="round" />
              <clipPath id="bbore"><rect x={BX - 8} y={cas - 2} width={16} height={bot - cas + 5} /></clipPath>
              <g clipPath="url(#bbore)">
                <rect x={BX - 12} y={lv} width={24} height={bot + 10 - lv} fill={WATER} opacity={0.95} />
                <path d={`M${BX - 12},${n1(lv)}q6,${n1(Math.sin(frame / 5) * 2.4)} 12,0t12,0`} stroke={WLINE} strokeWidth={2} fill="none" />
                <path d={`M${BX - 6},${lv + 12}V${bot}`} stroke="#EAF2F4" strokeWidth={1.2} strokeDasharray="10 22" opacity={0.5} />
              </g>
              {[-1, 1].map((sd) => <g key={sd}>
                <rect x={sd < 0 ? BX - 13 : BX + 9.5} y={BG} width={3.5} height={cas - BG} fill="#8FA3AD" stroke={INK} strokeWidth={1.1} />
                {Array.from({ length: 5 }, (_, j) => <rect key={j} x={sd < 0 ? BX - 15.5 : BX + 9.5} y={BG + 28 + j * 50} width={6} height={7} fill="#6F8590" stroke={INK} strokeWidth={0.9} />)}
                <path d={`M${sd < 0 ? BX - 13 : BX + 13},${cas}l${sd * 4},6h${-sd * 7}z`} fill={INK} />
              </g>)}
              {/* riser pipe, cable, and the pump hanging near the bottom */}
              <rect x={BX - 2.6} y={BG - 44} width={5.2} height={pT - BG + 44} fill="#9FB3BD" stroke={INK} strokeWidth={1} />
              {wet > 0.02 && <path d={`M${BX},${pT}V${BG - 40}`} stroke="#F4F8F8" strokeWidth={1.8} strokeDasharray="7 15" strokeDashoffset={-frame * 3.2} opacity={0.95 * wet} />}
              {Array.from({ length: 10 }, (_, j) => <rect key={j} x={BX - 4.4} y={BG + 30 + j * 62} width={8.8} height={6} fill="#6F8590" stroke={INK} strokeWidth={0.9} />)}
              <path d={`M${BX + 5.5},${BG - 8}` + Array.from({ length: Math.floor((pT + 40 - BG) / 31) }, (_, j) => `q${j % 2 ? 2.2 : -1.2},15.5 0,31`).join("")} stroke={INK} strokeWidth={1} fill="none" />
              <g>
                <rect x={BX - 4} y={pT} width={8} height={9} fill="#6F8590" stroke={INK} strokeWidth={1} />
                <rect x={BX - 6 + 1} y={pT + 9 + 0.8} width={12} height={25} fill={pumpDry ? "#D9A999" : "#A9B9C0"} /><rect x={BX - 6} y={pT + 9} width={12} height={25} fill="none" stroke={pumpDry ? ALARM : INK} strokeWidth={1.3} />
                <path d={`M${BX - 6},${pT + 15}h12M${BX - 6},${pT + 21}h12M${BX - 6},${pT + 27}h12`} stroke={pumpDry ? ALARM : INK} strokeWidth={0.7} />
                <rect x={BX - 6} y={pT + 34} width={12} height={9} fill="#3B3733" stroke={pumpDry ? ALARM : INK} strokeWidth={1.1} />
                <path d={`M${BX - 4},${pT + 36}v5M${BX - 1.3},${pT + 36}v5M${BX + 1.3},${pT + 36}v5M${BX + 4},${pT + 36}v5`} stroke="#CFC8BB" strokeWidth={0.9} />
                <path d={`M${BX - 6},${pT + 43}V${pT + 58}Q${BX},${pT + 64} ${BX + 6},${pT + 58}V${pT + 43}Z`} fill={pumpDry ? "#C98B7E" : "#7F939D"} stroke={pumpDry ? ALARM : INK} strokeWidth={1.3} strokeLinejoin="round" />
                <path d={`M${BX + 2.5},${pT + 45}v12`} stroke="#F4EDE0" strokeWidth={1.2} opacity={0.5} />
              </g>
              {/* air: a few bubbles as the level passes the intake, then nothing */}
              {wet > 0.01 && wet < 0.99 && Array.from({ length: 6 }, (_, j) => { const span = Math.max(4, intake - Math.min(intake - 4, lv) + 26), t = (frame * 1.6 + j * 9) % span; return <circle key={j} cx={BX + (j % 2 ? 7.5 : -7.5) + Math.sin(frame / 3 + j) * 1.2} cy={intake + 4 - t} r={1.5 + (j % 3) * 0.5} fill="#F1EADC" stroke={WLINE} strokeWidth={0.9} opacity={0.95} />; })}
              {/* depth staff */}
              <g>
                <rect x={534 + 1.5} y={BG + 1} width={9} height={1200 * FT + 30} fill="#F4EDE0" />
                {Array.from({ length: 25 }, (_, j) => j % 2 === 0 && <rect key={j} x={534} y={BG + j * 50 * FT} width={9} height={50 * FT} fill={INK} opacity={0.82} />)}
                <rect x={534} y={BG} width={9} height={1200 * FT + 30} fill="none" stroke={INK} strokeWidth={1.2} />
                {Array.from({ length: 12 }, (_, j) => { const ft = (j + 1) * 100, y = BG + ft * FT, big = ft % 200 === 0; return <g key={j}><path d={`M543,${y}h${big ? 13 : 7}`} stroke={INK} strokeWidth={big ? 1.6 : 1} />{big && <text x={560} y={y + 5.5} fontFamily={mono} fontSize={15.5} fill={INK} letterSpacing="0.06em">{ft.toLocaleString("en-US")} FT</text>}</g>; })}
              </g>
              <g transform={`translate(${BX},${BG})`}>{heroHead(wet, frame)}</g>
            </g>
          </g>
        </svg>
      </div>
      {/* the count */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g filter="url(#wobT)">
          {Array.from({ length: N }, (_, i) => {
            const c = i % COLS, r = Math.floor(i / COLS), t0 = 304 + c * 2.2 + r * 7;
            const a = fade(frame, t0, t0 + 18);
            if (a <= 0) return null;
            const d = Math.max(0, Math.min(1, (dry - st.rank[i]) * 1.2));
            return <g key={i} opacity={a} transform={`translate(${IX + c * CW},${IY + r * CH + (1 - a) * 6})`}>{wellIcon(d, frame, i)}</g>;
          })}
        </g>
      </svg>
      <div style={{ position: "absolute", left: 800, top: 150, opacity: fade(frame, 400, 424) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust }}>BOREWELLS THAT RAN DRY</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 26 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 196, lineHeight: 1.08, color: ALARM, fontVariantNumeric: "tabular-nums" }}>{(Math.round(dry) * 100).toLocaleString("en-US")}</div>
          <div style={{ fontFamily: sans, fontSize: 38, color: C.ink }}>of 13,900</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 806, top: 902, fontFamily: mono, fontSize: 20, color: C.mute, opacity: fade(frame, 350, 380) }}>one mark = 100 borewells</div>
      <div style={{ position: "absolute", left: 806, top: 950, fontFamily: sans, fontSize: 32, color: C.ink, opacity: fade(frame, 630, 656) }}>Half of the wells counted. <span style={{ color: C.rust }}>In one summer.</span></div>
      <Stamp text="MARCH 2024" chip={1 - back} />
    </PaperX>
  );
};

// ================================================================ 8.1 the monsoon of 2026, v2
// Bengaluru city, June to September 2026 (India Meteorological Department): 31 cm against a normal 55 cm, 43% short.
export const MONSOON2_FRAMES = 660;
const MG = 790, MSC = 0.9;
const hex = (c: string) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
const mix = (a: string, b: string, t: number) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(",")})`; };
// cloud lobes: [dx, dy, r, group]; the three groups drift apart as the cloud thins
const MLOBES: [number, number, number, number][] = [[-236, 44, 60, 0], [-168, -8, 84, 0], [-76, -50, 100, 0], [26, -68, 114, 1], [128, -42, 98, 1], [216, 0, 80, 2], [288, 42, 56, 2], [-112, 52, 76, 0], [-12, 58, 86, 1], [90, 56, 82, 1], [184, 58, 64, 2], [-296, 66, 34, 0], [336, 68, 32, 2], [-30, -20, 96, 1]];
const MGOFF = [[-84, -22], [14, -50], [128, -6]];
const buildMonsoon = () => {
  const slots: { k: string; x: number; p: Piece }[] = [
    { k: "h1", x: 22, p: pcHouse("mh1", 150, 62, "#EADFC8") },
    { k: "a1", x: 232, p: pcApartment("ma1", 118, 5, 31, "#DDBCA4", { balc: true, shop: true, roof: 0 }) },
    { k: "t1", x: 384, p: pcTower("mt1", 184) },
    { k: "o1", x: 492, p: pcOffice("mo1", 150, 240) },
    { k: "h2", x: 684, p: pcHouse("mh2", 146, 104, "#DCE2D0", 2) },
    { k: "a2", x: 896, p: pcApartment("ma2", 142, 6, 31, "#E4CC96", { balc: true, stilt: true, roof: 1 }) },
    { k: "h3", x: 1086, p: pcHouse("mh3", 138, 66, "#E7D3B6") },
  ];
  const trees: [number, number, number][] = [[196, 40, 0], [660, 32, 2], [852, 46, 1], [1052, 36, 0], [1246, 46, 2]];
  const palms: [number, number][] = [[462, 112], [1226, 128]];
  const farTowers = [[270, 60, 150], [356, 50, 210], [640, 64, 190], [760, 52, 250], [830, 70, 170], [1010, 56, 220], [1150, 66, 160], [1230, 48, 230]];
  const cracks = Array.from({ length: 22 }, (_, i) => {
    const x = 30 + i * 56 + rr("mcx" + i, -18, 18);
    let d = `M${n1(x)},${MG + 1}`, cx = x, cy = MG + 1;
    const n = 3 + Math.floor(random("mcn" + i) * 3);
    for (let j = 0; j < n; j++) { cx += rr("mca" + i + j, -9, 9); cy += rr("mcb" + i + j, 6, 13); d += `L${n1(cx)},${n1(cy)}`; if (random("mcc" + i + j) < 0.5) d += `l${n1(rr("mcd" + i + j, -14, 14))},${n1(rr("mce" + i + j, 3, 8))}M${n1(cx)},${n1(cy)}`; }
    return d;
  });
  const peb = Array.from({ length: 70 }, (_, i) => ({ x: rr("mpx" + i, 0, 1300), y: MG + rr("mpy" + i, 8, 44), rx: rr("mpr" + i, 2, 6), ry: rr("mps" + i, 1.5, 3.5), c: random("mpc" + i) < 0.4 }));
  const edge: [number, number][] = [];
  for (let x = -20; x <= 1320; x += 20) edge.push([x, MG + 50 + 5 * Math.sin(x / 37) + 4 * Math.sin(x / 13 + 2)]);
  return { slots, trees, palms, farTowers, cracks, peb, edge, rain: mkRain("mr", 150, 250, 1180), rf: MLOBES.map((_, i) => (random("mlf" + i) < 0.4 ? 0 : rr("mlr" + i, 0.24, 0.46))) };
};

export const Monsoon2: React.FC = () => {
  const frame = useCurrentFrame();
  const st = React.useMemo(buildMonsoon, []);
  const G = MG, T0 = 60, T1 = 400;
  const mt = interpolate(frame, [T0, T1], [0, 1], clamp);
  const thin = ip(frame, 120, 420, 0, 1, ios);
  const dry = ip(frame, 300, 470);
  const crack = ip(frame, 396, 570);
  const amount = Math.pow(1 - ip(frame, 110, 392, 0, 1, ios), 1.25) * fade(frame, 24, 60);
  const vA = 55 * mt, vB = 31 * (0.5 * mt + 0.5 * (1 - (1 - mt) * (1 - mt)));
  const short = ip(frame, 420, 484);
  const CX = 600 + frame * 0.05, CY = 318;
  const lobes = MLOBES.map(([dx, dy, r, g], i) => { const t = Math.max(0, Math.min(1, thin * 1.3 - random("mld" + i) * 0.3)); return [CX + dx + MGOFF[g][0] * t, CY + dy + MGOFF[g][1] * t * 0.7, r * lerp(1, st.rf[i], t)] as [number, number, number]; });
  const small = (cx: number, cy: number, sc: number, k: string) => cloudEl(([[-90, 12, 40], [-40, -14, 52], [24, -6, 58], [86, 14, 38], [-6, 22, 44], [130, 24, 24], [-134, 26, 22]] as [number, number, number][]).map(([dx, dy, r], i) => [cx + frame * 0.09 + dx * sc, cy + dy * sc, r * sc * lerp(1, i % 2 ? 0 : 0.45, thin)] as [number, number, number]), mix("#B9C4CA", "#E8E6DC", thin), k, lerp(0.35, 0.05, thin), 1.6);
  const roofAt = (x: number) => { for (const s of st.slots) if (x > s.x && x < s.x + s.p.w * MSC) return G - (s.p.h + (s.k[0] === "a" ? 5 : 0)) * MSC; return G; };
  const mask = "linear-gradient(90deg, #000 0px, #000 1170px, transparent 1300px)";
  const Y0 = 850, PXC = 7.6, gy = (v: number) => Y0 - v * PXC, XA = 1400, XB = 1556, TW = 92, top = gy(60);
  const gauge = (x: number, v: number, col: string, hatch: boolean, k: string) => (
    <g>
      <clipPath id={k}><path d={`M${x},${top - 6}V${Y0 - 12}Q${x},${Y0} ${x + 12},${Y0}H${x + TW - 12}Q${x + TW},${Y0} ${x + TW},${Y0 - 12}V${top - 6}Z`} /></clipPath>
      <path d={`M${x},${top - 6}V${Y0 - 12}Q${x},${Y0} ${x + 12},${Y0}H${x + TW - 12}Q${x + TW},${Y0} ${x + TW},${Y0 - 12}V${top - 6}Z`} fill="#F6F1E6" opacity={0.75} transform="translate(2.5,2)" />
      <g clipPath={`url(#${k})`}>
        <rect x={x} y={gy(v)} width={TW} height={Y0 - gy(v) + 2} fill={col} transform="translate(2,1.5)" />
        {hatch && <rect x={x} y={gy(v)} width={TW} height={Y0 - gy(v) + 2} fill="url(#h45w)" opacity={0.28} />}
        {v > 0.3 && <path d={`M${x},${n1(gy(v))}` + Array.from({ length: 8 }, (_, i) => `q${TW / 16},${n1(Math.sin(frame / 5 + i * 1.6) * 2.2)} ${TW / 8},0`).join("")} stroke={WLINE} strokeWidth={2.2} fill="none" />}
        {v > 2 && <path d={`M${x + 12},${gy(v) + 10}h22M${x + 46},${gy(v) + 22}h16`} stroke="#EAF2F4" strokeWidth={1.4} opacity={0.6} />}
      </g>
      <path d={Array.from({ length: 11 }, (_, i) => `M${x},${gy((i + 1) * 5)}h${i % 2 ? 14 : 8}`).join("")} stroke={INK} strokeWidth={1.1} opacity={0.75} />
      <path d={`M${x + TW - 11},${top + 8}V${Y0 - 22}`} stroke="#FFFFFF" strokeWidth={3.5} opacity={0.5} strokeLinecap="round" />
      <path d={`M${x},${top - 6}V${Y0 - 12}Q${x},${Y0} ${x + 12},${Y0}H${x + TW - 12}Q${x + TW},${Y0} ${x + TW},${Y0 - 12}V${top - 6}`} fill="none" stroke={INK} strokeWidth={2.4} strokeLinejoin="round" />
      <path d={`M${x - 5},${top - 6}h${TW + 10}`} stroke={INK} strokeWidth={3} strokeLinecap="round" />
      {/* collecting funnel */}
      <path d={`M${x - 20},${top - 46}H${x + TW + 20}L${x + TW / 2 + 7},${top - 12}V${top + 2}H${x + TW / 2 - 7}V${top - 12}Z`} fill="#D9DCD9" transform="translate(2.5,2)" opacity={0.9} />
      <path d={`M${x + TW / 2 + 8},${top - 46}H${x + TW + 20}L${x + TW / 2 + 7},${top - 12}z`} fill="url(#h45)" opacity={0.4} />
      <path d={`M${x - 20},${top - 46}H${x + TW + 20}L${x + TW / 2 + 7},${top - 12}V${top + 2}H${x + TW / 2 - 7}V${top - 12}Z`} fill="none" stroke={INK} strokeWidth={2} strokeLinejoin="round" />
      <path d={`M${x - 24},${top - 47}h${TW + 48}`} stroke={INK} strokeWidth={3.4} strokeLinecap="round" />
      <rect x={x - 14} y={Y0 + 1} width={TW + 28} height={8} fill="#8C6A4A" stroke={INK} strokeWidth={1.6} />
    </g>
  );
  const drip = (x: number, v: number, on: number, ph: number) => on > 0.03 && [0, 1].map((j) => { const span = Math.max(10, gy(v) - top - 4), t = ((frame * 9 + ph + j * span * 0.5) % span); return <path key={j} d={`M${x + TW / 2},${n1(top + 4 + t)}v7`} stroke={WLINE} strokeWidth={2.4} strokeLinecap="round" opacity={Math.min(1, on * 1.5)} />; });
  const MONTHS = ["JUN", "JUL", "AUG", "SEP"];
  return (
    <PaperX>
      <div style={{ position: "absolute", inset: 0, WebkitMaskImage: mask, maskImage: mask }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1320, height: G, background: "linear-gradient(180deg, rgba(105,126,142,0.46) 0%, rgba(135,152,160,0.26) 62%, rgba(150,162,166,0.12) 100%)", opacity: 1 - dry }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: 1320, height: G, background: "linear-gradient(180deg, rgba(232,186,84,0.30) 0%, rgba(236,200,120,0.17) 62%, rgba(236,200,120,0.1) 100%)", opacity: dry }} />
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <Defs />
          <g filter="url(#wob)">
            {/* the sun comes out as the cloud breaks */}
            <g opacity={dry * 0.95}>
              <circle cx={1010} cy={236} r={46} fill="#F2D58A" transform="translate(3,2)" />
              <circle cx={1010} cy={236} r={46} fill="none" stroke={INK} strokeWidth={1.8} />
              <path d={Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * Math.PI * 2 + frame / 400, r1 = 58, r2 = i % 2 ? 72 : 82; return `M${n1(1010 + Math.cos(a) * r1)},${n1(236 + Math.sin(a) * r1)}L${n1(1010 + Math.cos(a) * r2)},${n1(236 + Math.sin(a) * r2)}`; }).join("")} stroke={INK} strokeWidth={1.4} strokeLinecap="round" opacity={0.7} />
            </g>
            {small(196, 250, 0.72, "mcs1")}
            {small(1040, 232, 0.8, "mcs2")}
            {/* far skyline with a domed hall */}
            <g opacity={0.6}>
              {st.farTowers.map(([x, w, h], i) => <g key={i}><rect x={x} y={G - h} width={w} height={h} fill="#C6CBC6" /><rect x={x} y={G - h} width={w} height={h} fill="url(#grid)" opacity={0.3} /><path d={`M${x},${G}V${G - h}H${x + w}V${G}`} stroke={INK} strokeWidth={1} fill="none" opacity={0.6} /></g>)}
              <g transform={`translate(8,${G})`}>
                <path d="M0,0V-96H224V0ZM92,-96V-120H132V-96M88,-120Q112,-176 136,-120ZM12,-96Q24,-122 36,-96ZM188,-96Q200,-122 212,-96Z" fill="#CFCFC2" stroke={INK} strokeWidth={1.2} strokeLinejoin="round" />
                <path d={"M112,-148v-14M0,-84H224M0,-90H224" + Array.from({ length: 9 }, (_, i) => `M${68 + i * 11},-84V-20`).join("") + Array.from({ length: 5 }, (_, i) => `M${8 + i * 11},-76v20M${172 + i * 11},-76v20M${8 + i * 11},-46v20M${172 + i * 11},-46v20`).join("")} stroke={INK} strokeWidth={0.9} fill="none" opacity={0.7} />
              </g>
            </g>
            {/* rain: slanted ink dashes from the cloud's belly */}
            {rainEl(st.rain, frame, CY + 40, roofAt, amount, WLINE, 2.3)}
            {cloudEl(lobes, mix("#A7B4BE", "#E9E7DD", thin), "mcl", lerp(0.5, 0.05, thin), 2.4)}
            {/* the city */}
            {st.trees.map(([x, r, tone], i) => <g key={i} transform={`translate(${x},${G}) rotate(${n1(Math.sin(frame / 17 + i * 2) * 1.1 * (1 - thin))})`}>{treeEl("mtr" + i, r, tone)}</g>)}
            {st.palms.map(([x, h], i) => <g key={i} transform={`translate(${x},${G}) rotate(${n1(Math.sin(frame / 20 + i) * 1.6 * (1.2 - thin))})`}>{palmEl("mpm" + i, h)}</g>)}
            {st.slots.map((s) => <g key={s.k} transform={`translate(${s.x},${G}) scale(${MSC})`}>{s.p.art}{lightsEl(s.p.lights, frame, 40, 220).map((l, i) => l && <g key={i} opacity={1 - ip(frame, 330, 430)}>{l}</g>)}</g>)}
            {/* the ground: damp earth that pales and cracks */}
            <path d={`M-20,${G}H1320` + ptsD([...st.edge].reverse()).replace("M", "L") + "Z"} fill={mix("#A98B66", "#D6BE96", crack)} />
            <path d={`M-20,${G}H1320` + ptsD([...st.edge].reverse()).replace("M", "L") + "Z"} fill="url(#dots)" opacity={0.22} />
            {st.peb.map((q, i) => <ellipse key={i} cx={n1(q.x)} cy={n1(q.y)} rx={n1(q.rx)} ry={n1(q.ry)} fill={q.c ? "#E6D8BE" : "#9E8467"} stroke={INK} strokeWidth={0.7} opacity={0.8} />)}
            <path d={ptsD(st.edge)} stroke={INK} strokeWidth={1.2} fill="none" opacity={0.5} strokeDasharray="14 9 3 9" />
            <path d={`M-20,${G}H1320`} stroke={INK} strokeWidth={2.4} />
            {st.cracks.map((d, i) => { const k = Math.max(0, Math.min(1, crack * 1.6 - random("mck" + i) * 0.6)); return k > 0 && <path key={i} d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} stroke={INK} strokeWidth={1.5} fill="none" strokeLinejoin="round" opacity={0.85} />; })}
            {/* puddles with rings */}
            {[120, 330, 640, 866, 1040, 1190].map((x, i) => { const k = ip(frame, 46 + i * 9, 150 + i * 9) * (1 - ip(frame, 372 + i * 11, 470 + i * 11)); if (k <= 0.02) return null; const t = (frame + i * 7) % 22; return <g key={i}><ellipse cx={x} cy={G + 2} rx={(26 + (i % 3) * 8) * k} ry={3.4 * k} fill={WATER} stroke={WLINE} strokeWidth={1.1} />{amount > 0.08 && <ellipse cx={x + Math.sin(i * 3) * 9} cy={G + 2} rx={t * 0.9 * k} ry={t * 0.13 * k} fill="none" stroke="#EAF2F4" strokeWidth={1.1} opacity={1 - t / 22} />}</g>; })}
            {/* kites circle once the sky clears */}
            {[0, 1, 2].map((i) => { const a = frame / (58 + i * 9) + i * 2.2, x = 560 + i * 170 + Math.cos(a) * (60 + i * 16), y = 250 + i * 34 + Math.sin(a) * 20, fl = 5 + Math.sin(frame / 6 + i) * 1.6; return <path key={i} d={`M${n1(x - 10)},${n1(y)}q5,${n1(-fl)} 10,0q5,${n1(-fl)} 10,0`} stroke={INK} strokeWidth={1.7} fill="none" strokeLinecap="round" opacity={fade(frame, 440 + i * 16, 480 + i * 16)} />; })}
          </g>
        </svg>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1320, height: G + 60, background: "rgb(96,120,140)", opacity: 0.16 * (1 - dry), mixBlendMode: "multiply" }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: 1320, height: G + 60, background: "rgb(244,206,120)", opacity: 0.14 * dry, mixBlendMode: "multiply" }} />
      </div>
      {/* months, gauges, numbers */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={fade(frame, 40, 64)}>
          <path d={`M110,${G + 84}H1190` + MONTHS.map((_, i) => `M${110 + i * 270},${G + 76}v16`).join("") + `M1190,${G + 76}v16`} stroke={INK} strokeWidth={1.6} fill="none" opacity={0.8} />
          <path d={`M110,${G + 84}H${n1(110 + 1080 * mt)}`} stroke={WLINE} strokeWidth={5} opacity={0.85} />
          <path d={`M${n1(110 + 1080 * mt)},${G + 72}l-7,-11h14z`} fill={INK} />
          {MONTHS.map((m, i) => { const on = mt >= i / 4 && (mt < (i + 1) / 4 || (i === 3 && mt >= 1)), past = mt >= (i + 1) / 4; return <text key={m} x={110 + i * 270 + 135} y={G + 116} textAnchor="middle" fontFamily={mono} fontSize={23} letterSpacing="0.22em" fill={on ? C.ink : C.mute} opacity={on ? 1 : past ? 0.75 : 0.4} fontWeight={on ? 500 : 400}>{m}</text>; })}
        </g>
        <g filter="url(#wobT)" opacity={fade(frame, 44, 70)}>
          {gauge(XA, vA, "#A9C6D8", true, "mga")}
          {gauge(XB, vB, WATER, false, "mgb")}
          {drip(XA, vA, mt > 0 && mt < 1 ? 1 : 0, 0)}
          {drip(XB, vB, mt > 0 ? amount : 0, 40)}
          {/* the gap */}
          <g opacity={short}>
            <clipPath id="mgap"><rect x={XB + 2} y={gy(55)} width={TW - 4} height={gy(31) - gy(55) - 3} /></clipPath>
            <rect x={XB} y={gy(55)} width={TW} height={gy(31) - gy(55)} fill="url(#hred)" clipPath="url(#mgap)" />
            <path d={`M${XA + TW + 4},${gy(55)}H${XB + TW + 22}`} stroke={INK} strokeWidth={1.8} strokeDasharray="7 6" />
            <path d={`M${XB + TW + 12},${gy(55)}h10V${gy(31)}h-10`} stroke={ALARM} strokeWidth={2.4} fill="none" />
          </g>
        </g>
        <g opacity={fade(frame, 44, 70)}>
          {[10, 20, 30, 40, 50].map((v) => <text key={v} x={XA - 12} y={gy(v) + 5} textAnchor="end" fontFamily={mono} fontSize={15} fill={C.mute}>{v}</text>)}
          <text x={XA - 12} y={gy(60) + 5} textAnchor="end" fontFamily={mono} fontSize={15} fill={C.mute}>cm</text>
        </g>
      </svg>
      <Stamp text="MONSOON 2026" />
      <div style={{ position: "absolute", left: 1352, top: 132, fontFamily: mono, fontSize: 22, letterSpacing: "0.24em", lineHeight: 1.5, color: C.rust, opacity: fade(frame, 10, 34) }}>RAIN THAT FELL,<br />AGAINST A NORMAL YEAR</div>
      <div style={{ position: "absolute", left: 1352, top: 216, opacity: fade(frame, 44, 68) }}>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 38, color: C.ink }}>Bengaluru</div>
        <div style={{ fontFamily: mono, fontSize: 20, color: C.mute, marginTop: 2 }}>the city, June to September</div>
      </div>
      {[[XA, "NORMAL", vA, 55], [XB, "2026", vB, 31]].map(([x, lab, v, end]) => (
        <div key={lab as string} style={{ position: "absolute", left: (x as number) - 54, width: TW + 108, top: 868, textAlign: "center", opacity: fade(frame, 44, 68) }}>
          <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: "0.2em", color: C.mute, marginRight: "-0.2em" }}>{lab}</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 46, lineHeight: 1.15, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{Math.min(end as number, Math.round(v as number))}<span style={{ fontFamily: sans, fontWeight: 400, fontSize: 28 }}> cm</span></div>
        </div>
      ))}
      <div style={{ position: "absolute", left: XB + TW + 34, top: gy(55) + 34, opacity: short }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 72, lineHeight: 1, color: ALARM, fontVariantNumeric: "tabular-nums" }}>{Math.round(43 * short)}%</div>
        <div style={{ fontFamily: sans, fontSize: 30, color: C.ink, marginTop: 2 }}>short</div>
      </div>
      <div style={{ position: "absolute", left: 96, top: 950, fontFamily: sans, fontSize: 36, color: C.ink, opacity: fade(frame, 500, 526) }}>Karnataka declared a drought. <span style={{ color: C.rust }}>The second in four years.</span></div>
    </PaperX>
  );
};

const size = { fps: 24, width: 1920, height: 1080 } as const;
export const RegIllus: React.FC = () => (
  <>
    <Composition id="CH07-S03-UnderCity-v2" component={UnderCity2} durationInFrames={UNDER2_FRAMES} {...size} />
    <Composition id="CH07-S06-Borewells-v2" component={Borewells2} durationInFrames={BORE2_FRAMES} {...size} />
    <Composition id="CH08-S01-Monsoon-v2" component={Monsoon2} durationInFrames={MONSOON2_FRAMES} {...size} />
  </>
);
