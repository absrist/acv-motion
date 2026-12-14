// v2 of the Majestic 3D shot in a LEMMiNO-style "night map" look (ref: The Enduring Mystery of Jack the Ripper):
// dark warm-charcoal city, thin light edges, soft long shadows, one glowing accent, tilt-shift blur,
// drifting haze, grain + vignette, boxed callouts with leader lines, street names printed on the roads.
// Same motion as v1 (LakeToStation3D.tsx). Data: public/majestic/scene.json (prep_majestic_3d.py).
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, Easing, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { mono, sans } from "./theme";

export type Pt = [number, number];
export type Label = { name: string; x: number; y: number; a: number };
export type Scene = {
  lake: Pt[];
  paving: Pt[][];
  surround: { p: Pt[]; h: number }[];
  rise: { p: Pt[]; h: number; d: number }[];
  roads: { p: Pt[]; w: number }[];
  rail: { p: Pt[] }[];
  labels: Label[];
};

export const LAKE3D_NOIR_FRAMES = 288; // 12 s
const W = 1920;
const H = 1080;
const FOV = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// palette: ACV warm colours pushed into night
const N = {
  bg: "#12100E",
  ground: "#1D1A16",
  road: "#2B2722",
  rail: "#4A443C",
  block: "#2E2A25",
  edge: "#EFE6D6",
  rise: "#EFE6D6",
  riseEdge: "#1E1B18",
  mud: "#3A3027",
  paved: "#3B362F",
  water: "#1F4A6C",
  shore: "#8CC3EA",
  accent: "#E8693F", // warm rust, brightened for a dark frame
  text: "#EFE6D6",
  mute: "#8C8274",
};
const col = (h: string) => new THREE.Color(h);
const glow = (h: string, k: number) => new THREE.Color(h).multiplyScalar(k); // >1 so bloom picks it up

// ---------- geometry helpers ----------
export function shapeOf(p: Pt[]) {
  const s = new THREE.Shape();
  p.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
  s.closePath();
  return s;
}
function extrude(p: Pt[], h: number) {
  const g = new THREE.ExtrudeGeometry(shapeOf(p), { depth: h, bevelEnabled: false });
  g.rotateX(-Math.PI / 2);
  return g;
}
export function flat(p: Pt[], y: number) {
  const g = new THREE.ShapeGeometry(shapeOf(p));
  g.rotateX(-Math.PI / 2);
  g.translate(0, y, 0);
  return g;
}
export function ribbon(p: Pt[], w: number, y: number) {
  const pos: number[] = [];
  for (let i = 0; i < p.length - 1; i++) {
    const [x1, y1] = p[i];
    const [x2, y2] = p[i + 1];
    const L = Math.hypot(x2 - x1, y2 - y1) || 1;
    const nx = (-(y2 - y1) / L) * (w / 2);
    const ny = ((x2 - x1) / L) * (w / 2);
    const a = [x1 + nx, y, -(y1 + ny)];
    const b = [x1 - nx, y, -(y1 - ny)];
    const c = [x2 + nx, y, -(y2 + ny)];
    const d = [x2 - nx, y, -(y2 - ny)];
    pos.push(...a, ...b, ...c, ...c, ...b, ...d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
// dashed ribbon around a closed ring
export function dashRing(ring: Pt[], dash: number, gap: number, w: number, y: number) {
  const pts = [...ring, ring[0]];
  const parts: THREE.BufferGeometry[] = [];
  let cur: Pt[] = [];
  let on = true;
  let left = dash;
  for (let i = 0; i < pts.length - 1; i++) {
    let [ax, ay] = pts[i];
    const [bx, by] = pts[i + 1];
    let segL = Math.hypot(bx - ax, by - ay);
    if (on && cur.length === 0) cur.push([ax, ay]);
    while (segL > left) {
      const f = left / segL;
      const mx = ax + (bx - ax) * f;
      const my = ay + (by - ay) * f;
      if (on) {
        cur.push([mx, my]);
        if (cur.length > 1) parts.push(ribbon(cur, w, y));
        cur = [];
      } else cur = [[mx, my]];
      segL -= left;
      ax = mx;
      ay = my;
      on = !on;
      left = on ? dash : gap;
    }
    left -= segL;
    if (on) cur.push([bx, by]);
  }
  if (on && cur.length > 1) parts.push(ribbon(cur, w, y));
  return mergeGeometries(parts, false)!;
}
export function centroid(p: Pt[]): Pt {
  return [p.reduce((s, q) => s + q[0], 0) / p.length, p.reduce((s, q) => s + q[1], 0) / p.length];
}

// soft haze texture (seeded, so every render is identical)
function hazeTexture(seed: string) {
  const c = document.createElement("canvas");
  c.width = c.height = 512;
  const g = c.getContext("2d")!;
  for (let i = 0; i < 70; i++) {
    const x = random(`${seed}x${i}`) * 512;
    const y = random(`${seed}y${i}`) * 512;
    const r = 30 + random(`${seed}r${i}`) * 110;
    const grd = g.createRadialGradient(x, y, 0, x, y, r);
    grd.addColorStop(0, `rgba(239,230,214,${0.10 + random(`${seed}a${i}`) * 0.16})`);
    grd.addColorStop(1, "rgba(239,230,214,0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, 512, 512);
  }
  // fade the square's edges so the plane never shows a border
  const m = g.createRadialGradient(256, 256, 120, 256, 256, 256);
  m.addColorStop(0, "rgba(0,0,0,1)");
  m.addColorStop(1, "rgba(0,0,0,0)");
  g.globalCompositeOperation = "destination-in";
  g.fillStyle = m;
  g.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// street name drawn to a canvas, laid flat on the road
export function labelMesh(l: Label) {
  const fontPx = 64;
  const c = document.createElement("canvas");
  const g = c.getContext("2d")!;
  const font = `500 ${fontPx}px "${sans}"`;
  g.font = font;
  (g as unknown as { letterSpacing: string }).letterSpacing = "14px";
  const tw = Math.ceil(g.measureText(l.name).width) + 40;
  c.width = tw;
  c.height = 96;
  g.font = font;
  (g as unknown as { letterSpacing: string }).letterSpacing = "14px";
  g.fillStyle = "#EFE6D6";
  g.textBaseline = "middle";
  g.fillText(l.name, 20, 50);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const hWorld = 11; // metres
  const geo = new THREE.PlaneGeometry((tw / 96) * hWorld, hWorld);
  return { tex, geo, pos: [l.x, 0.6, -(l.name === "TANK BUND ROAD" ? l.y - 30 : l.y)] as [number, number, number], rot: [-Math.PI / 2, 0, l.a] as [number, number, number] };
}

// ---------- camera (shared by the 3D rig and the 2D callouts) ----------
export function camPos(frame: number) {
  const polar = interpolate(frame, [12, 120], [0.02, 0.92], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const radius = interpolate(frame, [0, LAKE3D_NOIR_FRAMES], [1750, 1080], { ...clamp, easing: Easing.out(Easing.quad) });
  const az = interpolate(frame, [0, LAKE3D_NOIR_FRAMES], [-0.18, 0.32], clamp);
  const r = radius * Math.sin(polar);
  return new THREE.Vector3(r * Math.sin(az), radius * Math.cos(polar), r * Math.cos(az));
}
export function projector(frame: number) {
  const cam = new THREE.PerspectiveCamera(FOV, W / H, 5, 8000);
  cam.position.copy(camPos(frame));
  cam.lookAt(0, 0, 0);
  cam.updateMatrixWorld();
  cam.updateProjectionMatrix();
  return (x: number, y: number, z: number) => {
    const v = new THREE.Vector3(x, y, z).project(cam);
    return { x: ((v.x + 1) / 2) * W, y: ((1 - v.y) / 2) * H };
  };
}

const CameraRig: React.FC<{ frame: number }> = ({ frame }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.copy(camPos(frame));
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
  }, [camera, frame]);
  return null;
};

// ---------- the 3D world ----------
const World: React.FC<{ s: Scene; frame: number }> = ({ s, frame }) => {
  const geo = useMemo(() => {
    const surround = mergeGeometries(s.surround.map((b) => extrude(b.p, b.h)), false)!;
    const surroundEdges = new THREE.EdgesGeometry(surround, 30);
    const roads = mergeGeometries(s.roads.map((r) => ribbon(r.p, r.w, 0.06)), false)!;
    const rail = mergeGeometries(s.rail.map((r) => ribbon(r.p, 1.6, 0.1)), false)!;
    const paving = mergeGeometries(s.paving.map((p) => flat(p, 0.14)), false)!;
    const pavingEdge = mergeGeometries(s.paving.map((p) => ribbon([...p, p[0]], 1.2, 0.2)), false)!;
    const lakeFlat = flat(s.lake, 0.04);
    const water = flat(s.lake, 0);
    const shore = ribbon([...s.lake, s.lake[0]], 2.6, 0.45);
    const shoreHalo = ribbon([...s.lake, s.lake[0]], 13, 0.42);
    const ghost = dashRing(s.lake, 14, 9, 2.6, 0.5);
    const ghostHalo = dashRing(s.lake, 14, 9, 11, 0.48);
    const maxd = Math.max(...s.rise.map((b) => b.d), 1);
    const rise = s.rise.map((b) => {
      const g = extrude(b.p, 1);
      const [cx, cy] = centroid(b.p);
      return { g, e: new THREE.EdgesGeometry(g, 30), h: b.h, delay: (b.d / maxd) * 42, cx, cy };
    });
    const labels = (s.labels || []).map(labelMesh);
    const haze = [hazeTexture("h1"), hazeTexture("h2")];
    return { surround, surroundEdges, roads, rail, paving, pavingEdge, lakeFlat, water, shore, shoreHalo, ghost, ghostHalo, rise, labels, haze };
  }, [s]);

  const drain = interpolate(frame, [96, 156], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillGround = interpolate(frame, [148, 186], [0, 1], clamp);
  const paveIn = interpolate(frame, [170, 192], [0, 1], clamp);
  const shoreOn = interpolate(frame, [4, 30, 132, 160], [0, 1, 1, 0], clamp);
  const ghostOn = interpolate(frame, [150, 178], [0, 1], clamp);
  const pulse = 0.82 + 0.18 * Math.sin(frame / 7);
  const labelsOn = interpolate(frame, [30, 70], [0, 0.62], clamp);
  const basin = col(N.mud).lerp(col(N.ground), fillGround);
  const waterScale = 1 - 0.8 * drain;
  const hazeOn = interpolate(frame, [0, 90, 200, 288], [0.9, 0.55, 0.4, 0.4], clamp);

  return (
    <>
      <color attach="background" args={[N.bg]} />
      <fog attach="fog" args={[N.bg, 1300, 3000]} />
      <hemisphereLight args={["#E9DCC6", "#2A231C", 0.55]} />
      <directionalLight
        position={[-520, 430, 300]}
        intensity={2.3}
        color="#FFE6C4"
        castShadow
        shadow-mapSize={[4096, 4096]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.6}
        shadow-camera-left={-900}
        shadow-camera-right={900}
        shadow-camera-top={900}
        shadow-camera-bottom={-900}
        shadow-camera-near={10}
        shadow-camera-far={2400}
      />

      {/* ground, roads, rail */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[7000, 7000]} />
        <meshLambertMaterial color={N.ground} />
      </mesh>
      <mesh geometry={geo.roads} receiveShadow>
        <meshLambertMaterial color={N.road} />
      </mesh>
      <mesh geometry={geo.rail} receiveShadow>
        <meshLambertMaterial color={N.rail} />
      </mesh>

      {/* street names on the roads */}
      {geo.labels.map((l, i) => (
        <mesh key={i} geometry={l.geo} position={l.pos} rotation={l.rot} renderOrder={2}>
          <meshBasicMaterial map={l.tex} transparent opacity={labelsOn} depthWrite={false} toneMapped={false} />
        </mesh>
      ))}

      {/* the dark city around the lake */}
      <mesh geometry={geo.surround} castShadow receiveShadow>
        <meshLambertMaterial color={N.block} />
      </mesh>
      <lineSegments geometry={geo.surroundEdges}>
        <lineBasicMaterial color={N.edge} transparent opacity={0.16} />
      </lineSegments>

      {/* lake bed, water, glowing shore */}
      <mesh geometry={geo.lakeFlat} receiveShadow>
        <meshLambertMaterial color={basin} />
      </mesh>
      {drain < 1 && (
        <mesh geometry={geo.water} position={[0, 0.25, 0]} scale={[waterScale, 1, waterScale]}>
          <meshLambertMaterial color={N.water} emissive={N.water} emissiveIntensity={0.3} transparent opacity={0.94 * (1 - drain * 0.9)} />
        </mesh>
      )}
      {shoreOn > 0 && (
        <>
          <mesh geometry={geo.shoreHalo}>
            <meshBasicMaterial color={N.shore} transparent opacity={0.16 * shoreOn} blending={THREE.AdditiveBlending} toneMapped={false} depthWrite={false} />
          </mesh>
          <mesh geometry={geo.shore}>
            <meshBasicMaterial color={glow(N.shore, 1.2)} transparent opacity={shoreOn} toneMapped={false} depthWrite={false} />
          </mesh>
        </>
      )}

      {/* bus station paving */}
      {paveIn > 0 && (
        <>
          <mesh geometry={geo.paving} receiveShadow>
            <meshLambertMaterial color={N.paved} transparent opacity={paveIn} />
          </mesh>
          <mesh geometry={geo.pavingEdge}>
            <meshBasicMaterial color={N.edge} transparent opacity={0.35 * paveIn} depthWrite={false} />
          </mesh>
        </>
      )}

      {/* the lost lake, kept as a dashed accent outline */}
      {ghostOn > 0 && (
        <>
          <mesh geometry={geo.ghostHalo} renderOrder={3}>
            <meshBasicMaterial color={N.accent} transparent opacity={0.2 * ghostOn * pulse} blending={THREE.AdditiveBlending} toneMapped={false} depthWrite={false} />
          </mesh>
          <mesh geometry={geo.ghost} renderOrder={4}>
            <meshBasicMaterial color={glow(N.accent, 1.15)} transparent opacity={ghostOn * pulse} toneMapped={false} depthWrite={false} />
          </mesh>
        </>
      )}

      {/* buildings rising where the water was: pale "clay" against the dark city */}
      {geo.rise.map((b, i) => {
        const t = interpolate(frame, [178 + b.delay, 178 + b.delay + 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        if (t <= 0) return null;
        const h = Math.max(0.01, b.h * t);
        return (
          <group key={i} scale={[1, h, 1]}>
            <mesh geometry={b.g} castShadow receiveShadow>
              <meshLambertMaterial color={N.rise} emissive={N.accent} emissiveIntensity={0.06} />
            </mesh>
            <lineSegments geometry={b.e}>
              <lineBasicMaterial color={N.riseEdge} transparent opacity={0.55} />
            </lineSegments>
          </group>
        );
      })}

      {/* drifting haze above the city */}
      <mesh position={[-300 + frame * 1.1, 230, -150]} rotation={[-Math.PI / 2, 0, 0.4]} renderOrder={5}>
        <planeGeometry args={[2400, 2400]} />
        <meshBasicMaterial map={geo.haze[0]} transparent opacity={0.5 * hazeOn} depthWrite={false} toneMapped={false} />
      </mesh>
      <mesh position={[420 - frame * 0.7, 320, 260]} rotation={[-Math.PI / 2, 0, -0.9]} renderOrder={5}>
        <planeGeometry args={[2600, 2600]} />
        <meshBasicMaterial map={geo.haze[1]} transparent opacity={0.4 * hazeOn} depthWrite={false} toneMapped={false} />
      </mesh>

    </>
  );
};

// ---------- 2D overlay pieces ----------
const Grain: React.FC<{ frame: number; amount: number }> = ({ frame, amount }) => {
  const seed = Math.floor(random(`n${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: amount, mixBlendMode: "screen", pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={`ng${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#ng${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

// LEMMiNO-style callout: dot on the place, thin leader line, dark box with a light border
const Callout: React.FC<{ at: { x: number; y: number }; dx: number; dy: number; title: string; sub?: string; show: number; color: string }> = ({ at, dx, dy, title, sub, show, color }) => {
  if (show <= 0) return null;
  const bx = at.x + dx;
  const by = at.y + dy;
  const lineT = Math.min(1, show * 1.6);
  const boxT = Math.max(0, Math.min(1, (show - 0.35) / 0.65));
  const ex = at.x + (bx - at.x) * lineT;
  const ey = at.y + (by - at.y) * lineT;
  return (
    <>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={at.x} cy={at.y} r={7 * Math.min(1, show * 3)} fill={color} />
        <circle cx={at.x} cy={at.y} r={16} fill="none" stroke={color} strokeWidth={1.5} opacity={0.6 * Math.min(1, show * 3)} />
        <line x1={at.x} y1={at.y} x2={ex} y2={ey} stroke={N.text} strokeWidth={1.5} opacity={0.85} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: bx,
          top: by,
          transform: `translate(0, -100%) translateY(${(1 - boxT) * 10}px)`,
          opacity: boxT,
          background: "rgba(18,16,14,0.86)",
          border: `1.5px solid rgba(239,230,214,0.85)`,
          padding: "14px 22px 13px",
          whiteSpace: "nowrap",
        }}
      >
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: "0.2em", color: N.text }}>{title}</div>
        {sub && <div style={{ fontFamily: mono, fontSize: 17, letterSpacing: "0.12em", color, marginTop: 6 }}>{sub}</div>}
      </div>
    </>
  );
};

// thin progress line at the top, nodes light up in order (LEMMiNO timeline bar, no dates)
const Steps: React.FC<{ frame: number }> = ({ frame }) => {
  const steps = [
    { t: 20, label: "LAKE" },
    { t: 150, label: "DRAINED" },
    { t: 215, label: "BUS STATION" },
  ];
  const x0 = 660;
  const x1 = 1260;
  const fill = interpolate(frame, [20, 150, 215], [0, 0.5, 1], clamp);
  const on = interpolate(frame, [6, 24], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 160, opacity: on }}>
      <svg width={W} height={160} style={{ position: "absolute" }}>
        <line x1={x0} y1={84} x2={x1} y2={84} stroke={N.text} strokeOpacity={0.25} strokeWidth={2} />
        <line x1={x0} y1={84} x2={x0 + (x1 - x0) * fill} y2={84} stroke={N.accent} strokeWidth={2} />
        {steps.map((s, i) => {
          const x = x0 + ((x1 - x0) * i) / (steps.length - 1);
          const lit = frame >= s.t;
          return <circle key={i} cx={x} cy={84} r={lit ? 7 : 5} fill={lit ? N.accent : N.bg} stroke={lit ? N.accent : N.mute} strokeWidth={2} />;
        })}
      </svg>
      {steps.map((s, i) => {
        const x = x0 + ((x1 - x0) * i) / (steps.length - 1);
        const lit = frame >= s.t;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: 104, transform: "translateX(-50%)", fontFamily: mono, fontSize: 16, letterSpacing: "0.18em", color: lit ? N.text : N.mute, whiteSpace: "nowrap" }}>
            {s.label}
          </div>
        );
      })}
    </div>
  );
};

export const LakeToStation3DNoir: React.FC = () => {
  const frame = useCurrentFrame();
  const [scene, setScene] = useState<Scene | null>(null);
  const [handle] = useState(() => delayRender("Loading Majestic scene + fonts"));
  useEffect(() => {
    Promise.all([
      fetch(staticFile("majestic/scene.json")).then((r) => r.json()),
      document.fonts.load(`500 64px "${sans}"`),
    ])
      .then(([j]) => {
        setScene(j);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [handle]);

  const proj = useMemo(() => projector(frame), [frame]);
  const lakeTop = useMemo(() => {
    if (!scene) return null;
    return scene.lake.reduce((a, b) => (b[1] > a[1] ? b : a));
  }, [scene]);

  const fadeIn = interpolate(frame, [0, 14], [0, 1], clamp);
  const calloutA = interpolate(frame, [22, 46, 168, 186], [0, 1, 1, 0], clamp);
  const calloutB = interpolate(frame, [214, 240], [0, 1], clamp);
  
  return (
    <AbsoluteFill style={{ backgroundColor: N.bg }}>
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <ThreeCanvas
          width={W}
          height={H}
          shadows
          gl={{ antialias: true }}
          camera={{ fov: FOV, near: 5, far: 8000, position: [0, 1750, 1] }}
        >
          <CameraRig frame={frame} />
          {scene && <World s={scene} frame={frame} />}
        </ThreeCanvas>
        {/* tilt-shift: blur the top and bottom of the frame, sharp band through the middle */}
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 470, backdropFilter: "blur(3.5px)", WebkitMaskImage: "linear-gradient(to bottom, black 0%, black 25%, transparent 100%)", maskImage: "linear-gradient(to bottom, black 0%, black 25%, transparent 100%)" }} />
        <div style={{ position: "absolute", left: 0, bottom: 0, width: W, height: 400, backdropFilter: "blur(4.5px)", WebkitMaskImage: "linear-gradient(to top, black 0%, black 30%, transparent 100%)", maskImage: "linear-gradient(to top, black 0%, black 30%, transparent 100%)" }} />
        {/* vignette + soft scrims so the type always reads */}
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 52%, rgba(18,16,14,0) 45%, rgba(10,9,8,0.82) 100%)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(18,16,14,0.78) 0px, rgba(18,16,14,0) 210px, rgba(18,16,14,0) 900px, rgba(18,16,14,0.7) 1080px)" }} />
        <Grain frame={frame} amount={0.07} />

        {scene && lakeTop && (
          <>
            <Callout at={proj(lakeTop[0] * 0.55, 0.5, -lakeTop[1] * 0.55)} dx={150} dy={-170} title="DHARMAMBUDHI LAKE" show={calloutA} color={N.shore} />
            <Callout at={proj(0, 14, 0)} dx={300} dy={-170} title="KEMPEGOWDA BUS STATION" sub="ON THE OLD LAKE BED" show={calloutB} color={N.accent} />
          </>
        )}
        <Steps frame={frame} />

        <div style={{ position: "absolute", left: 96, top: 70, fontFamily: sans, fontWeight: 500, fontSize: 20, letterSpacing: "0.3em", color: N.text, opacity: 0.85 }}>
          MAJESTIC
          <div style={{ fontFamily: mono, fontWeight: 400, fontSize: 16, letterSpacing: "0.2em", color: N.mute, marginTop: 6 }}>BENGALURU</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
