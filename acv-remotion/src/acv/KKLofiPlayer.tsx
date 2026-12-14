// Kannada Klub lofi video: still background with slow push-in, rain, beat glow,
// and a small glassy "Apple Music" style player with an audio visualizer.
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { useAudioData, visualizeAudio } from "@remotion/media-utils";
import { SKINS, SkinName } from "./KKPlayers";
import { loadFont as loadBaloo } from "@remotion/google-fonts/BalooTamma2";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadNotoKn } from "@remotion/google-fonts/NotoSansKannada";

const kn = loadBaloo("normal", { weights: ["600", "700"], subsets: ["kannada", "latin"] }).fontFamily;
const ui = loadInter("normal", { weights: ["400", "500", "600", "700", "800"], subsets: ["latin"] }).fontFamily;
// Heavy, high-legibility Kannada for thumbnails (reads at phone size).
const knBold = loadNotoKn("normal", { weights: ["900"], subsets: ["kannada"] }).fontFamily;

export type KKLofiProps = {
  audio: string; // file in public/
  bg: string;
  art: string;
  titleKn: string;
  titleEn: string;
  subtitle: string;
  durationSec: number;
  glowPoints: { x: number; y: number; r: number }[]; // warm lights in the background that pulse with the beat
  fx?: "rain" | "motes" | "none"; // weather layer (default rain)
  brandLine?: string; // small line under KANNADA KLUB (default LOFI · RAIN DRIVE)
  origin?: string; // push-in origin
  short?: boolean; // vertical 1080x1920 Short
  focusX?: number; // Short: x of her face in the 1920-wide photo
  audioStart?: number; // Short: seconds into the song where the clip starts
  skin?: SkinName; // player look (default glass)
  accent?: string; // player accent colour
};

// Motes: slow warm dust or pollen drifting up through the light.
const Motes: React.FC<{ count: number; seed: string; w?: number; h?: number }> = ({ count, seed, w = 1920, h = 1080 }) => {
  const W = w, H = h;
  const frame = useCurrentFrame();
  const dots = [];
  for (let i = 0; i < count; i++) {
    const x0 = random(`${seed}x${i}`) * W;
    const y0 = random(`${seed}y${i}`) * H;
    const v = 0.35 + random(`${seed}v${i}`) * 0.6;
    const r = 1.2 + random(`${seed}r${i}`) * 2.6;
    const y = H - ((H - y0 + frame * v) % (H + 40)) + 20;
    const x = x0 + Math.sin(frame / (40 + random(`${seed}w${i}`) * 50) + i) * 18;
    const a = 0.18 + 0.4 * random(`${seed}a${i}`) * (0.6 + 0.4 * Math.sin(frame / 23 + i * 1.7));
    dots.push(<circle key={i} cx={x} cy={y} r={r} fill={`rgba(255,226,170,${a})`} />);
  }
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "blur(0.6px)" }}>
      {dots}
    </svg>
  );
};

const W = 1920;
const H = 1080;

const fmt = (s: number) => {
  const t = Math.max(0, Math.floor(s));
  return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`;
};

// Rain: deterministic streaks that fall on a slant and wrap around.
const Rain: React.FC<{ count: number; speed: number; len: number; width: number; opacity: number; seed: string; w?: number; h?: number }> = ({ count, speed, len, width, opacity, seed, w = 1920, h = 1080 }) => {
  const W = w, H = h;
  const frame = useCurrentFrame();
  const slant = 0.18;
  const drops = [];
  for (let i = 0; i < count; i++) {
    const x0 = random(`${seed}x${i}`) * (W + 300) - 150;
    const y0 = random(`${seed}y${i}`) * (H + len);
    const v = speed * (0.75 + random(`${seed}v${i}`) * 0.5);
    const l = len * (0.6 + random(`${seed}l${i}`) * 0.8);
    const y = ((y0 + frame * v) % (H + l)) - l;
    const x = x0 - slant * (y - y0);
    const a = opacity * (0.5 + random(`${seed}a${i}`) * 0.5);
    drops.push(<line key={i} x1={x} y1={y} x2={x - slant * l} y2={y + l} stroke={`rgba(220,232,240,${a})`} strokeWidth={width} strokeLinecap="round" />);
  }
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {drops}
    </svg>
  );
};

const Grain: React.FC<{ amount: number }> = ({ amount }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`kkg${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: amount, mixBlendMode: "overlay" }}>
      <svg width="100%" height="100%">
        <filter id={`kkgrain${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#kkgrain${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Icon: React.FC<{ d: string; size: number; opacity?: number }> = ({ d, size, opacity = 1 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ opacity }}>
    <path d={d} fill="white" />
  </svg>
);
const ICONS = {
  prev: "M6 6h2v12H6zM9.5 12 18 6v12z",
  next: "M16 6h2v12h-2zM6 18V6l8.5 6z",
  pause: "M7 5h3.5v14H7zM13.5 5H17v14h-3.5z",
  shuffle: "M17 3l4 4-4 4V8h-2.6l-2.2 2.8-1.3-1.6L13.4 6H17zM3 7h4.6l8 10H17v-3l4 4-4 4v-3h-2.6l-8-10H3zM3 17h3.6l2.2-2.8 1.3 1.6L7.6 19H3z",
  repeat: "M7 7h10v3l4-4-4-4v3H5v6h2zM17 17H7v-3l-4 4 4 4v-3h12v-6h-2z",
};

export const KKLofiPlayer: React.FC<KKLofiProps> = (p) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const audioData = useAudioData(staticFile(p.audio));
  const a0 = Math.round((p.audioStart ?? 0) * fps);
  const S = !!p.short;
  const VW = S ? 1080 : W, VH = S ? 1920 : H;
  const bgW = S ? Math.round(1920 * 1920 / 1080) : W;
  const bgLeft = S ? Math.round(540 - (p.focusX ?? 1200) * bgW / 1920) : 0;

  // Spectrum, smoothed over 3 frames. Bins are spread on a log scale so the bass doesn't take every bar.
  const BARS = 22;
  let bars = new Array(BARS).fill(0);
  let bass = 0;
  if (audioData) {
    const acc = new Array(BARS).fill(0);
    let bassAcc = 0;
    const offs = [-1, 0, 1];
    for (const o of offs) {
      const f = Math.max(0, frame + o + a0);
      const spec = visualizeAudio({ fps, frame: f, audioData, numberOfSamples: 128, optimizeFor: "speed" });
      for (let i = 0; i < BARS; i++) {
        const lo = Math.floor(Math.pow(i / BARS, 1.8) * 90) + 1;
        const hi = Math.max(lo + 1, Math.floor(Math.pow((i + 1) / BARS, 1.8) * 90) + 1);
        let m = 0;
        for (let k = lo; k < hi; k++) m = Math.max(m, spec[k]);
        acc[i] += m;
      }
      bassAcc += (spec[0] + spec[1] + spec[2]) / 3;
    }
    // dB scale with a gentle tilt so the highs move as much as the lows
    bars = acc.map((v, i) => {
      const db = 20 * Math.log10(Math.max(1e-6, v / offs.length)) + i * 1.7;
      return Math.min(1, Math.max(0, (db + 52) / 40));
    });
    bass = Math.min(1, Math.sqrt(bassAcc / offs.length) * 1.4);
  }

  const t = frame / fps + (p.audioStart ?? 0);
  const fadeIn = interpolate(frame, [0, fps * 1.2], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - fps * 2.5, durationInFrames - 1], [1, 0], { extrapolateLeft: "clamp" });
  const scale = interpolate(frame, [0, durationInFrames], [1.0, 1.09]);
  const driftX = Math.sin(t / 9) * 8;
  const driftY = Math.cos(t / 11) * 5;

  const cardIn = interpolate(frame, [fps * 0.7, fps * 2.0], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const brandIn = interpolate(frame, [fps * 1.2, fps * 2.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const progress = Math.min(1, t / p.durationSec);

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Audio src={staticFile(p.audio)} startFrom={a0} />
      <AbsoluteFill style={{ opacity: fadeIn * fadeOut }}>
        {/* background + beat glow move together */}
        <AbsoluteFill style={{ transform: `translate(${driftX}px, ${driftY}px) scale(${scale})`, transformOrigin: p.origin ?? "58% 45%" }}>
          <Img src={staticFile(p.bg)} style={S ? { position: "absolute", left: bgLeft, top: 0, width: bgW, height: VH } : { width: W, height: H }} />
          {p.glowPoints.map((g, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: g.x - g.r,
                top: g.y - g.r,
                width: g.r * 2,
                height: g.r * 2,
                borderRadius: "50%",
                background: "radial-gradient(circle, rgba(255,176,92,0.9) 0%, rgba(255,150,70,0.35) 35%, rgba(255,140,60,0) 70%)",
                mixBlendMode: "screen",
                opacity: 0.08 + bass * 0.42,
              }}
            />
          ))}
        </AbsoluteFill>

        {/* grade: teal shadows, warm vignette, darker lower-left for the player */}
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,30,40,0.10) 0%, rgba(0,0,0,0) 40%, rgba(5,12,18,0.45) 100%)" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 60% 45%, rgba(0,0,0,0) 50%, rgba(8,10,14,0.55) 100%)" }} />

        {(p.fx ?? "rain") === "rain" && <Rain count={S ? 140 : 110} speed={34} len={46} width={1.1} opacity={0.22} seed="far" w={VW} h={VH} />}
        {(p.fx ?? "rain") === "rain" && <Rain count={S ? 44 : 34} speed={58} len={90} width={2.0} opacity={0.20} seed="near" w={VW} h={VH} />}
        {p.fx === "motes" && <Motes count={70} seed="mote" w={VW} h={VH} />}
        <Grain amount={0.16} />

        {/* brand, top left */}
        <div style={S ? { position: "absolute", left: 0, right: 0, top: 150, textAlign: "center", opacity: brandIn * 0.92, color: "white" } : { position: "absolute", left: 76, top: 64, opacity: brandIn * 0.92, color: "white" }}>
          <div style={{ fontFamily: ui, fontWeight: 700, fontSize: S ? 30 : 22, letterSpacing: S ? 9 : 7 }}>KANNADA KLUB</div>
          {p.brandLine ? <div style={{ fontFamily: ui, fontWeight: 500, fontSize: 17, letterSpacing: 3, opacity: 0.7, marginTop: 6 }}>{p.brandLine}</div> : null}
        </div>

        {/* glass player, bottom left */}
        {(p.skin ?? "glass") === "glass" && (
        <div
          style={{
            position: "absolute",
            left: S ? 110 : 76,
            bottom: S ? 440 : 70,
            width: 700,
            padding: 26,
            borderRadius: 30,
            background: "linear-gradient(135deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.07) 100%)",
            backdropFilter: "blur(26px) saturate(170%)",
            WebkitBackdropFilter: "blur(26px) saturate(170%)",
            border: "1px solid rgba(255,255,255,0.30)",
            boxShadow: "0 24px 70px rgba(0,0,0,0.38), inset 0 1px 0 rgba(255,255,255,0.35)",
            color: "white",
            opacity: cardIn,
            transform: `translateY(${(1 - cardIn) * 40}px) scale(${S ? 1.23 : 0.8})`,
            transformOrigin: S ? "left bottom" : "left bottom",
          }}
        >
          <div style={{ display: "flex", gap: 24, alignItems: "center" }}>
            <Img src={staticFile(p.art)} style={{ width: 128, height: 128, borderRadius: 16, objectFit: "cover", boxShadow: "0 10px 30px rgba(0,0,0,0.35)" }} />
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <div style={{ fontFamily: ui, fontSize: 15, fontWeight: 600, letterSpacing: 2.5, opacity: 0.7 }}>NOW PLAYING</div>
                {/* visualizer */}
                <div style={{ display: "flex", alignItems: "flex-end", gap: 3, height: 34 }}>
                  {bars.map((v, i) => (
                    <div key={i} style={{ width: 5, height: 3 + v * 31, borderRadius: 3, background: "rgba(255,255,255,0.88)" }} />
                  ))}
                </div>
              </div>
              <div style={{ fontFamily: kn, fontWeight: 700, fontSize: 46, lineHeight: 1.15, marginTop: 4 }}>{p.titleKn}</div>
              <div style={{ fontFamily: ui, fontWeight: 500, fontSize: 21, opacity: 0.78, marginTop: 2 }}>
                {p.titleEn} <span style={{ opacity: 0.6 }}>· {p.subtitle}</span>
              </div>
            </div>
          </div>

          {/* progress */}
          <div style={{ marginTop: 22 }}>
            <div style={{ position: "relative", height: 6, borderRadius: 3, background: "rgba(255,255,255,0.22)" }}>
              <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${progress * 100}%`, borderRadius: 3, background: "rgba(255,255,255,0.92)" }} />
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", fontFamily: ui, fontSize: 15, fontWeight: 500, opacity: 0.7, marginTop: 8, fontVariantNumeric: "tabular-nums" }}>
              <span>{fmt(t)}</span>
              <span>-{fmt(p.durationSec - t)}</span>
            </div>
          </div>

          {/* controls */}
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 54, marginTop: 4 }}>
            <Icon d={ICONS.shuffle} size={24} opacity={0.55} />
            <Icon d={ICONS.prev} size={34} />
            <Icon d={ICONS.pause} size={44} />
            <Icon d={ICONS.next} size={34} />
            <Icon d={ICONS.repeat} size={24} opacity={0.55} />
          </div>
        </div>
        )}
        {(p.skin ?? "glass") !== "glass" && (() => {
          const Skin = SKINS[p.skin as Exclude<SkinName, "glass">];
          return (
            <div style={S ? { position: "absolute", left: 0, right: 0, bottom: 440, display: "flex", justifyContent: "center", opacity: cardIn, transform: `translateY(${(1 - cardIn) * 40}px) scale(1.12)`, transformOrigin: "center bottom" } : { position: "absolute", left: 76, bottom: 70, opacity: cardIn, transform: `translateY(${(1 - cardIn) * 40}px) scale(0.86)`, transformOrigin: "left bottom" }}>
              <Skin frame={frame} t={t} dur={p.durationSec} progress={progress} bars={bars} bass={bass} art={p.art} titleKn={p.titleKn} titleEn={p.titleEn} subtitle={p.subtitle} accent={p.accent ?? "#ffc94a"} />
            </div>
          );
        })()}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Thumbnail: title tucked behind the subject (fg = cut-out PNG with alpha).
export const KKLofiThumb: React.FC<{ bg: string; fg: string; titleKn: string; kicker: string; titleLeft?: number; titleTop?: number; titleSize?: number; kickerLeft?: number; kickerTop?: number; bold?: boolean }> = ({ bg, fg, titleKn, kicker, titleLeft = 60, titleTop = 62, titleSize = 215, kickerLeft = 76, kickerTop = 352, bold = false }) => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Img src={staticFile(bg)} style={{ width: W, height: H, position: "absolute" }} />
    <AbsoluteFill style={{ background: bold
      ? "linear-gradient(180deg, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0.12) 40%, rgba(0,0,0,0) 60%)"
      : "linear-gradient(90deg, rgba(5,12,18,0.55) 0%, rgba(5,12,18,0.15) 45%, rgba(0,0,0,0) 70%)" }} />
    <div style={{ position: "absolute", left: titleLeft, top: titleTop, color: "white" }}>
      {bold ? (
        <div style={{ fontFamily: knBold, fontWeight: 900, fontSize: titleSize, lineHeight: 1.15, letterSpacing: 0, color: "#FFFFFF",
          WebkitTextStroke: "3px rgba(20,12,6,0.55)", paintOrder: "stroke fill",
          textShadow: "0 6px 0 rgba(0,0,0,0.25), 0 10px 36px rgba(0,0,0,0.65)", whiteSpace: "pre" }}>{titleKn}</div>
      ) : (
        <div style={{ fontFamily: kn, fontWeight: 700, fontSize: titleSize, lineHeight: 1.08, letterSpacing: -2, color: "#FFF4E4",
          textShadow: "0 0 60px rgba(255,170,90,0.45), 0 10px 40px rgba(0,0,0,0.5)", whiteSpace: "pre" }}>{titleKn}</div>
      )}
    </div>
    <Img src={staticFile(fg)} style={{ width: W, height: H, position: "absolute" }} />
    {bold ? (
      <div style={{ position: "absolute", left: kickerLeft, top: kickerTop, fontFamily: ui, fontWeight: 800, fontSize: 44, letterSpacing: 6, color: "#1A1208",
        background: "#FFC94A", padding: "10px 26px", borderRadius: 10, boxShadow: "0 8px 30px rgba(0,0,0,0.45)" }}>{kicker}</div>
    ) : (
      <div style={{ position: "absolute", left: kickerLeft, top: kickerTop, fontFamily: ui, fontWeight: 700, fontSize: 40, letterSpacing: 11, color: "white",
        textShadow: "0 4px 24px rgba(0,0,0,0.6)" }}>{kicker}</div>
    )}
  </AbsoluteFill>
);
