// ACV overlay kit: transparent graphics to lay over footage in Premiere (render as ProRes 4444 with alpha).
// Same family as the day-look 3D maps: cream card, thin ink border, rust mono kicker, Fraunces number.
// No source lines on screen (user rule): sources go in the YouTube description.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { C, mono, sans, serif } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const CARD = "rgba(250,247,241,0.95)";

// ---------- fact card (bottom left): kicker, big number or word, one line ----------
export type FactProps = { kicker?: string; big: string; count?: number; sub: string };
export const FactCard: React.FC<FactProps> = ({ kicker, big, count, sub }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const open = interpolate(frame, [6, 24], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const out = interpolate(frame, [durationInFrames - 12, durationInFrames - 2], [1, 0], clamp);
  const kIn = interpolate(frame, [16, 28], [0, 1], clamp);
  const subIn = interpolate(frame, [40, 54], [0, 1], clamp);
  // typewriter count-up: digits tick to the final figure
  const t = interpolate(frame, [20, 48], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  const shown = count !== undefined ? Math.round(count * t).toLocaleString("en-US") : big;
  const bigIn = count !== undefined ? interpolate(frame, [18, 24], [0, 1], clamp) : interpolate(frame, [22, 36], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div
        style={{
          position: "absolute",
          left: 96,
          bottom: 96,
          background: CARD,
          border: "1.5px solid rgba(30,27,24,0.8)",
          boxShadow: "0 8px 30px rgba(30,20,10,0.22)",
          padding: "26px 40px 28px 36px",
          clipPath: `inset(0 ${(1 - open) * 100}% 0 0)`,
          whiteSpace: "nowrap",
        }}
      >
        {kicker && <div style={{ fontFamily: mono, fontSize: 24, letterSpacing: "0.22em", color: C.rust, opacity: kIn }}>{kicker}</div>}
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 124, lineHeight: 1.05, color: C.ink, marginTop: kicker ? 6 : 0, opacity: bigIn, fontVariantNumeric: "tabular-nums" }}>
          {count !== undefined ? shown : big}
        </div>
        <div style={{ fontFamily: sans, fontSize: 32, color: C.ink, marginTop: 6, opacity: subIn }}>{sub}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- date stamp (top left), like an old camera ----------
export const StampOverlay: React.FC<{ text: string; sub?: string }> = ({ text, sub }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const chars = Math.floor(interpolate(frame, [6, 6 + text.length * 2], [0, text.length], clamp));
  const out = interpolate(frame, [durationInFrames - 12, durationInFrames - 2], [1, 0], clamp);
  const subIn = interpolate(frame, [10 + text.length * 2, 22 + text.length * 2], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div style={{ position: "absolute", left: 96, top: 80, background: CARD, border: "1.5px solid rgba(30,27,24,0.8)", boxShadow: "0 6px 22px rgba(30,20,10,0.2)", padding: "12px 20px 11px", opacity: interpolate(frame, [2, 8], [0, 1], clamp), whiteSpace: "nowrap" }}>
        <span style={{ fontFamily: mono, fontSize: 30, letterSpacing: "0.2em", color: C.rust }}>
          {text.slice(0, chars)}
          <span style={{ opacity: 0 }}>{text.slice(chars)}</span>
        </span>
        {sub && <span style={{ fontFamily: sans, fontSize: 26, color: C.ink, marginLeft: 22, opacity: subIn }}>{sub}</span>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- place label (lower third): name + one line ----------
export const PlaceLabel: React.FC<{ name: string; sub?: string }> = ({ name, sub }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const open = interpolate(frame, [6, 26], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const out = interpolate(frame, [durationInFrames - 12, durationInFrames - 2], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div style={{ position: "absolute", left: 96, bottom: 96, background: CARD, border: "1.5px solid rgba(30,27,24,0.8)", boxShadow: "0 8px 30px rgba(30,20,10,0.22)", padding: "16px 26px 15px", clipPath: `inset(0 ${(1 - open) * 100}% 0 0)`, whiteSpace: "nowrap" }}>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 30, letterSpacing: "0.2em", color: C.ink }}>{name.toUpperCase()}</div>
        {sub && <div style={{ fontFamily: mono, fontSize: 19, letterSpacing: "0.12em", color: C.rust, marginTop: 6 }}>{sub.toUpperCase()}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- chapter card (centre): number + name ----------
export const ChapterCard: React.FC<{ n: string; name: string; solid?: boolean }> = ({ n, name, solid }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const line = interpolate(frame, [8, 34], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const a = interpolate(frame, [14, 30], [0, 1], clamp);
  const b = interpolate(frame, [26, 48], [0, 1], clamp);
  const out = interpolate(frame, [durationInFrames - 14, durationInFrames - 2], [1, 0], clamp);
  const fg = "#F4EEE2";
  return (
    <AbsoluteFill style={{ backgroundColor: solid ? "#0E0D0C" : "transparent", alignItems: "center", justifyContent: "center", opacity: out }}>
      <div style={{ textAlign: "center", textShadow: solid ? "none" : "0 2px 24px rgba(0,0,0,0.55)" }}>
        <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: "0.34em", color: "#E08A66", opacity: a }}>CHAPTER {n}</div>
        <div style={{ width: 360 * line, height: 2, background: fg, margin: "26px auto 22px", opacity: 0.8 }} />
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 110, color: fg, opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>{name}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- film title ----------
export const TitleCard: React.FC<{ solid?: boolean }> = ({ solid }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const words = ["The", "City", "Running", "Out", "of", "Room"];
  const k = interpolate(frame, [6, 22], [0, 1], clamp);
  const line = interpolate(frame, [14, 60], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const track = interpolate(frame, [0, durationInFrames], [0.0, 0.012], clamp);
  const out = interpolate(frame, [durationInFrames - 16, durationInFrames - 2], [1, 0], clamp);
  const fg = "#F4EEE2";
  return (
    <AbsoluteFill style={{ backgroundColor: solid ? "#0E0D0C" : "transparent", alignItems: "center", justifyContent: "center", opacity: out }}>
      <div style={{ textAlign: "center", textShadow: solid ? "none" : "0 2px 28px rgba(0,0,0,0.6)" }}>
        <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: "0.5em", color: "#E08A66", opacity: k, marginRight: "-0.5em" }}>BENGALURU</div>
        <div style={{ width: 520 * line, height: 2, background: fg, margin: "30px auto 26px", opacity: 0.8 }} />
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 100, color: fg, letterSpacing: `${track}em`, whiteSpace: "nowrap" }}>
          {words.map((w, i) => {
            const o = interpolate(frame, [24 + i * 7, 44 + i * 7], [0, 1], clamp);
            return (
              <span key={i} style={{ opacity: o, display: "inline-block", transform: `translateY(${(1 - o) * 12}px)`, marginRight: i < words.length - 1 ? "0.26em" : 0 }}>
                {w}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
