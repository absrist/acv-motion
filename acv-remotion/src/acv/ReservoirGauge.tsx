// CH00 S06: KRS reservoir gauge (paper look, because it is a chart).
// Water falls from last year's level to this year's; last year's line stays as a dashed mark.
// Figures: 05 Dec 2025 46.78 tmcft, 05 Dec 2026 15.85 tmcft (plan doc). Full = 49.45 tmcft (gross capacity; check before lock).
import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { C, Paper, mono, sans, serif } from "./theme";

export const RESERVOIR_FRAMES = 336; // 14 s
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const FULL = 49.45;
const LAST = 46.78;
const NOW = 15.85;

export const ReservoirGauge: React.FC = () => {
  const frame = useCurrentFrame();
  const fadeIn = interpolate(frame, [0, 18], [0, 1], clamp);
  const draw = interpolate(frame, [4, 40], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const fall = interpolate(frame, [84, 236], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const level = LAST + (NOW - LAST) * fall;
  const rise = interpolate(frame, [22, 60], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }); // water fills in at the start
  const lastMark = interpolate(frame, [86, 104], [0, 1], clamp);
  const nowMark = interpolate(frame, [240, 256], [0, 1], clamp);
  const third = interpolate(frame, [262, 282], [0, 1], clamp);

  // tank geometry
  const X = 250;
  const Wd = 560;
  const TOP = 190;
  const BOT = 900;
  const yOf = (v: number) => BOT - ((BOT - TOP) * v) / FULL;
  const yW = BOT - (BOT - yOf(level)) * rise;
  const wave = (ph: number, amp: number) => {
    let d = `M ${X} ${yW}`;
    for (let i = 0; i <= 28; i++) {
      const x = X + (Wd * i) / 28;
      d += ` L ${x} ${yW + Math.sin(i * 0.9 + frame / 9 + ph) * amp}`;
    }
    return d + ` L ${X + Wd} ${BOT} L ${X} ${BOT} Z`;
  };
  const outline = 2 * (BOT - TOP) + Wd;

  return (
    <Paper>
      <div style={{ position: "absolute", inset: 0, opacity: fadeIn }}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {/* water */}
          <path d={wave(1.7, 5)} fill={C.water} opacity={0.35} />
          <path d={wave(0, 4)} fill={C.water} opacity={0.9} />
          {/* tank: open top, ink line */}
          <path d={`M ${X} ${TOP - 20} L ${X} ${BOT} L ${X + Wd} ${BOT} L ${X + Wd} ${TOP - 20}`} fill="none" stroke={C.ink} strokeWidth={4} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={outline + 40} strokeDashoffset={(outline + 40) * (1 - draw)} />
          {/* full mark */}
          <line x1={X - 26} y1={TOP} x2={X} y2={TOP} stroke={C.ink} strokeWidth={3} opacity={draw} />
          {/* last year's level stays as a dashed line */}
          <line x1={X} y1={yOf(LAST)} x2={X + Wd + 40} y2={yOf(LAST)} stroke={C.rust} strokeWidth={3} strokeDasharray="12 9" opacity={lastMark} />
          <line x1={X + Wd} y1={yOf(NOW)} x2={X + Wd + 40} y2={yOf(NOW)} stroke={C.ink} strokeWidth={3} opacity={nowMark} />
        </svg>
        <div style={{ position: "absolute", left: X - 120, top: TOP - 16, width: 84, textAlign: "right", fontFamily: mono, fontSize: 22, color: C.mute, opacity: draw }}>FULL</div>
        <div style={{ position: "absolute", left: X + Wd + 56, top: yOf(LAST) - 17, fontFamily: mono, fontSize: 24, letterSpacing: "0.12em", color: C.rust, opacity: lastMark }}>05 DEC 2025</div>
        <div style={{ position: "absolute", left: X + Wd + 56, top: yOf(NOW) - 17, fontFamily: mono, fontSize: 24, letterSpacing: "0.12em", color: C.ink, opacity: nowMark }}>05 DEC 2026</div>

        <div style={{ position: "absolute", left: 96, top: 80, fontFamily: mono, fontSize: 30, letterSpacing: 4, color: C.rust }}>KRS RESERVOIR</div>

        {/* the number */}
        <div style={{ position: "absolute", left: 1160, top: 330 }}>
          <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 220, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{(LAST + (NOW - LAST) * fall).toFixed(2)}</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 22 }}>tmcft of water stored</div>
          <div style={{ fontFamily: sans, fontSize: 40, color: C.rust, marginTop: 34, opacity: third, transform: `translateY(${(1 - third) * 8}px)` }}>A third of last year.</div>
        </div>
      </div>
    </Paper>
  );
};
