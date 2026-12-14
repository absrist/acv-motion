// Missing shots for the rough cut (2026-12-12), in the archive look of V2Archive (boxes on a dark stage).
//   CH01-S05-ColonialBoxes  35 s  the 1935 city and cantonment map, Commercial Street 1900, Cubbon Park 1890, the Glass House 1918, Lalbagh 1880s
//   CH01-S06-IIScPatheBoxes 35 s  IISc main building (modern photo printed as an old print, labelled only "opened 1909"), then quiet streets in 1956 and Lalbagh in 1961
//                                 (v1 render used two 1961 crowd clips; v2 swaps them for the 1956 home movie)
//   CH01-S07-HomeMovie1956  15 s  Bengaluru in 1956: the road by the Victoria statue, the M.G. Road sign, a quiet street with cattle
//   CH03-S02-SatelliteBox   35 s  Bengaluru from space, 1984 to 2022: twelve clean years of Google Earth Engine Timelapse (2023 release)
//                                 dissolving one into the next in a still box, with a 1984-2022 year scale under it. Stills are stitched
//                                 from the Timelapse video tiles at full resolution (ACV-CLAUDE-Tools\scripts\timelapse\tl_mosaic.py, tl_grade.py),
//                                 about 50 x 28 km, 1:1 pixels. Credit in the description: Google Earth Engine Timelapse, Landsat, Copernicus Sentinel-2.
// v3 of all four (2026-12-12, user): nothing moves inside a box; the frame and the stage carry the motion (see ArchiveBox).
// 1956 clips: public/archive/CH01_S07_homemovie_1956_*.mp4 (Joshua Mathew's "Bangalore 1956" home movie on YouTube; credit in the description).
// Stills: public/archive/ch01_*.jpg (from 01 Research\Images\CH01_S05_*, sources in CH01_S05_sources.txt).
// Clips: public/archive/CH01_S06_pathe_1961_*.mp4 (British Pathe "Now Southern India", 1961; logo cropped; credit in the description).
import React from "react";
import { AbsoluteFill, Composition, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ARC, ArchiveBox, ArchiveStage, ClipSpec } from "./V2Archive";
import { mono, serif } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// shows its boxes until `until`, then they fade out (no movement)
const Until: React.FC<{ until: number; children: React.ReactNode }> = ({ until, children }) => {
  const f = useCurrentFrame();
  if (f >= until + 12) return null;
  const k = Easing.inOut(Easing.sin)(interpolate(f, [until, until + 12], [0, 1], clamp));
  return <AbsoluteFill style={{ opacity: 1 - k }}>{children}</AbsoluteFill>;
};

// outer box height for a picture of aspect `ar` in a box `w` wide with border `b`
const hFor = (w: number, ar: number, b = 13) => Math.round((w - 2 * b) / ar) + 2 * b;

// ------------------------------------------------------------------ CH01 S05: cantonment, Cubbon Park, Glass House (35 s)
export const COLONIAL_FRAMES = 840;
export const ColonialBoxes: React.FC = () => {
  const mapH = hFor(900, 2374 / 1889, 14);
  const comH = hFor(780, 1800 / 1226);
  const cubH = hFor(900, 1800 / 1216, 14);
  const pubH = hFor(760, 1800 / 1297);
  const glaH = hFor(1000, 1550 / 903, 14);
  const lalH = hFor(640, 1723 / 1490);
  return (
    <ArchiveStage>
      <Until until={262}>
        <ArchiveBox id="c1" x={96} y={(1080 - mapH) / 2} w={900} h={mapH} at={8} border={14} img="ch01_map_1935.jpg" grade="warm" grain={0.08} push={0.04} pushOver={262} label={{ place: "CITY AND CANTONMENT", date: "MAP, 1935" }} fontSize={17} />
        <ArchiveBox id="c2" x={1046} y={262} w={780} h={comH} at={96} img="ch01_commercial_street_1900_doveton.jpg" grade="warm" grain={0.1} pushOver={262} label={{ place: "COMMERCIAL STREET", date: "1900" }} fontSize={16} />
      </Until>
      <Until until={520}>
        <ArchiveBox id="c3" x={110} y={(1080 - cubH) / 2 - 20} w={900} h={cubH} at={270} border={14} img="ch01_cubbon_park_1890_curzon.jpg" grade="warm" grain={0.1} pushOver={260} label={{ place: "CUBBON PARK", date: "1890" }} fontSize={17} />
        <ArchiveBox id="c4" x={1060} y={330} w={760} h={pubH} at={350} img="ch01_public_offices_cubbon_statue_1890_curzon.jpg" grade="warm" grain={0.1} pushOver={260} label={{ place: "CUBBON PARK", date: "1890" }} fontSize={16} />
      </Until>
      <ArchiveBox id="c5" x={96} y={(1080 - glaH) / 2 - 30} w={1000} h={glaH} at={528} border={14} img="ch01_glass_house_postcard_1918_v2.jpg" grade="warm" grain={0.1} pushOver={312} label={{ place: "LALBAGH GLASS HOUSE", date: "1918" }} fontSize={17} />
      <ArchiveBox id="c6" x={1170} y={300} w={640} h={lalH} at={610} img="ch01_lalbagh_garden_1888.jpg" grade="warm" grain={0.12} pushOver={230} label={{ place: "LALBAGH", date: "1880s" }} fontSize={15} />
    </ArchiveStage>
  );
};

// layout for the 480p films (1956 home movie, 1961 Pathe): big 4:3 box with the picture about 1.5x the source,
// two side boxes a little under 1x, so the old film stays sharp; gaps leave room for the outlines and corner marks
const FILM_LAYOUT = (() => {
  const bigW = 928, bigH = hFor(928, 4 / 3, 14); // picture 900 x 675
  const gapY = 50, gapX = 60;
  const colH = (bigH - gapY) / 2;
  const colW = Math.round(((colH - 24) * 4) / 3) + 24;
  const x0 = Math.round((1920 - (bigW + gapX + colW)) / 2);
  const y0 = Math.round((1080 - bigH) / 2);
  return { bigW, bigH, colW, colH, x0, y0, colX: x0 + bigW + gapX };
})();

// ------------------------------------------------------------------ CH01 S06: IISc, then the city in 1961 (35 s)
const P: Record<string, ClipSpec> = {
  fountain: { src: "CH01_S06_pathe_1961_lalbagh_fountain_v1.mp4", n: 77, xf: 14 },
  flowers: { src: "CH01_S06_pathe_1961_lalbagh_flowers_v1.mp4", n: 66, xf: 14 },
  street: { src: "CH01_S06_pathe_1961_street_arch_v1.mp4", n: 99, xf: 14 },
  trees: { src: "CH01_S06_pathe_1961_lalbagh_crowd_trees_v1.mp4", n: 68, xf: 14 },
  carts56: { src: "CH01_S07_homemovie_1956_cubbon_carts_v1.mp4", n: 266, xf: 20 },
  fountain56: { src: "CH01_S07_homemovie_1956_lalbagh_fountain_v1.mp4", n: 171, xf: 20 },
  quiet56: { src: "CH01_S06_homemovie_1956_quiet_street_v1.mp4", n: 179, xf: 24 },
  handcart56: { src: "CH01_S07_homemovie_1956_hand_cart_v1.mp4", n: 183, xf: 20 },
  statue56: { src: "CH01_S07_homemovie_1956_victoria_statue_road_v1.mp4", n: 408, once: true },
  sign56: { src: "CH01_S07_homemovie_1956_mg_road_sign_v1.mp4", n: 224, once: true },
  cattle56: { src: "CH01_S07_homemovie_1956_cattle_road_v1.mp4", n: 334, once: true },
};
export const IISC_FRAMES = 840;
export const IIScPatheBoxes: React.FC = () => {
  const f = useCurrentFrame();
  const { bigW, bigH, colW, colH, x0, y0, colX } = FILM_LAYOUT;
  const iiscH = hFor(bigW, 2000 / 1333, 14);
  const iiscY = y0; // top edge in line with the side box
  return (
    <ArchiveStage bg={{ clip: P.quiet56, t: f, o: interpolate(f, [300, 340], [0, 0.6], clamp), grade: "warm" }}>
      <Until until={300}>
        <ArchiveBox id="i1" x={x0} y={iiscY} w={bigW} h={iiscH} at={8} border={14} img="ch01_iisc_main_building_bw.jpg" grade="warm" grain={0.1} label={{ place: "INDIAN INSTITUTE OF SCIENCE", date: "OPENED 1909" }} fontSize={17} />
      </Until>
      <ArchiveBox id="i2" x={colX} y={y0} w={colW} h={colH} at={150} border={12} clip={P.carts56} grade="warm" grain={0.1} label={{ place: "BENGALURU", date: "1956" }} fontSize={14} />
      {/* big box: a short piece of the 1961 Pathe film (fountain, flowers, about 6 s), then Lalbagh and a quiet street in 1956 */}
      <ArchiveBox id="i3" x={x0} y={y0} w={bigW} h={bigH} at={308} border={14} clip={{ ...P.fountain, once: true }} grade="warm" grain={0.1} label={{ place: "LALBAGH", date: "1961" }} fontSize={18}
        swap={[
          { at: 376, clip: { ...P.flowers, once: true } },
          { at: 440, clip: P.fountain56, label: { place: "LALBAGH", date: "1956" } },
          { at: 604, clip: P.quiet56, label: { place: "BENGALURU", date: "1956" } },
        ]} />
      <ArchiveBox id="i4" x={colX} y={y0 + bigH - colH} w={colW} h={colH} at={420} border={12} clip={P.handcart56} grade="warm" grain={0.1} label={{ place: "BENGALURU", date: "1956" }} fontSize={14} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH01 S07: Bengaluru in 1956 (15 s)
export const HOME56_FRAMES = 360;
export const HomeMovie1956: React.FC = () => {
  const f = useCurrentFrame();
  const { bigW, bigH, colW, colH, x0, y0, colX } = FILM_LAYOUT;
  return (
    <ArchiveStage bg={{ clip: P.statue56, t: f, o: interpolate(f, [8, 40], [0, 0.8], clamp), grade: "warm" }}>
      <ArchiveBox id="h1" x={x0} y={y0} w={bigW} h={bigH} at={8} border={14} clip={P.statue56} grade="warm" grain={0.12} pushOver={360} label={{ place: "BENGALURU", date: "1956" }} fontSize={18} />
      <ArchiveBox id="h2" x={colX} y={y0} w={colW} h={colH} at={64} border={12} clip={P.sign56} grade="warm" grain={0.12} pushOver={300} label={{ place: "M.G. ROAD", date: "1956" }} fontSize={14} />
      <ArchiveBox id="h3" x={colX} y={y0 + bigH - colH} w={colW} h={colH} at={140} border={12} clip={P.cattle56} grade="warm" grain={0.12} pushOver={220} label={{ place: "BENGALURU", date: "1956" }} fontSize={14} />
    </ArchiveStage>
  );
};

// ------------------------------------------------------------------ CH03 S02: east Bengaluru from space, 1988 to 2025 (36 s)
// Raw single-day scenes (Landsat 1988-2014, Sentinel-2 2018-2025), lined up with Google Maps' satellite view:
// HAL airport, Bellandur, Varthur, Whitefield. Made by ACV-CLAUDE-Tools\scripts\timelapse\tl_raw.py + tl_region.py (user picked view A, 2026-12-12).
const SAT_YEARS = [1988, 1992, 1995, 1998, 2000, 2002, 2004, 2008, 2011, 2014, 2018, 2020, 2022, 2024, 2025];
const SAT_Y0 = 1988, SAT_Y1 = 2025;
const SAT_FIRST = 92; // 1988 holds until here ("From space, it looks like this." + beat)
const SAT_RUN = 672; // then the year runs 1988 -> 2025 at one steady speed (about 18 frames a year)
export const SAT_FRAMES = SAT_FIRST + SAT_RUN + 96; // 2025 holds 4 s
const ioSine = Easing.inOut(Easing.sin);
// v3 (2026-12-12, user): the year moves at one speed; the picture always matches it. At a year we have a picture of,
// that picture is fully on; between two such years the two pictures blend in step with the year.
const satYear = (f: number) => SAT_Y0 + (SAT_Y1 - SAT_Y0) * interpolate(f, [SAT_FIRST, SAT_FIRST + SAT_RUN], [0, 1], clamp);
const satAt = (f: number) => {
  const y = satYear(f);
  let i = 0;
  while (i < SAT_YEARS.length - 1 && SAT_YEARS[i + 1] <= y) i++;
  if (i >= SAT_YEARS.length - 1) return { i, mix: 0, y };
  const p = (y - SAT_YEARS[i]) / (SAT_YEARS[i + 1] - SAT_YEARS[i]);
  return { i, mix: ioSine(Math.min(1, Math.max(0, p))), y };
};
const SatStills: React.FC<{ w: number; h: number }> = ({ w, h }) => {
  const f = useCurrentFrame();
  const { i, mix } = satAt(f);
  const st: React.CSSProperties = { position: "absolute", left: 1, top: 1, width: w, height: h };
  return (
    <>
      <Img src={staticFile(`archive/sat_east/blr_east_${SAT_YEARS[i]}.png`)} style={st} />
      {mix > 0.002 && i < SAT_YEARS.length - 1 && <Img src={staticFile(`archive/sat_east/blr_east_${SAT_YEARS[i + 1]}.png`)} style={{ ...st, opacity: mix }} />}
    </>
  );
};
// the year scale: one tick a year, longer ticks for the years we have pictures of, a marker gliding at one speed
const SatScale: React.FC<{ x: number; y: number; w: number; at: number }> = ({ x, y, w, at }) => {
  const f = useCurrentFrame();
  const t = f - at;
  if (t < 0) return null;
  const draw = Easing.inOut(Easing.cubic)(interpolate(t, [10, 40], [0, 1], clamp));
  const lab = ioSine(interpolate(t, [30, 46], [0, 1], clamp));
  const X = (yr: number) => x + ((yr - SAT_Y0) / (SAT_Y1 - SAT_Y0)) * w;
  const yNow = satYear(f);
  const years = Array.from({ length: SAT_Y1 - SAT_Y0 + 1 }, (_, k) => SAT_Y0 + k);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <line x1={x} y1={y} x2={x + w * draw} y2={y} stroke={ARC.white} strokeOpacity={0.3} strokeWidth={1.1} />
      <line x1={x} y1={y} x2={X(yNow)} y2={y} stroke={ARC.white} strokeOpacity={0.75 * lab} strokeWidth={1.6} />
      {years.map((yr) => {
        const key = SAT_YEARS.includes(yr);
        if (X(yr) > x + w * draw + 0.5) return null;
        const passed = yr <= yNow + 0.001;
        return <line key={yr} x1={X(yr)} y1={y - (key ? 7 : 3.5)} x2={X(yr)} y2={y + (key ? 7 : 3.5)} stroke={ARC.white} strokeOpacity={(key ? (passed ? 0.85 : 0.45) : passed ? 0.4 : 0.24) * Math.max(lab, 0.6)} strokeWidth={key ? 1.6 : 1} />;
      })}
      <g opacity={lab}>
        <path d={`M${X(yNow) - 6},${y - 17}L${X(yNow) + 6},${y - 17}L${X(yNow)},${y - 9}Z`} fill={ARC.white} />
        <text x={X(yNow)} y={y - 26} fill={ARC.white} fontFamily={mono} fontSize={17} letterSpacing="0.14em" textAnchor="middle">{Math.floor(yNow + 1e-6)}</text>
        <text x={x} y={y + 30} fill={ARC.dim} fontFamily={mono} fontSize={15} letterSpacing="0.2em">{SAT_Y0}</text>
        <text x={x + w} y={y + 30} fill={ARC.dim} fontFamily={mono} fontSize={15} letterSpacing="0.2em" textAnchor="end">{SAT_Y1}</text>
      </g>
    </svg>
  );
};
// the words under the box
const SatWords: React.FC<{ y: number; at: number }> = ({ y, at }) => {
  const f = useCurrentFrame();
  const k = ioSine(interpolate(f - at, [0, 18], [0, 1], clamp));
  const k2 = ioSine(interpolate(f - at, [10, 28], [0, 1], clamp));
  return (
    <div style={{ position: "absolute", left: 0, top: y, width: 1920, textAlign: "center" }}>
      <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 36, color: ARC.white, opacity: k, letterSpacing: "0.005em" }}>The eastern edge of Bengaluru, seen from space</div>
      <div style={{ fontFamily: mono, fontSize: 16, color: ARC.dim, opacity: k2, letterSpacing: "0.28em", marginTop: 14 }}>HAL AIRPORT · BELLANDUR · VARTHUR · WHITEFIELD</div>
    </div>
  );
};
export const SatelliteBox: React.FC = () => {
  const f = useCurrentFrame();
  const at = 8;
  const B = 12, PW = 1200, PH = 675; // v3: smaller box, so the soft footage reads cleaner
  const W = PW + 2 * B, H = PH + 2 * B;
  const X = (1920 - W) / 2, Y = 64;
  const year = Math.floor(satYear(f) + 1e-6);
  return (
    <ArchiveStage light="230,236,255">
      <ArchiveBox id="sat" x={X} y={Y} w={W} h={H} at={at} border={B} grade="none" grain={0.05} content={<SatStills w={PW} h={PH} />} label={{ place: "EAST BENGALURU FROM SPACE", date: String(year) }} fontSize={17} />
      <SatWords y={Y + H + 50} at={at + 26} />
      <SatScale x={X + 60} y={Y + H + 210} w={W - 120} at={at} />
    </ArchiveStage>
  );
};

const size = { fps: 24, width: 1920, height: 1080 };
export const RegArchive3: React.FC = () => (
  <>
    <Composition id="CH01-S05-ColonialBoxes" component={ColonialBoxes} durationInFrames={COLONIAL_FRAMES} {...size} />
    <Composition id="CH01-S06-IIScPatheBoxes" component={IIScPatheBoxes} durationInFrames={IISC_FRAMES} {...size} />
    <Composition id="CH03-S02-SatelliteBox" component={SatelliteBox} durationInFrames={SAT_FRAMES} {...size} />
    <Composition id="CH01-S07-HomeMovie1956" component={HomeMovie1956} durationInFrames={HOME56_FRAMES} {...size} />
  </>
);
