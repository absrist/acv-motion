// ACV Style building blocks (see S:\ACViO\_Channel Assets\ACV Style.md)
import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { loadFont as loadFraunces } from "@remotion/google-fonts/Fraunces";
import { loadFont as loadPlexSans } from "@remotion/google-fonts/IBMPlexSans";
import { loadFont as loadPlexMono } from "@remotion/google-fonts/IBMPlexMono";

export const serif = loadFraunces("normal", { weights: ["500", "700"], subsets: ["latin"] }).fontFamily;
export const sans = loadPlexSans("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily;
export const mono = loadPlexMono("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily;

export const C = {
  paper: "#EFE6D6",
  ink: "#1E1B18",
  mute: "#6B6257",
  rust: "#9B3B24",
  water: "#3F6E8C",
  green: "#6F8455",
};

// Paper background, soft vignette and moving film grain. Put content as children.
export const Paper: React.FC<{ children?: React.ReactNode; grain?: number }> = ({ children, grain = 0.10 }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`g${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      {children}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(40,25,10,0.28) 100%)" }} />
      <AbsoluteFill style={{ opacity: grain, mixBlendMode: "multiply" }}>
        <svg width="100%" height="100%">
          <filter id={`grain${seed}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Small rust date stamp, top left.
export const DateStamp: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 96, top: 80, fontFamily: mono, fontSize: 30, letterSpacing: 4, color: C.rust }}>{text}</div>
);

// Source line, bottom left.
export const Source: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 96, bottom: 72, fontFamily: mono, fontSize: 20, color: C.mute }}>Source: {text}</div>
);

// ACVIO logo mark: the three triangles, traced from "ACVIO one colour 4 Print.png" (S:\\ACViO\\Assets\\_Channel Assets\\Logo). One flat colour.
export const Logo: React.FC<{ width?: number; color?: string; opacity?: number }> = ({ width = 240, color = C.ink, opacity = 1 }) => (
  <svg width={width} height={(width * 295) / 873} viewBox="189 455 873 295" style={{ opacity, display: "block" }}>
    <g fill={color} stroke={color} strokeWidth={8} strokeLinejoin="round">
      <polygon points="337,481 201,720 475,720" />
      <polygon points="720,467 489,605 720,738" />
      <polygon points="779,483 916,722 1050,483" />
    </g>
  </svg>
);
