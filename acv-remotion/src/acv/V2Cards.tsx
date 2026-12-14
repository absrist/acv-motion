// Review round 2 (2026-12-11). See V2_BRIEF.md.
// Chapter title cards, v2: the same number, title, colour family and title timing as the v1 cards,
// plus a hand-drawn moving illustration in the lower half that shows what the chapter is about
// (the way the Thirst card's sinking water line does).
//  CH01-S01-ChapterCard-v2  The Garden: a tank and its bund, trees grow in, egrets lift off, the Glass House far off
//  CH02-S01-ChapterCard-v2  The Magnet: a small city with a dish and a factory shed; buses, trains and people stream in, it gets denser
//  CH03-S01-ChapterCard-v2  The Build: cranes turn, towers rise floor by floor, the lake at their feet shrinks to a puddle
//  CH04-S01-ChapterCard-v2  Stopped: a packed road rolls in, brake lights come on one by one, the signal stays red
//  CH05-S01-ChapterCard-v2  The Pause: the same road empty; shutters down, amber blinking, birds on the wire, a paper blows across
//  CH06-S01-ChapterCard-v2  Who Runs the City: six offices with six flags, an open ledger, stamps, coins counted into columns
//  CH08-S00-ChapterCard     Epilogue: Summer 2027: a calendar turns to March 2027, a tap with one hanging drop, a line of pots, the sun high
// No source lines, no brand names, no people close up.
import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { C, mono, serif } from "./theme";
import { Finish, clamp } from "./Ch1Maps";
import { fade } from "./Ch5";

const FR = 240;
const INK = C.ink;
const io = Easing.inOut(Easing.cubic);
const eo = Easing.out(Easing.cubic);
const R = (k: string | number) => random(`v2c${k}`);
const pr = (f: number, a: number, b: number, e: (t: number) => number = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const n1 = (v: number) => Math.round(v * 10) / 10;
const rgb = (a: number[], b: number[], t: number) => `rgb(${Math.round(lerp(a[0], b[0], t))},${Math.round(lerp(a[1], b[1], t))},${Math.round(lerp(a[2], b[2], t))})`;
const ink = (w = 2.2, o = 1) => ({ fill: "none", stroke: INK, strokeWidth: w, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, opacity: o });
const inkf = (fill: string, w = 2.2) => ({ fill, stroke: INK, strokeWidth: w, strokeLinecap: "round" as const, strokeLinejoin: "round" as const });
const draw = (p: number) => ({ pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - p, visibility: p > 0.002 ? ("visible" as const) : ("hidden" as const) });

// ---------------------------------------------------------------- shared paper, line wobble and title
// Background + art + paper mottling, fibres, vignette and grain.
const Sheet: React.FC<{ bg: string; children?: React.ReactNode; grain?: number; rules?: number }> = ({ bg, children, grain = 0.09, rules = 0 }) => (
  <AbsoluteFill style={{ backgroundColor: bg }}>
    {rules > 0 && (
      <>
        <AbsoluteFill style={{ opacity: 0.5 * rules, background: "repeating-linear-gradient(180deg, transparent 0 53px, rgba(63,110,140,0.16) 53px 54px)" }} />
        <div style={{ position: "absolute", left: 120, top: 0, bottom: 0, width: 1.5, background: "rgba(155,59,36,0.28)", opacity: rules }} />
      </>
    )}
    {children}
    <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.5 }}>
      <svg width={1920} height={1080}>
        <filter id="v2c-mott" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.005" numOctaves={3} seed={11} />
          <feColorMatrix type="matrix" values="0.22 0 0 0 0.86  0.22 0 0 0 0.855  0.22 0 0 0 0.83  0 0 0 0 1" />
        </filter>
        <filter id="v2c-fib" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.012 0.7" numOctaves={2} seed={5} />
          <feColorMatrix type="matrix" values="0.12 0 0 0 0.93  0.12 0 0 0 0.93  0.12 0 0 0 0.92  0 0 0 0 1" />
        </filter>
        <rect width={1920} height={1080} filter="url(#v2c-mott)" />
        <rect width={1920} height={1080} filter="url(#v2c-fib)" style={{ mixBlendMode: "multiply" }} />
      </svg>
    </AbsoluteFill>
    <Finish grain={grain} />
  </AbsoluteFill>
);

// SVG stage for the drawing. Everything inside gets a slight hand wobble that "boils" every 3 frames.
const Art: React.FC<{ id: string; f: number; children?: React.ReactNode; wob?: number; opacity?: number }> = ({ id, f, children, wob = 3.6, opacity = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity }}>
    <defs>
      <filter id={`${id}-wob`} filterUnits="userSpaceOnUse" x={-40} y={-40} width={2000} height={1160}>
        <feTurbulence type="fractalNoise" baseFrequency="0.021" numOctaves={2} seed={20 + (Math.floor(f / 3) % 4)} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={wob} xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <pattern id="v2c-hatch" width={7} height={7} patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
        <line x1={0} y1={3.5} x2={7} y2={3.5} stroke={INK} strokeWidth={1.1} opacity={0.42} />
      </pattern>
      <pattern id="v2c-hatch2" width={5} height={5} patternUnits="userSpaceOnUse" patternTransform="rotate(-30)">
        <line x1={0} y1={2.5} x2={5} y2={2.5} stroke={INK} strokeWidth={0.9} opacity={0.3} />
      </pattern>
      <pattern id="v2c-dots" width={6} height={6} patternUnits="userSpaceOnUse" patternTransform="rotate(20)">
        <circle cx={3} cy={3} r={1} fill={INK} opacity={0.3} />
      </pattern>
    </defs>
    <g filter={`url(#${id}-wob)`}>{children}</g>
  </svg>
);

const Title: React.FC<{ n: string; name: string; top: number; a: number; b: number; rise?: boolean; size?: number; kcol?: string }> = ({ n, name, top, a, b, rise = true, size = 132, kcol = C.rust }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center" }}>
    <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: kcol, opacity: a, marginRight: "-0.34em" }}>CHAPTER {n}</div>
    <div style={{ fontFamily: serif, fontWeight: 700, fontSize: size, color: C.ink, marginTop: 22, opacity: b, transform: rise ? `translateY(${(1 - b) * 10}px)` : undefined }}>{name}</div>
  </div>
);

// ---------------------------------------------------------------- small drawing kit
// a lumpy closed shape (tree canopy, bush, cloud, smoke)
const blob = (cx: number, cy: number, rx: number, ry: number, n: number, seed: string, bulge = 0.34) => {
  const pts = Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2 + (R(seed + "a" + i) - 0.5) * 0.3;
    const k = 0.88 + R(seed + "r" + i) * 0.24;
    return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k];
  });
  let d = `M${n1(pts[0][0])},${n1(pts[0][1])}`;
  for (let i = 0; i < n; i++) {
    const p = pts[i], q = pts[(i + 1) % n];
    const mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2;
    d += `Q${n1(mx + (mx - cx) * bulge)},${n1(my + (my - cy) * bulge)} ${n1(q[0])},${n1(q[1])}`;
  }
  return d + "Z";
};

const Tree: React.FC<{ x: number; y: number; h: number; w: number; col: string; seed: string; p: number; sw: number; lw?: number; dots?: string; bark?: string }> = ({ x, y, h, w, col, seed, p, sw, lw = 2.2, dots, bark = "#8C745C" }) => {
  if (p <= 0) return null;
  const th = h * 0.52, tw = Math.max(2.5, h * 0.034);
  const cy = -h * 0.68, ry = h * 0.32;
  const bl = [[-w * 0.25, cy + ry * 0.26, w * 0.3, ry * 0.66], [w * 0.26, cy + ry * 0.3, w * 0.29, ry * 0.62], [0, cy - ry * 0.04, w * 0.38, ry * 0.9]];
  return (
    <g transform={`translate(${x},${y}) scale(${0.55 + 0.45 * p},${p})`}>
      <path d={`M${-tw},0 Q${-tw * 0.5},${-th * 0.5} ${-tw * 0.45},${-th} L${tw * 0.45},${-th} Q${tw * 0.5},${-th * 0.5} ${tw},0Z`} {...inkf(bark, lw)} />
      <path d={`M0,${-th * 0.86} L${-w * 0.2},${-th * 1.2} M0,${-th * 0.94} L${w * 0.2},${-th * 1.24}`} {...ink(lw)} />
      <g transform={`rotate(${sw} 0 ${-th})`}>
        {bl.map((b, i) => <path key={i} d={blob(b[0], b[1], b[2], b[3], 9, seed + i)} {...inkf(col, lw)} transform={`rotate(${sw * 0.7 * (i - 1)} ${b[0]} ${b[1] + b[3]})`} />)}
        <path d={blob(w * 0.13, cy + ry * 0.46, w * 0.25, ry * 0.3, 7, seed + "s")} fill="url(#v2c-hatch)" opacity={0.55} />
        {Array.from({ length: Math.round(w / 16) }, (_, i) => {
          const a = R(seed + "la" + i) * Math.PI * 2, rr = Math.sqrt(R(seed + "lr" + i)) * 0.78;
          const lx = Math.cos(a) * w * 0.4 * rr, ly = cy + Math.sin(a) * ry * 0.8 * rr;
          return dots && i % 2 === 0 ? <circle key={i} cx={lx} cy={ly} r={Math.max(2.2, h * 0.012)} fill={dots} stroke={INK} strokeWidth={0.8} /> : <path key={i} d={`M${n1(lx)},${n1(ly)}q4,-6 9,-1`} {...ink(1.2, 0.6)} />;
        })}
      </g>
    </g>
  );
};

// ============================================================ 1. The Garden
const FLOWER = ["#C8553A", "#E2A93B", "#D9828F", "#FBF6EA", "#E2A93B"];
const GardenArt: React.FC<{ f: number }> = ({ f }) => {
  const sw = (ph: number, amp = 1.5, sp = 22) => Math.sin(f / sp + ph) * amp;
  const land = pr(f, 4, 44);
  const lake = pr(f, 24, 84);
  const house = pr(f, 60, 150);
  // far tree line, a row of soft bumps along the horizon
  let far = "M-20,802";
  for (let x = -20, i = 0; x < 1940; i++) {
    const w = 26 + R("fw" + i) * 30, h = 12 + R("fh" + i) * 26;
    far += `q${n1(w / 2)},${n1(-h * 2)} ${n1(w)},0`;
    x += w;
  }
  far += "L1940,812 L-20,812Z";
  const egrets = Array.from({ length: 9 }, (_, i) => {
    const sx = 400 + i * 52 + R("ex" + i) * 30, sy = 822 + R("ey" + i) * 40;
    const t0 = 104 + i * 9 + R("et" + i) * 10;
    const u = (f - t0) / 170;
    return { sx, sy, u, i };
  });
  return (
    <>
      {/* sun and its halo */}
      <g opacity={land * 0.9}>
        <circle cx={1130} cy={lerp(716, 668, pr(f, 0, 240, Easing.out(Easing.quad)))} r={54} fill="#F2C57E" opacity={0.6} />
        <circle cx={1130} cy={lerp(716, 668, pr(f, 0, 240, Easing.out(Easing.quad)))} r={72} fill="none" stroke="#D99A45" strokeWidth={1.4} strokeDasharray="3 11" opacity={0.7} transform={`rotate(${f * 0.25} 1130 ${lerp(716, 668, pr(f, 0, 240, Easing.out(Easing.quad)))})`} />
      </g>
      {/* ground washes */}
      <rect x={-40} y={806} width={2000} height={330} fill="#D4D6A8" opacity={0.62 * land} />
      <path d={far} fill="#B9C59C" stroke={INK} strokeWidth={1.2} opacity={0.62 * land} />
      {/* the rock and its small watch tower, far left */}
      <g opacity={0.7 * pr(f, 50, 90)}>
        <path d="M596,806 Q650,752 742,748 Q840,746 908,806Z" {...inkf("#D9CDB6", 1.5)} />
        <path d="M640,790 q30,-14 60,-10 M760,770 q40,4 70,22" {...ink(1, 0.5)} />
        <path d="M726,748 L726,728 L758,728 L758,748 M722,728 L762,728 L756,720 L728,720Z M732,720 L742,706 L752,720 M734,748 L734,730 M750,748 L750,730 M742,706 L742,698" {...inkf("#E7DCC6", 1.4)} />
      </g>
      {/* the Glass House in the distance */}
      <g transform="translate(1545,806) scale(1.16)" opacity={0.2 + 0.62 * house}>
        {[1, -1].map((s) => (
          <g key={s} transform={`scale(${s},1)`}>
            <path d="M48,0 L48,-50 Q100,-68 152,-50 L152,0Z" fill="#E1EBE4" opacity={house} />
            <path d="M48,0 L48,-50 Q100,-68 152,-50 L152,0" {...ink(1.5)} {...draw(pr(f, 84, 130))} />
            <path d="M152,0 L152,-40 L178,-62 L204,-40 L204,0Z" fill="#E1EBE4" opacity={house} />
            <path d="M152,-40 L178,-62 L204,-40 L204,0 M164,0 L164,-26 A14,14 0 0 1 192,-26 L192,0" {...ink(1.5)} {...draw(pr(f, 104, 150))} />
            <path d="M70,-58 L70,-70 L130,-70 L130,-58 M70,-64 L130,-64" {...ink(1.2)} {...draw(pr(f, 110, 150))} />
            {Array.from({ length: 7 }, (_, i) => <line key={i} x1={61 + i * 13} y1={0} x2={61 + i * 13} y2={-53 - Math.sin(((i + 1) / 8) * Math.PI) * 9} {...ink(1, 0.75 * pr(f, 112 + i * 4, 126 + i * 4))} />)}
            <line x1={48} y1={-24} x2={204} y2={-24} {...ink(1, 0.6 * pr(f, 130, 150))} />
          </g>
        ))}
        <path d="M-48,0 L-48,-46 A48,48 0 0 1 48,-46 L48,0Z" fill="#E6EFE8" opacity={house} />
        <path d="M-48,0 L-48,-46 A48,48 0 0 1 48,-46 L48,0" {...ink(1.7)} {...draw(pr(f, 60, 104))} />
        <path d="M-33,0 L-33,-46 A33,33 0 0 1 33,-46 L33,0 M-16,0 L-16,-46 A16,16 0 0 1 16,-46 L16,0" {...ink(1.2)} {...draw(pr(f, 76, 120))} />
        {Array.from({ length: 9 }, (_, i) => {
          const a = ((i + 1) / 10) * Math.PI;
          return <line key={i} x1={Math.cos(a) * 16} y1={-46 - Math.sin(a) * 16} x2={Math.cos(a) * 48} y2={-46 - Math.sin(a) * 48} {...ink(1, 0.75 * pr(f, 96 + i * 3, 110 + i * 3))} />;
        })}
        <path d="M0,-94 L0,-112 M-5,-104 L5,-104" {...ink(1.4)} {...draw(pr(f, 120, 140))} />
        <path d="M-214,0 L214,0" {...ink(1.4, 0.8)} />
      </g>
      {/* kites circling far off */}
      {[0, 1, 2].map((i) => {
        const a = f / (58 + i * 12) + i * 2.1, w = Math.sin(f / 5 + i) * 0.25 + 0.75;
        const x = 1560 + i * 60 + Math.cos(a) * (60 + i * 16), y = 632 - i * 22 + Math.sin(a) * 16;
        return <path key={i} d={`M${n1(x - 11)},${n1(y - 5 * w)} Q${n1(x - 5)},${n1(y - 7 * w)} ${n1(x)},${n1(y)} Q${n1(x + 5)},${n1(y - 7 * w)} ${n1(x + 11)},${n1(y - 5 * w)}`} {...ink(1.5, 0.7 * pr(f, 70, 100))} />;
      })}
      {/* the tank: water, ripples, lotus */}
      <g opacity={lake}>
        <clipPath id="g-lake"><rect x={130} y={780} width={lerp(0, 960, pr(f, 24, 96))} height={130} /></clipPath>
        <g clipPath="url(#g-lake)">
          <path d="M150,846 C210,806 520,798 760,803 C940,807 1040,822 1034,848 C1026,882 800,894 520,892 C300,890 124,884 150,846Z" fill="#8FB6D0" stroke="#3D7598" strokeWidth={2.2} />
          <path d="M210,838 C300,816 520,808 740,812 C860,814 960,822 1000,834" fill="none" stroke="#DCEAF0" strokeWidth={5} opacity={0.6} strokeLinecap="round" />
          {Array.from({ length: 22 }, (_, i) => {
            const y = 818 + R("ry" + i) * 62, ph = R("rp" + i) * 6.28, len = 18 + R("rl" + i) * 34;
            const x = 210 + ((R("rx" + i) * 780 + f * (0.25 + R("rs" + i) * 0.3)) % 780);
            return <line key={i} x1={x} y1={y} x2={x + len} y2={y} stroke={i % 3 ? "#3D7598" : "#F1F6F6"} strokeWidth={1.5} strokeLinecap="round" opacity={0.25 + 0.45 * (0.5 + 0.5 * Math.sin(f / 13 + ph))} />;
          })}
          {Array.from({ length: 9 }, (_, i) => {
            const x = 300 + R("lx" + i) * 600, y = 852 + R("ly" + i) * 28, b = Math.sin(f / 17 + i) * 1.2;
            return (
              <g key={i} transform={`translate(${n1(x)},${n1(y + b)})`}>
                <ellipse rx={11 + R("lr" + i) * 6} ry={3.6} {...inkf("#9DB37F", 1.2)} />
                {i % 3 === 0 && <path d="M0,-2 q-4,-8 0,-11 q4,3 0,11" {...inkf("#E7A0A8", 1)} />}
              </g>
            );
          })}
        </g>
      </g>
      {/* the bund: an earth bank faced with stone, a sluice, young trees on top */}
      <g opacity={pr(f, 44, 84)}>
        <path d="M946,888 L1004,826 L1296,826 L1352,888Z" {...inkf("#CDB893", 2)} />
        {[0, 1, 2, 3].map((r) => Array.from({ length: 11 - r }, (_, i) => {
          const y = 838 + r * 13, x0 = 996 - r * 11 + i * (30 + r * 1.5) + (r % 2) * 14;
          return <path key={`${r}-${i}`} d={`M${x0},${y} h${20 + R("st" + r + i) * 7} v8 h-${20 + R("st" + r + i) * 7}Z`} {...inkf(R("sc" + r + i) > 0.5 ? "#BCAE97" : "#D4C8B0", 1)} opacity={0.85} />;
        }))}
        <path d="M1128,826 L1128,804 L1176,804 L1176,826 M1122,804 L1182,804 M1138,826 L1138,812 L1166,812 L1166,826 M1152,804 L1152,790 M1144,790 L1160,790" {...inkf("#DDD2BC", 1.5)} />
        <path d="M1004,826 L1296,826" {...ink(2)} />
      </g>
      {[[1040, 96, 0.3], [1092, 118, 1.4], [1216, 104, 2.2], [1262, 124, 3.3], [1318, 92, 4.1]].map(([x, h, ph], i) => (
        <Tree key={i} x={x} y={i === 4 ? 850 : 826} h={h} w={h * 0.78} col={i % 2 ? "#9DB37F" : "#AEBF8A"} seed={"bt" + i} p={pr(f, 70 + i * 9, 112 + i * 9, eo)} sw={sw(ph, 1.8)} lw={1.7} />
      ))}
      {/* the formal garden in front of the Glass House: a path, a clipped hedge, round beds, two palms */}
      <g opacity={pr(f, 76, 110)}>
        <path d="M1470,932 L1532,812 L1560,812 L1622,932Z" fill="#E7D9B6" stroke={INK} strokeWidth={1.1} strokeOpacity={0.5} />
        {[1, -1].map((sgn) => {
          let d = `M${1546 + sgn * 22},826`;
          for (let q = 0; q < 12; q++) d += `q${sgn * 9},-13 ${sgn * 18},0`;
          return <path key={sgn} d={d + `L${1546 + sgn * 238},834 L${1546 + sgn * 22},834Z`} {...inkf("#8FA872", 1.3)} />;
        })}
        {[[1408, 872, 54], [1700, 868, 50], [1432, 908, 40], [1668, 906, 38]].map(([x, y, rx], b) => (
          <g key={b}>
            <ellipse cx={x} cy={y} rx={rx} ry={rx * 0.2} {...inkf("#BFCB98", 1.2)} />
            {Array.from({ length: 9 }, (_, q) => <circle key={q} cx={n1(x + Math.cos((q / 9) * 6.283) * rx * 0.7)} cy={n1(y + Math.sin((q / 9) * 6.283) * rx * 0.12 - 3 + Math.sin(f / 15 + q + b) * 0.8)} r={3.4} fill={FLOWER[(q + b) % 5]} stroke={INK} strokeWidth={0.8} opacity={pr(f, 100 + q * 3 + b * 8, 108 + q * 3 + b * 8)} />)}
            <path d={`M${x - 7},${y - 2} L${x},${y - 30} L${x + 7},${y - 2}Z`} {...inkf("#7F9A62", 1.2)} />
          </g>
        ))}
      </g>
      {[[1356, 150, 0.7], [1742, 134, 2.9]].map(([x, h, ph], i) => {
        const p = pr(f, 88 + i * 12, 132 + i * 12, eo);
        return p > 0 ? (
          <g key={i} transform={`translate(${x},826) scale(${n1(0.6 + 0.4 * p)},${n1(p)})`}>
            <path d={`M0,0 Q${h * 0.1},${-h * 0.5} ${h * 0.04},${-h}`} fill="none" stroke={INK} strokeWidth={7.4} strokeLinecap="round" />
            <path d={`M0,0 Q${h * 0.1},${-h * 0.5} ${h * 0.04},${-h}`} fill="none" stroke="#A08C6E" strokeWidth={4.8} strokeLinecap="round" />
            {[-168, -140, -108, -72, -40, -12, 20].map((a, q) => {
              const ar = ((a + sw(ph + q, 4, 18)) * Math.PI) / 180, L = 46 + (q % 2) * 8, ex = Math.cos(ar) * L, ey = Math.sin(ar) * L + 16;
              return <path key={q} d={`M0,0 Q${n1(ex * 0.55)},${n1(ey * 0.55 - 22)} ${n1(ex)},${n1(ey)} Q${n1(ex * 0.5)},${n1(ey * 0.5 - 6)} 0,0Z`} transform={`translate(${n1(h * 0.04)},${-h})`} {...inkf("#7F9A62", 1.2)} />;
            })}
          </g>
        ) : null;
      })}
      {/* reeds at the near shore */}
      {Array.from({ length: 46 }, (_, i) => {
        const x = 240 + i * 16 + R("rdx" + i) * 10, h = 20 + R("rdh" + i) * 30, lean = sw(i * 0.7, 3.4, 16) + (R("rdl" + i) - 0.5) * 6;
        const p = pr(f, 50 + i * 1.6, 76 + i * 1.6, eo);
        if (x > 938 || p <= 0) return null;
        return (
          <g key={i} transform={`translate(${n1(x)},${n1(893 + Math.sin(i) * 3)}) scale(1,${p}) rotate(${n1(lean)})`}>
            <path d={`M0,0 Q2,${-h * 0.5} 0,${-h}`} fill="none" stroke="#5F7748" strokeWidth={1.8} strokeLinecap="round" />
            {i % 3 === 0 && <rect x={-2.2} y={-h - 3} width={4.4} height={11} rx={2.2} fill="#7A5638" stroke={INK} strokeWidth={0.8} />}
          </g>
        );
      })}
      {/* egrets: standing at the water's edge, then lifting off toward the right */}
      {egrets.map(({ sx, sy, u, i }) => {
        const o = pr(f, 56 + i * 4, 72 + i * 4);
        if (u <= 0) {
          const nod = Math.sin(f / 9 + i * 2) > 0.86 ? 3 : 0;
          return (
            <g key={i} transform={`translate(${n1(sx)},${n1(sy)}) scale(${i % 2 ? -1 : 1},1)`} opacity={o}>
              <path d="M-2,-9 L-3,1 M3,-9 L4,1" {...ink(1.2)} />
              <ellipse cx={0} cy={-14} rx={9} ry={5.6} {...inkf("#FBF8F0", 1.4)} />
              <path d={`M6,-17 C13,-24 3,-29 ${9 + nod},${-36 + nod}`} fill="none" stroke="#FBF8F0" strokeWidth={4.4} strokeLinecap="round" />
              <path d={`M6,-17 C13,-24 3,-29 ${9 + nod},${-36 + nod}`} {...ink(1.1)} />
              <path d={`M${9 + nod},${-36 + nod} l10,2`} stroke="#C98F2B" strokeWidth={2.2} strokeLinecap="round" />
            </g>
          );
        }
        const e = 1 - Math.pow(1 - Math.min(u, 1.4), 2.2);
        const x = sx + 940 * Math.pow(u, 1.15) + i * 14 * u, y = sy - (210 + i * 7) * e + Math.sin(f / 6 + i) * 3;
        const s = lerp(1, 0.5, Math.min(1, u)), w = Math.sin(f * 0.62 + i * 1.7);
        return (
          <g key={i} transform={`translate(${n1(x)},${n1(y)}) scale(${n1(s)}) rotate(${-14 * (1 - Math.min(1, u * 2))})`} opacity={o * (1 - pr(u, 1.05, 1.35))}>
            <path d="M-8,1 L-24,5" {...ink(1.2)} />
            <path d={`M-6,-1 Q-4,${n1(-20 * w)} 10,${n1(-25 * w)} Q9,${n1(-9 * w)} 8,-1Z`} {...inkf("#FBF8F0", 1.4)} />
            <ellipse cx={0} cy={0} rx={12} ry={4.6} {...inkf("#FBF8F0", 1.4)} />
            <path d="M11,-1 q6,-4 10,-1 l8,2" {...ink(1.3)} />
            <path d="M21,-2 l8,2" stroke="#C98F2B" strokeWidth={2} strokeLinecap="round" />
          </g>
        );
      })}
      {/* walk, lawn and beds in front */}
      <g opacity={land}>
        <path d="M0,930 C400,912 900,940 1300,922 C1600,910 1800,924 1920,918 L1960,918 L1960,984 L1920,984 C1500,972 1000,1000 500,984 C300,978 100,990 0,986 L-40,986 L-40,930Z" fill="#E7D9B6" stroke={INK} strokeWidth={1.4} strokeOpacity={0.5} />
        {Array.from({ length: 70 }, (_, i) => <circle key={i} cx={R("gx" + i) * 1920} cy={936 + R("gy" + i) * 40} r={1.2 + R("gr" + i)} fill={INK} opacity={0.22} />)}
        <path d="M0,992 C300,980 700,1004 1100,990 C1500,978 1750,996 1920,986 L1960,986 L1960,1130 L-40,1130 L-40,992Z" fill="#B7C48F" />
        <path d="M0,992 C300,980 700,1004 1100,990 C1500,978 1750,996 1920,986" {...ink(2)} />
        <rect x={-40} y={1030} width={2000} height={100} fill="url(#v2c-hatch2)" opacity={0.5} />
      </g>
      {Array.from({ length: 74 }, (_, i) => {
        const x = 14 + i * 26 + R("tx" + i) * 14, y = 990 + Math.sin(x / 190) * 7 + R("ty" + i) * 60, l = sw(i, 5, 14);
        return <path key={i} d={`M${n1(x)},${n1(y)} l${n1(-4 + l * 0.4)},-10 M${n1(x)},${n1(y)} l${n1(l * 0.5)},-13 M${n1(x)},${n1(y)} l${n1(5 + l * 0.4)},-9`} fill="none" stroke="#586E3F" strokeWidth={1.4} strokeLinecap="round" opacity={land * 0.9} />;
      })}
      {[[520, 1034, 420], [1060, 1040, 330]].map(([bx, by, bw], b) => Array.from({ length: Math.round(bw / 15) }, (_, i) => {
        const x = bx + i * 15 + R("fx" + b + i) * 8, y = by + R("fy" + b + i) * 26, h = 16 + R("fh2" + b + i) * 16;
        const p = pr(f, 96 + i * 2.6 + b * 20, 118 + i * 2.6 + b * 20, Easing.out(Easing.back(2)));
        if (p <= 0) return null;
        return (
          <g key={`${b}-${i}`} transform={`translate(${n1(x)},${n1(y)}) scale(${p}) rotate(${n1(sw(i * 1.3 + b, 5, 15))})`}>
            <path d={`M0,0 L0,${-h} M0,${-h * 0.4} q-6,-2 -8,-8 M0,${-h * 0.55} q6,-2 7,-8`} fill="none" stroke="#586E3F" strokeWidth={1.5} strokeLinecap="round" />
            <circle cx={0} cy={-h} r={4.6 + R("fr" + b + i) * 2.4} fill={FLOWER[(i + b) % 5]} stroke={INK} strokeWidth={1} />
            <circle cx={0} cy={-h} r={1.5} fill={INK} opacity={0.55} />
          </g>
        );
      }))}
      {/* the big rain tree on the left */}
      <ellipse cx={236} cy={1000} rx={210 * pr(f, 40, 110)} ry={15} fill="url(#v2c-hatch)" opacity={0.7} />
      <Tree x={214} y={998} h={410} w={470} col="#8FA872" seed="rain" p={pr(f, 30, 104, eo)} sw={sw(0.5, 1.1, 30)} lw={2.4} />
      {/* bench and lamp */}
      <g transform="translate(1392,972)" opacity={pr(f, 112, 136)}>
        <ellipse cx={76} cy={3} rx={96} ry={6} fill="url(#v2c-hatch)" opacity={0.7} />
        <path d="M12,-32 C4,-16 8,-6 2,0 M30,-32 C36,-18 32,-6 38,0 M122,-32 C116,-16 120,-6 114,0 M140,-32 C146,-18 142,-6 148,0" {...ink(2.4)} />
        <path d="M2,-42 C-10,-58 4,-66 10,-84 M150,-42 C162,-58 148,-66 142,-84" {...ink(2.4)} />
        {[-84, -70, -56].map((y) => <rect key={y} x={8} y={y} width={136} height={9} rx={2} {...inkf("#7F9463", 1.6)} />)}
        <path d="M-2,-42 L154,-42 L162,-31 L-10,-31Z" {...inkf("#7F9463", 1.8)} />
        <path d="M2,-37 L156,-37" {...ink(1, 0.5)} />
      </g>
      <g transform="translate(1606,978)" opacity={pr(f, 124, 148)}>
        <path d="M-9,0 L-7,-14 L7,-14 L9,0Z M-5,-14 L-3,-24 L3,-24 L5,-14" {...inkf("#5E5A52", 1.6)} />
        <path d="M0,-24 L0,-176 M-5,-60 L5,-60 M-5,-66 L5,-66 M0,-150 C-16,-150 -20,-162 -12,-168 M0,-150 C16,-150 20,-162 12,-168" {...ink(2.6)} />
        <circle cx={0} cy={-194} r={30} fill="#F6D98C" opacity={0.2 + 0.1 * Math.sin(f / 9)} />
        <path d="M-11,-176 L-15,-206 L15,-206 L11,-176Z" {...inkf("#F6D98C", 1.6)} />
        <path d="M-19,-206 L0,-222 L19,-206Z M0,-222 L0,-230 M0,-176 L0,-206" {...inkf("#5E5A52", 1.5)} />
      </g>
      {/* a flowering tree on the right, petals coming down */}
      <ellipse cx={1820} cy={1000} rx={120 * pr(f, 60, 130)} ry={11} fill="url(#v2c-hatch)" opacity={0.7} />
      <Tree x={1808} y={998} h={340} w={230} col="#E6B4B4" seed="tab" p={pr(f, 52, 128, eo)} sw={sw(2.2, 1.5, 26)} dots="#D9828F" bark="#7B6654" />
      {Array.from({ length: 16 }, (_, i) => {
        const T = 110 + R("pt" + i) * 60, u = (((f + R("pp" + i) * T) % T) + T) % T / T;
        const x = 1720 + R("px" + i) * 190 + Math.sin(u * 6 + i) * 14 - u * 30, y = 730 + u * 262;
        return <ellipse key={i} cx={x} cy={y} rx={3.4} ry={2} fill="#D9828F" stroke={INK} strokeWidth={0.6} transform={`rotate(${n1(u * 300 + i * 40)} ${n1(x)} ${n1(y)})`} opacity={pr(f, 130, 160) * Math.min(1, u * 8) * (1 - pr(u, 0.9, 1))} />;
      })}
    </>
  );
};

export const CardGarden: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg={C.paper} grain={0.1}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="gd" f={f}><GardenArt f={f} /></Art>
        <Title n="1" name="The Garden" top={330} a={fade(f, 14, 34)} b={fade(f, 30, 58)} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ---------------------------------------------------------------- vehicles, side-on, facing right. x = front bumper, y = road
type VK = "car" | "sedan" | "suv" | "auto" | "bus" | "scooter" | "bike" | "tempo";
const VW: Record<VK, number> = { car: 150, sedan: 170, suv: 165, auto: 98, bus: 330, scooter: 72, bike: 74, tempo: 176 };
const VTAIL: Record<VK, [number, number, number]> = { car: [4, -34, 8], sedan: [4, -36, 8], suv: [4, -50, 13], auto: [3, -32, 7], bus: [4, -54, 13], scooter: [2, -30, 5], bike: [3, -32, 5], tempo: [4, -31, 8] };
const GLASS = "#C6D6DB", TYRE = "#35322E", ALARM = "#C4281C";
const Wheel: React.FC<{ x: number; r: number; lw: number; spin: number }> = ({ x, r, lw, spin }) => (
  <g transform={`translate(${x},${-r})`}>
    <circle r={r} fill={TYRE} stroke={INK} strokeWidth={lw} />
    <circle r={r * 0.44} fill="#BDB8AE" stroke={INK} strokeWidth={lw * 0.6} />
    <path d={`M${-r * 0.44},0 L${r * 0.44},0 M0,${-r * 0.44} L0,${r * 0.44}`} transform={`rotate(${n1(spin)})`} stroke={INK} strokeWidth={lw * 0.5} />
  </g>
);
const Rider: React.FC<{ col: string; helm: string; lw: number }> = ({ col, helm, lw }) => (
  <>
    <path d="M22,-30 L38,-31 L44,-14" fill="none" stroke={INK} strokeWidth={8.4} strokeLinecap="round" strokeLinejoin="round" />
    <path d="M22,-30 L38,-31 L44,-14" fill="none" stroke="#4A5563" strokeWidth={5.6} strokeLinecap="round" strokeLinejoin="round" />
    <path d="M22,-31 Q23,-50 31,-57" fill="none" stroke={INK} strokeWidth={13.6} strokeLinecap="round" />
    <path d="M22,-31 Q23,-50 31,-57" fill="none" stroke={col} strokeWidth={10.6} strokeLinecap="round" />
    <path d="M30,-53 L50,-45" fill="none" stroke={INK} strokeWidth={6.6} strokeLinecap="round" />
    <path d="M30,-53 L50,-45" fill="none" stroke={col} strokeWidth={4} strokeLinecap="round" />
    <circle cx={33} cy={-66} r={7.6} fill={helm} stroke={INK} strokeWidth={lw * 0.8} />
    <path d="M36,-68 L40.5,-66" stroke={INK} strokeWidth={lw} strokeLinecap="round" />
  </>
);
const Veh: React.FC<{ k: VK; x: number; y: number; s?: number; dir?: 1 | -1; col: string; col2?: string; brake?: boolean; lw?: number; rider?: boolean; spin?: number; o?: number; helm?: string }> = ({ k, x, y, s = 1, dir = 1, col, col2 = "#E8E1D0", brake = false, lw = 2, rider = true, spin = 0, o = 1, helm = "#3E3B37" }) => {
  const W = VW[k], t = VTAIL[k];
  const A = inkf(col, lw), G = inkf(GLASS, lw * 0.8), L = ink(lw * 0.7, 0.7);
  let body: React.ReactNode = null;
  if (k === "car" || k === "sedan") {
    const d = k === "car" ? 0 : 6;
    body = (
      <>
        <path d={k === "car" ? "M5,-12 L5,-30 Q7,-36 20,-37 L40,-39 Q56,-58 76,-59 L100,-59 Q116,-58 128,-41 L142,-37 Q149,-34 149,-24 L149,-12Z" : "M5,-12 L5,-32 Q7,-38 22,-39 L48,-40 Q62,-58 82,-59 L108,-59 Q124,-58 136,-41 L160,-37 Q169,-34 169,-24 L169,-12Z"} {...A} />
        <path d={`M${46 + d},-41 Q${58 + d},-54 ${76 + d},-54 L${85 + d},-54 L${85 + d},-41Z M${90 + d},-54 L${100 + d},-54 Q${112 + d},-52 ${122 + d},-41 L${90 + d},-41Z`} {...G} />
        <path d={`M${87 + d},-41 L${87 + d},-15 M${93 + d},-34 h8 M8,-18 L${W - 3},-18`} {...L} />
        <rect x={W - 8} y={-34} width={6} height={6} rx={1.5} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        <Wheel x={36 + d / 2} r={11.5} lw={lw} spin={spin} /><Wheel x={W - 34} r={11.5} lw={lw} spin={spin} />
      </>
    );
  } else if (k === "suv") {
    body = (
      <>
        <path d="M5,-13 L5,-48 Q7,-67 24,-68 L104,-68 Q118,-67 130,-47 L154,-43 Q164,-40 164,-27 L164,-13Z" {...A} />
        <path d="M17,-62 L56,-62 L56,-46 L15,-46Z M61,-62 L98,-62 L98,-46 L61,-46Z M103,-62 Q112,-61 122,-46 L103,-46Z" {...G} />
        <path d="M58,-46 L58,-16 M100,-46 L100,-16 M64,-39 h8 M8,-22 L162,-22 M20,-71 L100,-71" {...L} />
        <rect x={157} y={-40} width={6} height={7} rx={1.5} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        <Wheel x={40} r={13.5} lw={lw} spin={spin} /><Wheel x={126} r={13.5} lw={lw} spin={spin} />
      </>
    );
  } else if (k === "auto") {
    body = (
      <>
        <path d="M7,-36 Q7,-67 30,-71 L64,-71 Q75,-69 81,-50 L85,-36Z" {...inkf("#D8B54E", lw)} />
        <path d="M5,-12 L5,-37 L85,-37 L94,-27 Q98,-23 98,-12Z" {...A} />
        <path d="M32,-63 L60,-63 Q66,-61 70,-39 L32,-39Z" {...inkf("#4C4841", lw * 0.8)} />
        <path d="M73,-63 Q79,-59 83,-41 L77,-41Z" {...G} />
        <path d="M7,-30 L92,-30 M12,-37 L12,-64" {...L} />
        <circle cx={94} cy={-25} r={3.6} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        <Wheel x={24} r={10} lw={lw} spin={spin} /><Wheel x={84} r={10} lw={lw} spin={spin} />
      </>
    );
  } else if (k === "bus") {
    body = (
      <>
        <rect x={92} y={-114} width={140} height={10} rx={3} {...inkf(col2, lw * 0.8)} />
        <path d="M5,-17 L5,-98 Q5,-106 16,-106 L310,-106 Q324,-104 326,-84 L328,-40 Q328,-19 322,-17Z" {...A} />
        <path d="M6,-50 L327,-50 L328,-40 Q328,-19 322,-17 L6,-17Z" {...inkf(col2, lw * 0.8)} />
        {Array.from({ length: 8 }, (_, i) => <rect key={i} x={16 + i * 31} y={-95} width={25} height={31} rx={2} {...G} />)}
        <path d="M306,-95 Q320,-93 322,-62 L306,-62Z" {...G} />
        <path d="M268,-95 L268,-19 L298,-19 L298,-95Z M283,-95 L283,-19" {...ink(lw * 0.8)} />
        <path d="M8,-58 L266,-58" {...L} />
        <rect x={321} y={-36} width={6} height={9} rx={1.5} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        <Wheel x={66} r={17} lw={lw} spin={spin} /><Wheel x={256} r={17} lw={lw} spin={spin} />
      </>
    );
  } else if (k === "tempo") {
    body = (
      <>
        <path d="M10,-35 Q14,-70 40,-73 L92,-75 Q110,-71 112,-35Z" {...inkf(col2, lw)} />
        <path d="M30,-72 L26,-35 M62,-74 L62,-35 M92,-74 L96,-35" {...L} />
        <rect x={5} y={-36} width={110} height={22} {...inkf("#8F887C", lw)} />
        <path d="M118,-13 L118,-67 L146,-67 Q157,-65 165,-45 L172,-41 Q176,-37 176,-13Z" {...A} />
        <path d="M124,-61 L144,-61 Q152,-59 159,-45 L124,-45Z" {...G} />
        <rect x={169} y={-34} width={6} height={7} rx={1.5} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        <Wheel x={34} r={12} lw={lw} spin={spin} /><Wheel x={146} r={12} lw={lw} spin={spin} />
      </>
    );
  } else if (k === "scooter") {
    body = (
      <>
        <Wheel x={13} r={10} lw={lw} spin={spin} /><Wheel x={59} r={10} lw={lw} spin={spin} />
        <path d="M5,-28 Q18,-35 36,-29 L34,-21 L30,-13 L10,-13 L7,-21Z" {...A} />
        <path d="M30,-13 L48,-13 L54,-42 L59,-42 L61,-14" {...inkf(col, lw)} />
        <path d="M49,-47 L60,-48 M55,-42 L54,-47" {...ink(lw)} />
        <circle cx={60} cy={-39} r={3.2} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        {rider && <Rider col={col2} helm={helm} lw={lw} />}
      </>
    );
  } else {
    body = (
      <>
        <Wheel x={13} r={11} lw={lw} spin={spin} /><Wheel x={61} r={11} lw={lw} spin={spin} />
        <path d="M13,-11 L30,-29 L48,-29 L44,-12 L26,-13 L30,-29 M61,-11 L53,-42 M4,-15 L27,-13" {...ink(lw)} />
        <path d="M29,-33 Q40,-40 51,-31 L49,-26 L30,-26Z" {...A} />
        <path d="M8,-32 L30,-31 L30,-26 L11,-25Z" {...inkf("#4C4841", lw * 0.8)} />
        <path d="M48,-47 L59,-48" {...ink(lw)} />
        <circle cx={57} cy={-39} r={3.2} fill="#F6E7AE" stroke={INK} strokeWidth={lw * 0.6} />
        {rider && <Rider col={col2} helm={helm} lw={lw} />}
      </>
    );
  }
  return (
    <g transform={`translate(${n1(x)},${n1(y)}) scale(${s * dir},${s}) translate(${-W},0)`} opacity={o}>
      <ellipse cx={W / 2} cy={1.5} rx={W * 0.5} ry={4.5} fill={INK} opacity={0.16} />
      {body}
      {brake && <circle cx={t[0] + 2} cy={t[1] + t[2] / 2} r={t[2] * 1.1 + 4} fill={ALARM} opacity={0.3} />}
      <rect x={t[0]} y={t[1]} width={5.5} height={t[2]} rx={1.5} fill={brake ? ALARM : "#8A4A40"} stroke={INK} strokeWidth={lw * 0.6} />
    </g>
  );
};

// a plain block with a window grid; rises out of the ground as p goes 0 to 1
const Block: React.FC<{ x: number; base: number; w: number; h: number; p: number; col: string; seed: string; f: number; cols: number; rows: number; lw?: number; top?: number; lit?: number; o?: number }> = ({ x, base, w, h, p, col, seed, f, cols, rows, lw = 1.6, top = 0, lit = 0.4, o = 1 }) => {
  if (p <= 0) return null;
  const cw = w / cols, rh = h / rows, y0 = base - h;
  return (
    <g opacity={o}>
      <clipPath id={`bk${seed}`}><rect x={x - 30} y={y0 - 80} width={w + 60} height={h + 80} /></clipPath>
      <g clipPath={`url(#bk${seed})`}>
        <g transform={`translate(0,${n1((1 - p) * (h + 60))})`}>
          <rect x={x} y={y0} width={w} height={h + 6} {...inkf(col, lw)} />
          <rect x={x + w * 0.7} y={y0} width={w * 0.3} height={h} fill="url(#v2c-hatch2)" opacity={0.7} />
          {Array.from({ length: rows * cols }, (_, k) => {
            const r = Math.floor(k / cols), c = k % cols;
            const on = R(seed + "w" + k) < lit && f > 96 + R(seed + "t" + k) * 138;
            return <rect key={k} x={n1(x + c * cw + cw * 0.22)} y={n1(y0 + r * rh + rh * 0.26)} width={n1(cw * 0.56)} height={n1(rh * 0.5)} fill={on ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={lw * 0.5} />;
          })}
          {top === 1 && <path d={`M${x + w * 0.2},${y0} v-7 h18 v7 M${x + w * 0.2 - 2},${y0 - 7} v-11 h22 v11Z`} {...inkf("#57534C", lw * 0.8)} />}
          {top === 2 && <path d={`M${x + w * 0.6},${y0} v-34 M${x + w * 0.6 - 7},${y0 - 24} h14 M${x + w * 0.6 - 5},${y0 - 16} h10`} {...ink(lw)} />}
          {top === 3 && <rect x={x + w * 0.5} y={y0 - 13} width={w * 0.34} height={13} {...inkf(col, lw * 0.8)} />}
          <line x1={x - 2} y1={y0} x2={x + w + 2} y2={y0} {...ink(lw * 1.2)} />
        </g>
      </g>
    </g>
  );
};

// ============================================================ 2. The Magnet
type P2 = [number, number];
const qb = (a: P2, c: P2, b: P2, t: number): P2 => {
  const u = 1 - t;
  return [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]];
};
const qdeg = (a: P2, c: P2, b: P2, t: number) => (Math.atan2(2 * (1 - t) * (c[1] - a[1]) + 2 * t * (b[1] - c[1]), 2 * (1 - t) * (c[0] - a[0]) + 2 * t * (b[0] - c[0])) * 180) / Math.PI;
const ROUTES: { a: P2; c: P2; b: P2; s: number; rail?: boolean; t0?: number }[] = [
  { a: [-30, 704], c: [330, 716], b: [640, 904], s: 0.5 },
  { a: [-30, 796], c: [340, 800], b: [590, 930], s: 0.66, rail: true, t0: 50 },
  { a: [-30, 886], c: [300, 902], b: [540, 952], s: 0.84 },
  { a: [1950, 692], c: [1590, 724], b: [1296, 904], s: 0.5 },
  { a: [1950, 802], c: [1570, 794], b: [1340, 930], s: 0.66 },
  { a: [1950, 888], c: [1620, 914], b: [1392, 952], s: 0.84, rail: true, t0: 118 },
];
const BUSCOL = ["#B5604A", "#8FA3B0", "#D9C9A0", "#7F9463", "#B5604A", "#C9A24A"];
const NEWB: [number, number, number, number, string, number][] = [ // x, w, h, t0, colour, roof
  [530, 60, 150, 100, "#D5D2C8", 1], [596, 72, 214, 142, "#C8CED0", 2], [674, 62, 172, 88, "#DDD8CC", 0], [742, 78, 252, 124, "#C2CACE", 3], [826, 60, 196, 108, "#D5D2C8", 1], [892, 66, 284, 162, "#CBD1D3", 2],
  [964, 72, 236, 94, "#DDD8CC", 3], [1042, 66, 300, 178, "#C2CACE", 1], [1114, 70, 204, 114, "#D5D2C8", 0], [1190, 60, 262, 152, "#CBD1D3", 2], [1256, 72, 184, 102, "#DDD8CC", 1], [1334, 58, 146, 132, "#C8CED0", 3],
];
const MagnetArt: React.FC<{ f: number; cool: number }> = ({ f, cool }) => {
  const sw = (ph: number, amp = 1.5, sp = 22) => Math.sin(f / sp + ph) * amp;
  const land = pr(f, 4, 40);
  const dens = pr(f, 40, 205);
  const town = (t: number) => pr(f, t, t + 26, eo);
  return (
    <>
      {/* the land: a shallow bowl with the town in the middle */}
      <path d="M-40,650 Q480,800 960,806 Q1440,800 1960,640 L1960,1130 L-40,1130Z" fill={rgb([224, 216, 190], [205, 213, 212], cool)} opacity={0.75 * land} />
      <path d="M-40,650 Q480,800 960,806 Q1440,800 1960,640" {...ink(1.4, 0.5 * land)} />
      <path d="M-40,742 Q300,800 560,860 M1960,738 Q1640,800 1400,858 M-40,842 Q200,866 420,910 M1960,846 Q1740,870 1520,912" {...ink(1, 0.22 * land)} />
      {Array.from({ length: 26 }, (_, i) => {
        const left = i % 2 === 0, u = R("fu" + i), v = R("fv" + i);
        const x = left ? 20 + u * 470 : 1900 - u * 470, y = 700 + (left ? x : 1920 - x) * 0.2 + v * 150;
        if (i % 3 === 0) return <path key={i} d={`M${n1(x)},${n1(y)} l34,5 l-6,13 l-34,-5Z`} fill="url(#v2c-hatch2)" stroke={INK} strokeWidth={0.8} opacity={0.5 * land} />;
        return <path key={i} d={blob(x, y, 9 + v * 6, 7 + u * 4, 6, "ft" + i)} fill={rgb([174, 191, 138], [170, 186, 168], cool)} stroke={INK} strokeWidth={0.9} opacity={0.7 * land} />;
      })}
      {/* villages far out along the roads */}
      {[[90, 694], [250, 786], [120, 876], [1830, 682], [1680, 786], [1800, 880], [420, 742], [1500, 748]].map(([x, y], i) => (
        <g key={i} transform={`translate(${x},${y})`} opacity={0.75 * pr(f, 14 + i * 3, 40 + i * 3)}>
          <path d="M0,0 L0,-10 L8,-17 L16,-10 L16,0Z M20,0 L20,-8 L36,-8 L36,0Z M18,-8 L22,-14 L34,-14 L38,-8" {...inkf("#E6DAC0", 1)} />
          <path d="M-2,-10 L8,-19 L18,-10" {...inkf("#B9775A", 1)} />
        </g>
      ))}
      {/* roads and rail lines drawn in from the edges to the town */}
      {ROUTES.map((r, i) => {
        const d = `M${r.a[0]},${r.a[1]} Q${r.c[0]},${r.c[1]} ${r.b[0]},${r.b[1]}`, p = pr(f, 30 + i * 5, 96 + i * 5);
        return r.rail ? (
          <g key={i}>
            <path d={d} fill="none" stroke={INK} strokeWidth={8 * r.s} strokeDasharray="1.6 6.4" opacity={0.6 * p} />
            <path d={d} {...ink(1.3, 0.85)} {...draw(p)} />
          </g>
        ) : (
          <g key={i}>
            <path d={d} {...ink(9 * r.s + 2.4, 0.55)} {...draw(p)} />
            <path d={d} fill="none" stroke="#EFE8D6" strokeWidth={9 * r.s} strokeLinecap="round" {...draw(p)} />
          </g>
        );
      })}
      {/* people (dots) and small buses on the far roads, more of them as time goes */}
      {ROUTES.map((r, i) => r.rail ? null : Array.from({ length: 18 }, (_, j) => {
        const dur = 250 + R("rd" + i + j) * 120, t = (f / dur + R("rp" + i + j)) % 1;
        if (R("rv" + i + j) > 0.3 + 0.7 * dens || f < 60 + i * 5) return null;
        const p = qb(r.a, r.c, r.b, t), s = r.s * (0.7 + 0.3 * t), o = Math.min(1, t * 14, (1 - t) * 12);
        if (j % 4 === 0) return (
          <g key={`${i}-${j}`} transform={`translate(${n1(p[0])},${n1(p[1])}) rotate(${n1(qdeg(r.a, r.c, r.b, t) + (r.a[0] > 960 ? 180 : 0))}) scale(${n1(s)})`} opacity={o}>
            <rect x={-13} y={-11} width={26} height={11} rx={2.5} fill={BUSCOL[(i + j) % 6]} stroke={INK} strokeWidth={1.3} />
            <path d="M-9,-8 h18" stroke={GLASS} strokeWidth={2.4} />
            <circle cx={-7} cy={0} r={2.6} fill={TYRE} /><circle cx={7} cy={0} r={2.6} fill={TYRE} />
          </g>
        );
        const off = (R("ro" + i + j) - 0.5) * 16 * r.s;
        return <circle key={`${i}-${j}`} cx={n1(p[0])} cy={n1(p[1] + off - 2)} r={n1(3 * s + 1)} fill={INK} opacity={0.85 * o} />;
      }))}
      {/* trains */}
      {ROUTES.map((r, i) => {
        if (!r.rail || r.t0 === undefined) return null;
        const head = lerp(-0.1, 0.95, pr(f, r.t0, r.t0 + 96, eo));
        return Array.from({ length: 7 }, (_, j) => {
          const t = head - j * 0.062;
          if (t <= 0.005) return null;
          const p = qb(r.a, r.c, r.b, t), s = r.s * (0.7 + 0.3 * t), flip = r.a[0] > 960 ? 180 : 0;
          return (
            <g key={`${i}-${j}`} transform={`translate(${n1(p[0])},${n1(p[1])}) rotate(${n1(qdeg(r.a, r.c, r.b, t) + flip)}) scale(${n1(s)})`}>
              <rect x={-20} y={-17} width={40} height={15} rx={j === 0 ? 4 : 1.5} fill={j === 0 ? "#6E5B4E" : "#A0604E"} stroke={INK} strokeWidth={1.5} />
              {j === 0 ? <path d="M8,-17 v-7 h7 v7 M-14,-17 v-4 h12 v4" {...inkf("#57534C", 1.2)} /> : <path d="M-15,-12 h30" stroke="#E9E0CC" strokeWidth={3} strokeDasharray="5 2.5" />}
              <circle cx={-12} cy={-1} r={2.6} fill={TYRE} /><circle cx={12} cy={-1} r={2.6} fill={TYRE} />
              {j === 0 && [0, 1, 2].map((k) => {
                const u = (f / 34 + k / 3) % 1;
                return <circle key={k} cx={11 - u * 34} cy={-28 - u * 22} r={4 + u * 9} fill="#D8D4CA" stroke={INK} strokeWidth={0.8} opacity={(1 - u) * 0.7} />;
              })}
            </g>
          );
        });
      })}
      {/* the new city rising behind the old town: two rows of blocks */}
      {Array.from({ length: 9 }, (_, i) => {
        const x = 566 + i * 88 + R("fx2" + i) * 20, h = 200 + R("fh3" + i) * 110, t0 = 150 + R("ft2" + i) * 56;
        return <Block key={i} x={x} base={938} w={46 + R("fw2" + i) * 18} h={h} p={pr(f, t0, t0 + 44, eo)} col={rgb([226, 222, 212], [208, 215, 218], cool)} seed={"fa" + i} f={f} cols={3} rows={Math.round(h / 20)} lw={1.1} lit={0.2} o={0.6} />;
      })}
      {NEWB.map(([x, w, h, t0, col, top], i) => <Block key={i} x={x} base={948} w={w} h={h} p={pr(f, t0 - 22, t0 + 26, eo)} col={col} seed={"nb" + i} f={f} cols={Math.round(w / 19)} rows={Math.round(h / 21)} top={top} lit={0.36} />)}
      {/* the old town in front */}
      <g opacity={town(10)}>
        {/* factory shed with a saw-tooth roof and its chimney */}
        <g transform="translate(612,962)">
          <path d="M232,0 L236,-172 L252,-172 L256,0Z" {...inkf("#B98468", 1.8)} />
          <path d="M235,-150 h18 M234,-120 h20 M233,-60 h22 M234,-166 h18" {...ink(1, 0.6)} />
          <rect x={0} y={-72} width={212} height={72} {...inkf("#CDBB9C", 2)} />
          {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M${i * 42.4},-72 L${i * 42.4},-104 L${(i + 1) * 42.4},-72Z`} {...inkf(i % 2 ? "#A9B4B4" : "#B7C0BF", 1.8)} />)}
          {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M${i * 42.4 + 4},-76 L${i * 42.4 + 4},-96 M${i * 42.4 + 9},-76 L${i * 42.4 + 9},-91`} {...ink(1, 0.55)} />)}
          {[0, 1, 3, 4].map((i) => <path key={i} d={`M${12 + i * 42},-14 v-36 a9,9 0 0 1 18,0 v36Z M${21 + i * 42},-14 v-45 M${12 + i * 42},-34 h18`} {...inkf(GLASS, 1.1)} />)}
          <path d="M90,0 v-50 h36 v50 M108,0 v-50 M90,-50 L126,0 M126,-50 L90,0" {...inkf("#8C745C", 1.3)} />
          <rect x={150} y={-72} width={62} height={72} fill="url(#v2c-hatch2)" opacity={0.6} />
        </g>
        {[0, 1, 2, 3, 4, 5].map((k) => {
          const u = (f / 96 + k / 6) % 1;
          return <path key={k} d={blob(856 + u * 70 + Math.sin(u * 5 + k) * 6, 784 - u * 104, 7 + u * 17, 6 + u * 13, 7, "sm" + k)} fill="#C9C4B8" stroke={INK} strokeWidth={0.9} opacity={(1 - u) * 0.62 * Math.min(1, u * 8)} />;
        })}
      </g>
      {/* the institute with its tower */}
      <g transform="translate(884,962)" opacity={town(18)}>
        <path d="M-4,-66 L84,-66 L78,-82 L2,-82Z M116,-66 L204,-66 L198,-82 L122,-82Z" {...inkf("#B9775A", 1.6)} />
        <rect x={0} y={-66} width={200} height={66} {...inkf("#DDD1B8", 2)} />
        {[0, 1, 2, 3, 6, 7, 8, 9].map((i) => <path key={i} d={`M${8 + i * 19},0 v-26 a6.5,6.5 0 0 1 13,0 v26 M${9 + i * 19},-42 h11 v-14 h-11Z`} {...inkf("#8B8478", 1.1)} />)}
        <rect x={80} y={-154} width={40} height={154} {...inkf("#E3D8C0", 2)} />
        <path d="M76,-154 L100,-192 L124,-154Z M100,-192 L100,-206" {...inkf("#B9775A", 1.8)} />
        <path d="M92,0 v-34 a8,8 0 0 1 16,0 v34 M93,-74 v-22 a7,7 0 0 1 14,0 v22Z M93,-116 v-18 a7,7 0 0 1 14,0 v18Z M80,-62 h40 M80,-106 h40 M80,-144 h40" {...inkf("#8B8478", 1.2)} />
        <rect x={108} y={-154} width={12} height={154} fill="url(#v2c-hatch2)" opacity={0.6} />
      </g>
      {/* the lab block with its dish, sending out rings */}
      <g transform="translate(1112,962)" opacity={town(26)}>
        <rect x={0} y={-58} width={150} height={58} {...inkf("#D6D3CA", 2)} />
        <path d="M-3,-58 h156 M-3,-64 h156 M-3,-64 v6 M153,-64 v6" {...ink(1.6)} />
        {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={10 + i * 28} y={-46} width={18} height={20} fill={f > 150 + i * 14 && i % 2 === 0 ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={1.1} />)}
        <path d="M68,0 v-18 h16 v18" {...inkf("#8C745C", 1.2)} />
        <path d="M58,-64 L76,-92 L94,-64 M76,-64 L76,-92" {...ink(1.8)} />
        <g transform={`translate(76,-94) rotate(${n1(-38 + sw(0, 7, 34))})`}>
          <path d="M-38,-8 Q0,32 38,-8 Q0,-20 -38,-8Z" {...inkf("#ECE8DE", 2)} />
          <path d="M-38,-8 L0,-34 L38,-8 M0,-34 L0,8" {...ink(1.2)} />
          <circle cx={0} cy={-35} r={3.4} fill={C.rust} stroke={INK} strokeWidth={1} />
          {[0, 1, 2].map((k) => {
            const u = (f / 46 + k / 3) % 1, r = 16 + u * 74;
            return <path key={k} d={`M${n1(-r * 0.62)},${n1(-35 - r * 0.78)} A${n1(r)},${n1(r)} 0 0 1 ${n1(r * 0.62)},${n1(-35 - r * 0.78)}`} fill="none" stroke={C.rust} strokeWidth={2} strokeLinecap="round" opacity={(1 - u) * 0.8 * pr(f, 70, 96)} />;
          })}
        </g>
        <rect x={108} y={-58} width={42} height={58} fill="url(#v2c-hatch2)" opacity={0.6} />
      </g>
      {/* small tiled houses and the two stations */}
      {[[538, 60, 46, 0], [1270, 62, 50, 1], [1338, 52, 40, 2], [482, 50, 38, 3], [1396, 56, 44, 4]].map(([x, w, h, k]) => (
        <g key={k} transform={`translate(${x},962)`} opacity={town(8 + k * 6)}>
          <rect x={0} y={-h} width={w} height={h} {...inkf(k % 2 ? "#E6DAC0" : "#DCCFB4", 1.8)} />
          <path d={`M-6,${-h} L${w * 0.5},${-h - 24} L${w + 6},${-h}Z`} {...inkf("#B9775A", 1.8)} />
          <path d={`M${w * 0.2},${-h - 6} l${w * 0.3},-12 M${w * 0.5},${-h - 6} l${w * 0.2},-8`} {...ink(1, 0.5)} />
          <path d={`M${w * 0.16},0 v-22 h13 v22 M${w * 0.58},-16 h14 v-14 h-14Z`} {...inkf(f > 170 + k * 9 ? "#F2C76A" : "#8B8478", 1.1)} />
        </g>
      ))}
      {[[556, 940, 1], [1330, 940, -1]].map(([x, y, s], i) => (
        <g key={i} transform={`translate(${x},${y}) scale(${s},1)`} opacity={town(34)}>
          <path d="M0,0 L0,-20 L48,-20 L48,0Z M-8,-20 L56,-20 L50,-29 L-2,-29Z M8,0 v-12 h9 v12 M26,-6 h12 v-9 h-12Z" {...inkf("#DCCFB4", 1.4)} />
          <path d="M48,-13 h34 M82,-13 v13 M66,-13 v13" {...ink(1.4)} />
        </g>
      ))}
      {[[508, 52, 0.4], [600, 44, 1.7], [866, 58, 2.6], [1092, 48, 3.9], [1262, 46, 0.9], [1436, 56, 2.2], [452, 48, 3.1]].map(([x, h, ph], i) => (
        <Tree key={i} x={x} y={966} h={h} w={h * 0.8} col={rgb([157, 179, 127], [150, 172, 150], cool)} seed={"mt" + i} p={town(20 + i * 5)} sw={sw(ph, 2)} lw={1.5} />
      ))}
      {/* the main road in front: buses, lorries and people on foot heading into town from both sides */}
      <g opacity={land}>
        <path d="M-40,990 L1960,990 L1960,1056 L-40,1056Z" fill={rgb([226, 219, 202], [209, 213, 212], cool)} />
        <path d="M-40,990 L1960,990 M-40,1056 L1960,1056" {...ink(1.8)} />
        <path d="M-40,1023 L1960,1023" fill="none" stroke="#F7F2E6" strokeWidth={3} strokeDasharray="34 26" />
        <path d="M-40,972 L1960,972" {...ink(1.4, 0.6)} />
        <rect x={-40} y={1056} width={2000} height={74} fill="url(#v2c-hatch2)" opacity={0.45} />
      </g>
      {Array.from({ length: 12 }, (_, j) => {
        const left = j % 2 === 0, lane = Math.floor(j / 2);
        if (lane > 1.4 + 4.6 * dens) return null;
        const kinds: VK[] = ["bus", "tempo", "car", "bus", "scooter", "bus"], k = kinds[(lane + (left ? 0 : 2)) % 6];
        const span = 1010, d = (f * 2.7 + lane * 172 + (left ? 0 : 90)) % span;
        const x = left ? -150 + d : 2070 - d, gate = left ? 852 : 1100;
        const near = Math.max(0, Math.min(1, (left ? gate - x : x - gate) / 80));
        if (near <= 0) return null;
        return <Veh key={j} k={k} x={x} y={(left ? 1019 : 1051) - 16 * (1 - near)} s={0.37 * (0.7 + 0.3 * near)} dir={left ? 1 : -1} col={BUSCOL[(lane * 2 + (left ? 1 : 0)) % 6]} col2={k === "tempo" ? "#8FA3B0" : "#E8E1D0"} lw={4.6} spin={(x / 5) * 57} o={near * pr(f, 10, 40)} />;
      })}
      {Array.from({ length: 34 }, (_, i) => {
        const left = i % 2 === 0, far = i % 4 < 2;
        if (R("wv" + i) > 0.25 + 0.75 * dens) return null;
        const d = (f * (0.75 + R("ws" + i) * 0.4) + R("wp" + i) * 900) % 900;
        const x = left ? -20 + d : 1940 - d, gate = left ? 860 : 1094;
        const near = Math.max(0, Math.min(1, (left ? gate - x : x - gate) / 60));
        const y = far ? 986 - R("wy" + i) * 4 : 1070 + R("wy" + i) * 8, st = Math.sin(f * 0.7 + i) * 2.4;
        return (
          <g key={i} transform={`translate(${n1(x)},${n1(y)})`} opacity={near * (far ? 0.8 : 0.95) * land}>
            <circle cx={0} cy={-14.5} r={3} fill={INK} />
            <path d={`M0,-11 L0,-6`} {...ink(4.4)} />
            <path d={`M0,-6 L${n1(st)},0 M0,-6 L${n1(-st)},0`} {...ink(1.8)} />
            {i % 5 === 0 && <rect x={left ? -7 : 2} y={-10} width={5} height={6} fill={INK} />}
          </g>
        );
      })}
    </>
  );
};

export const CardMagnet: React.FC = () => {
  const f = useCurrentFrame();
  const cool = interpolate(f, [30, 220], [0, 1], clamp);
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg={rgb([239, 230, 214], [220, 229, 232], cool)}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="mg" f={f}><MagnetArt f={f} cool={cool} /></Art>
        <Title n="2" name="The Magnet" top={300} a={fade(f, 14, 34)} b={fade(f, 30, 58)} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ============================================================ 3. The Build
const TOWERS: [number, number, number, number, string][] = [ // x, width, floors, start frame, colour
  [58, 126, 11, 54, "#C9CED0"], [236, 104, 14, 86, "#D8D4CA"], [462, 132, 12, 40, "#C3CACE"], [644, 112, 15, 104, "#DAD7D0"], [806, 142, 10, 66, "#C9CED0"],
  [1012, 122, 15, 92, "#D8D4CA"], [1184, 112, 13, 50, "#C3CACE"], [1346, 150, 11, 116, "#DAD7D0"], [1558, 112, 15, 74, "#C9CED0"], [1718, 144, 12, 100, "#D8D4CA"],
];
const FH = 22, GY = 944;
const Tower: React.FC<{ t: (typeof TOWERS)[number]; i: number; f: number }> = ({ t, i, f }) => {
  const [x, w, floors, t0, col] = t;
  const step = Math.min(9.5, (210 - t0) / floors), built = Math.max(0, Math.min(floors, (f - t0) / step));
  if (built <= 0) return null;
  const nb = Math.min(floors, Math.ceil(built)), cols = Math.round(w / 24), cw = w / cols;
  const fin = pr(f, t0 + floors * step, t0 + floors * step + 18), skin = built - 2.4 + 2.6 * fin;
  const top = GY - built * FH;
  return (
    <g>
      {Array.from({ length: nb }, (_, j) => {
        const pj = pr(f, t0 + j * step, t0 + j * step + 7, eo), y = GY - (j + 1) * FH - (1 - pj) * 16, done = j < skin;
        return (
          <g key={j} opacity={pj}>
            <rect x={x} y={y} width={w} height={FH} fill={done ? col : "#E2DED5"} stroke={INK} strokeWidth={done ? 1.5 : 1.1} />
            {done ? Array.from({ length: cols }, (_, c) => {
              const on = R(`tw${i}-${j}-${c}`) < 0.3 && f > 120 + R(`tt${i}-${j}-${c}`) * 112;
              return <rect key={c} x={n1(x + c * cw + cw * 0.2)} y={y + 5} width={n1(cw * 0.6)} height={FH - 11} fill={on ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={0.9} />;
            }) : Array.from({ length: cols - 1 }, (_, c) => <line key={c} x1={x + (c + 1) * cw} y1={y} x2={x + (c + 1) * cw} y2={y + FH} {...ink(1.6, 0.8)} />)}
            {done && j % 4 === 3 && <rect x={x - 3} y={y + FH - 3} width={w + 6} height={3} fill={INK} opacity={0.55} />}
          </g>
        );
      })}
      <rect x={x + w * 0.74} y={top} width={w * 0.26} height={built * FH} fill="url(#v2c-hatch2)" opacity={0.55} />
      {/* bars sticking up from the newest floor, and bamboo scaffolding on the top floors */}
      <g opacity={1 - fin}>
        {Array.from({ length: cols + 1 }, (_, c) => <line key={c} x1={x + c * cw} y1={top} x2={x + c * cw + (c % 2 ? 1.5 : -1.5)} y2={top - 13} {...ink(1.3)} />)}
        {Array.from({ length: Math.round(w / 15) + 1 }, (_, c) => <line key={c} x1={x - 6 + c * ((w + 12) / Math.round(w / 15))} y1={top - 6} x2={x - 6 + c * ((w + 12) / Math.round(w / 15))} y2={Math.min(GY, top + 4.4 * FH)} stroke="#A9772F" strokeWidth={1.5} />)}
        {[0, 1, 2, 3, 4, 5, 6, 7].map((r) => (top + r * 13 < GY ? <line key={r} x1={x - 9} y1={top + r * 13} x2={x + w + 9} y2={top + r * 13 + (r % 2 ? 1.5 : -1)} stroke="#A9772F" strokeWidth={1.4} /> : null))}
        <rect x={x - 6} y={top + 13} width={w * 0.42} height={Math.min(39, Math.max(0, GY - top - 13))} fill="#7F9A80" opacity={0.45} />
      </g>
      <g opacity={fin}>
        <path d={`M${x - 3},${GY - floors * FH} h${w + 6} M${x + w * 0.16},${GY - floors * FH} v-12 h20 v12 M${x + w * 0.56},${GY - floors * FH} v-18 h${w * 0.26} v18`} {...inkf(col, 1.5)} />
        <path d={`M${x + w * 0.9},${GY - floors * FH} v-30 m-6,10 h12`} {...ink(1.3)} />
      </g>
    </g>
  );
};
const Crane: React.FC<{ x: number; H: number; L: number; th: number; f: number; ph: number }> = ({ x, H, L, th, f, ph }) => {
  const top = GY - H, c = Math.cos(th), jx = x + L * c, cjx = x - L * 0.34 * c;
  let lat = "";
  for (let y = GY; y > top + 8; y -= 16) lat += `M${x - 6},${y} L${x + 6},${y - 16} M${x + 6},${y} L${x - 6},${y - 16} `;
  let tr = "";
  const n = 12;
  for (let k = 0; k < n; k++) tr += `M${n1(x + ((jx - x) * k) / n)},${top + 3} L${n1(x + ((jx - x) * (k + 0.5)) / n)},${top - 8} L${n1(x + ((jx - x) * (k + 1)) / n)},${top + 3} `;
  const tx = x + (jx - x) * (0.5 + 0.3 * Math.sin(f / 47 + ph)), hy = top + 46 + 46 * (0.5 + 0.5 * Math.sin(f / 31 + ph * 2));
  return (
    <g>
      <path d={`M${x - 6},${GY} L${x - 6},${top} M${x + 6},${GY} L${x + 6},${top}`} {...ink(1.8)} />
      <path d={lat} {...ink(1, 0.75)} />
      <path d={`M${x},${top - 8} L${n1(jx)},${top - 8} M${x},${top + 3} L${n1(jx)},${top + 3} M${x},${top + 3} L${n1(cjx)},${top + 3} M${x},${top - 8} L${n1(cjx)},${top - 4}`} {...ink(1.8)} />
      <path d={tr} {...ink(1, 0.8)} />
      <path d={`M${x},${top - 46} L${n1(x + (jx - x) * 0.72)},${top - 8} M${x},${top - 46} L${n1(cjx)},${top - 4} M${x - 4},${top - 8} L${x},${top - 46} L${x + 4},${top - 8}`} {...ink(1.3)} />
      <rect x={n1(cjx - 9)} y={top + 3} width={18} height={15} {...inkf("#8F887C", 1.4)} />
      <rect x={x - 10} y={top - 6} width={20} height={18} {...inkf("#DDB14E", 1.6)} />
      <rect x={x - 6} y={top - 2} width={9} height={8} fill={GLASS} stroke={INK} strokeWidth={0.9} />
      <path d={`M${n1(tx)},${top + 3} L${n1(tx)},${n1(hy)} M${n1(tx - 12)},${n1(hy + 12)} L${n1(tx)},${n1(hy)} L${n1(tx + 12)},${n1(hy + 12)}`} {...ink(1.1)} />
      <rect x={n1(tx - 4)} y={top + 1} width={8} height={5} fill={INK} />
      <rect x={n1(tx - 15)} y={n1(hy + 12)} width={30} height={7} {...inkf("#C9C4B8", 1.3)} />
      <circle cx={x} cy={top - 48} r={2.6} fill={ALARM} opacity={0.5 + 0.5 * Math.sin(f / 5 + ph)} />
    </g>
  );
};
const BuildArt: React.FC<{ f: number }> = ({ f }) => {
  const sw = (ph: number, amp = 1.5, sp = 22) => Math.sin(f / sp + ph) * amp;
  const land = pr(f, 4, 36);
  const k = lerp(1, 0.12, pr(f, 34, 228, Easing.inOut(Easing.quad))); // how much of the lake is left
  const LCX = lerp(960, 1010, 1 - k), LCY = 1012, RX = 650, RY = 46;
  const ell = (kk: number, cx: number) => {
    const rx = RX * kk, ry = RY * (0.22 + 0.78 * kk);
    return `M${n1(cx - rx)},${LCY} C${n1(cx - rx)},${n1(LCY - ry * 1.25)} ${n1(cx + rx * 0.9)},${n1(LCY - ry * 1.2)} ${n1(cx + rx)},${n1(LCY - ry * 0.1)} C${n1(cx + rx * 1.02)},${n1(LCY + ry * 1.2)} ${n1(cx - rx * 0.92)},${n1(LCY + ry * 1.25)} ${n1(cx - rx)},${LCY}Z`;
  };
  const craneH = (h: number) => lerp(120, h, pr(f, 16, 196));
  const tip = pr(f, 44, 92, eo), tilt = pr(f, 100, 124) * (1 - pr(f, 168, 186));
  const a1 = ((218 + 13 * Math.sin(f / 19)) * Math.PI) / 180, a2 = a1 - ((78 + 24 * Math.sin(f / 19 + 1.1)) * Math.PI) / 180;
  const bx = -18 + Math.cos(a1) * 80, by = -50 + Math.sin(a1) * 80, sx = bx + Math.cos(a2) * 58, sy = by + Math.sin(a2) * 58;
  return (
    <>
      {/* far haze of more blocks */}
      {Array.from({ length: 16 }, (_, i) => {
        const x = -10 + i * 124 + R("hz" + i) * 40, h = 90 + R("hh" + i) * 150;
        return <rect key={i} x={x} y={GY - h * pr(f, 60 + R("ht" + i) * 110, 110 + R("ht" + i) * 110, eo)} width={50 + R("hw" + i) * 40} height={h} fill="#B9C0C2" opacity={0.3} />;
      })}
      <rect x={-40} y={GY} width={2000} height={190} fill="#CFCABB" opacity={0.75 * land} />
      {/* cranes behind the towers */}
      <g opacity={pr(f, 14, 40)}>
        <Crane x={408} H={craneH(318)} L={178} th={f / 66 + 0.4} f={f} ph={0} />
        <Crane x={980} H={craneH(362)} L={210} th={-f / 80 + 2.2} f={f} ph={2} />
        <Crane x={1520} H={craneH(342)} L={170} th={f / 58 + 3.6} f={f} ph={4} />
      </g>
      {TOWERS.map((t, i) => <Tower key={i} t={t} i={i} f={f} />)}
      {/* site fence */}
      <g opacity={pr(f, 16, 44)}>
        {Array.from({ length: 42 }, (_, i) => <rect key={i} x={-30 + i * 48} y={GY - 26 + (i % 5 === 2 ? 2 : 0)} width={48} height={26} fill={i % 7 === 3 ? "#93A6AF" : "#A9B8C0"} stroke={INK} strokeWidth={1.1} />)}
        {Array.from({ length: 42 }, (_, i) => <path key={i} d={`M${-18 + i * 48},${GY - 24} v22 M${-6 + i * 48},${GY - 24} v22 M${6 + i * 48},${GY - 24} v22`} {...ink(0.7, 0.35)} />)}
      </g>
      <line x1={-40} y1={GY} x2={1960} y2={GY} {...ink(2)} />
      {/* lakeside trees, cut one by one; one is left */}
      {[150, 344, 548, 760, 936, 1150, 1318, 1508, 1690, 1840].map((x, i) => {
        const tc = 74 + ((i * 7) % 10) * 13, cut = i === 2 ? 0 : pr(f, tc, tc + 12);
        return (
          <g key={i} opacity={land}>
            <rect x={x - 3.5} y={GY + 4} width={7} height={7} {...inkf("#8C745C", 1.2)} opacity={cut} />
            <g transform={`rotate(${n1(cut * (i % 2 ? 80 : -80))} ${x} ${GY + 10})`} opacity={1 - pr(cut, 0.6, 1)}>
              <Tree x={x} y={GY + 10} h={74 + (i % 3) * 14} w={62 + (i % 2) * 14} col="#9AAE8C" seed={"lt" + i} p={1} sw={sw(i, 1.6)} lw={1.6} />
            </g>
          </g>
        );
      })}
      {/* the lake bed: old shoreline, drying rings and cracks, then the water that is left */}
      <g opacity={land}>
        <path d={ell(1, 960)} fill="#D6CDB6" stroke={INK} strokeWidth={1.4} strokeDasharray="7 7" strokeOpacity={0.6} />
        {[0.86, 0.72, 0.58, 0.45, 0.33, 0.22].map((kk, i) => <path key={i} d={ell(kk, lerp(960, 1010, 1 - kk))} fill="none" stroke="#9C927B" strokeWidth={1.1} strokeDasharray="3 6" opacity={(1 - pr(k, kk - 0.03, kk + 0.03)) * 0.8} />)}
        {Array.from({ length: 90 }, (_, i) => {
          const a = R("ca" + i) * 6.283, rr = 0.2 + R("cr" + i) * 0.78, x = 960 + Math.cos(a) * RX * rr, y = LCY + Math.sin(a) * RY * rr * 0.92;
          const o = pr(rr, k + 0.02, k + 0.14), d = R("cd" + i) * 6.283;
          return <path key={i} d={`M${n1(x)},${n1(y)} l${n1(Math.cos(d) * 11)},${n1(Math.sin(d) * 3.5)} l${n1(Math.cos(d + 1) * 8)},${n1(Math.sin(d + 1) * 3)} M${n1(x)},${n1(y)} l${n1(Math.cos(d + 2.4) * 8)},${n1(Math.sin(d + 2.4) * 3)}`} {...ink(1, 0.5 * o)} />;
        })}
        <path d={ell(k, LCX)} fill="#84AAC6" stroke="#3D7598" strokeWidth={2.2} />
        <clipPath id="bd-w"><path d={ell(k, LCX)} /></clipPath>
        <g clipPath="url(#bd-w)">
          <path d={`M${LCX - RX},${LCY - 12} Q${LCX},${LCY - 40} ${LCX + RX},${LCY - 12}`} fill="none" stroke="#DCEAF0" strokeWidth={6} opacity={0.5} />
          {Array.from({ length: 30 }, (_, i) => {
            const y = LCY - 36 + R("ly2" + i) * 76, len = 16 + R("ll" + i) * 34, x = 330 + ((R("lx2" + i) * 1300 + f * (0.3 + R("ls" + i) * 0.3)) % 1300);
            return <line key={i} x1={x} y1={y} x2={x + len} y2={y} stroke={i % 3 ? "#3D7598" : "#F1F6F6"} strokeWidth={1.5} strokeLinecap="round" opacity={0.25 + 0.45 * (0.5 + 0.5 * Math.sin(f / 12 + i))} />;
          })}
        </g>
        {/* rubble tipped on the bed */}
        {[[470, 1004, 100], [560, 1030, 130], [1440, 1000, 112], [1380, 1032, 146], [700, 1044, 176], [1250, 1046, 190]].map(([x, y, t], i) => {
          const p = pr(f, t, t + 40, eo);
          return p > 0 ? <g key={i} transform={`translate(${x},${y}) scale(${p})`}><path d={blob(0, -9, 44, 13, 9, "rb" + i, 0.2)} {...inkf(i % 2 ? "#B5AB98" : "#C2B8A4", 1.4)} /><path d="M-22,-10 l8,-5 l8,4 M4,-14 l9,-3 l7,5 M-6,-6 l10,-2" {...ink(1, 0.6)} /></g> : null;
        })}
      </g>
      {/* birds leave the water */}
      {[0, 1, 2, 3, 4].map((i) => {
        const t0 = 96 + i * 22, u = (f - t0) / 120, x0 = 800 + i * 70, w = Math.sin(f * 0.6 + i * 2);
        if (u <= 0) return <path key={i} d={`M${x0 - 9},${LCY - 6 + (i % 2) * 14} q4,-7 10,-3 l6,-4 l-2,6 q-6,6 -14,1Z`} {...inkf("#F6F2E8", 1.2)} opacity={land * pr(k, 0.2, 0.4)} />;
        const x = x0 - 560 * u - i * 20 * u, y = LCY - 6 - 330 * (1 - Math.pow(1 - Math.min(1, u), 2));
        return <path key={i} d={`M${n1(x - 13)},${n1(y - 9 * w)} Q${n1(x - 5)},${n1(y - 5 * w)} ${n1(x)},${n1(y)} Q${n1(x + 5)},${n1(y - 5 * w)} ${n1(x + 13)},${n1(y - 9 * w)}`} {...ink(1.7, 1 - pr(u, 0.7, 1))} />;
      })}
      {/* a tipper on the left, an excavator on the right */}
      <g transform={`translate(${n1(lerp(-200, 420, tip))},1000)`}>
        <g transform={`rotate(${n1(-26 * tilt)} 8 -36)`}>
          <path d="M6,-36 L6,-66 L112,-66 L116,-36Z" {...inkf("#8F9AA0", 1.8)} />
          <path d="M30,-66 v30 M58,-66 v30 M86,-66 v30" {...ink(1, 0.5)} />
          <path d={blob(58, -70, 44, 10, 8, "ld", 0.2)} {...inkf("#B5AB98", 1.3)} opacity={1 - pr(f, 104, 128)} />
        </g>
        <path d="M118,-13 L118,-67 L146,-67 Q157,-65 165,-45 L172,-41 Q176,-37 176,-13Z" {...inkf("#D8A848", 1.8)} />
        <path d="M124,-61 L144,-61 Q152,-59 159,-45 L124,-45Z" {...inkf(GLASS, 1.4)} />
        <rect x={4} y={-36} width={114} height={8} {...inkf("#57534C", 1.4)} />
        <Wheel x={30} r={13} lw={1.8} spin={lerp(-200, 420, tip) * 4.4} /><Wheel x={58} r={13} lw={1.8} spin={lerp(-200, 420, tip) * 4.4} /><Wheel x={148} r={13} lw={1.8} spin={lerp(-200, 420, tip) * 4.4} />
      </g>
      <g transform={`translate(${n1(lerp(2120, 1508, pr(f, 56, 106, eo)))},1004)`}>
        <rect x={-46} y={-20} width={94} height={20} rx={10} {...inkf("#4C4841", 1.8)} />
        {[-34, -17, 0, 17, 34].map((x) => <circle key={x} cx={x} cy={-10} r={6} fill="#8F887C" stroke={INK} strokeWidth={1} />)}
        <path d="M-36,-20 L-36,-52 L34,-52 L40,-34 L40,-20Z" {...inkf("#D8A848", 1.8)} />
        <path d="M-30,-52 L-30,-76 L-2,-76 L-2,-52Z" {...inkf("#D8A848", 1.8)} />
        <rect x={-26} y={-72} width={20} height={16} fill={GLASS} stroke={INK} strokeWidth={1.1} />
        <path d={`M-18,-50 L${n1(bx)},${n1(by)} L${n1(sx)},${n1(sy)}`} fill="none" stroke={INK} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M-18,-50 L${n1(bx)},${n1(by)} L${n1(sx)},${n1(sy)}`} fill="none" stroke="#D8A848" strokeWidth={7.4} strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M-4,-50 L${n1(-18 + (bx + 18) * 0.55)},${n1(-50 + (by + 50) * 0.55 + 7)}`} {...ink(2.4)} />
        <path d={`M${n1(sx + 7)},${n1(sy - 6)} L${n1(sx - 15)},${n1(sy - 2)} L${n1(sx - 12)},${n1(sy + 15)} L${n1(sx + 4)},${n1(sy + 9)}Z`} {...inkf("#57534C", 1.6)} />
        {[0, 1, 2].map((q) => {
          const u = (f / 30 + q / 3) % 1;
          return <circle key={q} cx={n1(sx - 12 - u * 22)} cy={n1(sy + 12 - u * 18)} r={3 + u * 9} fill="#CFC7B6" opacity={(1 - u) * 0.6 * pr(f, 110, 130)} />;
        })}
      </g>
      <rect x={-40} y={1062} width={2000} height={70} fill="url(#v2c-hatch2)" opacity={0.4 * land} />
    </>
  );
};

export const CardBuild: React.FC = () => {
  const f = useCurrentFrame();
  const cool = interpolate(f, [30, 220], [0, 1], clamp);
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg={rgb([220, 229, 232], [214, 213, 210], cool)}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="bd" f={f}><BuildArt f={f} /></Art>
        <Title n="3" name="The Build" top={300} a={fade(f, 14, 34)} b={fade(f, 30, 58)} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ---------------------------------------------------------------- the street shared by "Stopped" (busy) and "The Pause" (empty)
const BY = 900; // foot of the shop row
type StreetPal = { walls: string[]; signs: string[]; road: string; path: string; far: string; tree: string; open: string };
const COOLP: StreetPal = { walls: ["#C9CCCB", "#BFC6C8", "#D3D0C8", "#C4C9C3", "#CFCBC6", "#B8C1C6"], signs: ["#7E8C94", "#8A7F78", "#6F8089", "#9A8F80", "#8C6E64"], road: "#B7B6B2", path: "#CFCDC8", far: "#B4BABC", tree: "#9AA897", open: "#57534D" };
const WARMP: StreetPal = { walls: ["#E7D9BC", "#E2C9A8", "#D9D2B4", "#EADFCA", "#DCC3A6", "#CFD6C0"], signs: ["#B4502F", "#3F6E8C", "#C9A24A", "#6F8455", "#8A5A44"], road: "#CFC8B9", path: "#E0D8C6", far: "#C9CDBE", tree: "#9DB37F", open: "#5E574C" };
const SHOPS = (() => {
  const out: { x: number; w: number; fl: number; i: number; bays: number }[] = [];
  let x = -36;
  for (let i = 0; x < 1950; i++) {
    const w = 150 + Math.round(R("sw" + i) * 10) * 10;
    out.push({ x, w, fl: Math.min(x > 470 && x < 1330 ? 2 : 3, 1 + Math.floor(R("sf" + i) * 2.99)), i, bays: w > 205 ? 3 : 2 });
    x += w + (R("sg" + i) < 0.3 ? 12 : 0);
  }
  return out;
})();
const WP = [-140, 384, 1292, 2060];
const wireY = (x: number, lvl: number) => {
  for (let k = 0; k < WP.length - 1; k++) {
    if (x >= WP[k] && x <= WP[k + 1]) {
      const t = (x - WP[k]) / (WP[k + 1] - WP[k]);
      return 722 + lvl * 13 + 4 * (24 + lvl * 5) * t * (1 - t);
    }
  }
  return 722;
};
const Bird: React.FC<{ x: number; y: number; s?: number; flip?: number; col?: string; peck?: number }> = ({ x, y, s = 1, flip = 1, col = "#45423D", peck = 0 }) => (
  <g transform={`translate(${n1(x)},${n1(y)}) scale(${flip * s},${s})`}>
    <path d="M-1,-2 v4 M3,-2 v4" {...ink(1)} />
    <path d="M-8,-4 l-9,3" {...ink(2.2)} />
    <path d="M-9,-6 Q-2,-14 6,-9 Q9,-6 7,-2 Q0,2 -8,-2Z" {...inkf(col, 1.1)} />
    <g transform={`rotate(${n1(peck * 62)} 5 -7)`}>
      <circle cx={7} cy={-11.5} r={4} {...inkf(col, 1.1)} />
      <path d="M10.5,-11.5 l5,1.2" stroke="#C98F2B" strokeWidth={1.8} strokeLinecap="round" />
    </g>
  </g>
);
const SigHead: React.FC<{ x: number; y: number; r: number; a: number; g: number }> = ({ x, y, r, a, g }) => (
  <g transform={`translate(${x},${y})`}>
    <path d="M0,-10 v10" {...ink(2.2)} />
    <rect x={-12} y={0} width={24} height={62} rx={4} {...inkf("#45423D", 1.6)} />
    {[[r, ALARM, "#6E3D36"], [a, "#E8A62C", "#6E5C36"], [g, "#58A06C", "#3E5747"]].map(([on, c1, c0], k) => (
      <g key={k}>
        <circle cx={0} cy={12 + k * 19} r={19} fill={c1 as string} opacity={0.3 * (on as number)} />
        <circle cx={0} cy={12 + k * 19} r={6.8} fill={(on as number) > 0.5 ? (c1 as string) : (c0 as string)} stroke={INK} strokeWidth={1.1} />
        <path d={`M-9,${7 + k * 19} q9,-8 18,0`} {...ink(1.3)} />
      </g>
    ))}
  </g>
);
const Street: React.FC<{ f: number; pal: StreetPal; shut: (g: number) => number; sig: [number, number, number]; skyline: number; inAt: number; lamps?: number }> = ({ f, pal, shut, sig, skyline, inAt, lamps = 0 }) => {
  const sw = (ph: number, amp = 1.5, sp = 22) => Math.sin(f / sp + ph) * amp;
  const o = pr(f, inAt, inAt + 30);
  let gbay = 0;
  return (
    <>
      {/* far blocks */}
      {skyline > 0 && Array.from({ length: 15 }, (_, i) => {
        const x = -30 + i * 134 + R("kx" + i) * 50, w = 60 + R("kw" + i) * 56, h = (120 + R("kh" + i) * 180) * skyline;
        return (
          <g key={i} opacity={0.55 * pr(f, inAt + i * 2, inAt + 34 + i * 2)}>
            <rect x={x} y={BY - h} width={w} height={h} fill={pal.far} stroke={INK} strokeWidth={0.9} strokeOpacity={0.4} />
            <rect x={x + 5} y={BY - h + 6} width={w - 10} height={h - 8} fill="url(#v2c-dots)" opacity={0.8} />
            {i % 4 === 1 && <path d={`M${x + w * 0.5},${BY - h} v-26 M${x + w * 0.5 - 6},${BY - h - 18} h12`} {...ink(1, 0.5)} />}
          </g>
        );
      })}
      {/* shop row */}
      <g opacity={o}>
        {SHOPS.map((b) => {
          const GF = 86, UF = 54, H = GF + (b.fl - 1) * UF, top = BY - H, wall = pal.walls[b.i % pal.walls.length], bw = (b.w - 12) / b.bays;
          return (
            <g key={b.i}>
              <rect x={b.x} y={top} width={b.w} height={H} {...inkf(wall, 2)} />
              <rect x={b.x + b.w * 0.82} y={top} width={b.w * 0.18} height={H} fill="url(#v2c-hatch2)" opacity={0.6} />
              {Array.from({ length: b.fl - 1 }, (_, u) => {
                const fy = top + u * UF, nw = b.bays + 1, ww = b.w / nw, bal = R(`bal${b.i}-${u}`) < 0.45;
                return (
                  <g key={u}>
                    {Array.from({ length: nw }, (_, c) => {
                      const lit = R(`wl${b.i}-${u}-${c}`) < lamps;
                      return (
                        <g key={c}>
                          <rect x={n1(b.x + c * ww + ww * 0.28)} y={fy + 11} width={n1(ww * 0.44)} height={28} fill={lit ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={1.2} />
                          <path d={`M${n1(b.x + c * ww + ww * 0.5)},${fy + 11} v28 M${n1(b.x + c * ww + ww * 0.22)},${fy + 40} h${n1(ww * 0.56)}`} {...ink(1, 0.7)} />
                          {R(`ac${b.i}-${u}-${c}`) < 0.3 && <path d={`M${n1(b.x + c * ww + ww * 0.74)},${fy + 28} h15 v10 h-15Z m3,5 h9`} {...inkf("#DDDAD2", 1)} />}
                        </g>
                      );
                    })}
                    {bal && <path d={`M${b.x + 6},${fy + 44} h${b.w - 12} v-15 h${-(b.w - 12)}Z ${Array.from({ length: Math.floor((b.w - 12) / 9) }, (_, q) => `M${b.x + 6 + q * 9},${fy + 44} v-15`).join(" ")}`} {...ink(1, 0.8)} />}
                    <line x1={b.x} y1={fy + UF} x2={b.x + b.w} y2={fy + UF} {...ink(1.2, 0.7)} />
                  </g>
                );
              })}
              {/* roof clutter: tank, bars, clothes line */}
              {b.i % 3 === 0 && <path d={`M${b.x + b.w * 0.2},${top} v-8 h26 v8 M${b.x + b.w * 0.2 - 3},${top - 8} v-17 q16,-6 32,0 v17Z`} {...inkf("#45423D", 1.3)} />}
              {b.i % 3 === 1 && <path d={`M${b.x + 8},${top} v-16 M${b.x + 30},${top} v-13 M${b.x + b.w - 10},${top} v-17 M${b.x + b.w - 32},${top} v-12`} {...ink(1.4)} />}
              {b.i % 3 === 2 && (
                <g>
                  <path d={`M${b.x + 12},${top} v-24 M${b.x + b.w - 14},${top} v-24 M${b.x + 12},${top - 22} Q${b.x + b.w / 2},${top - 15} ${b.x + b.w - 14},${top - 22}`} {...ink(1.2)} />
                  {[0, 1, 2, 3].map((q) => <rect key={q} x={b.x + 30 + q * ((b.w - 70) / 3)} y={top - 20 + Math.sin((q + 0.5) * 0.9) * 3} width={13} height={15 + (q % 2) * 4} fill={pal.signs[(q + b.i) % 5]} stroke={INK} strokeWidth={0.9} transform={`rotate(${n1(sw(q + b.i, 5, 13))} ${b.x + 36 + q * ((b.w - 70) / 3)} ${top - 20})`} />)}
                </g>
              )}
              {/* shop fronts: board, opening with shelves, shutter */}
              {Array.from({ length: b.bays }, (_, c) => {
                const g = gbay++, x0 = b.x + 6 + c * bw + 4, ow = bw - 8, sh = shut(g), oy = BY - 64;
                return (
                  <g key={c}>
                    <rect x={x0} y={oy} width={ow} height={64} fill={pal.open} stroke={INK} strokeWidth={1.4} />
                    {[0, 1, 2].map((r) => <path key={r} d={`M${x0 + 4},${oy + 16 + r * 15} h${ow - 8}`} {...ink(1, 0.6)} />)}
                    {Array.from({ length: Math.floor(ow / 9) * 3 }, (_, q) => {
                      const r = q % 3, cc = Math.floor(q / 3);
                      return R(`gd${g}-${q}`) < 0.7 ? <rect key={q} x={x0 + 5 + cc * 9} y={oy + 16 + r * 15 - 6 - R(`gh${g}-${q}`) * 4} width={6} height={6 + R(`gh${g}-${q}`) * 4} fill={pal.signs[Math.floor(R(`gc${g}-${q}`) * 5)]} opacity={0.85} /> : null;
                    })}
                    <circle cx={x0 + ow / 2} cy={oy + 7} r={3} fill="#F6D98C" opacity={sh < 0.5 ? 0.95 : 0} />
                    <circle cx={x0 + ow / 2} cy={oy + 7} r={11} fill="#F6D98C" opacity={sh < 0.5 ? 0.25 : 0} />
                    {/* shutter */}
                    <clipPath id={`sh${g}`}><rect x={x0 - 1} y={oy} width={ow + 2} height={Math.max(4, 64 * sh)} /></clipPath>
                    <g clipPath={`url(#sh${g})`}>
                      <rect x={x0} y={oy} width={ow} height={64} fill={g % 3 === 0 ? "#B3B5B1" : g % 3 === 1 ? "#C2BDB2" : "#A9B4B8"} stroke={INK} strokeWidth={1.2} transform={`translate(0,${n1(-64 * (1 - sh))})`} />
                      {Array.from({ length: 11 }, (_, q) => <line key={q} x1={x0} y1={oy + 3 + q * 5.6 - 64 * (1 - sh)} x2={x0 + ow} y2={oy + 3 + q * 5.6 - 64 * (1 - sh)} {...ink(0.9, 0.55)} />)}
                      <path d={`M${x0 + ow / 2 - 4},${oy + 62 - 64 * (1 - sh)} v-6 h8 v6Z m1.5,-6 v-3 a2.5,2.5 0 0 1 5,0 v3`} {...inkf("#C9A24A", 1)} />
                    </g>
                    <rect x={x0 - 3} y={oy - 5} width={ow + 6} height={6} {...inkf("#8F8C86", 1.1)} />
                    <rect x={x0 - 2} y={BY - GF + 4} width={ow + 4} height={14} {...inkf(pal.signs[(g * 3 + b.i) % 5], 1.3)} />
                    <path d={`M${x0 + 3},${BY - GF + 11} h${ow * 0.5}`} stroke="#F4EFE2" strokeWidth={2.4} strokeLinecap="round" opacity={0.7} />
                    {g % 4 === 1 && (
                      <g>
                        <path d={`M${x0 - 5},${oy - 4} L${x0 + ow + 5},${oy - 4} L${x0 + ow + 12},${oy + 16} L${x0 - 12},${oy + 16}Z`} {...inkf("#E9E2D2", 1.3)} />
                        {Array.from({ length: Math.floor(ow / 14) }, (_, q) => <path key={q} d={`M${x0 + 2 + q * 14},${oy - 4} l-3,20 h7 l3,-20Z`} fill={pal.signs[(g + 1) % 5]} opacity={0.8} />)}
                      </g>
                    )}
                  </g>
                );
              })}
              <line x1={b.x} y1={top} x2={b.x + b.w} y2={top} {...ink(2.4)} />
            </g>
          );
        })}
      </g>
      {/* road, markings, crossing, footpath and kerb */}
      <g opacity={pr(f, Math.max(0, inAt - 6), inAt + 16)}>
        <rect x={-40} y={916} width={2000} height={220} fill={pal.road} />
        <rect x={-40} y={1070} width={2000} height={60} fill="url(#v2c-hatch2)" opacity={0.35} />
        {Array.from({ length: 60 }, (_, i) => <circle key={i} cx={R("rx" + i) * 1920} cy={926 + R("ry" + i) * 140} r={1 + R("rr" + i) * 1.4} fill={INK} opacity={0.13} />)}
        <path d="M-40,992 L1960,992" fill="none" stroke="#F2EEE4" strokeWidth={4} strokeDasharray="46 34" opacity={0.9} />
        {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${1474 + i * 2},${926 + i * 18} h74 l3,11 h-74Z`} fill="#F2EEE4" opacity={0.85} />)}
        <path d="M190,1010 q60,-8 110,4 M900,950 q40,6 90,-2 M1240,1034 q50,8 120,0" {...ink(1, 0.25)} />
        <ellipse cx={1180} cy={960} rx={24} ry={5} fill="none" stroke={INK} strokeWidth={1.2} opacity={0.4} />
        <rect x={-40} y={BY} width={2000} height={10} fill={pal.path} stroke={INK} strokeWidth={1.2} />
        {Array.from({ length: 82 }, (_, i) => <rect key={i} x={-34 + i * 24} y={BY + 10} width={24} height={7} fill={i % 2 ? "#45423D" : "#E9E4D8"} stroke={INK} strokeWidth={0.8} />)}
      </g>
      {/* bus shelter */}
      <g transform={`translate(806,${BY})`} opacity={o}>
        <path d="M0,0 v-62 M124,0 v-62 M-10,-62 h146 l-6,-9 h-134Z" {...inkf("#8F9AA0", 1.8)} />
        <rect x={10} y={-54} width={104} height={34} fill="#DDE4E4" stroke={INK} strokeWidth={1.1} opacity={0.75} />
        <path d="M14,-16 h96 M22,-16 v16 M102,-16 v16" {...ink(2)} />
      </g>
      {/* street trees in guards */}
      {[[1014, 150, 0.6], [1806, 170, 2.4], [560, 132, 4]].map(([x, h, ph], i) => (
        <g key={i} opacity={o}>
          <Tree x={x} y={BY + 2} h={h} w={h * 0.82} col={pal.tree} seed={"st" + i} p={1} sw={sw(ph, 1.4, 27)} lw={1.9} />
          <path d={`M${x - 10},${BY + 2} v-30 M${x + 10},${BY + 2} v-30 M${x - 10},${BY - 26} h20 M${x - 10},${BY - 14} h20`} {...ink(1.2, 0.8)} />
        </g>
      ))}
      {/* lamp posts */}
      {[150, 668, 1130].map((x, i) => (
        <g key={i} opacity={o}>
          <path d={`M${x},${BY + 6} L${x},742 Q${x},724 ${x + 20},722 L${x + 44},722`} {...ink(3)} />
          <path d={`M${x + 34},722 l22,0 l-3,8 l-16,0Z`} {...inkf(lamps > 0 ? "#F6D98C" : "#DDDAD2", 1.3)} />
          <rect x={x - 5} y={BY - 12} width={10} height={18} {...inkf("#8F8C86", 1.2)} />
        </g>
      ))}
      {/* power poles and sagging wires */}
      <g opacity={o}>
        {[0, 1, 2].map((lvl) => WP.slice(0, -1).map((x1, k) => <path key={`${lvl}-${k}`} d={`M${x1 + (lvl - 1) * 20},${722 + lvl * 13} Q${(x1 + WP[k + 1]) / 2},${722 + lvl * 13 + 2 * (24 + lvl * 5)} ${WP[k + 1] + (lvl - 1) * 20},${722 + lvl * 13}`} {...ink(1.2, 0.85)} />))}
        {[384, 1292].map((x) => (
          <g key={x}>
            <path d={`M${x - 4},${BY + 6} L${x - 2.5},706 L${x + 2.5},706 L${x + 4},${BY + 6}Z`} {...inkf("#8C745C", 1.6)} />
            <path d={`M${x - 30},722 h60 M${x - 24},735 h48 M${x - 18},748 h36`} {...ink(3)} />
            {[-26, 26, -20, 20].map((dx, q) => <rect key={q} x={x + dx - 2} y={q < 2 ? 714 : 727} width={4} height={8} fill="#DDDAD2" stroke={INK} strokeWidth={0.8} />)}
            {x === 1292 && <path d="M1298,770 h22 v30 h-22Z M1302,776 h14 M1302,782 h14 M1309,800 v10" {...inkf("#8F8C86", 1.3)} />}
          </g>
        ))}
      </g>
      {/* the signal: mast, arm over the road, two heads */}
      <g opacity={o}>
        <path d={`M1668,${BY + 6} L1668,712 Q1668,704 1660,704 L1512,704`} {...ink(4)} />
        <path d="M1668,740 L1630,704" {...ink(1.6)} />
        <rect x={1660} y={BY - 30} width={16} height={36} {...inkf("#8F8C86", 1.3)} />
        <SigHead x={1540} y={716} r={sig[0]} a={sig[1]} g={sig[2]} />
        <SigHead x={1604} y={716} r={sig[0]} a={sig[1]} g={sig[2]} />
      </g>
    </>
  );
};

// ============================================================ 4. Stopped
type Q = [VK, string, string?];
const NEARQ: Q[] = [["car", "#9FA9AE"], ["auto", "#5E7F5B"], ["bus", "#8FA3B0", "#DAD6CC"], ["suv", "#D9D6CF"], ["car", "#A8695A"], ["tempo", "#C4BFB4", "#7D8FA0"], ["auto", "#5E7F5B"], ["sedan", "#6F7B84"], ["bus", "#A8695A", "#DAD6CC"]];
const FARQ: Q[] = [["bus", "#9AA5A8", "#D5D2CA"], ["car", "#C9C6BE"], ["auto", "#62806A"], ["suv", "#7B8790"], ["tempo", "#B9B4AA", "#8E9AA4"], ["car", "#A07A70"], ["sedan", "#BFC3C2"], ["auto", "#62806A"], ["bus", "#8FA3B0", "#D5D2CA"], ["car", "#8C959A"], ["suv", "#C9C6BE"], ["sedan", "#7B8790"]];
const JACK = ["#7D8FA0", "#A8695A", "#C9A24A", "#6F8455", "#8C857A", "#D5D2CA"];
const HELM = ["#3E3B37", "#E9E4D8", "#A8483A", "#3E3B37", "#566573"];
// distance still to go for a vehicle that starts braking at t0 and is at rest T frames later
const toGo = (f: number, t0: number, V: number, T: number) => {
  const tau = f - t0;
  return tau >= T ? 0 : tau >= 0 ? ((V * T) / 2) * Math.pow(1 - tau / T, 2) : (V * T) / 2 - V * tau;
};
const StoppedArt: React.FC<{ f: number }> = ({ f }) => {
  const els: React.ReactNode[] = [];
  const puffs: React.ReactNode[] = [];
  const lane = (q: Q[], y: number, s: number, dir: 1 | -1, front: number, tA: number, dt: number, key: string) => {
    let xf = front;
    q.forEach(([k, col, col2], i) => {
      const t0 = tA + i * dt, V = 13.5 * s, T = 34, go = toGo(f, t0, V, T), x = xf - dir * go, W = VW[k] * s;
      const stopped = f - t0 >= T, shake = stopped && (k === "auto" || k === "bus" || k === "tempo") ? Math.sin(f * 2.1 + i) * 0.55 : 0;
      if (x * dir > -200 * dir - (dir > 0 ? 0 : 2300)) {
        els.push(<Veh key={key + i} k={k} x={x} y={y + shake} s={s} dir={dir} col={col} col2={col2} brake={f >= t0} lw={2 / Math.sqrt(s)} spin={(x / (11 * s)) * 57 * dir} />);
        if (f >= t0) [0, 1].forEach((n) => {
          const u = (f / 30 + n / 2 + i * 0.37) % 1;
          puffs.push(<circle key={`${key}p${i}-${n}`} cx={n1(x - dir * (W + 4 + u * 26))} cy={n1(y - 9 * s - u * 20)} r={n1(3 + u * 8)} fill="#8D8B87" opacity={(1 - u) * 0.36} />);
        });
      }
      xf -= dir * (W + 13 + R(key + "g" + i) * 9);
    });
  };
  const twos = (n: number, y: number, s: number, dir: 1 | -1, front: number, tA: number, dt: number, key: string) => {
    let xf = front;
    for (let j = 0; j < n; j++) {
      const k: VK = R(key + "k" + j) < 0.55 ? "scooter" : "bike", t0 = tA + j * dt, go = toGo(f, t0, 11 * s, 40), x = xf - dir * go;
      const lean = f - t0 >= 40 ? 0 : 0;
      els.push(<Veh key={key + j} k={k} x={x + lean} y={y + (j % 2) * 5} s={s} dir={dir} col={["#7B8790", "#A8695A", "#3F4A52", "#C9C6BE", "#6F8455"][j % 5]} col2={JACK[(j * 2 + 1) % 6]} helm={HELM[j % 5]} brake={f >= t0} lw={2 / Math.sqrt(s)} spin={(x / (10 * s)) * 57 * dir} />);
      xf -= dir * (VW[k] * s + (j < 4 ? 6 : 40 + R(key + "g" + j) * 120));
    }
  };
  lane(FARQ, 972, 0.8, -1, 300, 30, 10, "fq");
  twos(7, 986, 0.8, -1, 292, 70, 13, "ft");
  const nearStart = els.length;
  lane(NEARQ, 1050, 1, 1, 1462, 20, 12, "nq");
  twos(9, 1072, 1, 1, 1466, 58, 12, "nt");
  const sig: [number, number, number] = f < 12 ? [0, 0, 1] : f < 22 ? [0, 1, 0] : [0.8 + 0.2 * Math.sin(f / 7), 0, 0];
  return (
    <>
      <Street f={f} pal={COOLP} shut={() => 0.1} sig={sig} skyline={1} inAt={0} />
      {/* crow on the signal arm, a few birds on the wire */}
      <Bird x={1586} y={703} flip={Math.sin(f / 31) > 0.3 ? -1 : 1} />
      {[520, 548, 890, 1108, 1420].map((x, i) => <Bird key={i} x={x} y={wireY(x, 0) - (Math.sin(f / 13 + i * 3) > 0.95 ? 3 : 0)} s={0.9} flip={i % 2 ? -1 : 1} />)}
      {/* haze lying over the road */}
      <rect x={-40} y={820} width={2000} height={130} fill="#D9D8D4" opacity={0.2 + 0.12 * pr(f, 60, 220)} />
      <g opacity={0.93}>{els.slice(0, nearStart)}</g>
      {els.slice(nearStart)}
      {puffs}
      {/* heat shimmer over the stopped roofs */}
      {Array.from({ length: 9 }, (_, i) => {
        const x = 120 + i * 200 + R("hsx" + i) * 60, u = (f / 60 + R("hsp" + i)) % 1, y = 930 - u * 40;
        return <path key={i} d={`M${x},${n1(y)} q8,-7 16,0 t16,0 t16,0`} {...ink(1.1, 0.25 * Math.sin(u * Math.PI) * pr(f, 150, 190))} />;
      })}
    </>
  );
};
export const CardStopped: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg="rgb(212,211,208)">
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="st" f={f}><StoppedArt f={f} /></Art>
        <Title n="4" name="Stopped" top={300} a={fade(f, 14, 34)} b={fade(f, 30, 58)} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ============================================================ 5. The Pause
const PauseArt: React.FC<{ f: number }> = ({ f }) => {
  const bar = pr(f, 20, 80);
  const shut = (g: number) => 0.1 + 0.9 * pr(f, 22 + ((g * 37) % 23) * 4.2, 46 + ((g * 37) % 23) * 4.2);
  const amber = (Math.floor(f / 14) % 2 === 0 ? 1 : 0) * pr(f, 6, 20);
  const pu = pr(f, 44, 236, (t) => t), gust = pu + 0.035 * Math.sin(pu * 21);
  const px = lerp(60, 1880, gust), py = 1046 - Math.abs(Math.sin(pu * 13)) * (34 - 16 * pu), prot = pu * 1500;
  return (
    <>
      {/* the pause sign from the first version of this card */}
      {[0, 1].map((i) => <rect key={i} x={900 + i * 76} y={250 + (1 - bar) * 150} width={44} height={150 * bar} fill="none" stroke={INK} strokeWidth={2.5} opacity={0.8} />)}
      {/* clear air: far hills show, slow clouds */}
      <path d="M-40,800 Q120,742 300,770 Q420,716 600,764 Q760,790 900,772 Q1100,730 1300,776 Q1500,742 1700,770 Q1820,754 1960,790 L1960,900 L-40,900Z" fill="#B9C7C9" stroke={INK} strokeWidth={1} strokeOpacity={0.4} opacity={0.6 * pr(f, 0, 40)} />
      {[[250, 742, 70], [1430, 724, 86], [840, 716, 54]].map(([x, y, r], i) => <path key={i} d={blob(((x + f * (0.16 + i * 0.05)) % 2100) - 80, y, r, r * 0.3, 9, "cl" + i, 0.3)} {...inkf("#F6F1E6", 1.2)} opacity={0.75 * pr(f, 10, 50)} />)}
      <Street f={f} pal={WARMP} shut={shut} sig={[0, amber, 0]} skyline={0} inAt={0} lamps={0.06} />
      {/* things left parked at the kerb */}
      <g opacity={pr(f, 8, 36)}>
        <Veh k="auto" x={520} y={934} s={0.78} dir={-1} col="#5E7F5B" lw={2.2} />
        <Veh k="scooter" x={278} y={932} s={0.78} dir={1} col="#8FA3B0" rider={false} lw={2.2} />
        <Veh k="car" x={1322} y={936} s={0.8} dir={-1} col="#B9B6AD" lw={2.2} />
        <path d="M1322,936 m4,-12 l0,-16 q2,-6 12,-6 l16,-2 q12,-16 30,-16 l22,0 q12,0 22,14 l12,3 q6,2 6,10 l0,13Z" fill="url(#v2c-hatch)" opacity={0.5} />
        <path d="M700,930 a13,13 0 1 0 0.1,0 M744,930 a13,13 0 1 0 0.1,0 M700,943 l14,-26 l22,0 l8,26 M714,917 l-4,-8 h-8 M736,917 l-3,-12 h9 M714,917 l12,26 l18,-22" {...ink(1.6)} />
      </g>
      {/* birds take the wires and the road */}
      {Array.from({ length: 13 }, (_, i) => {
        const x = 150 + i * 128 + R("bw" + i) * 60, lvl = i % 3 === 2 ? 1 : 0, land = 30 + i * 13, u = pr(f, land - 44, land, eo);
        if (x > 1250 && x < 1340) return null;
        if (u < 1) {
          const w = Math.sin(f * 0.8 + i), fx = x + (i % 2 ? 1 : -1) * 420 * (1 - u), fy = wireY(x, lvl) - 8 - 150 * (1 - u) * (1 - u) - 60 * Math.sin(u * Math.PI);
          return u > 0 ? <path key={i} d={`M${n1(fx - 12)},${n1(fy - 8 * w)} Q${n1(fx - 5)},${n1(fy - 5 * w)} ${n1(fx)},${n1(fy)} Q${n1(fx + 5)},${n1(fy - 5 * w)} ${n1(fx + 12)},${n1(fy - 8 * w)}`} {...ink(2)} /> : null;
        }
        return <Bird key={i} x={x} y={wireY(x, lvl) - (Math.sin(f / 11 + i * 2.3) > 0.94 ? 3 : 0)} s={0.92} flip={Math.sin(f / 37 + i * 1.9) > 0 ? 1 : -1} col={i % 4 === 0 ? "#8E959B" : "#45423D"} />;
      })}
      {Array.from({ length: 7 }, (_, i) => {
        const land = 96 + i * 12, u = pr(f, land - 30, land, eo), x0 = 980 + i * 52 + R("pg" + i) * 30, y0 = 1000 + R("pgy" + i) * 56;
        if (u <= 0) return null;
        const hop = Math.floor((f + i * 9) / 34), x = x0 + ((hop * 7919 + i * 13) % 5) * 5 - 10, pk = Math.max(0, Math.sin(f / 4.5 + i * 2)) * (Math.sin(f / 23 + i) > 0 ? 1 : 0);
        return <Bird key={i} x={lerp(x + 260, x, u)} y={lerp(y0 - 240, y0, u * u)} s={1.05} flip={i % 2 ? -1 : 1} col="#8E959B" peck={u >= 1 ? pk : 0} />;
      })}
      {/* a dog asleep in the middle of the road */}
      <g transform="translate(676,1052)" opacity={pr(f, 14, 40)}>
        <ellipse cx={4} cy={2} rx={48} ry={5} fill={INK} opacity={0.14} />
        <path d={`M-40,0 Q-46,-18 -22,-${n1(22 + Math.sin(f / 16) * 1.4)} Q4,-${n1(28 + Math.sin(f / 16) * 1.6)} 24,-18 Q40,-16 46,-6 Q44,2 30,1Z`} {...inkf("#C9A77B", 1.8)} />
        <path d="M24,-18 q8,-6 16,-2 l6,8" {...ink(1.6)} />
        <path d={`M28,-17 q-2,-${n1(9 + (Math.sin(f / 7) > 0.9 ? 4 : 0))} 6,-9`} {...inkf("#A9855C", 1.5)} />
        <path d={`M-40,-2 q-14,-2 -${n1(18 + Math.sin(f / 9) * 3)},-${n1(10 + Math.sin(f / 9) * 4)}`} {...ink(3)} />
        <path d="M-6,0 q6,-8 16,-2 M36,-9 l2,0" {...ink(1.3)} />
      </g>
      {/* a sheet of newspaper and a few leaves blow along the empty road */}
      <g transform={`translate(${n1(px)},${n1(py)}) rotate(${n1(prot)}) scale(1,${n1(0.35 + 0.65 * Math.abs(Math.cos(prot / 70)))})`} opacity={pr(f, 44, 56)}>
        <path d="M-17,-12 L15,-14 L18,11 L-15,13Z" {...inkf("#F4EEDF", 1.4)} />
        <path d="M-11,-7 h20 M-11,-2 h22 M-11,3 h14 M-11,8 h19" {...ink(0.9, 0.45)} />
      </g>
      {Array.from({ length: 6 }, (_, i) => {
        const u = ((f + i * 53) % 190) / 190, x = lerp(-40, 1980, (u + R("lf" + i)) % 1), y = 930 + R("lfy" + i) * 130 - Math.abs(Math.sin(u * 20 + i)) * 12;
        return <path key={i} d="M-6,0 Q0,-6 7,0 Q0,5 -6,0Z" fill={i % 2 ? "#B98A4A" : "#8FA06B"} stroke={INK} strokeWidth={0.9} transform={`translate(${n1(x)},${n1(y)}) rotate(${n1(u * 1400 + i * 60)})`} />;
      })}
    </>
  );
};
export const CardPause: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg={C.paper} grain={0.08}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="ps" f={f}><PauseArt f={f} /></Art>
        <Title n="5" name="The Pause" top={470} a={fade(f, 60, 84)} b={fade(f, 78, 108)} rise={false} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ============================================================ 6. Who Runs the City
const OB = 812; // foot of the six offices
const OX = (i: number) => 250 + i * 284;
const FLAGS = ["#B4502F", "#3F6E8C", "#6F8455", "#C9A24A", "#7A6A8A", "#3E3B37"];
const OWALL = ["#E7E2D6", "#EFE6D2", "#E1E7E9", "#E5E2DB", "#EDE4D4", "#E1E6DD"];
const FLAGAT: P2[] = [[58, -104], [0, -112], [62, -74], [-62, -84], [0, -101], [66, -78]];
const LEDX = [638, 765, 892, 1028, 1155, 1282]; // tops of the six ledger columns
const cb = (a: P2, b: P2, c: P2, d: P2, t: number): P2 => {
  const u = 1 - t;
  return [u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]];
};
const Office: React.FC<{ i: number; f: number }> = ({ i, f }) => {
  const W = inkf(OWALL[i], 1.9), L = ink(1.1, 0.75), G = inkf(GLASS, 1);
  const win = (x: number, y: number, w = 13, h = 17, k = 0) => <rect key={`${x}_${y}`} x={x} y={y} width={w} height={h} fill={R(`ow${i}${x}${y}`) < 0.22 && f > 110 + k * 9 ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={1} />;
  if (i === 0) return (
    <>
      <rect x={-84} y={-104} width={168} height={104} {...W} />
      <rect x={-30} y={-118} width={60} height={14} {...W} />
      {[0, 1, 2].map((r) => [0, 1, 2, 3, 4, 5, 6].map((c) => (c === 3 && r === 2 ? null : win(-76 + c * 22.4, -96 + r * 29, 14, 19, r + c))))}
      {[0, 1, 2, 3, 4, 5, 6, 7].map((c) => <line key={c} x1={-84 + c * 24} y1={-104} x2={-84 + c * 24} y2={-12} {...L} />)}
      <path d="M-22,0 v-30 h44 v30 M-30,-30 h60 M0,0 v-30" {...ink(1.6)} />
      <circle cx={0} cy={-46} r={10} {...inkf("#FBF8F0", 1.2)} />
      <path d="M-5,-42 L5,-42 L-5,-52Z" {...ink(1.2)} />
      <rect x={46} y={-104} width={38} height={104} fill="url(#v2c-hatch2)" opacity={0.5} />
    </>
  );
  if (i === 1) return (
    <>
      <rect x={-98} y={-66} width={196} height={66} {...W} />
      <path d="M-102,-66 h204 M-98,-58 h196" {...ink(1.6)} />
      {[-86, -66, -46, 46, 66, 86].map((x, k) => <path key={x} d={`M${x - 6},-12 v-30 a6,6 0 0 1 12,0 v30Z`} fill={R("cw" + k) < 0.3 && f > 130 ? "#F2C76A" : GLASS} stroke={INK} strokeWidth={1} />)}
      <rect x={-38} y={-84} width={76} height={84} {...W} />
      <path d="M-44,-84 L0,-114 L44,-84Z" {...W} />
      {[-28, -10, 10, 28].map((x) => <path key={x} d={`M${x - 3.5},-6 v-72 h7 v72Z`} {...inkf("#FBF8F0", 1.1)} />)}
      <path d="M-40,-6 h80 M-44,-3 h88 M-48,0 h96 M-38,-78 h76 M-10,-6 v-36 a10,10 0 0 1 20,0 v36" {...ink(1.3)} />
      <circle cx={0} cy={-95} r={8.5} {...inkf("#FBF8F0", 1.2)} />
      <path d={`M0,-95 L${n1(Math.sin(f / 60) * 5)},${n1(-95 - Math.cos(f / 60) * 5)} M0,-95 L${n1(Math.sin(f / 5) * 7)},${n1(-95 - Math.cos(f / 5) * 7)}`} {...ink(1.2)} />
    </>
  );
  if (i === 2) {
    const u = (f % 46) / 46;
    return (
      <>
        <path d="M-94,0 L-88,-84 M-50,0 L-56,-84 M-93,-20 L-51,-48 M-51,-20 L-93,-48 M-91,-48 L-53,-78 M-53,-48 L-91,-78 M-92,-48 h40" {...ink(1.5)} />
        <path d="M-102,-84 v-30 q30,-16 60,0 v30Z" {...inkf("#DDE4E6", 1.9)} />
        <path d="M-102,-104 h60 M-102,-92 h60" {...L} />
        <path d="M-72,-106 q-7,9 0,13 q7,-4 0,-13Z" fill="#6D9EBF" stroke={INK} strokeWidth={1} />
        <path d="M-60,-84 v52 h24" {...ink(3.4)} />
        <rect x={-36} y={-74} width={124} height={74} {...W} />
        <path d="M-40,-74 h132 M-36,-66 h124" {...ink(1.5)} />
        {[0, 1].map((r) => [0, 1, 2, 3, 4].map((c) => (r === 1 && c === 2 ? null : win(-26 + c * 23, -58 + r * 28, 13, 17, c))))}
        <path d="M14,0 v-26 h18 v26" {...ink(1.5)} />
        <path d="M-70,-32 v8 h8" {...ink(2.4)} />
        <path d={`M-62,${n1(-22 + u * 20)} q-3,4 0,6 q3,-2 0,-6Z`} fill="#6D9EBF" stroke={INK} strokeWidth={0.8} opacity={u < 0.85 ? 1 : 0} />
        <rect x={54} y={-74} width={34} height={74} fill="url(#v2c-hatch2)" opacity={0.5} />
      </>
    );
  }
  if (i === 3) {
    const tx = -34 + Math.sin(f / 38) * 46;
    return (
      <>
        <rect x={-97} y={-106} width={11} height={106} {...inkf("#D9D6CE", 1.6)} />
        <rect x={86} y={-106} width={11} height={106} {...inkf("#D9D6CE", 1.6)} />
        <rect x={-72} y={-84} width={144} height={84} {...W} />
        {[0, 1, 2].map((r) => <rect key={r} x={-64} y={-76 + r * 24} width={128} height={14} {...G} />)}
        {[0, 1, 2].map((r) => [1, 2, 3, 4, 5].map((c) => <line key={`${r}-${c}`} x1={-64 + c * 21.3} y1={-76 + r * 24} x2={-64 + c * 21.3} y2={-62 + r * 24} {...L} />))}
        <path d="M-12,0 v-10 h24 v10" {...ink(1.5)} />
        <g transform={`translate(${n1(tx)},-114)`}>
          {[0, 46].map((x) => <g key={x}><rect x={x} y={-17} width={43} height={17} rx={4} {...inkf("#7A6A8A", 1.4)} /><rect x={x + 4} y={-13} width={35} height={6} fill={GLASS} stroke={INK} strokeWidth={0.8} /></g>)}
        </g>
        <path d="M-116,-114 h232 v9 h-232Z" {...inkf("#D9D6CE", 1.7)} />
        <path d="M-116,-118 h232" {...ink(1.2)} />
      </>
    );
  }
  if (i === 4) return (
    <>
      <path d="M-100,0 L-100,-66 Q0,-104 100,-66 L100,0Z" {...W} />
      <path d="M-100,-66 Q0,-104 100,-66 M-90,-70 Q0,-106 90,-70" {...ink(1.4)} />
      {[-88, -28, 32].map((x, k) => (
        <g key={x}>
          <rect x={x} y={-52} width={56} height={52} {...inkf("#57534D", 1.4)} />
          {k !== 1 && (
            <g transform={`translate(${x + 8},${n1(k === 0 ? Math.sin(f / 3) * 0.5 : 0)})`}>
              <rect x={0} y={-44} width={40} height={42} rx={4} {...inkf(k === 0 ? "#8FA3B0" : "#B5604A", 1.4)} />
              <rect x={4} y={-40} width={32} height={15} {...G} />
              <circle cx={7} cy={-9} r={3} fill="#F6E7AE" stroke={INK} strokeWidth={0.8} /><circle cx={33} cy={-9} r={3} fill="#F6E7AE" stroke={INK} strokeWidth={0.8} />
              <path d="M12,-9 h16 M6,-21 h28" {...L} />
            </g>
          )}
        </g>
      ))}
      <circle cx={0} cy={-70} r={9} {...inkf("#FBF8F0", 1.2)} />
      <circle cx={0} cy={-70} r={4} {...ink(1.2)} />
    </>
  );
  return (
    <>
      <path d="M-102,0 L-86,-124 L-74,-124 L-58,0 M-99,-24 L-62,-48 M-61,-24 L-98,-48 M-95,-48 L-66,-76 M-65,-48 L-94,-76 M-91,-76 L-70,-100 M-69,-76 L-90,-100 M-96,-48 h34 M-92,-76 h26" {...ink(1.4)} />
      <path d="M-110,-114 h60 M-104,-94 h48 M-110,-114 v6 M-50,-114 v6 M-104,-94 v6 M-56,-94 v6" {...ink(1.6)} />
      <path d={`M-50,-108 Q-10,${n1(-82 + Math.sin(f / 21) * 2)} 30,-78 M-56,-88 Q-16,${n1(-66 + Math.sin(f / 19 + 1) * 2)} 30,-70`} {...ink(1.1)} />
      <rect x={-30} y={-78} width={126} height={78} {...W} />
      <path d="M-34,-78 h134 M-30,-70 h126" {...ink(1.5)} />
      {[0, 1].map((r) => [0, 1, 2, 3, 4].map((c) => (r === 1 && c === 0 ? null : win(-20 + c * 23, -60 + r * 28, 13, 17, c + r))))}
      <path d="M-20,0 v-26 h17 v26" {...ink(1.5)} />
      <path d="M72,-52 l-9,15 h8 l-5,14 l14,-19 h-8 l5,-10Z" fill="#E2A93B" stroke={INK} strokeWidth={1.1} opacity={0.75 + 0.25 * Math.sin(f / 4)} />
      <rect x={62} y={-78} width={34} height={78} fill="url(#v2c-hatch2)" opacity={0.45} />
    </>
  );
};
const LedgerArt: React.FC<{ f: number }> = ({ f }) => {
  // ledger page geometry (two pages in slight perspective)
  const TOP = 884, BOT = 1056, ROWS = 9, rh = (BOT - TOP) / ROWS;
  const edge = (page: number, y: number): [number, number] => {
    const t = (y - TOP) / (BOT - TOP);
    return page === 0 ? [lerp(574, 520, t), 956] : [964, lerp(1346, 1400, t)];
  };
  const cell = (c: number, r: number) => {
    const y = TOP + (r + 0.66) * rh, [l, rr] = edge(c < 3 ? 0 : 1, y), w = (rr - l) / 3;
    return { x: l + (c % 3) * w + 12, y, w: w - 24 };
  };
  const book = pr(f, 34, 70, eo);
  const widx = (f - 86) / 3.05; // which entry the pen is on
  const cur = Math.max(0, Math.min(47.99, widx)), ci = Math.floor(cur), cf = cur - ci, cc = cell(ci % 6, 1 + Math.floor(ci / 6));
  const penx = cc.x + cc.w * cf, peny = cc.y - Math.abs(Math.sin(cf * Math.PI * 4)) * 2;
  // the stamp: three hits on the forms, dipping in the ink pad in between
  const HITS = [100, 150, 200], SP: P2[] = [[1542, 962], [1606, 1004], [1530, 1030]], PAD: P2 = [1770, 1002];
  let sx = PAD[0], sy = PAD[1] - 40, press = 0;
  HITS.forEach((h, k) => {
    const go = pr(f, h - 22, h - 4), dn = pr(f, h - 4, h, Easing.in(Easing.quad)), up = pr(f, h + 3, h + 12), back = pr(f, h + 12, h + 34);
    if (f >= h - 22 && f < h + 34) {
      sx = lerp(lerp(PAD[0], SP[k][0], go), PAD[0], back);
      sy = lerp(lerp(PAD[1] - 40, SP[k][1] - 95, go), PAD[1] - 40, back) + (dn - up) * 46 + (back > 0 && back < 1 ? -Math.sin(back * Math.PI) * 30 : 0) + (back > 0.8 ? (back - 0.8) * 5 * 34 : 0);
      press = dn * (1 - up);
    }
  });
  const coinH = [3, 5, 8, 6, 10, 12];
  return (
    <>
      {/* ground line of the six offices, small trees between them */}
      <path d="M96,812 L1824,812" {...ink(1.8)} {...draw(pr(f, 8, 50))} />
      {[392, 676, 960, 1244, 1528].map((x, i) => <Tree key={i} x={x} y={OB} h={44 + (i % 2) * 10} w={36} col="#B7C4A2" seed={"ot" + i} p={pr(f, 40 + i * 8, 70 + i * 8, eo)} sw={Math.sin(f / 20 + i) * 2} lw={1.4} />)}
      {/* red tape from each office door down to its own column in the ledger */}
      {LEDX.map((lx, i) => {
        const a: P2 = [OX(i), OB + 2], b: P2 = [OX(i), OB + 44], c: P2 = [lx, OB + 22], d: P2 = [lx, TOP - 2], p = pr(f, 62 + i * 7, 104 + i * 7);
        return (
          <g key={i}>
            <path d={`M${a[0]},${a[1]} C${b[0]},${b[1]} ${c[0]},${c[1]} ${d[0]},${d[1]}`} fill="none" stroke={C.rust} strokeWidth={2.6} strokeLinecap="round" opacity={0.85} {...draw(p)} />
            {[0, 1, 2].map((k) => {
              const t = (f / 76 + k / 3 + i * 0.19) % 1, pt = cb(a, b, c, d, t), p2 = cb(a, b, c, d, Math.min(1, t + 0.02));
              return p >= 1 ? <rect key={k} x={-8} y={-5.5} width={16} height={11} fill="#FBF8F0" stroke={INK} strokeWidth={1.1} transform={`translate(${n1(pt[0])},${n1(pt[1])}) rotate(${n1((Math.atan2(p2[1] - pt[1], p2[0] - pt[0]) * 180) / Math.PI)})`} opacity={Math.min(1, t * 10, (1 - t) * 10)} /> : null;
            })}
          </g>
        );
      })}
      {/* six offices, six flags */}
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const p = pr(f, 6 + i * 8, 36 + i * 8, eo), fl = FLAGAT[i], a = Math.sin(f / 5.5 + i * 1.3) * 4.5, a2 = Math.cos(f / 5.5 + i * 1.3) * 3;
        return (
          <g key={i} transform={`translate(${OX(i)},${n1(OB + (1 - p) * 14)})`} opacity={p}>
            <ellipse cx={0} cy={3} rx={112} ry={5} fill="url(#v2c-hatch)" opacity={0.6} />
            <Office i={i} f={f} />
            <path d={`M${fl[0]},${fl[1]} v-40`} {...ink(1.8)} />
            <circle cx={fl[0]} cy={fl[1] - 41} r={2.2} fill={INK} />
            <path d={`M${fl[0]},${fl[1] - 38} q8,${n1(a)} 16,${n1(a2 * 0.4)} t16,${n1(-a2 * 0.4)} l0,17 q-8,${n1(-a)} -16,${n1(a2 * 0.4)} t-16,${n1(-a2 * 0.4)}Z`} {...inkf(FLAGS[i], 1.3)} />
          </g>
        );
      })}
      {/* the open ledger */}
      <g opacity={book} transform={`translate(0,${n1((1 - book) * 26)})`}>
        <ellipse cx={960} cy={1066} rx={500} ry={12} fill={INK} opacity={0.12} />
        <path d="M498,1066 L560,874 L1360,874 L1422,1066Z" {...inkf("#6E4E3E", 2.2)} />
        <path d="M512,1062 L568,880 L956,880 L956,1060Z M964,880 L1352,880 L1408,1062 L964,1060Z" fill="#EDE6D6" stroke={INK} strokeWidth={1} />
        <path d="M520,1056 L574,884 L956,884 L956,1056Z M964,884 L1346,884 L1400,1056 L964,1056Z" {...inkf("#FBF8F0", 1.6)} />
        <path d="M574,884 L956,884 L956,903 L568,903Z M964,884 L1346,884 L1352,903 L964,903Z" fill="#E4EBEC" opacity={0.9} />
        {Array.from({ length: ROWS - 1 }, (_, r) => {
          const y = TOP + (r + 1) * rh, [l0, r0] = edge(0, y), [l1, r1] = edge(1, y);
          return <path key={r} d={`M${n1(l0)},${n1(y)} L${r0},${n1(y)} M${l1},${n1(y)} L${n1(r1)},${n1(y)}`} stroke="#3F6E8C" strokeWidth={1} opacity={0.4} />;
        })}
        {[1, 2].map((k) => <path key={k} d={`M${n1(574 + (382 * k) / 3)},884 L${n1(520 + (436 * k) / 3)},1056 M${n1(964 + (382 * k) / 3)},884 L${n1(964 + (436 * k) / 3)},1056`} stroke={C.rust} strokeWidth={1.2} opacity={0.5} />)}
        <path d="M948,884 Q960,892 972,884 L972,1056 Q960,1064 948,1056Z" fill="url(#v2c-hatch2)" opacity={0.8} />
        <path d="M960,880 L960,1060" {...ink(1.6)} />
        <path d="M930,884 L924,1080 l8,-8 l8,8 L942,884" {...inkf(C.rust, 1.2)} opacity={0.9} />
        {/* column heads: one small flag colour each */}
        {LEDX.map((lx, i) => <rect key={i} x={lx - 16} y={889} width={32} height={9} fill={FLAGS[i]} stroke={INK} strokeWidth={0.9} opacity={pr(f, 100 + i * 7, 110 + i * 7)} />)}
        {/* entries written row by row */}
        {Array.from({ length: 48 }, (_, k) => {
          const p = Math.max(0, Math.min(1, widx - k));
          if (p <= 0) return null;
          const cl = cell(k % 6, 1 + Math.floor(k / 6)), n = 3 + Math.floor(R("en" + k) * 3), seg = (cl.w * (0.55 + R("ew" + k) * 0.4)) / (n * 2);
          let d = `M${n1(cl.x)},${n1(cl.y)} q${n1(seg / 2)},-6 ${n1(seg)},0`;
          for (let q = 1; q < n * 2; q++) d += ` t${n1(seg)},0`;
          return <path key={k} d={d} fill="none" stroke={k % 7 === 5 ? C.rust : INK} strokeWidth={1.5} strokeLinecap="round" opacity={0.85} {...draw(p)} />;
        })}
        {/* the pen */}
        <g transform={`translate(${n1(penx)},${n1(peny)}) rotate(${n1(-52 + Math.sin(cf * Math.PI * 6) * 4)})`} opacity={pr(f, 80, 90)}>
          <path d="M0,0 L12,-5 L12,5Z" {...inkf("#C9A24A", 1)} />
          <path d="M12,-5 L84,-7 Q92,0 84,7 L12,5Z" {...inkf("#3E3B37", 1.4)} />
          <path d="M30,-5.5 v11 M36,-5.6 v11.2" stroke="#C9A24A" strokeWidth={1.6} />
        </g>
      </g>
      {/* coins counted into stacks on the left */}
      <g opacity={pr(f, 40, 60)}>
        <ellipse cx={296} cy={1052} rx={200} ry={10} fill="url(#v2c-hatch)" opacity={0.6} />
        {coinH.map((h, j) => Array.from({ length: h }, (_, k) => {
          const order = coinH.reduce((a, hh, jj) => a + Math.min(hh, k) + (jj < j && hh > k ? 1 : 0), 0), t0 = 58 + order * 3.9, p = pr(f, t0, t0 + 9, Easing.out(Easing.bounce));
          if (p <= 0) return null;
          const x = 150 + j * 58, y = 1046 - k * 7.4 - (1 - p) * 60, silver = (j + k) % 4 === 3;
          return (
            <g key={`${j}-${k}`} opacity={Math.min(1, p * 3)}>
              <path d={`M${x - 24},${n1(y - 7)} v7 a24,7 0 0 0 48,0 v-7`} {...inkf(silver ? "#B9BDBB" : "#C99F3F", 1.2)} />
              <ellipse cx={x} cy={n1(y - 7)} rx={24} ry={7} {...inkf(silver ? "#D5D8D5" : "#E0BC62", 1.2)} />
              {k === h - 1 && <ellipse cx={x} cy={n1(y - 7)} rx={15} ry={4} {...ink(0.9, 0.6)} />}
            </g>
          );
        }))}
        {/* a banded bundle of notes */}
        <g transform="translate(86,1040) rotate(-6)" opacity={pr(f, 50, 70)}>
          <rect x={-30} y={-22} width={62} height={34} {...inkf("#C7D3B8", 1.4)} />
          <rect x={-33} y={-26} width={62} height={34} {...inkf("#D3DDC4", 1.4)} />
          <rect x={-10} y={-26} width={14} height={34} {...inkf("#FBF8F0", 1.1)} />
          <circle cx={16} cy={-9} r={7} {...ink(1, 0.6)} />
        </g>
      </g>
      {/* forms waiting for the stamp, ink pad, the stamp itself */}
      <g opacity={pr(f, 48, 72)}>
        <ellipse cx={1600} cy={1058} rx={170} ry={9} fill="url(#v2c-hatch)" opacity={0.6} />
        {[[-7, "#EFE9DA"], [4, "#F5F0E3"], [-2, "#FBF8F0"]].map(([rot, col], k) => (
          <g key={k} transform={`rotate(${rot} 1570 1000)`}>
            <path d="M1474,1052 L1492,928 L1658,928 L1676,1052Z" {...inkf(col as string, 1.5)} />
            {k === 2 && [0, 1, 2, 3, 4, 5].map((q) => <path key={q} d={`M${1500 - q * 2.4},${946 + q * 17} h${86 + (q % 3) * 20}`} {...ink(1, 0.35)} />)}
          </g>
        ))}
        {HITS.map((h, k) => f >= h ? (
          <g key={k} transform={`translate(${SP[k][0]},${SP[k][1]}) rotate(${[-12, 8, -4][k]}) scale(1,0.62)`} opacity={0.82 - 0.2 * pr(f, h, h + 30)}>
            <circle r={24} fill="none" stroke={C.rust} strokeWidth={3.4} strokeDasharray="60 4 30 3" />
            <circle r={16.5} fill="none" stroke={C.rust} strokeWidth={1.6} />
            <path d="M-9,0 h18 M-6,-6 h12 M-6,6 h12" stroke={C.rust} strokeWidth={2.4} strokeLinecap="round" />
          </g>
        ) : null)}
        <path d="M1716,1014 L1724,996 L1816,996 L1824,1014 L1824,1022 L1716,1022Z" {...inkf("#57534D", 1.6)} />
        <path d="M1728,998 L1812,998 L1816,1010 L1724,1010Z" fill={C.rust} stroke={INK} strokeWidth={1} />
        <g transform={`translate(${n1(sx)},${n1(sy)})`}>
          <ellipse cx={0} cy={48} rx={24 + press * 4} ry={4} fill={INK} opacity={0.14 + 0.2 * press} />
          <path d={`M-22,${n1(46 - press * 2)} L-22,${n1(36)} Q-22,30 -14,30 L14,30 Q22,30 22,36 L22,${n1(46 - press * 2)}Z`} {...inkf("#8C5B3C", 1.6)} />
          <rect x={-23} y={n1(44 - press * 2)} width={46} height={5} {...inkf(C.rust, 1.1)} />
          <path d="M-7,30 L-6,8 Q-14,-4 -8,-14 Q0,-22 8,-14 Q14,-4 6,8 L7,30Z" {...inkf("#A9744E", 1.6)} />
          <path d="M-4,-10 q4,-4 8,0" {...ink(1, 0.5)} />
        </g>
      </g>
    </>
  );
};
export const CardLedger: React.FC = () => {
  const f = useCurrentFrame();
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg="#F6F4EE" grain={0.05} rules={fade(f, 0, 50)}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="lg" f={f} wob={3}><LedgerArt f={f} /></Art>
        <Title n="6" name="Who Runs the City" top={380} a={fade(f, 30, 54)} b={fade(f, 48, 78)} rise={false} size={124} />
      </AbsoluteFill>
    </Sheet>
  );
};

// ============================================================ 8. Epilogue: Summer 2027
const POTC = ["#D9793F", "#4F8A6B", "#3F6E8C", "#C8553A", "#D9B24A", "#B9BDBC", "#C9A24A", "#7A6A8A"];
const Pot: React.FC<{ x: number; y: number; s?: number; col: string; rot?: number; steel?: boolean }> = ({ x, y, s = 1, col, rot = 0, steel = false }) => (
  <g transform={`translate(${n1(x)},${n1(y)}) rotate(${rot}) scale(${s})`}>
    <ellipse cx={3} cy={1} rx={50} ry={5} fill={INK} opacity={0.2} />
    <path d="M-17,-96 L17,-96 L14,-83 Q44,-70 46,-40 Q46,-8 22,0 L-22,0 Q-46,-8 -46,-40 Q-44,-70 -14,-83Z" {...inkf(col, 2)} />
    <path d="M16,-80 Q40,-66 41,-40 Q41,-12 22,-3 L10,-3 Q30,-14 30,-40 Q30,-64 12,-80Z" fill="url(#v2c-hatch2)" opacity={0.8} />
    <path d="M-34,-52 Q-36,-66 -22,-74" fill="none" stroke="#FFF8E6" strokeWidth={4} strokeLinecap="round" opacity={0.65} />
    <ellipse cx={0} cy={-96} rx={19} ry={5} {...inkf(steel ? "#8F9391" : "#3E3B37", 1.6)} />
    <path d={steel ? "M-45,-46 Q0,-36 45,-46 M-42,-26 Q0,-16 42,-26" : "M-44,-50 Q0,-40 44,-50"} {...ink(1.1, 0.6)} />
  </g>
);
const MONTHS: [string, number, number][] = [["JANUARY 2027", 4, 31], ["FEBRUARY 2027", 0, 28], ["MARCH 2027", 0, 31]]; // name, weekday of the 1st (0 = Monday), days
const CalPage: React.FC<{ m: number; crossed?: number }> = ({ m, crossed = 0 }) => {
  const [name, first, days] = MONTHS[m];
  return (
    <>
      <rect x={-84} y={0} width={168} height={132} {...inkf("#FBF8F0", 1.6)} />
      <text x={0} y={22} textAnchor="middle" fontFamily={mono} fontSize={15.5} fontWeight={500} letterSpacing={1.6} fill={C.rust}>{name}</text>
      <path d="M-74,30 h148" {...ink(1, 0.5)} />
      {Array.from({ length: days }, (_, d) => {
        const k = d + first, cx = -66 + (k % 7) * 22, cy = 44 + Math.floor(k / 7) * 17;
        return (
          <g key={d}>
            <rect x={cx - 6} y={cy - 5} width={12} height={10} fill={k % 7 === 6 ? "#E7B9A8" : "#E6E0D0"} stroke={INK} strokeWidth={0.7} />
            {d < crossed && <path d={`M${cx - 6},${cy - 5} l12,10 M${cx + 6},${cy - 5} l-12,10`} stroke={ALARM} strokeWidth={1.8} strokeLinecap="round" />}
          </g>
        );
      })}
    </>
  );
};
const EpilogueArt: React.FC<{ f: number; heat: number }> = ({ f, heat }) => {
  const GY8 = 990, TAPX = 676;
  const land = pr(f, 4, 40);
  const flip = [pr(f, 50, 74), pr(f, 102, 126)];
  const crossed = Math.floor(Math.max(0, f - 134) / 7.4);
  // the first drop falls; the second only hangs
  const d1 = pr(f, 16, 62), fall = pr(f, 62, 76, Easing.in(Easing.quad)), d2 = pr(f, 92, 236, Easing.out(Easing.quad));
  const tremble = Math.sin(f / 2.3) * 0.5 * d2;
  const sunx = 1500, suny = 196;
  return (
    <>
      {/* the sun, high */}
      <g opacity={pr(f, 0, 30)}>
        {[0, 1, 2].map((k) => {
          const u = (f / 80 + k / 3) % 1;
          return <circle key={k} cx={sunx} cy={suny} r={86 + u * 70} fill="none" stroke="#E0933A" strokeWidth={1.6} strokeDasharray="5 12" opacity={(1 - u) * 0.5} />;
        })}
        <circle cx={sunx} cy={suny} r={62} fill="#F3B551" stroke={INK} strokeWidth={2.2} />
        <circle cx={sunx} cy={suny} r={44} fill="#F6C870" opacity={0.7} />
        {Array.from({ length: 16 }, (_, i) => {
          const a = (i / 16) * Math.PI * 2 + f / 150, r0 = 74, r1 = i % 2 ? 92 : 104 + Math.sin(f / 9 + i) * 4;
          return <line key={i} x1={n1(sunx + Math.cos(a) * r0)} y1={n1(suny + Math.sin(a) * r0)} x2={n1(sunx + Math.cos(a) * r1)} y2={n1(suny + Math.sin(a) * r1)} {...ink(2.2)} />;
        })}
      </g>
      {/* dry land to the right: far roofs and a water tower in the shimmer, a tanker raising dust */}
      <g opacity={land}>
        <rect x={-40} y={902} width={2000} height={230} fill={rgb([228, 212, 176], [226, 204, 160], heat)} />
        <path d="M1180,902 L1960,902" {...ink(1.4, 0.6)} />
        <g opacity={0.6} transform={`translate(0,${n1(Math.sin(f / 7) * 0.8)})`}>
          <path d="M1230,902 v-22 h44 v10 h30 v-20 h36 v32 M1560,902 v-18 h50 v-12 h34 v30 M1760,902 v-26 h40 v12 h46 v-8 h30 v22" {...inkf("#D9C9A6", 1.1)} />
          <path d="M1682,902 L1688,852 M1722,902 L1716,852 M1676,852 h52 v-20 q-26,-10 -52,0Z M1686,880 L1719,862 M1719,880 L1686,862" {...inkf("#D9C9A6", 1.2)} />
        </g>
        {(() => {
          const tx = lerp(1960, 1380, pr(f, 20, 240, (t) => t));
          return (
            <g>
              {[0, 1, 2, 3].map((k) => {
                const u = (f / 44 + k / 4) % 1;
                return <path key={k} d={blob(tx + 62 + u * 70, 896 - u * 20, 6 + u * 16, 4 + u * 9, 7, "td" + k)} fill="#D6C29A" stroke={INK} strokeWidth={0.7} opacity={(1 - u) * 0.6} />;
              })}
              <g transform={`translate(${n1(tx)},902)`}>
                <rect x={18} y={-22} width={40} height={16} rx={8} {...inkf("#8FA3B0", 1.2)} />
                <path d="M0,-4 v-12 l6,-6 h10 v18Z" {...inkf("#C8553A", 1.2)} />
                <circle cx={8} cy={-3} r={3.6} fill={TYRE} /><circle cx={44} cy={-3} r={3.6} fill={TYRE} /><circle cx={34} cy={-3} r={3.6} fill={TYRE} />
              </g>
            </g>
          );
        })()}
        {/* cracked earth */}
        {Array.from({ length: 46 }, (_, i) => {
          const x = R("ex8" + i) * 1960, y = 1000 + R("ey8" + i) * 80, a = R("ea8" + i) * 6.28;
          return <path key={i} d={`M${n1(x)},${n1(y)} l${n1(Math.cos(a) * 26)},${n1(Math.sin(a) * 8)} l${n1(Math.cos(a + 0.9) * 18)},${n1(Math.sin(a + 0.9) * 7)} M${n1(x)},${n1(y)} l${n1(Math.cos(a + 2.3) * 20)},${n1(Math.sin(a + 2.3) * 7)} l${n1(Math.cos(a + 3) * 12)},${n1(Math.sin(a + 3) * 5)}`} {...ink(1.1, 0.4)} />;
        })}
        <rect x={-40} y={1050} width={2000} height={80} fill="url(#v2c-hatch2)" opacity={0.35} />
      </g>
      {/* a bare tree */}
      <g transform="translate(1448,992)" opacity={pr(f, 20, 50)}>
        <ellipse cx={30} cy={2} rx={90} ry={6} fill="url(#v2c-hatch)" opacity={0.6} />
        <path d="M-12,0 Q-6,-70 -8,-130 L8,-130 Q8,-70 14,0Z" {...inkf("#9A8468", 2)} />
        <path d="M0,-126 Q-6,-180 -50,-226 M-22,-196 Q-52,-200 -80,-186 M-38,-214 Q-40,-244 -30,-262 M0,-126 Q20,-176 64,-210 M36,-186 Q70,-186 96,-170 M52,-200 Q56,-236 76,-256 M0,-130 Q4,-200 10,-286 M8,-240 Q-8,-262 -12,-290 M9,-250 Q28,-270 30,-300 M-60,-192 l-16,-22 M72,-180 l22,-16" {...ink(2.4)} />
        <Bird x={66} y={-212} s={1.1} flip={Math.sin(f / 43) > 0 ? -1 : 1} />
        {[0, 1, 2].map((k) => {
          const u = ((f + k * 70) % 200) / 200, x = -40 + k * 50 + Math.sin(u * 9 + k) * 22, y = -230 + u * 230;
          return <path key={k} d="M-6,0 Q0,-6 7,0 Q0,5 -6,0Z" fill="#B98A4A" stroke={INK} strokeWidth={0.9} transform={`translate(${n1(x)},${n1(y)}) rotate(${n1(u * 700 + k * 80)})`} opacity={Math.min(1, u * 8, (1 - u) * 6)} />;
        })}
      </g>
      {/* the compound wall: plaster, coping, cracks, a patch of bare brick */}
      <g opacity={land}>
        <rect x={-40} y={748} width={1210} height={244} {...inkf(rgb([232, 216, 184], [230, 210, 172], heat), 2.2)} />
        <rect x={-40} y={736} width={1222} height={14} {...inkf("#D3BF98", 2)} />
        <path d="M1150,992 L1150,724 L1196,724 L1196,992Z M1144,724 h58 v-12 h-58Z" {...inkf("#DCCAA4", 2.2)} />
        <rect x={1178} y={724} width={18} height={268} fill="url(#v2c-hatch2)" opacity={0.6} />
        <path d="M120,750 l14,40 l-8,34 l16,30 M470,992 l-10,-40 l14,-30 l-6,-36 M860,750 l-12,30 l10,22 M1100,992 l-8,-52 l12,-28" {...ink(1.2, 0.6)} />
        {[0, 1, 2, 3].map((r) => [0, 1, 2, 3].map((c) => (r === 0 && c === 3) || (r === 3 && c === 0) ? null : <rect key={`${r}-${c}`} x={964 + c * 30 + (r % 2) * 14} y={880 + r * 15} width={28} height={13} fill={(r + c) % 3 ? "#C98B6B" : "#B97A5C"} stroke={INK} strokeWidth={1} />))}
        <path d="M956,876 q30,-10 70,-2 q40,-6 70,10 l8,44 q-10,20 -40,16 q-50,10 -100,-4 q-16,-30 -8,-64" {...ink(1.2, 0.55)} />
        <rect x={-40} y={748} width={1190} height={20} fill="url(#v2c-hatch2)" opacity={0.5} />
        <path d="M664,880 q10,50 4,108 M690,884 q-6,46 2,104" fill="none" stroke="#C7B48C" strokeWidth={7} strokeLinecap="round" opacity={0.55} />
      </g>
      {/* wilted plant in a pot on the wall, a crow waiting */}
      <g transform="translate(884,736)" opacity={pr(f, 26, 50)}>
        <path d="M-15,0 L-19,-24 L19,-24 L15,0Z M-22,-24 h44 v-6 h-44Z" {...inkf("#B9775A", 1.6)} />
        <path d={`M0,-30 Q-4,-50 -${n1(20 + Math.sin(f / 15) * 2)},-44 M0,-30 Q6,-56 ${n1(24 + Math.sin(f / 17) * 2)},-40 M0,-30 Q0,-52 -4,-62 q-8,-2 -12,8`} fill="none" stroke="#8A8658" strokeWidth={2} strokeLinecap="round" />
      </g>
      <Bird x={548 + (Math.floor(f / 52) % 2) * 10} y={734 - (f % 52 < 5 ? Math.sin(((f % 52) / 5) * Math.PI) * 7 : 0)} s={1.5} flip={1} peck={Math.sin(f / 6) > 0.5 ? 0.12 : 0} />
      {/* things with nothing to do: a broom, a coiled hose on its hook, an upturned bucket */}
      <g opacity={pr(f, 16, 44)}>
        <path d="M468,800 L446,960" {...ink(4)} />
        <path d="M446,956 L428,992 L470,992 L452,958Z" {...inkf("#C9A86A", 1.6)} />
        <path d="M436,990 l6,-24 M446,990 l2,-26 M458,990 l-4,-26" {...ink(1, 0.6)} />
        <path d="M540,806 v10" {...ink(3)} />
        {[0, 1, 2].map((k) => <ellipse key={k} cx={540 + k * 3 - 3} cy={852 + k * 2} rx={30 - k * 5} ry={37 - k * 5} fill="none" stroke={INK} strokeWidth={8.4} />)}
        {[0, 1, 2].map((k) => <ellipse key={k} cx={540 + k * 3 - 3} cy={852 + k * 2} rx={30 - k * 5} ry={37 - k * 5} fill="none" stroke="#6F8455" strokeWidth={5.4} />)}
        <path d={`M512,866 q-10,30 ${n1(-4 + Math.sin(f / 18) * 3)},58`} fill="none" stroke={INK} strokeWidth={8.4} strokeLinecap="round" />
        <path d={`M512,866 q-10,30 ${n1(-4 + Math.sin(f / 18) * 3)},58`} fill="none" stroke="#6F8455" strokeWidth={5.4} strokeLinecap="round" />
        <ellipse cx={566} cy={994} rx={34} ry={4} fill={INK} opacity={0.18} />
        <path d="M538,994 L546,946 L586,946 L594,994Z" {...inkf("#3F6E8C", 1.8)} />
        <path d="M542,970 h48 M546,946 q20,8 40,0" {...ink(1.1, 0.6)} />
        <path d="M580,950 L588,990" stroke="#FFF8E6" strokeWidth={3} strokeLinecap="round" opacity={0.4} />
      </g>
      {/* the calendar on its nail: January and February are turned over, March 2027 stays */}
      <g transform={`translate(330,770) rotate(${n1(Math.sin(f / 26) * 0.9)})`} opacity={pr(f, 8, 30)}>
        <path d="M0,0 L-60,22 M0,0 L60,22" {...ink(1.3)} />
        <circle cx={0} cy={0} r={3.4} fill={INK} />
        <rect x={-88} y={22} width={176} height={56} {...inkf(C.rust, 1.8)} />
        <circle cx={44} cy={44} r={11} fill="#F3B551" stroke={INK} strokeWidth={1.1} />
        <path d="M-80,78 L-52,48 L-30,66 L-8,40 L28,78Z" fill="#E7D9BC" stroke={INK} strokeWidth={1.1} />
        <g transform="translate(0,78)">
          <CalPage m={2} crossed={crossed} />
          {[0, 1].map((m) => {
            const u = flip[m];
            if (u >= 1) return null;
            const sy = Math.cos(u * Math.PI);
            return (
              <g key={m} transform={`scale(1,${n1(Math.abs(sy) < 0.03 ? 0.03 : sy)}) skewX(${n1(Math.sin(u * Math.PI) * -6)})`} opacity={u > 0.5 ? 1 - (u - 0.5) * 1.4 : 1}>
                {sy > 0 ? <CalPage m={m} /> : <rect x={-84} y={0} width={168} height={132} {...inkf("#EFE8D8", 1.6)} />}
              </g>
            );
          }).reverse()}
        </g>
        {[-60, -30, 0, 30, 60].map((x) => <path key={x} d={`M${x},72 q-5,6 0,12`} {...ink(2)} />)}
      </g>
      {/* the pipe along the wall, its valve, and the tap */}
      <g opacity={pr(f, 12, 40)}>
        <path d={`M1152,792 L${TAPX + 56},792 L${TAPX + 56},824`} fill="none" stroke={INK} strokeWidth={13} strokeLinejoin="round" />
        <path d={`M1152,792 L${TAPX + 56},792 L${TAPX + 56},824`} fill="none" stroke="#A9AEAC" strokeWidth={9} strokeLinejoin="round" />
        {[1060, 900, 780].map((x) => <rect key={x} x={x - 5} y={782} width={10} height={20} {...inkf("#8F9391", 1.2)} />)}
        <path d="M984,792 v-17 M968,775 h32" {...ink(2.4)} />
        <ellipse cx={984} cy={773} rx={17} ry={5} {...inkf("#C8553A", 1.4)} />
        <path d="M1066,802 q4,30 -2,60 M786,802 q-4,22 2,40" fill="none" stroke="#B5805A" strokeWidth={3} strokeLinecap="round" opacity={0.4} />
        <g transform={`translate(${TAPX + 56},822) scale(1.6)`}>
          <path d="M-9,0 h18 v16 h-18Z" {...inkf("#C9A24A", 1.8)} />
          <path d="M-9,6 L-30,6 Q-42,6 -42,18 L-42,26 L-28,26 L-28,20 Q-28,16 -22,16 L-9,16Z" {...inkf("#C9A24A", 1.8)} />
          <path d="M0,0 v-12 M-13,-12 h26" {...ink(3)} />
          <path d="M-16,-12 q-4,-5 0,-6 M16,-12 q4,-5 0,-6" {...ink(2)} />
          <path d="M-5,3 v10" stroke="#F4E2A8" strokeWidth={2.4} strokeLinecap="round" opacity={0.8} />
        </g>
      </g>
      {/* the drops */}
      {fall < 1 && d1 > 0 && <path d={`M0,0 q-${n1(8 * d1)},${n1(14 * d1 + fall * 5)} 0,${n1(20 * d1 + fall * 5)} q${n1(8 * d1)},-${n1(6 * d1)} 0,-${n1(20 * d1 + fall * 5)}Z`} fill="#6D9EBF" stroke="#2F5F80" strokeWidth={1.6} transform={`translate(${TAPX},${n1(864 + fall * 30)})`} />}
      {f >= 76 && f < 96 && [0, 1].map((k) => <path key={k} d={`M${TAPX - 6 - (f - 76) * (1 + k)},${n1(898 - k * 3 - Math.sin(((f - 76) / 20) * Math.PI) * 12)} l-3,-5 M${TAPX + 6 + (f - 76) * (1 + k)},${n1(898 - k * 3 - Math.sin(((f - 76) / 20) * Math.PI) * 12)} l3,-5`} stroke="#3D7598" strokeWidth={1.8} strokeLinecap="round" opacity={1 - (f - 76) / 20} />)}
      {d2 > 0 && <path d={`M0,0 q-${n1(2 + 8.5 * d2)},${n1(5 + 15 * d2 + tremble)} 0,${n1(6 + 20 * d2 + tremble)} q${n1(2 + 8.5 * d2)},-${n1(1 + 5 * d2)} 0,-${n1(6 + 20 * d2 + tremble)}Z`} fill="#6D9EBF" stroke="#2F5F80" strokeWidth={1.6} transform={`translate(${n1(TAPX + tremble * 0.5)},864)`} />}
      {d2 > 0.3 && <circle cx={TAPX - 3} cy={n1(872 + 10 * d2)} r={2} fill="#F4FAFA" />}
      {/* the pot under the tap, and the line of pots behind it, longer by the second */}
      {Array.from({ length: 12 }, (_, k) => {
        const kk = 11 - k, t0 = kk === 0 ? 10 : 36 + kk * 15, p = pr(f, t0, t0 + 12, Easing.out(Easing.back(1.6)));
        if (p <= 0) return null;
        const x = TAPX + kk * 104 + (kk ? R("potx" + kk) * 16 : 0), s = kk === 0 ? 1 : 0.86 + R("pots" + kk) * 0.2, lying = false;
        return <Pot key={kk} x={x} y={(lying ? GY8 - 34 : GY8) + 6 + (kk % 2) * 8 - (1 - p) * 30} s={s * (0.7 + 0.3 * p)} col={POTC[kk % 8]} rot={lying ? 86 : Math.sin(f / 3 + kk) * (1 - Math.min(1, (f - t0) / 30)) * 5} steel={kk % 8 === 5} />;
      })}
      {/* heat coming off the wall and the ground */}
      {Array.from({ length: 14 }, (_, i) => {
        const x = 60 + i * 140 + R("hx8" + i) * 50, u = (f / 70 + R("hp8" + i)) % 1, base = i % 3 === 0 ? 900 : 734, y = base - u * 54;
        return <path key={i} d={`M${x},${n1(y)} q7,-8 0,-16 t0,-16 t0,-16`} {...ink(1.2, 0.3 * Math.sin(u * Math.PI) * land)} />;
      })}
    </>
  );
};
export const CardEpilogue: React.FC = () => {
  const f = useCurrentFrame();
  const heat = interpolate(f, [30, 220], [0, 1], clamp);
  const out = interpolate(f, [FR - 16, FR - 2], [1, 0], clamp);
  return (
    <Sheet bg={rgb([240, 230, 208], [241, 224, 192], heat)}>
      <AbsoluteFill style={{ opacity: out }}>
        <Art id="ep" f={f}><EpilogueArt f={f} heat={heat} /></Art>
        <Title n="8" name="Summer 2027" top={300} a={fade(f, 14, 34)} b={fade(f, 30, 58)} size={112} />
      </AbsoluteFill>
    </Sheet>
  );
};

export const RegCards: React.FC = () => (
  <>
    <Composition id="CH06-S01-ChapterCard-v2" component={CardLedger} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH08-S00-ChapterCard" component={CardEpilogue} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH04-S01-ChapterCard-v2" component={CardStopped} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH05-S01-ChapterCard-v2" component={CardPause} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH01-S01-ChapterCard-v2" component={CardGarden} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH02-S01-ChapterCard-v2" component={CardMagnet} durationInFrames={FR} fps={24} width={1920} height={1080} />
    <Composition id="CH03-S01-ChapterCard-v2" component={CardBuild} durationInFrames={FR} fps={24} width={1920} height={1080} />
  </>
);
