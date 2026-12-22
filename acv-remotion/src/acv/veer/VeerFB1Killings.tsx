// Veerappan Flashback 1, FB1-S09 (1:52-2:40): the killings map, 1983-1990 (2026-12-20, PC).
// Built on the approved CH10 locator v2 (VeerLocatorV2.tsx: night terrain, Kaveri in one flat blue, dotted state
// borders, red ripple beacons (the 2000-era gang zone is left out: wrong decade), one-box cards, the neon gold date with no box),
// so the flashback's one map matches the film's other maps (user, 20 Dec: "Same theme everywhere"). The shot list's
// earlier "paper-ink map" idea predates that look.
// Places on record, one at a time, only the ones two or more sources agree on (Veerappan Research v2 - Timeline,
// 1983-1990); single-source killings stay in the narration, credited. Coordinates from Google Maps (20 Dec 22:50):
//   1983  Ponnampet, Kodagu        12.1515, 75.9430   a forest guard, the first case on record (his name differs by source)
//   1987  Kunderipallam Dam         11.5648, 77.3723   ("Gunderi Dam" in the accounts) a Range Forest Officer, kidnapped, killed
//   1989  MM Hills (the temple)     12.0314, 77.5938   January: five men of a rival gang
//   1990  near Gopinatham           on the road to Hogenakkal; the exact spot is not on record, so the pin is Gopinatham
//                                   (12.0524, 77.6987, on the Kaveri's west bank, Google 20 Dec) and the card says "near"
//   then: the Special Task Force (formed after the 1990 ambush; May 1990 in one account, 1991 or 1992 in others).
// No victims' names on screen; no source numbers (they go in the description).
import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { useFonts, camAt, toScreen, type P, type Cam } from "./VeerLocator";
import { FPS, clamp01, MapLayers, Town, Beacon, Card, Shell } from "./VeerLocatorV2";

const N = 50 * FPS; // 48 s + 1 s handles
const CX = Math.cos((12.4 * Math.PI) / 180);
const ll = (lat: number, lon: number): P => [(lon - 77.6) * 420 * CX, (12.4 - lat) * 420];
const PTS: Record<string, P> = {
  Ponnampet: ll(12.1515, 75.943),
  Kunderipallam: ll(11.5648, 77.3723),
  MMHills: ll(12.0314, 77.5938),
  Gopinatham: ll(12.0524, 77.6987),
  Mysuru: ll(12.2958, 76.6394),
  Mettur: ll(11.8035, 77.8061),
};
const CAM: Cam[] = [
  { f: 0, c: [-322, 232], s: 1.74 }, { f: 940, c: [-292, 222], s: 1.86 }, { f: N, c: [-286, 220], s: 1.88 },
];
// v2 (user, 22 Dec, on review cut v3): "there is a gap on the map on left side, instead of creating it again, lets zoom in a
// bit": the terrain picture starts at x -820, so the camera's left edge stays right of it for the whole move; plain borders; lit towns.
const CAM2: Cam[] = [
  { f: 0, c: [-300, 226], s: 1.96 }, { f: 940, c: [-296, 220], s: 2.08 }, { f: N, c: [-295, 219], s: 2.1 },
];
const STEPS = [
  { f: 0, date: "1983", at: "Ponnampet", title: "Ponnampet, Kodagu", sub: "a forest guard \u00b7 the first case on record", dx: 64, dy: 92 },
  { f: 240, date: "1987", at: "Kunderipallam", title: "Kunderipallam Dam", sub: "a forest officer, kidnapped", dx: -64, dy: -88 },
  { f: 480, date: "January 1989", at: "MMHills", title: "MM Hills", sub: "five men of a rival gang", dx: -64, dy: -92 },
  { f: 720, date: "9 April 1990", at: "Gopinatham", title: "Near Gopinatham", sub: "four policemen \u00b7 the Hogenakkal road", dx: -64, dy: 104 },
];

// v2: a town's name in a small box beside its lights, never on them (the brighter towns swallowed the bare names)
const TownBox: React.FC<{ at: P; name: string; dx: number; dy?: number }> = ({ at, name, dx, dy = 0 }) => (
  <div style={{ position: "absolute", left: dx > 0 ? at[0] + dx : undefined, right: dx < 0 ? 1920 - at[0] - dx : undefined, top: at[1] + dy - 15, padding: "5px 10px 4px", borderRadius: 3,
    background: "rgba(17,25,23,.86)", border: "1.2px solid rgba(242,240,233,.26)", fontFamily: "Special Elite", fontSize: 20, lineHeight: 1, color: "#D8D7D1", whiteSpace: "nowrap" }}>{name}</div>
);

const fadeOut = (f: number, t1: number) => 1 - clamp01((f - t1) / 10);

// the closing card, top right like the CH10 event cards (no leader: it is about everything above)
const EventBox: React.FC<{ f: number; t0: number; title: string; sub: string }> = ({ f, t0, title, sub }) => {
  const a = clamp01((f - t0) / 8);
  if (a <= 0) return null;
  return (
    <div style={{ position: "absolute", right: 72, top: 132, opacity: a, transform: `translateY(${(1 - a) * 6}px)`, padding: "11px 18px 10px",
      borderRadius: 4, background: "rgba(17,25,23,.92)", border: "1.5px solid rgba(242,240,233,.42)", boxShadow: "0 4px 18px rgba(0,0,0,.45)" }}>
      <div style={{ fontFamily: "Special Elite", fontSize: 30, lineHeight: 1.1, whiteSpace: "nowrap", color: "#F2F0E9" }}>{title}</div>
      <div style={{ fontFamily: "Courier Prime", fontWeight: 700, fontSize: 18, letterSpacing: ".09em", textTransform: "uppercase", color: "#A8AAA5", marginTop: 7, whiteSpace: "nowrap" }}>{sub}</div>
    </div>
  );
};

export const VeerFB1KillingsMap: React.FC<{ v2?: boolean }> = ({ v2 = false }) => {
  useFonts();
  const f = useCurrentFrame();
  const CC = v2 ? CAM2 : CAM;
  const cam = camAt(CC, f);
  const S = (k: string) => toScreen(cam, PTS[k]);
  return (
    <Shell f={f} dates={STEPS.map((s) => ({ f: s.f, text: s.date }))}>
      <MapLayers cam={cam} c0={CC[0].c} f={f} zoneOp={0} solidBorders={v2} cityGlow={v2 ? 1 : 0} moon={v2 ? 0.58 : 0} />
      {v2 ? (
        <>
          <TownBox at={S("Mysuru")} name="Mysuru" dx={86} dy={8} />
          <TownBox at={S("Mettur")} name="Mettur" dx={-54} dy={4} />
        </>
      ) : (
        <>
          <Town at={S("Mysuru")} name="Mysuru" op={0.8} />
          <Town at={S("Mettur")} name="Mettur" op={0.8} dy={16} />
        </>
      )}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        {STEPS.map((s) => <Beacon key={s.at} at={S(s.at)} f={f} t0={s.f + 34} />)}
      </svg>
      {STEPS.map((s, i) => {
        const t1 = (STEPS[i + 1]?.f ?? 960) - 14;
        const o = fadeOut(f, t1);
        return o > 0 ? (
          <AbsoluteFill key={s.title} style={{ opacity: o }}>
            <Card at={S(s.at)} f={f} t0={s.f + 48} title={s.title} sub={s.sub} dx={s.dx} dy={s.dy} />
          </AbsoluteFill>
        ) : null;
      })}
      <EventBox f={f} t0={972} title="A special task force" sub={"formed after this \u00b7 the year: accounts differ"} />
    </Shell>
  );
};

export const RegVeerFB1Killings: React.FC = () => (
  <>
    <Composition id="VEER-FB1-S09-Killings-v1" component={VeerFB1KillingsMap} durationInFrames={N} fps={FPS} width={1920} height={1080} />
    <Composition id="VEER-FB1-S09-Killings-v2" component={VeerFB1KillingsMap} defaultProps={{ v2: true }} durationInFrames={N} fps={FPS} width={1920} height={1080} />
  </>
);
