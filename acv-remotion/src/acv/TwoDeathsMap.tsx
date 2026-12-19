// Two Deaths reel (2026-12-19): ink contour map of Mont Blanc's north face, both Air India crashes in the same area.
// Base: public/twodeaths/mb_base.png from scripts/prep_twodeaths_map.py (AWS Terrain Tiles + OpenStreetMap glaciers).
// Checked against Google Maps captures (map / terrain / satellite) saved in the reel's 01 Research/Images.
// 1088x1920 so it drops into the reel builder's footage slot (left -4). Words stay inside y 288-1048 (captions below).
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";
import { loadFont as loadPlexMono } from "@remotion/google-fonts/IBMPlexMono";
import labels from "../../public/twodeaths/mb_labels.json";

const inter = loadInter("normal", { weights: ["500", "600"], subsets: ["latin"] }).fontFamily;
const poppins = loadPoppins("normal", { weights: ["600", "700"], subsets: ["latin"] }).fontFamily;
const mono = loadPlexMono("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily;

const W = 1088, H = 1920, CX = 544;           // frame centre on x (540 on the reel, video sits at left -4)
const RED = "#ff4d4d";
type L = { kind: string; name: string; ele?: string | null; x: number; y: number; r_px?: number };
const LB = (labels as { labels: L[] }).labels;
const get = (n: string) => LB.find((l) => l.name === n)!;
const zone = LB.find((l) => l.kind === "zone")!;

export const TwoDeathsMap: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  // camera: slow push toward the crash zone; the zone ends at y 780 (well above the captions)
  const k = interpolate(t, [0, 6], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const s = 0.58 + (0.8 - 0.58) * k;
  const zy = 900 + (780 - 900) * k;
  const tx = CX - zone.x * s, ty = zy - zone.y * s;
  const P = (l: L) => ({ x: tx + l.x * s, y: ty + l.y * s });
  const fade = (a: number, d = 0.5) => interpolate(t, [a, a + d], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // labels stay inside the 90% safe box: a label that would cross x 64 / 1024 sits on the other side of its point
  const peak = (n: string, label: string, a: number, dx = 18, dy = -10, out = 99) => {
    const p = P(get(n));
    const wpx = Math.max(...label.split("\n").map((x) => x.length)) * 21;
    if (p.x + dx + wpx > 1024) dx = -wpx - 18;
    if (p.x + dx < 64) dx = 18;
    const o = fade(a) * (1 - fade(out, 0.4));
    return (
      <div key={n} style={{ position: "absolute", left: p.x, top: p.y, opacity: o }}>
        <div style={{ position: "absolute", left: -6, top: -6, width: 12, height: 12, transform: "rotate(45deg)", border: "2px solid rgba(220,232,250,.9)" }} />
        <div style={{ position: "absolute", left: dx, top: dy - 14, whiteSpace: "pre", lineHeight: 1.25, fontFamily: mono, fontSize: 28, letterSpacing: "0.12em", color: "rgba(220,232,250,.9)" }}>{label}</div>
      </div>
    );
  };
  const z = P(zone);
  const r = (zone.r_px ?? 100) * s;
  const pulse = 1 + 0.06 * Math.sin(t * 3.2);
  const tag = (year: string, a: number, dx: number, dy: number) => (
    <div style={{ position: "absolute", left: z.x + dx, top: z.y + dy, transform: "translate(-50%, -50%)", opacity: fade(a, 0.4),
      fontFamily: poppins, fontWeight: 700, fontSize: 64, color: "#fff", textShadow: "0 2px 18px rgba(0,0,0,.8)" }}>{year}</div>
  );
  const bos = P(get("Glacier des Bossons"));
  return (
    <AbsoluteFill style={{ backgroundColor: "#05080e", overflow: "hidden" }}>
      <Img src={staticFile("twodeaths/mb_base.png")} style={{ position: "absolute", left: tx, top: ty, width: 2160 * s, height: 3840 * s }} />
      {/* soft vignette so the frame edges fall into the dark */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 55% at 50% 45%, rgba(0,0,0,0) 40%, rgba(2,4,8,.75) 100%)" }} />
      <div style={{ position: "absolute", left: bos.x, top: bos.y, transform: "translate(-50%,-50%) rotate(-62deg)", opacity: fade(0.5) * 0.8, whiteSpace: "nowrap",
        fontFamily: inter, fontStyle: "italic", fontWeight: 500, fontSize: 30, letterSpacing: "0.18em", color: "rgba(190,210,240,.85)" }}>GLACIER DES BOSSONS</div>
      {peak("Aiguille du Midi", "AIGUILLE DU MIDI", 0.4)}
      {peak("Dôme du Goûter", "DÔME DU GOÛTER", 0.6, 18, 26, 1.1)}
      {peak("Mont Blanc", "MONT BLANC\n4,806 m", 0.3, 24, 34)}
      {/* the crash zone: a dashed circle, not a point (sources differ on the exact spot) */}
      <div style={{ position: "absolute", left: z.x - r * pulse, top: z.y - r * pulse, width: 2 * r * pulse, height: 2 * r * pulse, borderRadius: "50%",
        border: `4px dashed ${RED}`, background: "rgba(255,77,77,.10)", opacity: fade(1.0, 0.6) }} />
      {tag("1966", 1.3, 0, -r - 70)}
      {tag("1950", 2.4, 0, r + 70)}
    </AbsoluteFill>
  );
};
