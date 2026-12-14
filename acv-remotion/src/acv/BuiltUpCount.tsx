// Test clip: title card, soft fade, then a typewriter count-up 8% -> 93%.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { C, DateStamp, Paper, Source, mono, sans, serif } from "./theme";

const Title: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(f, [0, 30], [16, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <Paper>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: o, transform: `translateY(${y}px)` }}>
        <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 8, color: C.rust }}>CHAPTER THREE</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 150, color: C.ink, marginTop: 18 }}>The Fill</div>
      </AbsoluteFill>
    </Paper>
  );
};

const Count: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = interpolate(f, [12, durationInFrames - 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const value = Math.round(8 + t * (93 - 8));
  const year = Math.round(1973 + t * (2023 - 1973));
  const lineW = 1100 * t;
  const labelO = interpolate(f, [20, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Paper>
      <DateStamp text={String(year)} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 260, lineHeight: 1, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{value}%</div>
        <div style={{ width: 1100, height: 3, marginTop: 36, background: "rgba(30,27,24,0.12)" }}>
          <div style={{ width: lineW, height: 3, background: C.rust }} />
        </div>
        <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 30, opacity: labelO }}>of the city built over</div>
      </AbsoluteFill>
      <Source text="IISc Energy & Wetlands Research Group (placeholder for test)" />
    </Paper>
  );
};

export const BuiltUpCount: React.FC = () => (
  <TransitionSeries>
    <TransitionSeries.Sequence durationInFrames={60}>
      <Title />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 18 })} />
    <TransitionSeries.Sequence durationInFrames={150}>
      <Count />
    </TransitionSeries.Sequence>
  </TransitionSeries>
);
