// Review round 2 (2026-12-11). See V2_BRIEF.md.
// The "archive look": news and archive footage never fills the frame. It sits in white-bordered boxes
// on a near-black, grainy stage (LEMMiNO's recipe, kept in colour).
//   ArchiveStage  dark stage: flat near-black, optional blurred dark copy of a clip, mottling, grain
//   ArchiveBox    one framed clip or picture: deckled white border, grainy glow, grade, grain, label tag
// Shots registered here:
//   CH00-S04-MontageBoxes   CH07-S04-FloodBoxes   CH07-S06-TankerBoxes
//   CH02-S06-TaxiBox        CH05-S02-LockdownBoxes   ARCH-StageSample (still)
// Clips: public/archive/*.mp4 (copies from 05 Videos\Archival Footage and AI Visuals).
// Grain tiles: public/archive/*.png from ACV-Tools\scripts\gfx_archive_grain.py.
// No channel names, logos or source lines on screen (user rule).
import React from "react";
import { AbsoluteFill, Composition, Easing, Freeze, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { mono } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const A = (f: string) => staticFile(`archive/${f}`);
export const ARC = { bg: "#0D0E10", white: "#F3F1EA", plate: "#0E0F11", dim: "rgba(243,241,234,0.62)" };

// ------------------------------------------------------------------ clips
export type ClipSpec = {
  src: string; // file in public/archive
  n: number; // usable frames (at 24 fps) before a cut or the end
  start?: number; // first frame to use
  xf?: number; // frames of dissolve when the clip loops (default 12)
  once?: boolean; // do not loop: hold the last frame
  zoom?: number; // fixed enlargement inside the box (to crop leftovers at an edge)
  origin?: string; // which corner the enlargement keeps, e.g. "100% 0%"
};
export type Grade = "cool" | "warm" | "none";
export type Label = { place: string; date: string };

// which clip frame(s) to show at shot time t: loops with a short dissolve so short clips repeat quietly
const loopFrames = (c: ClipSpec, t: number): { a: number; b: number | null; mix: number } => {
  const s = c.start ?? 0;
  const tt = Math.max(0, Math.floor(t));
  if (c.once) return { a: s + Math.min(tt, c.n - 1), b: null, mix: 1 };
  const xf = Math.min(c.xf ?? 12, Math.floor(c.n / 3));
  const period = c.n - xf;
  const cyc = Math.floor(tt / period);
  const p = tt % period;
  if (cyc > 0 && p < xf) return { a: s + period + p, b: s + p, mix: (p + 1) / (xf + 1) };
  return { a: s + p, b: null, mix: 1 };
};

const vid: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover" };
const ClipLayers: React.FC<{ clip: ClipSpec; t: number }> = ({ clip, t }) => {
  const { a, b, mix } = loopFrames(clip, t);
  return (
    <>
      <Freeze frame={a}>
        <OffthreadVideo muted src={A(clip.src)} style={vid} />
      </Freeze>
      {b !== null && (
        <Freeze frame={b}>
          <OffthreadVideo muted src={A(clip.src)} style={{ ...vid, opacity: mix }} />
        </Freeze>
      )}
    </>
  );
};

// ------------------------------------------------------------------ grade (kept in colour: softer, a little faded)
const gradeMatrix = (sat: number, con: number, gain: number[], lift: number[]) => {
  const L = [0.2126, 0.7152, 0.0722];
  const rows = [0, 1, 2].map((i) => {
    const row = [0, 1, 2].map((j) => (L[j] * (1 - sat) + (i === j ? sat : 0)) * con * gain[i]);
    const off = (0.5 - 0.5 * con) * gain[i] + lift[i];
    return [...row, 0, off].map((v) => v.toFixed(4)).join(" ");
  });
  return rows.join(" ") + " 0 0 0 1 0";
};
const GRADES: Record<Exclude<Grade, "none">, string> = {
  // melancholic: less colour, soft contrast, lifted blue-grey blacks, no warmth
  cool: gradeMatrix(0.72, 0.95, [0.93, 0.985, 1.04], [0.008, 0.018, 0.034]),
  // the warm part of the film: old-photo warmth, creamy highlights
  warm: gradeMatrix(0.98, 0.95, [1.05, 1.0, 0.9], [0.032, 0.022, 0.01]),
};

// ------------------------------------------------------------------ grain helpers
const tileShift = (frame: number, key: string, size: number) => `${Math.floor(random(`${key}x${frame}`) * size)}px ${Math.floor(random(`${key}y${frame}`) * size)}px`;

// ------------------------------------------------------------------ stage
// Active frame (user, 2026-12-12): nothing moves INSIDE a box. The life is in the stage and the frame around the
// pictures: a slow warm light drifting behind the boxes, floating dust motes, film grain on the dark (12 fps),
// and on each box a hairline outline that draws itself on, corner marks and a soft light that travels round it.
// Every movement here is a smooth function of time (no per-frame jitter).
const TAU = Math.PI * 2;
const MOTES = Array.from({ length: 54 }, (_, i) => {
  const z = random(`mz${i}`);
  return {
    x0: random(`mx${i}`) * 2000 - 40,
    y0: random(`my${i}`) * 1180,
    z,
    size: 1.1 + z * 2.6,
    speed: 0.12 + z * 0.3, // px a frame, upward
    drift: (random(`md${i}`) - 0.5) * 0.12, // px a frame, sideways
    sway: 5 + z * 12,
    period: 24 * (7 + random(`mp${i}`) * 7),
    ph: random(`mq${i}`) * TAU,
    o: 0.07 + z * 0.22,
  };
});

export const ArchiveStage: React.FC<{
  children?: React.ReactNode;
  bg?: { clip: ClipSpec; t: number; o?: number; grade?: Grade }; // heavily blurred dark copy of a clip behind the boxes
  grain?: number;
  light?: string; // colour of the drifting light behind the boxes (default warm ivory)
}> = ({ children, bg, grain = 1, light = "255,228,190" }) => {
  const frame = useCurrentFrame();
  const g12 = Math.floor(frame / 2); // stage grain refreshes 12 times a second, like film
  const lx = 50 + 16 * Math.sin((TAU * frame) / (24 * 23)) + 6 * Math.sin((TAU * frame) / (24 * 9.5) + 1.3);
  const ly = 46 + 9 * Math.sin((TAU * frame) / (24 * 31) + 0.7);
  return (
    <AbsoluteFill style={{ backgroundColor: ARC.bg }}>
      {/* grade filters, used by the boxes through filter: url(#arc-cool) */}
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs>
          {(Object.keys(GRADES) as (keyof typeof GRADES)[]).map((g) => (
            <filter key={g} id={`arc-${g}`} colorInterpolationFilters="sRGB" x="0" y="0" width="1" height="1">
              <feColorMatrix type="matrix" values={GRADES[g]} />
            </filter>
          ))}
        </defs>
      </svg>
      {/* make sure the tiles are loaded before a frame is taken */}
      <div style={{ position: "absolute", width: 1, height: 1, overflow: "hidden", opacity: 0 }}>
        {["grain_grey.png", "grain_mask.png", "mottle.png", "dust.png"].map((f) => (
          <Img key={f} src={A(f)} />
        ))}
      </div>
      {bg && (bg.o ?? 1) > 0.001 && (
        <div style={{ position: "absolute", left: -96, top: -54, width: 480, height: 270, transformOrigin: "0 0", transform: "scale(4.4)", opacity: bg.o ?? 1, filter: `${bg.grade && bg.grade !== "none" ? `url(#arc-${bg.grade}) ` : ""}blur(20px) saturate(0.7) brightness(0.28)` }}>
          <ClipLayers clip={bg.clip} t={bg.t} />
        </div>
      )}
      {/* a slow pool of warm light wandering behind the boxes */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 55% 60% at ${lx.toFixed(2)}% ${ly.toFixed(2)}%, rgba(${light},0.075) 0%, rgba(${light},0.03) 45%, rgba(${light},0) 75%)` }} />
      {/* large soft mottling, drifting very slowly: the black is not perfectly even */}
      <AbsoluteFill style={{ backgroundImage: `url(${A("mottle.png")})`, backgroundSize: "1536px 1536px", backgroundPosition: `${(-frame * 0.12).toFixed(2)}px ${(-frame * 0.05).toFixed(2)}px`, opacity: 0.035 }} />
      {/* fixed dust and film grain on the dark only (pictures keep their own, still grain) */}
      <AbsoluteFill style={{ backgroundImage: `url(${A("dust.png")})`, backgroundSize: "1024px 1024px", opacity: 0.08 }} />
      <AbsoluteFill style={{ backgroundImage: `url(${A("grain_grey.png")})`, backgroundPosition: tileShift(g12, "sg", 512), opacity: 0.05 * grain }} />
      <AbsoluteFill style={{ backgroundImage: `url(${A("grain_grey.png")})`, backgroundPosition: tileShift(g12, "so", 512), mixBlendMode: "overlay", opacity: 0.06 * grain }} />
      {/* floating dust motes, nearer ones bigger, brighter and sharper */}
      <AbsoluteFill>
        {MOTES.map((m, i) => {
          const y = ((((m.y0 - frame * m.speed) % 1180) + 1180) % 1180) - 50;
          const x = m.x0 + frame * m.drift + m.sway * Math.sin((TAU * frame) / m.period + m.ph);
          const tw = 0.75 + 0.25 * Math.sin((TAU * frame) / (m.period * 0.6) + m.ph * 2);
          return (
            <div key={i} style={{ position: "absolute", left: x, top: y, width: m.size * 3, height: m.size * 3, marginLeft: -m.size * 1.5, marginTop: -m.size * 1.5, borderRadius: "50%", background: `radial-gradient(circle, rgba(250,244,230,${(m.o * tw).toFixed(3)}) 0%, rgba(250,244,230,${(m.o * tw * 0.35).toFixed(3)}) 35%, rgba(250,244,230,0) 70%)`, filter: m.z < 0.4 ? `blur(${((0.4 - m.z) * 3).toFixed(2)}px)` : undefined }} />
          );
        })}
      </AbsoluteFill>
      {/* soft vignette on the stage */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)" }} />
      {children}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ border
// White border as one rough-edged shape: outer edge deckled (small jitter, slow wobble, a few nicks), inner edge a little rough.
const roughLoop = (w: number, h: number, inset: number, amp: number, seed: string) => {
  const step = 5;
  const sides: [number, number, number, number, number][] = [
    [inset, inset, 1, 0, w - 2 * inset],
    [w - inset, inset, 0, 1, h - 2 * inset],
    [w - inset, h - inset, -1, 0, w - 2 * inset],
    [inset, h - inset, 0, -1, h - 2 * inset],
  ];
  const pts: string[] = [];
  sides.forEach(([x0, y0, dx, dy, len], si) => {
    const n = Math.max(2, Math.round(len / step));
    const ph = random(`${seed}p${si}`) * 6.28;
    for (let k = 0; k < n; k++) {
      const d = (k / n) * len;
      let j = (random(`${seed}-${si}-${k}`) - 0.5) * 1.5 * amp + (Math.sin(d * 0.043 + ph) * 0.55 + Math.sin(d * 0.21 + ph * 2) * 0.3) * amp;
      if (random(`${seed}n${si}-${k}`) < 0.03) j += amp * (0.8 + random(`${seed}m${si}-${k}`) * 1.4);
      const x = x0 + dx * d - dy * j;
      const y = y0 + dy * d + dx * j;
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
  });
  return `M${pts.join("L")}Z`;
};

// ------------------------------------------------------------------ box
const ioCubic = Easing.inOut(Easing.cubic);
const ioSine = Easing.inOut(Easing.sin);
const ARRIVE = 12; // frames: the box fades in, it does not move
const SWAP = 12; // frames: a new picture dissolves in over the old one

type Swap = { at: number; clip: ClipSpec; label?: Label; grade?: Grade };
export const ArchiveBox: React.FC<{
  id: string; // unique per box (filter ids, random seeds)
  x: number;
  y: number;
  w: number; // outer size, border included
  h: number;
  at?: number; // frame the box appears (fades in; its outline then draws itself on)
  clip?: ClipSpec;
  img?: string; // or a still picture in public/archive
  content?: React.ReactNode; // or any still content, drawn at the picture size (e.g. a sequence of stills)
  label?: Label;
  grade?: Grade;
  border?: number;
  grain?: number; // still grain on the picture itself (old or poor footage gets a little more)
  push?: number; // no longer used: nothing moves inside a box (kept so older shots still compile)
  pushOver?: number;
  clipOffset?: number; // start the clip this many frames in
  swap?: Swap | Swap[]; // the picture is replaced by a short dissolve (one, or a chain in time order)
  fontSize?: number;
  empty?: boolean; // no picture (look sample)
  frameFx?: boolean; // hairline, corner marks and travelling light (default on)
}> = ({ id, x, y, w, h, at = 0, clip, img, content, label, grade = "cool", border = 13, grain = 0.09, clipOffset = 0, swap, fontSize = 17, empty, frameFx = true }) => {
  const frame = useCurrentFrame();
  const t = frame - at;
  if (t < 0) return null;

  const o = ioSine(interpolate(t, [0, ARRIVE], [0, 1], clamp));
  const pw = w - 2 * border;
  const ph = h - 2 * border;

  // swaps: each new picture dissolves in on top of the one before; nothing slides
  const seq: { at: number; clip?: ClipSpec; label?: Label; grade: Grade }[] = [{ at, clip, label, grade }, ...(swap ? (Array.isArray(swap) ? swap : [swap]) : []).map((s) => ({ ...s, grade: s.grade ?? grade }))];
  let k = 0;
  for (let j = 1; j < seq.length; j++) if (frame >= seq[j].at) k = j;
  const st = k > 0 ? frame - seq[k].at : -1;
  const sMix = k > 0 ? ioSine(interpolate(st, [0, SWAP], [0, 1], clamp)) : 1;
  const mixing = k > 0 && st < SWAP;
  // label: the newest one given so far (it changes half-way through the dissolve)
  const labelAt = (j: number) => { for (let q = j; q >= 0; q--) if (seq[q].label) return seq[q].label; return undefined; };

  const picture = (c: ClipSpec | undefined, tt: number, g: Grade) => (
    <div style={{ position: "absolute", inset: 0, filter: g === "none" ? undefined : `url(#arc-${g})` }}>
      <div style={{ position: "absolute", inset: 0, transform: c?.zoom ? `scale(${c.zoom})` : undefined, transformOrigin: c?.origin ?? "50% 50%" }}>
        {c ? <ClipLayers clip={c} t={tt + clipOffset} /> : img ? <Img src={A(img)} style={vid} /> : content ?? null}
      </div>
    </div>
  );

  const labChanges = mixing && labelAt(k) !== labelAt(k - 1);
  const lab = mixing && st < SWAP / 2 ? labelAt(k - 1) : labelAt(k);
  const labO = labChanges ? Math.min(1, Math.abs(st - SWAP / 2) / (SWAP / 2)) : 1;
  const labIn = ioSine(interpolate(t, [ARRIVE, ARRIVE + 10], [0, 1], clamp));

  // the active frame around the box
  const gap = Math.max(9, Math.round(border * 0.8)); // hairline sits this far outside the white border
  const hw = w + 2 * gap;
  const hh = h + 2 * gap;
  const per = 2 * (hw + hh);
  const draw = ioCubic(interpolate(t, [4, 34], [0, 1], clamp));
  const corner = ioSine(interpolate(t, [20, 36], [0, 1], clamp));
  const lapFrames = 24 * 11; // the travelling light goes round once in 11 s
  const sheenPos = (random(`sh${id}`) * per + (t / lapFrames) * per) % per;
  const sheenO = ioSine(interpolate(t, [30, 50], [0, 1], clamp));
  const breathe = 0.9 + 0.1 * Math.sin((TAU * frame) / (24 * 6.5) + random(`br${id}`) * TAU);
  const cl = Math.min(30, Math.round(Math.min(w, h) * 0.06)); // corner mark length
  const rect = `M${gap * -1 + 0.5},${-gap + 0.5}H${w + gap - 0.5}V${h + gap - 0.5}H${-gap + 0.5}Z`;

  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o }}>
      {/* soft white outer glow, broken into grain by a fixed noise mask; it breathes very slowly */}
      <div style={{ position: "absolute", inset: -170, opacity: breathe, WebkitMaskImage: `url(${A("grain_mask.png")})`, maskImage: `url(${A("grain_mask.png")})`, WebkitMaskSize: "512px 512px", maskSize: "512px 512px", WebkitMaskPosition: tileShift(0, `gm${id}`, 512), maskPosition: tileShift(0, `gm${id}`, 512) }}>
        <div style={{ position: "absolute", inset: 172, boxShadow: "0 0 18px 2px rgba(255,255,255,0.18), 0 0 60px 10px rgba(255,255,255,0.11), 0 0 130px 30px rgba(255,255,255,0.06)" }} />
      </div>
      {/* a soft shadow under the box so it sits on the stage */}
      <div style={{ position: "absolute", inset: 0, boxShadow: "0 22px 60px rgba(0,0,0,0.55)" }} />
      {/* the picture: still, no push, no weave */}
      <div style={{ position: "absolute", left: border - 1, top: border - 1, width: pw + 2, height: ph + 2, overflow: "hidden", backgroundColor: empty ? "#17181B" : "#0A0A0B" }}>
        {!empty && (
          <>
            {mixing && <div style={{ position: "absolute", inset: 0 }}>{picture(seq[k - 1].clip, frame - seq[k - 1].at, seq[k - 1].grade)}</div>}
            <div style={{ position: "absolute", inset: 0, opacity: mixing ? sMix : 1 }}>{picture(seq[k].clip, k === 0 ? t : st, seq[k].grade)}</div>
          </>
        )}
        {/* its own grain, still (a print texture, not a flicker) */}
        {grain > 0 && <div style={{ position: "absolute", inset: 0, backgroundImage: `url(${A("grain_grey.png")})`, backgroundPosition: tileShift(0, `bg${id}`, 512), mixBlendMode: "overlay", opacity: grain * 0.85 }} />}
        {/* soft falloff to the corners and a thin dark line where picture meets border */}
        <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 66%, rgba(0,0,0,0.2) 100%)" }} />
        <div style={{ position: "absolute", inset: 0, boxShadow: "inset 0 0 0 2px rgba(0,0,0,0.35), inset 0 0 14px rgba(0,0,0,0.22)" }} />
      </div>
      {/* deckled white border */}
      <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <defs>
          <filter id={`sheen-${id}`} x="-10%" y="-10%" width="120%" height="120%">
            <feGaussianBlur stdDeviation="2.4" />
          </filter>
        </defs>
        <path d={roughLoop(w, h, 0, 1.5, `o${id}`) + roughLoop(w, h, border, 0.7, `i${id}`)} fill={ARC.white} fillRule="evenodd" />
        {frameFx && (
          <g fill="none">
            {/* hairline outline, drawn on when the box arrives */}
            <path d={rect} stroke={ARC.white} strokeOpacity={0.26} strokeWidth={1.1} strokeDasharray={`${per} ${per}`} strokeDashoffset={per * (1 - draw)} />
            {/* a soft light travelling round the hairline */}
            {sheenO > 0 && (
              <>
                <path d={rect} stroke={ARC.white} strokeOpacity={0.5 * sheenO} strokeWidth={3} strokeDasharray={`170 ${per - 170}`} strokeDashoffset={-sheenPos} strokeLinecap="round" filter={`url(#sheen-${id})`} />
                <path d={rect} stroke={ARC.white} strokeOpacity={0.75 * sheenO} strokeWidth={1.2} strokeDasharray={`70 ${per - 70}`} strokeDashoffset={-(sheenPos + 50)} strokeLinecap="round" />
              </>
            )}
            {/* corner marks */}
            <g stroke={ARC.white} strokeOpacity={0.8 * corner} strokeWidth={1.8} strokeLinecap="square">
              {[
                [-gap, -gap, 1, 1],
                [w + gap, -gap, -1, 1],
                [w + gap, h + gap, -1, -1],
                [-gap, h + gap, 1, -1],
              ].map(([cx, cy, sx, sy], k) => (
                <path key={k} d={`M${cx + sx * cl * corner},${cy}H${cx}V${cy + sy * cl * corner}`} />
              ))}
            </g>
          </g>
        )}
      </svg>
      {/* label plate straddling the bottom border: PLACE, then DATE */}
      {lab && (
        <div style={{ position: "absolute", left: "50%", bottom: border / 2, transform: "translate(-50%, 50%)", opacity: labIn * labO, backgroundColor: ARC.plate, border: `1.5px solid ${ARC.white}`, padding: `${Math.round(fontSize * 0.36)}px ${Math.round(fontSize * 0.78)}px ${Math.round(fontSize * 0.3)}px ${Math.round(fontSize * 0.98)}px`, fontFamily: mono, fontWeight: 500, fontSize, lineHeight: 1.15, letterSpacing: "0.2em", whiteSpace: "nowrap", color: ARC.white }}>
          {lab.place}
          <span style={{ color: ARC.dim, margin: "0 0.35em" }}>·</span>
          <span style={{ color: ARC.dim }}>{lab.date}</span>
        </div>
      )}
    </div>
  );
};

// ------------------------------------------------------------------ the clips (lengths checked with ffprobe; n stops before any cut)
const K = {
  jamDay: { src: "CH00_S04_news_orr_jam_day_deccanherald_v1.mp4", n: 122, zoom: 1.3, origin: "100% 0%" }, // cut at 124; zoom crops a signboard bottom left
  jamNight: { src: "CH00_S04_news_orr_jam_night_deccanherald_v1.mp4", n: 108 },
  jamHeli: { src: "CH00_S04_yt_orr_jam_helicopter_close_2016_hirenkalathiya_v1.mp4", n: 258, xf: 24 }, // YouTube, Hiren Kalathiya, July 2016 (credit in the description)
  tanker: { src: "CH00_S04_news_tanker_2024_ani_v1.mp4", n: 45, once: true } /* 1.9 s only: plays once, then holds */,
  queue: { src: "CH00_S04_news_water_queue_2024_indiacom_v1.mp4", n: 64, xf: 10 },
  aerial: { src: "CH07_S04_news_flood_aerial_sep2022_republic_v1.mp4", n: 303, xf: 24 },
  corridor: { src: "CH07_S04_news_flood_corridor_sep2022_ndtv_v1.mp4", n: 113, zoom: 1.1, origin: "100% 0%" }, // zoom crops a yellow graphic bottom left
  waterRoad: { src: "CH07_S04_news_flood_water_over_road_sep2022_ndtv_v1.mp4", n: 173 },
  cans: { src: "CH07_S06_news_filling_cans_2024_ani_v1.mp4", n: 99 },
  pots: { src: "CH07_S06_news_pots_at_tap_2024_indiacom_v1.mp4", n: 71 }, // a presenter cuts in at frame 73
  taxi: { src: "CH02_S06_bangalore_1999_taxi_ride_1440x1080_v1_first34s.mp4", n: 780, start: 20, once: true, zoom: 1.12, origin: "50% 85%" }, // zoom crops the windscreen sticker and edge noise
  orr: { src: "CH05_S02a_orr_empty_lockdown_v1.mp4", n: 214, xf: 30 },
  church: { src: "CH05_S02b_mg_road_empty_lockdown_v1.mp4", n: 214, xf: 30 },
  drone: { src: "CH05_S02c_news_lockdown_drone_flyover_2020_publictv_crop_v1.mp4", n: 213, xf: 20, zoom: 1.06, origin: "50% 100%" },
} satisfies Record<string, ClipSpec>;

// ------------------------------------------------------------------ CH00 S04: cold open montage, 2x2 grid (24 s)
export const MONTAGE_FRAMES = 576;
export const MontageBoxes: React.FC = () => {
  const f = useCurrentFrame();
  // grid sits to the right; the left band stays clear for a fact card (card is at left 96, bottom 96)
  const W = 576, H = 324, G = 46, X0 = 640, Y0 = 194; // gaps leave room for the outlines (2026-12-12)
  const cell = (c: number, r: number) => ({ x: X0 + c * (W + G), y: Y0 + r * (H + G), w: W, h: H });
  return (
    <ArchiveStage bg={{ clip: K.jamDay, t: f, o: interpolate(f, [10, 40], [0, 0.85], clamp), grade: "cool" }}>
      <ArchiveBox id="m1" {...cell(0, 0)} at={10} clip={K.jamDay} label={{ place: "OUTER RING ROAD", date: "SEPTEMBER 2023" }} fontSize={15} />
      <ArchiveBox id="m2" {...cell(1, 0)} at={62} clip={K.jamHeli} label={{ place: "OUTER RING ROAD", date: "JULY 2016" }} fontSize={15} swap={{ at: 524, clip: K.tanker, label: { place: "BENGALURU", date: "MARCH 2024" } }} />
      <ArchiveBox id="m3" {...cell(0, 1)} at={114} clip={K.aerial} clipOffset={60} label={{ place: "BENGALURU", date: "SEPTEMBER 2022" }} fontSize={15} />
      <ArchiveBox id="m4" {...cell(1, 1)} at={166} clip={K.queue} label={{ place: "BENGALURU", date: "MARCH 2024" }} fontSize={15} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH07 S04: floods, one large + two stacked (30 s)
export const FLOOD_FRAMES = 720;
const bigAndColumn = (f: number, moveAt: number) => {
  const W = 1152, H = 648;
  void f; void moveAt; // no slide any more (user, 2026-12-12): the big box starts where it ends
  const bx = 93;
  const cw = 528, ch = 297, cx = 93 + W + 54, cy = (1080 - H) / 2; // gaps leave room for the outlines (2026-12-12)
  return { big: { x: bx, y: cy, w: W, h: H }, top: { x: cx, y: cy, w: cw, h: ch }, bottom: { x: cx, y: cy + H - ch, w: cw, h: ch }, cx, cy, cw, ch, H };
};
export const FloodBoxes: React.FC = () => {
  const f = useCurrentFrame();
  const L = bigAndColumn(f, 206);
  return (
    <ArchiveStage bg={{ clip: K.aerial, t: f, o: interpolate(f, [8, 40], [0, 1], clamp), grade: "cool" }}>
      <ArchiveBox id="f1" {...L.big} at={8} border={14} clip={K.aerial} label={{ place: "OUTER RING ROAD", date: "5 SEPTEMBER 2022" }} fontSize={19} />
      <ArchiveBox id="f2" {...L.top} at={250} clip={K.waterRoad} label={{ place: "OUTER RING ROAD", date: "SEPTEMBER 2022" }} fontSize={14} />
      <ArchiveBox id="f3" {...L.bottom} at={396} clip={K.corridor} label={{ place: "OUTER RING ROAD", date: "SEPTEMBER 2022" }} fontSize={14} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH07 S06: tankers, two side by side, staggered (14 s)
export const TANKER_FRAMES = 336;
export const TankerBoxes: React.FC = () => {
  const f = useCurrentFrame();
  const W = 850, H = 478;
  return (
    <ArchiveStage bg={{ clip: K.cans, t: f, o: interpolate(f, [8, 40], [0, 0.9], clamp), grade: "cool" }}>
      <ArchiveBox id="t1" x={88} y={250} w={W} h={H} at={8} clip={K.cans} label={{ place: "BENGALURU", date: "MARCH 2024" }} fontSize={17} pushOver={336} />
      <ArchiveBox id="t2" x={982} y={352} w={W} h={H} at={64} clip={K.pots} label={{ place: "BENGALURU", date: "MARCH 2024" }} fontSize={17} pushOver={336} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH02 S06: 1999 taxi ride, one 4:3 box, warm (30 s)
export const TAXI_FRAMES = 720;
export const TaxiBox: React.FC = () => {
  const f = useCurrentFrame();
  const H = 842, B = 14, W = Math.round(((H - 2 * B) * 4) / 3) + 2 * B;
  return (
    <ArchiveStage bg={{ clip: K.taxi, t: f, o: interpolate(f, [8, 40], [0, 1], clamp), grade: "warm" }}>
      <ArchiveBox id="x1" x={(1920 - W) / 2} y={(1080 - H) / 2} w={W} h={H} at={8} border={B} clip={K.taxi} grade="warm" grain={0.1} label={{ place: "BENGALURU", date: "JANUARY 1999" }} fontSize={20} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH05 S02: lockdown, large + second + small low-res box (30 s)
export const LOCKDOWN_FRAMES = 720;
export const LockdownBoxes: React.FC = () => {
  const f = useCurrentFrame();
  const L = bigAndColumn(f, 216);
  const sw = 422, sh = 237;
  return (
    <ArchiveStage bg={{ clip: K.orr, t: f, o: interpolate(f, [8, 40], [0, 1], clamp), grade: "cool" }}>
      <ArchiveBox id="l1" {...L.big} at={8} border={14} clip={K.orr} label={{ place: "OUTER RING ROAD", date: "22 MARCH 2020" }} fontSize={19} />
      <ArchiveBox id="l2" {...L.top} at={262} clip={K.church} label={{ place: "CHURCH STREET", date: "MARCH 2020" }} fontSize={14} />
      <ArchiveBox id="l3" x={L.cx + L.cw - sw} y={L.cy + L.H - sh} w={sw} h={sh} at={420} border={12} clip={K.drone} grain={0.1} label={{ place: "BENGALURU", date: "LOCKDOWN, 2020" }} fontSize={13} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ look sample: the stage with one empty frame
export const StageSample: React.FC = () => (
  <ArchiveStage>
    <ArchiveBox id="s1" x={346} y={194} w={1229} h={691} at={-40} border={14} empty label={{ place: "PLACE", date: "DATE" }} fontSize={19} />
  </ArchiveStage>
);

const size = { fps: 24, width: 1920, height: 1080 };
export const RegArchive: React.FC = () => (
  <>
    <Composition id="CH00-S04-MontageBoxes" component={MontageBoxes} durationInFrames={MONTAGE_FRAMES} {...size} />
    <Composition id="CH07-S04-FloodBoxes" component={FloodBoxes} durationInFrames={FLOOD_FRAMES} {...size} />
    <Composition id="CH07-S06-TankerBoxes" component={TankerBoxes} durationInFrames={TANKER_FRAMES} {...size} />
    <Composition id="CH02-S06-TaxiBox" component={TaxiBox} durationInFrames={TAXI_FRAMES} {...size} />
    <Composition id="CH05-S02-LockdownBoxes" component={LockdownBoxes} durationInFrames={LOCKDOWN_FRAMES} {...size} />
    <Composition id="ARCH-StageSample" component={StageSample} durationInFrames={48} {...size} />
  </>
);
