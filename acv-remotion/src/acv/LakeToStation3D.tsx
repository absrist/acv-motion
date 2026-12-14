// 3D shot: Dharmambudhi Lake drains, the bus station paving goes down and real OSM buildings
// rise on the same spot (Majestic). Camera starts top-down, tilts into 3D and drifts.
// Data: public/majestic/scene.json from ACV-CLAUDE-Tools\scripts\prep_majestic_3d.py (lake outline is illustrative).
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { cancelRender, continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { C, Paper, mono } from "./theme";

type Pt = [number, number];
type Scene = {
  lake: Pt[];
  paving: Pt[][];
  surround: { p: Pt[]; h: number }[];
  rise: { p: Pt[]; h: number; d: number }[];
  roads: { p: Pt[]; w: number }[];
  rail: { p: Pt[] }[];
};

export const LAKE3D_FRAMES = 288; // 12 s
const W = 1920;
const H = 1080;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const COL = {
  paper: new THREE.Color(C.paper),
  ground: new THREE.Color("#E9DFCD"),
  road: new THREE.Color("#D6CAB4"),
  rail: new THREE.Color("#8C8274"),
  surround: new THREE.Color("#E3D8C5"),
  rise: new THREE.Color("#F6EEE0"),
  mud: new THREE.Color("#9B8466"),
  paved: new THREE.Color("#CFC5B4"),
  water: new THREE.Color("#5A8DAD"),
  ink: new THREE.Color(C.ink),
};

function shapeOf(p: Pt[]) {
  const s = new THREE.Shape();
  p.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
  s.closePath();
  return s;
}
// extruded footprint, standing up (y), north = -z
function extrude(p: Pt[], h: number) {
  const g = new THREE.ExtrudeGeometry(shapeOf(p), { depth: h, bevelEnabled: false });
  g.rotateX(-Math.PI / 2);
  return g;
}
function flat(p: Pt[], y: number) {
  const g = new THREE.ShapeGeometry(shapeOf(p));
  g.rotateX(-Math.PI / 2);
  g.translate(0, y, 0);
  return g;
}
// flat ribbon along a polyline
function ribbon(p: Pt[], w: number, y: number) {
  const pos: number[] = [];
  for (let i = 0; i < p.length - 1; i++) {
    const [x1, y1] = p[i];
    const [x2, y2] = p[i + 1];
    const dx = x2 - x1;
    const dy = y2 - y1;
    const L = Math.hypot(dx, dy) || 1;
    const nx = (-dy / L) * (w / 2);
    const ny = (dx / L) * (w / 2);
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
function centroid(p: Pt[]): Pt {
  return [p.reduce((s, q) => s + q[0], 0) / p.length, p.reduce((s, q) => s + q[1], 0) / p.length];
}

const CameraRig: React.FC<{ frame: number }> = ({ frame }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const polar = interpolate(frame, [12, 120], [0.02, 0.92], { ...clamp, easing: Easing.inOut(Easing.cubic) });
    const radius = interpolate(frame, [0, LAKE3D_FRAMES], [1750, 1080], { ...clamp, easing: Easing.out(Easing.quad) });
    const az = interpolate(frame, [0, LAKE3D_FRAMES], [-0.18, 0.32], clamp);
    const r = radius * Math.sin(polar);
    camera.position.set(r * Math.sin(az), radius * Math.cos(polar), r * Math.cos(az));
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
  }, [camera, frame]);
  return null;
};

const World: React.FC<{ s: Scene; frame: number }> = ({ s, frame }) => {
  // static geometry, built once
  const geo = useMemo(() => {
    const surround = mergeGeometries(s.surround.map((b) => extrude(b.p, b.h)), false)!;
    const surroundEdges = new THREE.EdgesGeometry(surround, 30);
    const roads = mergeGeometries(s.roads.map((r) => ribbon(r.p, r.w, 0.06)), false)!;
    const rail = mergeGeometries(s.rail.map((r) => ribbon(r.p, 2.2, 0.1)), false)!;
    const paving = mergeGeometries(s.paving.map((p) => flat(p, 0.14)), false)!;
    const lakeFlat = flat(s.lake, 0.04);
    const water = flat(s.lake.map(([x, y]) => [x, y] as Pt), 0);
    const shore = new THREE.BufferGeometry().setFromPoints(s.lake.map(([x, y]) => new THREE.Vector3(x, 0.4, -y)));
    const maxd = Math.max(...s.rise.map((b) => b.d), 1);
    const rise = s.rise.map((b) => {
      const g = extrude(b.p, 1); // unit height, scaled per frame
      const [cx, cy] = centroid(b.p);
      return { g, e: new THREE.EdgesGeometry(g, 30), h: b.h, delay: (b.d / maxd) * 42, cx, cy };
    });
    return { surround, surroundEdges, roads, rail, paving, lakeFlat, water, shore, rise };
  }, [s]);

  const drain = interpolate(frame, [96, 156], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const fillGround = interpolate(frame, [148, 186], [0, 1], clamp);
  const paveIn = interpolate(frame, [170, 192], [0, 1], clamp);
  const basin = COL.mud.clone().lerp(COL.ground, fillGround);
  const waterScale = 1 - 0.8 * drain;

  return (
    <>
      <color attach="background" args={[C.paper]} />
      <fog attach="fog" args={[C.paper, 1500, 3400]} />
      <hemisphereLight args={["#FFF6E6", "#B8A88E", 1.15]} />
      <directionalLight position={[-420, 620, 380]} intensity={1.7} color="#FFF1DC" />

      {/* ground, roads, rail */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[6000, 6000]} />
        <meshLambertMaterial color={COL.ground} />
      </mesh>
      <mesh geometry={geo.roads}>
        <meshLambertMaterial color={COL.road} />
      </mesh>
      <mesh geometry={geo.rail}>
        <meshLambertMaterial color={COL.rail} />
      </mesh>

      {/* the city around the lake */}
      <mesh geometry={geo.surround}>
        <meshLambertMaterial color={COL.surround} />
      </mesh>
      <lineSegments geometry={geo.surroundEdges}>
        <lineBasicMaterial color={COL.ink} transparent opacity={0.22} />
      </lineSegments>

      {/* lake bed, water, shore */}
      <mesh geometry={geo.lakeFlat}>
        <meshLambertMaterial color={basin} />
      </mesh>
      {drain < 1 && (
        <mesh geometry={geo.water} position={[0, 0.25, 0]} scale={[waterScale, 1, waterScale]}>
          <meshLambertMaterial color={COL.water} transparent opacity={1 - drain * 0.9} />
        </mesh>
      )}
      <lineLoop geometry={geo.shore}>
        <lineBasicMaterial color={COL.ink} transparent opacity={0.55 * (1 - fillGround)} />
      </lineLoop>

      {/* bus station paving */}
      {paveIn > 0 && (
        <mesh geometry={geo.paving}>
          <meshLambertMaterial color={COL.paved} transparent opacity={paveIn} />
        </mesh>
      )}

      {/* buildings rising where the water was */}
      {geo.rise.map((b, i) => {
        const t = interpolate(frame, [178 + b.delay, 178 + b.delay + 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        if (t <= 0) return null;
        const h = Math.max(0.01, b.h * t);
        return (
          <group key={i} scale={[1, h, 1]}>
            <mesh geometry={b.g}>
              <meshLambertMaterial color={COL.rise} />
            </mesh>
            <lineSegments geometry={b.e}>
              <lineBasicMaterial color={COL.ink} transparent opacity={0.7} />
            </lineSegments>
          </group>
        );
      })}
    </>
  );
};

export const LakeToStation3D: React.FC = () => {
  const frame = useCurrentFrame();
  const [scene, setScene] = useState<Scene | null>(null);
  const [handle] = useState(() => delayRender("Loading Majestic scene"));
  useEffect(() => {
    fetch(staticFile("majestic/scene.json"))
      .then((r) => r.json())
      .then((j) => {
        setScene(j);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [handle]);

  const nameA = interpolate(frame, [8, 28, 176, 196], [0, 1, 1, 0], clamp);
  const nameB = interpolate(frame, [206, 228], [0, 1], clamp);
  const fadeIn = interpolate(frame, [0, 14], [0, 1], clamp);

  return (
    <Paper grain={0.09}>
      <div style={{ position: "absolute", inset: 0, opacity: fadeIn }}>
        <ThreeCanvas width={W} height={H} camera={{ fov: 30, near: 5, far: 8000, position: [0, 1750, 1] }}>
          <CameraRig frame={frame} />
          {scene && <World s={scene} frame={frame} />}
        </ThreeCanvas>
      </div>
      <div style={{ position: "absolute", left: 96, top: 78, fontFamily: mono, color: C.rust, letterSpacing: 4, textShadow: `0 0 10px ${C.paper}, 0 0 4px ${C.paper}` }}>
        <div style={{ fontSize: 30, opacity: nameA, position: "absolute", whiteSpace: "nowrap" }}>DHARMAMBUDHI LAKE</div>
        <div style={{ fontSize: 30, opacity: nameB, position: "absolute", whiteSpace: "nowrap" }}>KEMPEGOWDA BUS STATION</div>
        <div style={{ fontSize: 20, color: C.mute, letterSpacing: 2, marginTop: 46, whiteSpace: "nowrap" }}>MAJESTIC, BENGALURU</div>
      </div>
    </Paper>
  );
};
