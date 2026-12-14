// Review round 2 (2026-12-11). See V2_BRIEF.md.
// Archive-photo card shots and two fixed stills-based shots.
//  CH02-S03-BullockCartCards   30 s  the 1985 bullock-cart print with callouts, then two smaller photo cards
//  CH04-S07-OldStreetsCards    30 s  old street photos as cards, then the metro photo
//  CH05-S04a-OfficeWindowsDark 10 s  office windows switch off room by room (lit + dark stills + timemap)
//  CH06-S07-FlyoverDuskPush    10 s  straight push-in on the unfinished flyover with depth parallax
// Data: public/stills/*, made by ACV-CLAUDE-Tools\scripts\prep_office_windows.py, prep_flyover_push.py, prep_archive_stills.py
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, Composition, Easing, Img, cancelRender, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { mono } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = 1920;
const H = 1080;

// ------------------------------------------------------------------ shared helpers
type Px = { w: number; h: number; d: Uint8ClampedArray };

function usePixels(files: string[]): Px[] | null {
  const [px, setPx] = useState<Px[] | null>(null);
  const [handle] = useState(() => delayRender("Loading stills " + files.join(", ")));
  const key = files.join("|");
  useEffect(() => {
    Promise.all(
      files.map(
        (f) =>
          new Promise<Px>((res, rej) => {
            const img = new Image();
            img.onload = () => {
              const cv = document.createElement("canvas");
              cv.width = img.naturalWidth;
              cv.height = img.naturalHeight;
              const cx = cv.getContext("2d", { willReadFrequently: true })!;
              cx.drawImage(img, 0, 0);
              res({ w: cv.width, h: cv.height, d: cx.getImageData(0, 0, cv.width, cv.height).data });
            };
            img.onerror = () => rej(new Error("could not load " + f));
            img.src = staticFile(f);
          }),
      ),
    )
      .then((r) => {
        setPx(r);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, handle]);
  return px;
}

// film grain that works on dark pictures (grey noise, overlay) plus a soft vignette
const FilmFinish: React.FC<{ grain?: number; vignette?: number; freq?: number; tint?: string }> = ({ grain = 0.16, vignette = 0.42, freq = 0.9, tint = "0,0,0" }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`sg${frame}`) * 1000);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(${tint},0) 52%, rgba(${tint},${vignette}) 100%)` }} />
      <AbsoluteFill style={{ opacity: grain, mixBlendMode: "overlay" }}>
        <svg width="100%" height="100%">
          <filter id={`sg${seed}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency={freq} numOctaves="2" seed={seed} stitchTiles="stitch" />
            <feColorMatrix type="matrix" values="0.6 0.6 0.6 0 -0.4  0.6 0.6 0.6 0 -0.4  0.6 0.6 0.6 0 -0.4  0 0 0 0 1" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#sg${seed})`} />
        </svg>
      </AbsoluteFill>
    </>
  );
};

// ================================================================== CH05 S04a office windows go dark
// timemap: R = frame the room starts to switch off, G = window weight, B = frames the switch-off takes
export const OFFICE_FRAMES = 240;
export const OfficeWindowsDark: React.FC = () => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const px = usePixels(["stills/office_lit.png", "stills/office_dark.png", "stills/office_timemap.png"]);
  // everything that is not a window (sky, walls, trees) cross-fades slowly over the whole shot
  const glob = 1 - interpolate(frame, [20, 222], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });

  useLayoutEffect(() => {
    if (!px || !ref.current) return;
    const [lit, dark, tm] = px;
    const ctx = ref.current.getContext("2d")!;
    const out = ctx.createImageData(W, H);
    const o = out.data;
    const L = lit.d;
    const Dk = dark.d;
    const T = tm.d;
    for (let i = 0; i < W * H * 4; i += 4) {
      const g = T[i + 1] / 255;
      let w = glob;
      if (g > 0) {
        const x = (frame - T[i]) / T[i + 2];
        const s = x <= 0 ? 1 : x >= 1 ? 0 : (1 - x) * (1 - x); // quick dim: most of the light goes in the first frames
        w = g * s + (1 - g) * glob;
      }
      o[i] = Dk[i] + (L[i] - Dk[i]) * w;
      o[i + 1] = Dk[i + 1] + (L[i + 1] - Dk[i + 1]) * w;
      o[i + 2] = Dk[i + 2] + (L[i + 2] - Dk[i + 2]) * w;
      o[i + 3] = 255;
    }
    ctx.putImageData(out, 0, 0);
  }, [px, frame, glob]);

  const s = interpolate(frame, [0, OFFICE_FRAMES - 1], [1, 1.015]);
  return (
    <AbsoluteFill style={{ backgroundColor: "#04060c" }}>
      <canvas ref={ref} width={W} height={H} style={{ position: "absolute", width: W, height: H, transform: `scale(${s})`, transformOrigin: "1040px 600px" }} />
      <FilmFinish grain={0.16} vignette={0.5} tint="2,4,10" />
    </AbsoluteFill>
  );
};

// ================================================================== CH06 S07 unfinished flyover, push-in
// A forward camera move through the still: every pixel grows away from the vanishing point by an amount
// set by the depth map (near = more). Done as a backward warp on a canvas, so there are no mesh tears.
export const FLYOVER_FRAMES = 240;
const FLY = {
  crop: { x: 400, y: 62, w: 1520 }, // tighter crop: hides the big rod loops on the left; lower-left stays calm
  foe: { x: 1290, y: 318 }, // where the camera is heading (source pixels)
  far: 0.022, // growth of the farthest things over the shot
  near: 0.062, // extra growth of the nearest things
};
type Lamp = { x: number; y: number; r: number; phase: number; k: number };
const LAMPS: Lamp[] = [
  { x: 1457, y: 207, r: 20, phase: 0, k: 1 },
  { x: 1442, y: 230, r: 15, phase: 0.5, k: 0.8 },
];
const BLINK = 44; // frames per blink cycle

export const FlyoverDuskPush: React.FC = () => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const px = usePixels(["stills/flyover_still.png", "stills/flyover_depth.png", "stills/flyover_depth_raw.png"]);
  // drifting haze field (value noise), made once
  const haze = useMemo(() => {
    const n = 64;
    const a = new Float32Array(n * n);
    let s = 7;
    for (let i = 0; i < n * n; i++) {
      s = (s * 1103515245 + 12345) & 0x7fffffff;
      a[i] = s / 0x7fffffff;
    }
    return { n, a };
  }, []);
  const t = interpolate(frame, [0, FLYOVER_FRAMES - 1], [0, 1]);

  useLayoutEffect(() => {
    if (!px || !ref.current) return;
    const [img, dep, raw] = px;
    const SW = img.w;
    const SH = img.h;
    const ctx = ref.current.getContext("2d")!;
    const out = ctx.createImageData(W, H);
    const o = out.data;
    const S = img.d;
    const Dp = dep.d;
    const Rw = raw.d;
    const k = FLY.crop.w / W;
    const cx = FLY.foe.x;
    const cy = FLY.foe.y;
    const a = FLY.far * t;
    const b = FLY.near * t;
    // the dusk light drops a touch and cools
    const gainR = 1 - 0.13 * t;
    const gainG = 1 - 0.105 * t;
    const gainB = 1 - 0.07 * t;
    const { n, a: hz } = haze;
    const hzAt = (u: number, v: number) => {
      const x = ((u % n) + n) % n;
      const y = ((v % n) + n) % n;
      const x0 = Math.floor(x);
      const y0 = Math.floor(y);
      let fx = x - x0;
      let fy = y - y0;
      fx = fx * fx * (3 - 2 * fx);
      fy = fy * fy * (3 - 2 * fy);
      const x1 = (x0 + 1) % n;
      const y1 = (y0 + 1) % n;
      return (hz[y0 * n + x0] * (1 - fx) + hz[y0 * n + x1] * fx) * (1 - fy) + (hz[y1 * n + x0] * (1 - fx) + hz[y1 * n + x1] * fx) * fy;
    };
    for (let y = 0; y < H; y++) {
      const qy = FLY.crop.y + (y + 0.5) * k - cy;
      // haze is slow and large, so sample it once per 8 pixels and reuse
      let hzv = 0;
      for (let x = 0; x < W; x++) {
        const qx = FLY.crop.x + (x + 0.5) * k - cx;
        // find the source pixel that lands here: p = c + q / m(p)
        let px_ = cx + qx;
        let py_ = cy + qy;
        for (let it = 0; it < 3; it++) {
          const ix = px_ < 0 ? 0 : px_ > SW - 1 ? SW - 1 : px_ | 0;
          const iy = py_ < 0 ? 0 : py_ > SH - 1 ? SH - 1 : py_ | 0;
          const m = 1 + a + b * (Dp[(iy * SW + ix) * 4] / 255);
          px_ = cx + qx / m;
          py_ = cy + qy / m;
        }
        const fx0 = px_ - 0.5;
        const fy0 = py_ - 0.5;
        let x0 = Math.floor(fx0);
        let y0 = Math.floor(fy0);
        const fx = fx0 - x0;
        const fy = fy0 - y0;
        if (x0 < 0) x0 = 0;
        if (y0 < 0) y0 = 0;
        const x1 = x0 + 1 > SW - 1 ? SW - 1 : x0 + 1;
        const y1 = y0 + 1 > SH - 1 ? SH - 1 : y0 + 1;
        if (x0 > SW - 1) x0 = SW - 1;
        if (y0 > SH - 1) y0 = SH - 1;
        const i00 = (y0 * SW + x0) * 4;
        const i10 = (y0 * SW + x1) * 4;
        const i01 = (y1 * SW + x0) * 4;
        const i11 = (y1 * SW + x1) * 4;
        const w00 = (1 - fx) * (1 - fy);
        const w10 = fx * (1 - fy);
        const w01 = (1 - fx) * fy;
        const w11 = fx * fy;
        let r = S[i00] * w00 + S[i10] * w10 + S[i01] * w01 + S[i11] * w11;
        let g = S[i00 + 1] * w00 + S[i10 + 1] * w10 + S[i01 + 1] * w01 + S[i11 + 1] * w11;
        let bl = S[i00 + 2] * w00 + S[i10 + 2] * w10 + S[i01 + 2] * w01 + S[i11 + 2] * w11;
        // haze: only on far things, drifting slowly to the left
        const farness = 1 - Rw[i00] / 255;
        if ((x & 7) === 0) hzv = 0.55 * hzAt(x / 150 + frame * 0.012, y / 95 + frame * 0.003) + 0.45 * hzAt(x / 60 + frame * 0.02 + 9, y / 40 + 5);
        const h = Math.min(0.42, farness * farness * farness * (0.13 + 0.36 * hzv) * (0.75 + 0.35 * t));
        r = r * gainR * (1 - h) + 128 * h;
        g = g * gainG * (1 - h) + 138 * h;
        bl = bl * gainB * (1 - h) + 154 * h;
        // cool, soft-black grade
        const lum = 0.3 * r + 0.59 * g + 0.11 * bl;
        r = lum + (r - lum) * 0.84;
        g = lum + (g - lum) * 0.86;
        bl = lum + (bl - lum) * 0.9 + 2;
        const i = (y * W + x) * 4;
        o[i] = r * 0.97 + 5;
        o[i + 1] = g * 0.985 + 7;
        o[i + 2] = bl + 11;
        o[i + 3] = 255;
      }
    }
    ctx.putImageData(out, 0, 0);

    // small lights, placed with the same camera move
    const toScreen = (sx: number, sy: number) => {
      const ix = Math.round(sx);
      const iy = Math.round(sy);
      const m = 1 + a + b * (Dp[(iy * SW + ix) * 4] / 255);
      return { x: (cx + (sx - cx) * m - FLY.crop.x) / k, y: (cy + (sy - cy) * m - FLY.crop.y) / k, m };
    };
    ctx.globalCompositeOperation = "lighter";
    for (const l of LAMPS) {
      const ph = (((frame / BLINK + l.phase) % 1) + 1) % 1;
      // slow blink: comes up, holds, dies away
      const on = ph < 0.1 ? ph / 0.1 : ph < 0.34 ? 1 : ph < 0.52 ? 1 - (ph - 0.34) / 0.18 : 0;
      const e = (0.06 + 0.94 * on * on) * l.k;
      const p = toScreen(l.x, l.y);
      const rad = l.r * (1 + 0.25 * t);
      const gr = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rad);
      gr.addColorStop(0, `rgba(255,70,40,${0.55 * e})`);
      gr.addColorStop(0.25, `rgba(230,40,25,${0.28 * e})`);
      gr.addColorStop(1, "rgba(200,20,10,0)");
      ctx.fillStyle = gr;
      ctx.fillRect(p.x - rad, p.y - rad, rad * 2, rad * 2);
      const core = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 3.2);
      core.addColorStop(0, `rgba(255,190,150,${0.95 * e})`);
      core.addColorStop(1, "rgba(255,60,30,0)");
      ctx.fillStyle = core;
      ctx.fillRect(p.x - 4, p.y - 4, 8, 8);
    }
    // the street lamp on the right reads a little stronger as the light goes
    {
      const p = toScreen(1739, 459);
      const e = 0.1 + 0.3 * t;
      const gr = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 70);
      gr.addColorStop(0, `rgba(255,190,120,${0.5 * e})`);
      gr.addColorStop(0.3, `rgba(255,170,100,${0.16 * e})`);
      gr.addColorStop(1, "rgba(255,160,90,0)");
      ctx.fillStyle = gr;
      ctx.fillRect(p.x - 70, p.y - 70, 140, 140);
    }
    ctx.globalCompositeOperation = "source-over";
  }, [px, frame, t, haze]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0e14" }}>
      <canvas ref={ref} width={W} height={H} style={{ position: "absolute", width: W, height: H }} />
      <FilmFinish grain={0.17} vignette={0.46} tint="6,9,16" />
    </AbsoluteFill>
  );
};

// ================================================================== archive-photo cards
// Near-black ground with grain; each photo sits in a white-bordered box with a rough edge, a soft grainy
// glow and grain of its own; small mono tags; cards arrive on a quick vertical slide and then barely move.
const BG = "#111111";
const CARD_WHITE = "#F2EFE7";
const TAG_PAPER = "#E9E1CF";
const INK = "#151312";
const PENCIL = "#E2582E"; // grease-pencil red for marks on a print

const ArchiveGround: React.FC = () => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`ag${Math.floor(frame / 2)}`) * 1000);
  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      {/* large soft mottling so the black is not dead flat */}
      <AbsoluteFill style={{ opacity: 0.5 }}>
        <svg width="100%" height="100%">
          <filter id="agMottle" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.0028 0.004" numOctaves="3" seed="11" />
            <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 0.97  0 0 0 0 0.9  0.16 0.1 0 0 -0.1" />
          </filter>
          <rect width="100%" height="100%" filter="url(#agMottle)" />
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: 0.085 }}>
        <svg width="100%" height="100%">
          <filter id={`agGrain${seed}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="2" seed={seed} stitchTiles="stitch" />
            <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.4 0 0 0 -0.35" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#agGrain${seed})`} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ArchiveVignette: React.FC = () => <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none" }} />;

// (cards no longer slide in)
const inOut = Easing.inOut(Easing.cubic);

type CardProps = {
  src: string;
  cx: number; // centre of the card on the 1920 x 1080 frame
  cy: number;
  w: number; // photo width in px (the white border is added around it)
  ar: number; // photo width / height
  enter: number; // frame the slide starts
  seed: number;
  border?: number;
  tilt?: number;
  tag?: string;
  tagRight?: boolean;
  from?: 1 | -1; // 1 = slides up from below, -1 = down from above
  dim?: number; // 0 = normal, up to 1 = pushed back into the dark
  leave?: number; // frame the card slides away (optional)
  grain?: number;
  children?: React.ReactNode; // marks drawn over the photo, in a box the size of the photo
};

const PhotoCard: React.FC<CardProps> = ({ src, cx, cy, w, ar, enter, seed, border = 13, tilt = 0, tag, tagRight, from = 1, dim = 0, leave, grain = 0.16, children }) => {
  const frame = useCurrentFrame();
  const h = Math.round(w / ar);
  const cw = w + border * 2;
  const ch = h + border * 2;
  const pad = 120;
  // 2026-12-12 (user): nothing moves in a picture box. The card fades in and out; tilt, size and grain stay fixed.
  const fadeIn = interpolate(frame, [enter, enter + 12], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const fadeOut = leave === undefined ? 0 : interpolate(frame, [leave, leave + 12], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const dy = 0;
  void from;
  if (frame < enter) return null;
  const sc = 1;
  const rot = tilt;
  const gseed = Math.floor(random(`cg${seed}`) * 1000);
  const tagO = interpolate(frame, [enter + 20, enter + 32], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: cx - cw / 2, top: cy - ch / 2 + dy, width: cw, height: ch, opacity: fadeIn * (1 - fadeOut), transform: `rotate(${rot}deg) scale(${sc})`, filter: dim > 0 ? `brightness(${1 - 0.62 * dim}) saturate(${1 - 0.35 * dim})` : undefined }}>
      <svg width={cw + pad * 2} height={ch + pad * 2} style={{ position: "absolute", left: -pad, top: -pad }}>
        <defs>
          <filter id={`glow${seed}`} x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur in="SourceGraphic" stdDeviation="30" result="b" />
            <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed={seed * 7 + 3} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.5 0 0 0 -0.2" result="na" />
            <feComposite in="b" in2="na" operator="in" />
          </filter>
          <filter id={`rough${seed}`} x="-5%" y="-5%" width="110%" height="110%">
            <feTurbulence type="fractalNoise" baseFrequency="0.03 0.045" numOctaves="3" seed={seed} result="t" />
            <feDisplacementMap in="SourceGraphic" in2="t" scale="5" xChannelSelector="R" yChannelSelector="G" />
          </filter>
        </defs>
        <rect x={pad - 8} y={pad - 8} width={cw + 16} height={ch + 16} fill="#fff" opacity={0.3} filter={`url(#glow${seed})`} />
        <rect x={pad} y={pad} width={cw} height={ch} fill={CARD_WHITE} filter={`url(#rough${seed})`} />
      </svg>
      <div style={{ position: "absolute", left: border, top: border, width: w, height: h, overflow: "hidden", backgroundColor: "#222" }}>
        <Img src={staticFile(src)} style={{ position: "absolute", width: w, height: h, objectFit: "cover" }} />
        <div style={{ position: "absolute", inset: 0, opacity: grain, mixBlendMode: "overlay" }}>
          <svg width={w} height={h}>
            <filter id={`pg${seed}-${gseed}`} x="0" y="0" width="100%" height="100%">
              <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" seed={gseed} />
              <feColorMatrix type="matrix" values="0.7 0.7 0.7 0 -0.55  0.7 0.7 0.7 0 -0.55  0.7 0.7 0.7 0 -0.55  0 0 0 0 1" />
            </filter>
            <rect width={w} height={h} filter={`url(#pg${seed}-${gseed})`} />
          </svg>
        </div>
        <div style={{ position: "absolute", inset: 0, boxShadow: "inset 0 0 0 1px rgba(0,0,0,0.35), inset 0 0 46px rgba(0,0,0,0.22)" }} />
        {children}
      </div>
      {tag && (
        <div style={{ position: "absolute", [tagRight ? "right" : "left"]: border + 20, bottom: -11, opacity: tagO, backgroundColor: TAG_PAPER, border: `1.5px solid ${INK}`, color: INK, fontFamily: mono, fontWeight: 500, fontSize: 17, letterSpacing: "0.22em", padding: "6px 12px 5px 15px", whiteSpace: "nowrap" }}>
          {tag}
        </div>
      )}
    </div>
  );
};

// a ring drawn by hand: a little uneven, does not quite close
function ringPath(cx: number, cy: number, rx: number, ry: number, rotDeg: number, seed: number) {
  const rot = (rotDeg * Math.PI) / 180;
  const pts: string[] = [];
  const n = 72;
  const a0 = -2.2;
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const a = a0 + u * (Math.PI * 2 + 0.42);
    const wob = 1 + 0.028 * Math.sin(a * 3 + seed) + 0.018 * Math.sin(a * 5 + seed * 2.3) + 0.055 * (u - 0.5);
    const x = Math.cos(a) * rx * wob;
    const y = Math.sin(a) * ry * wob;
    const X = cx + x * Math.cos(rot) - y * Math.sin(rot);
    const Y = cy + x * Math.sin(rot) + y * Math.cos(rot);
    pts.push(`${i === 0 ? "M" : "L"}${X.toFixed(1)} ${Y.toFixed(1)}`);
  }
  return pts.join(" ");
}

const MarkLabel: React.FC<{ x: number; y: number; text: string; o: number; anchor?: "left" | "center" }> = ({ x, y, text, o, anchor = "left" }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: `translate(${anchor === "center" ? "-50%" : "0"}, -50%)`, opacity: o, backgroundColor: "rgba(17,17,17,0.9)", color: CARD_WHITE, fontFamily: mono, fontWeight: 500, fontSize: 15, letterSpacing: "0.2em", padding: "5px 9px 4px 12px", whiteSpace: "nowrap", borderLeft: `3px solid ${PENCIL}` }}>{text}</div>
);

// ------------------------------------------------------------------ CH02 S03 bullock cart
export const BULLOCK_FRAMES = 720;
export const BullockCartCards: React.FC = () => {
  const frame = useCurrentFrame();
  const PW = 800;
  const AR = 1240 / 967;
  const PH = Math.round(PW / AR);
  const k = PW / 1600; // marks are placed in the 1600 x 1248 pixels of the cleaned photo
  const ring = useMemo(() => ringPath(298 * k, 428 * k, 272 * k, 168 * k, -17, 2.1), [k]);
  const ringP = interpolate(frame, [96, 122], [0, 1], { ...clamp, easing: inOut });
  const dishO = interpolate(frame, [118, 130], [0, 1], clamp);
  const cartO = interpolate(frame, [178, 190], [0, 1], clamp);
  const arrowP = interpolate(frame, [188, 206], [0, 1], { ...clamp, easing: inOut });
  const headP = interpolate(frame, [204, 212], [0, 1], clamp);
  const push = 1; // no push (2026-12-12)
  const later = interpolate(frame, [384, 420], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <ArchiveGround />
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "620px 530px" }}>
        <PhotoCard src="stills/ch02_bullock_print.jpg" cx={580} cy={528} w={PW} ar={AR} enter={10} seed={5} border={14} tilt={-0.5} tag="BENGALURU · 1985" grain={0.16}>
          <svg width={PW} height={PH} style={{ position: "absolute", left: 0, top: 0, opacity: 1 - 0.25 * later }}>
            <defs>
              <filter id="pencil" x="-10%" y="-10%" width="120%" height="120%">
                <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="4" result="t" />
                <feDisplacementMap in="SourceGraphic" in2="t" scale="2.2" xChannelSelector="R" yChannelSelector="G" />
              </filter>
            </defs>
            <g fill="none" stroke={PENCIL} strokeLinecap="round" strokeLinejoin="round" filter="url(#pencil)">
              <path d={ring} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ringP} opacity={ringP > 0 ? 0.95 : 0} />
              <path d={`M ${424 * k} ${1132 * k} C ${370 * k} ${1128 * k}, ${318 * k} ${1060 * k}, ${268 * k} ${930 * k}`} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arrowP} opacity={arrowP > 0 ? 0.95 : 0} />
              <path d={`M ${262 * k} ${976 * k} L ${268 * k} ${930 * k} L ${306 * k} ${958 * k}`} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - headP} opacity={headP > 0 ? 0.95 : 0} />
            </g>
          </svg>
          <MarkLabel x={300 * k} y={226 * k} text="SATELLITE DISH" o={dishO * (1 - 0.15 * later)} anchor="center" />
          <MarkLabel x={432 * k} y={1134 * k} text="BULLOCK CART" o={cartO * (1 - 0.15 * later)} />
        </PhotoCard>
        <PhotoCard src="stills/ch02_dish_roof.jpg" cx={1452} cy={306} w={520} ar={1400 / 889} enter={384} seed={8} tilt={0.9} tag="THE DISH, ON THE ROOF" />
        <PhotoCard src="stills/ch02_team.jpg" cx={1432} cy={752} w={520} ar={1400 / 984} enter={504} seed={13} tilt={-0.7} tag="THE TEAM, UNDER THE DISH" />
      </AbsoluteFill>
      <ArchiveVignette />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ CH04 S07 old streets, then the metro
// Commons has one street photograph of the city from the 1950s to 1980s (M.G. Road, 1950), so it carries the
// first half; two metro photos from October 2011 arrive after it. Sources: 01 Research\Images\CH04_S07_sources.txt
export const STREETS_FRAMES = 720;
export const OldStreetsCards: React.FC<{ marks?: boolean }> = ({ marks = true }) => {
  const frame = useCurrentFrame();
  const PW = 760;
  const AR = 1100 / 777;
  const PH = Math.round(PW / AR);
  const k = PW / 1100; // marks are placed in the 1100 x 777 pixels of the prepared photo
  const ring = useMemo(() => ringPath(524 * k, 630 * k, 64 * k, 86 * k, 6, 0.7), [k]);
  const carsO = interpolate(frame, [92, 104], [0, 1], clamp);
  const carsP = interpolate(frame, [102, 118], [0, 1], { ...clamp, easing: inOut });
  const carsHead = interpolate(frame, [116, 124], [0, 1], clamp);
  const ringP = interpolate(frame, [176, 198], [0, 1], { ...clamp, easing: inOut });
  const tickP = interpolate(frame, [196, 206], [0, 1], clamp);
  const bikeO = interpolate(frame, [204, 216], [0, 1], clamp);
  const push = 1; // no push (2026-12-12)
  const back1 = interpolate(frame, [306, 346], [0, 0.45], clamp) + interpolate(frame, [452, 490], [0, 0.2], clamp);
  const back2 = interpolate(frame, [452, 490], [0, 0.3], clamp);
  return (
    <AbsoluteFill>
      <ArchiveGround />
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "900px 540px" }}>
        <PhotoCard src="stills/ch04_mg_road_1950.jpg" cx={540} cy={520} w={PW} ar={AR} enter={10} seed={21} border={14} tilt={-0.6} tag="M.G. ROAD · 1950" dim={back1} grain={0.16}>
          {marks && (
            <>
              <svg width={PW} height={PH} style={{ position: "absolute", left: 0, top: 0 }}>
                <defs>
                  <filter id="pencil4" x="-10%" y="-10%" width="120%" height="120%">
                    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="9" result="t" />
                    <feDisplacementMap in="SourceGraphic" in2="t" scale="2.2" xChannelSelector="R" yChannelSelector="G" />
                  </filter>
                </defs>
                <g fill="none" stroke={PENCIL} strokeLinecap="round" strokeLinejoin="round" filter="url(#pencil4)">
                  <path d={`M ${905 * k} ${568 * k} C ${930 * k} ${580 * k}, ${946 * k} ${596 * k}, ${950 * k} ${622 * k}`} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - carsP} opacity={carsP > 0 ? 0.95 : 0} />
                  <path d={`M ${928 * k} ${604 * k} L ${950 * k} ${622 * k} L ${966 * k} ${598 * k}`} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - carsHead} opacity={carsHead > 0 ? 0.95 : 0} />
                  <path d={ring} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ringP} opacity={ringP > 0 ? 0.95 : 0} />
                  <path d={`M ${460 * k} ${668 * k} L ${384 * k} ${702 * k}`} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tickP} opacity={tickP > 0 ? 0.95 : 0} />
                </g>
              </svg>
              <MarkLabel x={748 * k} y={552 * k} text="A FEW CARS" o={carsO} />
              <MarkLabel x={156 * k} y={712 * k} text="A BICYCLE" o={bikeO} />
            </>
          )}
        </PhotoCard>
        <PhotoCard src="stills/ch04_metro_station_2011.jpg" cx={1600} cy={288} w={470} ar={1000 / 704} enter={312} seed={34} tilt={1.0} tag="BAIYAPPANAHALLI STATION" tagRight dim={back2} grain={0.16} />
        <PhotoCard src="stills/ch04_metro_train_2011.jpg" cx={1196} cy={604} w={500} ar={1100 / 1295} enter={456} seed={47} border={14} tilt={-0.4} tag="BAIYAPPANAHALLI · OCTOBER 2011" grain={0.16} />
      </AbsoluteFill>
      <ArchiveVignette />
    </AbsoluteFill>
  );
};

// ================================================================== registration
export const RegStills: React.FC = () => (
  <>
    <Composition id="CH02-S03-BullockCartCards" component={BullockCartCards} durationInFrames={BULLOCK_FRAMES} fps={24} width={W} height={H} />
    <Composition id="CH04-S07-OldStreetsCards" component={OldStreetsCards} durationInFrames={STREETS_FRAMES} fps={24} width={W} height={H} />
    <Composition id="CH05-S04a-OfficeWindowsDark" component={OfficeWindowsDark} durationInFrames={OFFICE_FRAMES} fps={24} width={W} height={H} />
    <Composition id="CH06-S07-FlyoverDuskPush" component={FlyoverDuskPush} durationInFrames={FLYOVER_FRAMES} fps={24} width={W} height={H} />
  </>
);
