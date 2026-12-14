// Chapter 6 "Who Runs the City" graphics. A clean ledger look: off-white, ruled lines, ink and one rust accent.
//  CH06-S01-ChapterCard  ledger lines rule themselves across a white page
//  CH06-S02-RunTimeline  1949 corporation, 1976 BDA, 2007 BBMP (226 to 713 sq km), 2025 GBA (five corporations)
//  CH06-S03-ManyHands    one city, six agencies, each with its own job
//  CH06-S04-GrowthBill   four line items the growing city has to pay for
//  CH06-S05-Guarantees   the five guarantees, about Rs 51,000 crore a year, 12% of state spending
//  CH06-S06-Prices       dated price changes, 2024 to 2026
// Figures only, no reactions. No source lines on screen.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { C, mono, sans, serif } from "./theme";
import { Finish, clamp, useJson } from "./Ch1Maps";
import { fade } from "./Ch5";

const io = Easing.inOut(Easing.cubic);
const BG = "#F6F4EE";
const Ledger: React.FC<{ children?: React.ReactNode; rules?: number }> = ({ children, rules = 1 }) => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <AbsoluteFill style={{ opacity: 0.5 * rules, background: "repeating-linear-gradient(180deg, transparent 0 53px, rgba(63,110,140,0.16) 53px 54px)" }} />
    <div style={{ position: "absolute", left: 120, top: 0, bottom: 0, width: 1.5, background: "rgba(155,59,36,0.28)", opacity: rules }} />
    {children}
    <Finish grain={0.05} />
  </AbsoluteFill>
);
const Kicker: React.FC<{ text: string; o: number }> = ({ text, o }) => (
  <div style={{ position: "absolute", left: 170, top: 96, fontFamily: mono, fontSize: 24, letterSpacing: "0.26em", color: C.rust, opacity: o }}>{text}</div>
);
const inr = (n: number) => Math.round(n).toLocaleString("en-IN");

// ============================================================ 6.1 chapter card
export const CH6_CARD_FRAMES = 240;
export const ChapterCardLedger: React.FC = () => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [CH6_CARD_FRAMES - 16, CH6_CARD_FRAMES - 2], [1, 0], clamp);
  return (
    <Ledger rules={fade(frame, 0, 50)}>
      <AbsoluteFill style={{ opacity: out }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 380, textAlign: "center" }}>
          <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: C.rust, opacity: fade(frame, 30, 54), marginRight: "-0.34em" }}>CHAPTER 6</div>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 124, color: C.ink, marginTop: 22, opacity: fade(frame, 48, 78) }}>Who Runs the City</div>
        </div>
      </AbsoluteFill>
    </Ledger>
  );
};

// ============================================================ 6.2 how the city has been run
export const RUN_FRAMES = 840;
const RUN: [string, string, string, number][] = [
  ["1949", "City Corporation", "Two towns, the old city and the cantonment, become one city.", 60],
  ["1976", "Development Authority", "A second body, to plan and lay out new neighbourhoods.", 210],
  ["2007", "One big corporation", "Seven councils, a town and 110 villages are added.", 360],
  ["2025", "Five corporations", "The city is divided again, under one authority.", 560],
];
export const RunTimeline: React.FC = () => {
  const frame = useCurrentFrame();
  const X0 = 250, DX = 400, Y = 330;
  const line = interpolate(frame, [30, 600], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const K = 11; // px per sqrt(sq km)
  const grow = interpolate(frame, [400, 470], [0, 1], { ...clamp, easing: io });
  const side = K * Math.sqrt(226 + (713 - 226) * grow);
  const split = interpolate(frame, [610, 680], [0, 1], { ...clamp, easing: io });
  return (
    <Ledger>
      <Kicker text="HOW THE CITY HAS BEEN RUN" o={fade(frame, 6, 30)} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={X0} y1={Y} x2={X0 + DX * 3 * line} y2={Y} stroke={C.ink} strokeWidth={2.5} />
        {RUN.map(([yr, , , t], i) => <circle key={yr} cx={X0 + i * DX} cy={Y} r={11} fill={BG} stroke={i === 3 ? C.rust : C.ink} strokeWidth={3.5} opacity={fade(frame, t, t + 16)} />)}
        <g opacity={fade(frame, 380, 404)}>
          <rect x={X0 + 2 * DX - 20} y={900 - K * Math.sqrt(226)} width={K * Math.sqrt(226)} height={K * Math.sqrt(226)} fill="none" stroke={C.ink} strokeWidth={1.5} strokeDasharray="6 6" />
          <rect x={X0 + 2 * DX - 20} y={900 - side} width={side} height={side} fill="rgba(30,27,24,0.08)" stroke={C.ink} strokeWidth={2.5} />
        </g>
        <g opacity={fade(frame, 590, 614)}>
          <rect x={X0 + 3 * DX - 20} y={900 - K * Math.sqrt(721)} width={K * Math.sqrt(721)} height={K * Math.sqrt(721)} fill="rgba(155,59,36,0.08)" stroke={C.rust} strokeWidth={2.5} />
          {[1, 2, 3, 4].map((i) => <line key={i} x1={X0 + 3 * DX - 20 + (K * Math.sqrt(721) * i) / 5} y1={900} x2={X0 + 3 * DX - 20 + (K * Math.sqrt(721) * i) / 5} y2={900 - K * Math.sqrt(721) * split} stroke={C.rust} strokeWidth={2} />)}
        </g>
      </svg>
      {RUN.map(([yr, name, note, t], i) => (
        <div key={yr} style={{ position: "absolute", left: X0 + i * DX - 20, top: Y - 130, width: 350, opacity: fade(frame, t, t + 22) }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 76, lineHeight: 1, color: i === 3 ? C.rust : C.ink }}>{yr}</div>
          <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 30, color: C.ink, marginTop: 70 }}>{name}</div>
          <div style={{ fontFamily: sans, fontSize: 24, lineHeight: 1.35, color: C.mute, marginTop: 10 }}>{note}</div>
        </div>
      ))}
      <div style={{ position: "absolute", left: X0 + 2 * DX - 20, top: 916, fontFamily: mono, fontSize: 22, color: C.ink, opacity: fade(frame, 380, 404), fontVariantNumeric: "tabular-nums" }}>{Math.round(226 + (713 - 226) * grow)} sq km</div>
      <div style={{ position: "absolute", left: X0 + 3 * DX - 20, top: 916, fontFamily: mono, fontSize: 22, color: C.rust, opacity: fade(frame, 590, 614) }}>721 sq km · 5 parts</div>
      <div style={{ position: "absolute", left: 250, top: 760, width: 640, fontFamily: sans, fontSize: 34, lineHeight: 1.3, color: C.ink, opacity: fade(frame, 720, 746) }}>Each time the city outgrew its shape, <span style={{ color: C.rust }}>the shape was redrawn.</span></div>
    </Ledger>
  );
};

// ============================================================ 6.3 many hands
export const HANDS_FRAMES = 720;
const HANDS: [string, string, number, number][] = [
  ["DEVELOPMENT AUTHORITY", "plans the land", 300, 250], ["CITY CORPORATIONS", "roads, drains, waste", 300, 520], ["WATER BOARD", "water and sewage", 300, 790],
  ["METRO COMPANY", "metro lines", 1620, 250], ["BUS CORPORATION", "city buses", 1620, 520], ["POWER COMPANY", "electricity", 1620, 790],
];
export const ManyHands: React.FC = () => {
  const frame = useCurrentFrame();
  const map = useJson<{ outline: string }>("bengaluru/map.json");
  if (!map) return <AbsoluteFill style={{ backgroundColor: BG }} />;
  const S = 0.62, ox = 960 - 500 * S, oy = 540 - 500 * S;
  return (
    <Ledger>
      <Kicker text="ONE CITY, MANY HANDS" o={fade(frame, 6, 30)} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${ox},${oy}) scale(${S})`} opacity={fade(frame, 10, 50)}>
          <path d={map.outline} fill="rgba(30,27,24,0.07)" stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
        </g>
        {HANDS.map(([n, , x, y], i) => {
          const t = 90 + i * 60, k = interpolate(frame, [t, t + 40], [0, 1], { ...clamp, easing: io });
          const x1 = x < 960 ? x + 190 : x - 190, x2 = x < 960 ? 760 : 1160, y2 = 540 + (y - 540) * 0.45;
          return <line key={n} x1={x1} y1={y} x2={x1 + (x2 - x1) * k} y2={y + (y2 - y) * k} stroke={C.ink} strokeWidth={2} />;
        })}
      </svg>
      {HANDS.map(([n, job, x, y], i) => {
        const t = 90 + i * 60;
        return (
          <div key={n} style={{ position: "absolute", left: x - 190, top: y - 58, width: 380, height: 116, boxSizing: "border-box", border: `2px solid ${C.ink}`, background: "#FCFBF7", opacity: fade(frame, t - 10, t + 12), display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}>
            <div style={{ fontFamily: mono, fontSize: 21, letterSpacing: "0.16em", color: C.ink }}>{n}</div>
            <div style={{ fontFamily: sans, fontSize: 27, color: C.rust, marginTop: 8 }}>{job}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 960, textAlign: "center", fontFamily: sans, fontSize: 34, color: C.ink, opacity: fade(frame, 520, 546) }}>Six bodies. <span style={{ color: C.rust }}>Each with its own budget, its own map and its own plan.</span></div>
    </Ledger>
  );
};

// ============================================================ 6.4 the bill for growth
export const BILL_FRAMES = 720;
const BILL: [string, string, number][] = [
  ["Metro, Phase 3", "44.65 km of new line", 15611], ["Metro, Phases 2A and 2B", "58 km, to the airport", 14788],
  ["Drains and lakes", "flood works, with a World Bank loan", 5754], ["Kaveri water, Stage V", "775 million litres a day", 4336],
];
const Rows: React.FC<{ rows: [string, string, number, string?][]; frame: number; t0: number; step: number; max: number; totalLabel: string; totalText: string }> = ({ rows, frame, t0, step, max, totalLabel, totalText }) => {
  const tEnd = t0 + rows.length * step;
  return (
    <div style={{ position: "absolute", left: 170, top: 200, width: 1580 }}>
      {rows.map(([name, note, amt, say], i) => {
        const t = t0 + i * step, k = interpolate(frame, [t + 8, t + 60], [0, 1], { ...clamp, easing: io });
        return (
          <div key={name} style={{ display: "flex", alignItems: "center", height: 108, borderBottom: "1.5px solid rgba(30,27,24,0.25)", opacity: fade(frame, t, t + 18) }}>
            <div style={{ width: 520 }}>
              <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 34, color: C.ink }}>{name}</div>
              <div style={{ fontFamily: mono, fontSize: 19, color: C.mute, marginTop: 6 }}>{note}</div>
            </div>
            <div style={{ width: 660 }}><div style={{ width: (amt / max) * 640 * k, height: 34, background: C.ink }} /></div>
            <div style={{ flex: 1, textAlign: "right", fontFamily: serif, fontWeight: 700, fontSize: 50, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{say && <span style={{ fontFamily: sans, fontWeight: 400, fontSize: 26 }}>{say} </span>}<span style={{ fontFamily: serif, fontWeight: 500, fontSize: 30 }}>Rs </span>{inr(say ? amt : amt * k)}<span style={{ fontFamily: sans, fontWeight: 400, fontSize: 26 }}> crore</span></div>
          </div>
        );
      })}
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", marginTop: 34, opacity: fade(frame, tEnd + 20, tEnd + 46) }}>
        <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.22em", color: C.rust }}>{totalLabel}</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 84, color: C.rust }}>{totalText}</div>
      </div>
    </div>
  );
};
export const GrowthBill: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Ledger>
      <Kicker text="WHAT GROWTH NEEDS · FOUR ITEMS ON THE BILL" o={fade(frame, 6, 30)} />
      <Rows rows={BILL} frame={frame} t0={60} step={90} max={16000} totalLabel="THESE FOUR ALONE" totalText="about Rs 40,500 crore" />
      <div style={{ position: "absolute", left: 170, top: 900, fontFamily: mono, fontSize: 22, color: C.mute, opacity: fade(frame, 520, 546) }}>1 crore = 10 million · Rs 40,500 crore is about 405 billion rupees</div>
    </Ledger>
  );
};

// ============================================================ 6.5 the guarantees
export const GUAR_FRAMES = 780;
const GUAR: [string, string, number, string?][] = [
  ["Gruha Lakshmi", "Rs 2,000 a month to women who head a household", 28608], ["Gruha Jyothi", "free or cheaper electricity", 10578],
  ["Anna Bhagya", "food grains", 6200], ["Shakti", "free bus travel for women", 5300], ["Yuva Nidhi", "support for jobless graduates", 1000, "under"],
];
export const Guarantees: React.FC = () => {
  const frame = useCurrentFrame();
  const share = interpolate(frame, [600, 660], [0, 12], { ...clamp, easing: io });
  return (
    <Ledger>
      <Kicker text="THE STATE'S FIVE GUARANTEES · 2026–27" o={fade(frame, 6, 30)} />
      <div style={{ transform: "scale(0.86)", transformOrigin: "170px 200px", position: "absolute", inset: 0 }}>
        <Rows rows={GUAR} frame={frame} t0={50} step={76} max={29000} totalLabel="TOGETHER, EACH YEAR" totalText="about Rs 51,000 crore" />
      </div>
      <div style={{ position: "absolute", left: 170, top: 880, width: 1580, opacity: fade(frame, 580, 604) }}>
        <div style={{ position: "relative", height: 40, border: `2px solid ${C.ink}`, boxSizing: "border-box" }}>
          <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${share}%`, background: C.rust }} />
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, fontFamily: sans, fontSize: 28, color: C.ink }}>
          <span><span style={{ color: C.rust, fontWeight: 500 }}>About 12%</span> of everything the state spends</span>
          <span style={{ fontFamily: mono, fontSize: 21, color: C.mute }}>ALL STATE SPENDING, ONE YEAR</span>
        </div>
      </div>
    </Ledger>
  );
};

// ============================================================ 6.6 prices that changed
export const PRICES_FRAMES = 720;
const PRICES: [string, string, string][] = [
  ["JUN 2024", "Petrol and diesel", "about Rs 3 a litre more"], ["JAN 2025", "Bus fares", "up 15%"], ["FEB 2025", "Metro fares", "first rise"],
  ["APR 2025", "Milk", "Rs 4 a litre more"], ["APR 2025", "Water", "first rise in 11 years"], ["FEB 2026", "Metro fares", "second rise"],
  ["NOV 2026", "Milk", "Rs 46 to Rs 54 a litre"], ["NOV 2026", "City bus, lowest fare", "Rs 6 to Rs 10"],
];
export const Prices: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Ledger>
      <Kicker text="PRICES THAT CHANGED · 2024 TO 2026" o={fade(frame, 6, 30)} />
      <div style={{ position: "absolute", left: 170, top: 176, width: 1400 }}>
        {PRICES.map(([d, what, how], i) => {
          const t = 50 + i * 62;
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", height: 86, borderBottom: "1.5px solid rgba(30,27,24,0.22)", opacity: fade(frame, t, t + 16), transform: `translateY(${(1 - fade(frame, t, t + 16)) * 8}px)` }}>
              <div style={{ width: 240, fontFamily: mono, fontSize: 26, letterSpacing: "0.14em", color: C.rust }}>{d}</div>
              <div style={{ width: 520, fontFamily: sans, fontWeight: 500, fontSize: 36, color: C.ink }}>{what}</div>
              <div style={{ flex: 1, fontFamily: serif, fontWeight: 700, fontSize: 42, color: C.ink }}>{how}</div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 170, top: 910, fontFamily: sans, fontSize: 34, color: C.ink, opacity: fade(frame, 590, 616) }}>The bus fares had not moved for about ten years. <span style={{ color: C.rust }}>The costs had.</span></div>
    </Ledger>
  );
};
