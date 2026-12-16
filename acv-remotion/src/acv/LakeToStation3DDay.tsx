// v3 of the Majestic 3D shot: the ACV "day" look for 3D maps (user's choice, 2026-12-11).
// Daylight, bevelled buildings (soft polished edges instead of ink lines), matte or glossy finish,
// lake and boundary lines as clean matte strokes with a minimal outer glow.
// Same motion and timing as v1/v2. Helpers shared with LakeToStation3DNoir.tsx.
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, Easing, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { mono, sans } from "./theme";
import { camPos, centroid, dashRing, flat, projector, ribbon, shapeOf, type Label, type Pt, type Scene } from "./LakeToStation3DNoir";

export const LAKE3D_DAY_FRAMES = 288;
const W = 1920;
const H = 1080;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export type Finish = "matte" | "glossy";

const D = {
  bg: "#E9E4DA",
  ground: "#CFC6B6",
  road: "#ECE6DB",
  rail: "#B9B0A1",
  block: "#F7F4EF",
  rise: "#CDCAC3", // concrete: the new buildings on the lake bed
  tree: "#9FB489",
  mud: "#A9A498",
  paved: "#E3DFD7",
  water: "#6D9EBF",
  shore: "#3D7598",
  shoreGlow: "#A8CDE4",
  accent: "#B4502F",
  accentGlow: "#EDB49C",
  ink: "#1E1B18",
  mute: "#6B6257",
};

// extrusion with a small rounded bevel, base on the ground, top at h
function bevelExtrude(p: Pt[], h: number) {
  const t = Math.min(0.7, h * 0.08);
  const g = new THREE.ExtrudeGeometry(shapeOf(p), {
    depth: Math.max(0.2, h - 2 * t),
    bevelEnabled: true,
    bevelThickness: t,
    bevelSize: t,
    bevelOffset: -t,
    bevelSegments: 2,
    curveSegments: 2,
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, t, 0);
  return g;
}

function dayLabel(l: Label) {
  const fontPx = 64;
  const c = document.createElement("canvas");
  const g = c.getContext("2d")!;
  const font = `500 ${fontPx}px "${sans}"`;
  const setup = () => {
    g.font = font;
    (g as unknown as { letterSpacing: string }).letterSpacing = "14px";
  };
  setup();
  const tw = Math.ceil(g.measureText(l.name).width) + 40;
  c.width = tw;
  c.height = 96;
  setup();
  g.fillStyle = D.mute;
  g.textBaseline = "middle";
  g.fillText(l.name, 20, 50);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const hWorld = 11;
  const y = l.name === "TANK BUND ROAD" ? l.y - 30 : l.y;
  return { tex, geo: new THREE.PlaneGeometry((tw / 96) * hWorld, hWorld), pos: [l.x, 0.6, -y] as [number, number, number], rot: [-Math.PI / 2, 0, l.a] as [number, number, number] };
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

// soft studio-sky reflections: gives matte surfaces a gentle fill and glossy ones their sheen
const Env: React.FC<{ intensity: number }> = ({ intensity }) => {
  const { gl, scene } = useThree();
  useLayoutEffect(() => {
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.toneMappingExposure = 0.95;
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = intensity;
    return () => {
      env.dispose();
      pm.dispose();
    };
  }, [gl, scene, intensity]);
  return null;
};

// a matte stroke with a minimal outer glow (wide, faint strip under a thin solid one)
const GlowStroke: React.FC<{ core: THREE.BufferGeometry; halo: THREE.BufferGeometry; color: string; glowColor: string; opacity: number; order?: number }> = ({ core, halo, color, glowColor, opacity, order = 3 }) =>
  opacity <= 0 ? null : (
    <>
      <mesh geometry={halo} renderOrder={order}>
        <meshBasicMaterial color={glowColor} transparent opacity={0.38 * opacity} depthWrite={false} toneMapped={false} />
      </mesh>
      <mesh geometry={core} renderOrder={order + 1}>
        <meshBasicMaterial color={color} transparent opacity={opacity} depthWrite={false} toneMapped={false} />
      </mesh>
    </>
  );

// fine concrete grain: speckle, soft blotches and a few faint pour lines. UVs are in metres, so one tile = 90 m.
function concreteTexture() {
  const S = 512;
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  g.fillStyle = "#F6F5F2";
  g.fillRect(0, 0, S, S);
  for (let i = 0; i < 46; i++) {
    const x = random(`cbx${i}`) * S;
    const y = random(`cby${i}`) * S;
    const r = 30 + random(`cbr${i}`) * 90;
    const dark = random(`cbd${i}`) > 0.45;
    for (const ox of [-S, 0, S])
      for (const oy of [-S, 0, S]) {
        const grd = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r);
        grd.addColorStop(0, dark ? "rgba(90,86,78,0.03)" : "rgba(255,255,255,0.05)");
        grd.addColorStop(1, "rgba(0,0,0,0)");
        g.fillStyle = grd;
        g.fillRect(0, 0, S, S);
      }
  }
  const img = g.getImageData(0, 0, S, S);
  for (let i = 0; i < S * S; i++) {
    const n = (random(`cs${i}`) - 0.5) * 22;
    img.data[i * 4] += n;
    img.data[i * 4 + 1] += n;
    img.data[i * 4 + 2] += n;
  }
  g.putImageData(img, 0, 0);
  g.strokeStyle = "rgba(80,76,70,0.10)";
  g.lineWidth = 1;
  for (let i = 0; i < 5; i++) {
    const y = Math.round(random(`cl${i}`) * S) + 0.5;
    g.beginPath();
    g.moveTo(0, y);
    g.lineTo(S, y);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(1 / 70, 1 / 70);
  t.anisotropy = 8;
  return t;
}

// soft round trees (instanced). They shrink away, nearest the lake first, as the station rises.
const Trees: React.FC<{ trees: Tree[]; frame: number }> = ({ trees, frame }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 2), []);
  const range = useMemo(() => {
    const ds = trees.map((t) => t.d);
    return [Math.min(...ds), Math.max(...ds)];
  }, [trees]);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    const o = new THREE.Object3D();
    const col = new THREE.Color();
    trees.forEach((t, i) => {
      const delay = ((t.d - range[0]) / (range[1] - range[0] || 1)) * 56;
      const gone = interpolate(frame, [174 + delay, 174 + delay + 34], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
      const k = Math.max(0.0001, 1 - gone);
      o.position.set(t.x, t.r * 0.8 * k, -t.y);
      o.scale.set(t.r * k, t.r * 0.9 * k, t.r * k);
      o.updateMatrix();
      m.setMatrixAt(i, o.matrix);
      const v = random(`tc${i}`);
      col.set(D.tree).offsetHSL((v - 0.5) * 0.03, 0, (random(`tl${i}`) - 0.5) * 0.07);
      m.setColorAt(i, col);
    });
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  }, [trees, frame, range]);
  return (
    <instancedMesh ref={ref} args={[geo, undefined, trees.length]} castShadow receiveShadow frustumCulled={false}>
      <meshStandardMaterial color="#FFFFFF" roughness={1} metalness={0} />
    </instancedMesh>
  );
};
type Tree = { x: number; y: number; r: number; d: number };

const BuildingMat: React.FC<{ color: string; finish: Finish; map?: THREE.Texture }> = ({ color, finish, map }) =>
  finish === "glossy" ? (
    <meshPhysicalMaterial color={color} map={map ?? null} roughness={0.42} metalness={0} clearcoat={1} clearcoatRoughness={0.05} />
  ) : (
    <meshStandardMaterial color={color} map={map ?? null} roughness={0.92} metalness={0} />
  );

const World: React.FC<{ s: Scene; frame: number; finish: Finish }> = ({ s, frame, finish }) => {
  const geo = useMemo(() => {
    const surround = mergeGeometries(s.surround.map((b) => bevelExtrude(b.p, b.h)), false)!;
    const roads = mergeGeometries(s.roads.map((r) => ribbon(r.p, r.w, 0.06)), false)!;
    const rail = s.rail.length ? mergeGeometries(s.rail.map((r) => ribbon(r.p, 1.4, 0.1)), false)! : new THREE.BufferGeometry();
    const paving = mergeGeometries(s.paving.map((p) => flat(p, 0.14)), false)!;
    const pavingEdge = mergeGeometries(s.paving.map((p) => ribbon([...p, p[0]], 1.3, 0.2)), false)!;
    const lakeFlat = flat(s.lake, 0.04);
    const water = flat(s.lake, 0);
    const ring = [...s.lake, s.lake[0]];
    const shore = ribbon(ring, 2.8, 0.45);
    const shoreHalo = ribbon(ring, 11, 0.42);
    const ghost = dashRing(s.lake, 14, 9, 3, 0.5);
    const ghostHalo = dashRing(s.lake, 14, 9, 11, 0.48);
    const maxd = Math.max(...s.rise.map((b) => b.d), 1);
    const rise = s.rise.map((b) => ({ g: bevelExtrude(b.p, b.h), delay: (b.d / maxd) * 42, c: centroid(b.p) }));
    const labels = (s.labels || []).map(dayLabel);
    const concrete = concreteTexture();
    const rem = (s as Scene & { remnant?: Pt[][] }).remnant;
    const remnant = rem && rem.length ? mergeGeometries(rem.map((p) => flat(p, 0)), false)! : null;
    return { surround, roads, rail, paving, pavingEdge, lakeFlat, water, shore, shoreHalo, ghost, ghostHalo, rise, labels, concrete, remnant };
  }, [s]);

  const drain = interpolate(frame, [96, 156], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillGround = interpolate(frame, [148, 186], [0, 1], clamp);
  const paveIn = interpolate(frame, [170, 192], [0, 1], clamp);
  const shoreOn = interpolate(frame, [4, 30, 132, 160], [0, 1, 1, 0], clamp);
  const ghostOn = interpolate(frame, [150, 178], [0, 1], clamp) * (0.88 + 0.12 * Math.sin(frame / 7));
  const labelsOn = interpolate(frame, [30, 70], [0, 0.85], clamp);
  const basin = new THREE.Color(D.mud).lerp(new THREE.Color(D.ground), fillGround);
  const waterScale = 1 - 0.8 * drain;

  return (
    <>
      <Env intensity={finish === "glossy" ? 0.5 : 0.18} />
      <color attach="background" args={[D.bg]} />
      <fog attach="fog" args={[D.bg, 1500, 3400]} />
      <hemisphereLight args={["#EEF0F2", "#A89A82", 0.55]} />
      <directionalLight
        position={[-560, 430, 300]}
        intensity={3.1}
        color="#FFF2DF"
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

      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[7000, 7000]} />
        <meshStandardMaterial color={D.ground} roughness={1} />
      </mesh>
      <mesh geometry={geo.roads} receiveShadow>
        <meshStandardMaterial color={D.road} roughness={1} />
      </mesh>
      <mesh geometry={geo.rail} receiveShadow>
        <meshStandardMaterial color={D.rail} roughness={1} />
      </mesh>
      {geo.labels.map((l, i) => (
        <mesh key={i} geometry={l.geo} position={l.pos} rotation={l.rot} renderOrder={2}>
          <meshBasicMaterial map={l.tex} transparent opacity={labelsOn} depthWrite={false} toneMapped={false} />
        </mesh>
      ))}

      <mesh geometry={geo.surround} castShadow receiveShadow>
        <BuildingMat color={D.block} finish={finish} />
      </mesh>

      {(s as Scene & { trees?: Tree[] }).trees && <Trees trees={(s as Scene & { trees: Tree[] }).trees} frame={frame} />}

      <mesh geometry={geo.lakeFlat} receiveShadow>
        <meshStandardMaterial color={basin} roughness={1} />
      </mesh>
      {drain < 1 && (
        <mesh geometry={geo.water} position={[0, 0.25, 0]} scale={[waterScale, 1, waterScale]}>
          <meshStandardMaterial color={D.water} roughness={finish === "glossy" ? 0.12 : 0.75} metalness={0} transparent opacity={0.96 * (1 - drain * 0.9)} />
        </mesh>
      )}
      {geo.remnant && (
        <mesh geometry={geo.remnant} position={[0, 0.3, 0]}>
          <meshStandardMaterial color={D.water} roughness={finish === "glossy" ? 0.12 : 0.75} />
        </mesh>
      )}
      <GlowStroke core={geo.shore} halo={geo.shoreHalo} color={D.shore} glowColor={D.shoreGlow} opacity={shoreOn} />

      {paveIn > 0 && (
        <>
          <mesh geometry={geo.paving} receiveShadow>
            <meshStandardMaterial color={D.paved} map={geo.concrete} roughness={1} transparent opacity={paveIn} />
          </mesh>
          <mesh geometry={geo.pavingEdge}>
            <meshBasicMaterial color="#FFFFFF" transparent opacity={0.9 * paveIn} depthWrite={false} toneMapped={false} />
          </mesh>
        </>
      )}

      <GlowStroke core={geo.ghost} halo={geo.ghostHalo} color={D.accent} glowColor={D.accentGlow} opacity={ghostOn} order={5} />

      {geo.rise.map((b, i) => {
        const t = interpolate(frame, [178 + b.delay, 178 + b.delay + 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        if (t <= 0) return null;
        return (
          <mesh key={i} geometry={b.g} scale={[1, Math.max(0.01, t), 1]} castShadow receiveShadow>
            <BuildingMat color={D.rise} finish={finish} map={geo.concrete} />
          </mesh>
        );
      })}
    </>
  );
};

const Grain: React.FC<{ frame: number }> = ({ frame }) => {
  const seed = Math.floor(random(`d${frame}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity: 0.05, mixBlendMode: "multiply", pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={`dg${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#dg${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Callout: React.FC<{ at: { x: number; y: number }; dx: number; dy: number; title: string; sub?: string; show: number; color: string }> = ({ at, dx, dy, title, sub, show, color }) => {
  if (show <= 0) return null;
  const bx = at.x + dx;
  const by = at.y + dy;
  const lineT = Math.min(1, show * 1.6);
  const boxT = Math.max(0, Math.min(1, (show - 0.35) / 0.65));
  const dot = Math.min(1, show * 3);
  return (
    <>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={at.x} cy={at.y} r={16} fill={color} opacity={0.18 * dot} />
        <circle cx={at.x} cy={at.y} r={6.5 * dot} fill={color} stroke="#FFFFFF" strokeWidth={2} />
        <line x1={at.x} y1={at.y} x2={at.x + (bx - at.x) * lineT} y2={at.y + (by - at.y) * lineT} stroke={D.ink} strokeWidth={1.5} opacity={0.8} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: bx,
          top: by,
          transform: `translate(0, -100%) translateY(${(1 - boxT) * 10}px)`,
          opacity: boxT,
          background: "rgba(250,247,241,0.94)",
          border: "1.5px solid rgba(30,27,24,0.8)",
          boxShadow: "0 6px 24px rgba(60,45,30,0.12)",
          padding: "14px 22px 13px",
          whiteSpace: "nowrap",
        }}
      >
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: "0.2em", color: D.ink }}>{title}</div>
        {sub && <div style={{ fontFamily: mono, fontSize: 17, letterSpacing: "0.12em", color, marginTop: 6 }}>{sub}</div>}
      </div>
    </>
  );
};

const Steps: React.FC<{ frame: number; last: string }> = ({ frame, last }) => {
  const steps = [
    { t: 20, label: "LAKE" },
    { t: 150, label: "DRAINED" },
    { t: 215, label: last },
  ];
  const x0 = 660;
  const x1 = 1260;
  const fill = interpolate(frame, [20, 150, 215], [0, 0.5, 1], clamp);
  const on = interpolate(frame, [6, 24], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 160, opacity: on }}>
      <svg width={W} height={160} style={{ position: "absolute" }}>
        <line x1={x0} y1={84} x2={x1} y2={84} stroke={D.ink} strokeOpacity={0.2} strokeWidth={2} />
        <line x1={x0} y1={84} x2={x0 + (x1 - x0) * fill} y2={84} stroke={D.accent} strokeWidth={2} />
        {steps.map((s, i) => {
          const x = x0 + ((x1 - x0) * i) / (steps.length - 1);
          const lit = frame >= s.t;
          return <circle key={i} cx={x} cy={84} r={lit ? 7 : 5} fill={lit ? D.accent : D.bg} stroke={lit ? D.accent : D.mute} strokeWidth={2} />;
        })}
      </svg>
      {steps.map((s, i) => {
        const x = x0 + ((x1 - x0) * i) / (steps.length - 1);
        return (
          <div key={i} style={{ position: "absolute", left: x, top: 104, transform: "translateX(-50%)", fontFamily: mono, fontSize: 16, letterSpacing: "0.18em", color: frame >= s.t ? D.ink : D.mute, whiteSpace: "nowrap" }}>
            {s.label}
          </div>
        );
      })}
    </div>
  );
};

export type StoryProps = { finish?: Finish; scene?: string; place?: string; lakeName?: string; newName?: string; newSub?: string; step?: string; bare?: boolean };
export const LakeToStation3DDay: React.FC<StoryProps> = ({
  finish = "matte",
  scene: sceneFile = "majestic/scene.json",
  place = "MAJESTIC",
  lakeName = "DHARMAMBUDHI LAKE",
  newName = "KEMPEGOWDA BUS STATION",
  newSub = "ON THE OLD LAKE BED",
  step = "BUS STATION",
  bare = false,
}) => {
  const frame = useCurrentFrame();
  const [scene, setScene] = useState<Scene | null>(null);
  const [handle] = useState(() => delayRender("Loading Majestic scene + fonts"));
  useEffect(() => {
    Promise.all([fetch(staticFile(sceneFile)).then((r) => r.json()), document.fonts.load(`500 64px "${sans}"`)])
      .then(([j]) => {
        setScene(j);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [handle, sceneFile]);

  const proj = useMemo(() => projector(frame), [frame]);
  const lakeTop = useMemo(() => (scene ? scene.lake.reduce((a, b) => (b[1] > a[1] ? b : a)) : null), [scene]);
  const fadeIn = interpolate(frame, [0, 14], [0, 1], clamp);
  const calloutA = interpolate(frame, [22, 46, 168, 186], [0, 1, 1, 0], clamp);
  const calloutB = interpolate(frame, [214, 240], [0, 1], clamp);

  return (
    <AbsoluteFill style={{ backgroundColor: D.bg }}>
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <ThreeCanvas width={W} height={H} shadows="soft" camera={{ fov: 30, near: 5, far: 8000, position: [0, 1750, 1] }}>
          <CameraRig frame={frame} />
          {scene && <World s={scene} frame={frame} finish={finish} />}
        </ThreeCanvas>
        {/* tilt-shift */}
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 470, backdropFilter: "blur(3.5px)", WebkitMaskImage: "linear-gradient(to bottom, black 0%, black 25%, transparent 100%)", maskImage: "linear-gradient(to bottom, black 0%, black 25%, transparent 100%)" }} />
        <div style={{ position: "absolute", left: 0, bottom: 0, width: W, height: 400, backdropFilter: "blur(4.5px)", WebkitMaskImage: "linear-gradient(to top, black 0%, black 30%, transparent 100%)", maskImage: "linear-gradient(to top, black 0%, black 30%, transparent 100%)" }} />
        {/* light vignette + scrims for the type */}
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 75% at 50% 52%, rgba(0,0,0,0) 55%, rgba(70,52,34,0.22) 100%)" }} />
        {!bare && <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(233,228,218,0.82) 0px, rgba(233,228,218,0) 210px, rgba(233,228,218,0) 900px, rgba(233,228,218,0.75) 1080px)" }} />}
        <Grain frame={frame} />

        {!bare && scene && lakeTop && (
          <>
            <Callout at={proj(lakeTop[0] * 0.55, 0.5, -lakeTop[1] * 0.55)} dx={150} dy={-170} title={lakeName} show={calloutA} color={D.shore} />
            <Callout at={proj(0, 14, 0)} dx={300} dy={-170} title={newName} sub={newSub} show={calloutB} color={D.accent} />
          </>
        )}
        {!bare && <Steps frame={frame} last={step} />}

        {!bare && <div style={{ position: "absolute", left: 96, top: 70, fontFamily: sans, fontWeight: 500, fontSize: 20, letterSpacing: "0.3em", color: D.ink }}>
          {place}
          <div style={{ fontFamily: mono, fontWeight: 400, fontSize: 16, letterSpacing: "0.2em", color: D.mute, marginTop: 6 }}>BENGALURU</div>
        </div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
