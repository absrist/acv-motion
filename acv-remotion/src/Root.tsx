import React from "react";
import { CH5_CARD_FRAMES, ChapterCardPause, EXODUS_FRAMES, Exodus, LANG_FRAMES, Languages, RENT_FRAMES, Rent } from "./acv/Ch5";
import { BILL_FRAMES, CH6_CARD_FRAMES, ChapterCardLedger, GUAR_FRAMES, GrowthBill, Guarantees, HANDS_FRAMES, ManyHands, PRICES_FRAMES, Prices, RUN_FRAMES, RunTimeline } from "./acv/Ch6";
import { BORE_FRAMES, Borewells, CENSUS27_FRAMES, CH7_CARD_FRAMES, CensusForm, ChapterCardThirst, END_FRAMES, EndCard, HOWLONG_FRAMES, HowLong, KAVERI_FRAMES, KaveriRoute, MONSOON_FRAMES, Monsoon, RES_FRAMES, Reservoir, SUPPLY_FRAMES, Supply, UNDER_FRAMES, UnderCity } from "./acv/Ch78";
import { CH4_CARD_FRAMES, CLOCKS_FRAMES, ChapterCardStopped, LOOP_FRAMES, METRO_FRAMES, Metro, ONEKM_FRAMES, ORR_FRAMES, OneKm, OrrStretch, RoadLoop, TwoClocks, VEH_FRAMES, Vehicles } from "./acv/Ch4";
import { BOUNDARY_FRAMES, Boundary, BuiltSteps, CH3_CARD_FRAMES, ChapterCardBuild, EDGE_FRAMES, Edge, LAKES_FRAMES, LakesVanish, STEPS_FRAMES, TOWER_FRAMES, TowerLines } from "./acv/Ch3";
import { CENSUS_FRAMES, CH2_CARD_FRAMES, CensusSheet, ChapterCardMagnet, INST_FRAMES, Institutions, POP_FRAMES, Population, TIMELINE_FRAMES, Timeline2 } from "./acv/Ch2";
import { CH1_CARD_FRAMES, CITY1973_FRAMES, ChapterCardPaper, City1973, NORIVER_FRAMES, NoRiverMap, TANKS_FRAMES, TankChain } from "./acv/Ch1Maps";
import { Composition } from "remotion";
import { BUILTMAP_FRAMES, BuiltMap, TOWERMAP_FRAMES, TowerMap } from "./acv/growth/Ch3Growth";
import { RegMaps } from "./acv/V2Maps";
import { RegWater } from "./acv/V2Water";
import { RegIllus } from "./acv/V2Illus";
import { RegCards } from "./acv/V2Cards";
import { RegArchive } from "./acv/V2Archive";
import { RegArchive3 } from "./acv/V3Archive";
import { RegEarth } from "./acv/V3Earth";
import { RegStills } from "./acv/V2Stills";
import { RegDrone } from "./acv/V2Drone";
import { RegVeer } from "./acv/veer/VeerLocator";
import { RegVeerStrip } from "./acv/veer/VeerStrip";
import { RegVeerCalendar } from "./acv/veer/VeerCalendar";
import { RegVeerLocatorV2 } from "./acv/veer/VeerLocatorV2";
import { RegVeerFB1Killings } from "./acv/veer/VeerFB1Killings";
import { RegVeerI06Chennai } from "./acv/veer/VeerI06Chennai";
import { RegVeerCh3Maps } from "./acv/veer/VeerCh3Maps";
import { RegVeerCh2TwoStates } from "./acv/veer/VeerCh2TwoStates";
import { RegVeerIntroRecord } from "./acv/veer/VeerIntroRecord";
import { RegVeerV9Maps } from "./acv/veer/VeerV9Maps";
import { MyComposition } from "./Composition";
import { BuiltUpCount } from "./acv/BuiltUpCount";
import { BUILTUP_MAP_FRAMES, BuiltUpMap } from "./acv/BuiltUpMap";
import { LAKE3D_FRAMES, LakeToStation3D } from "./acv/LakeToStation3D";
import { LAKE3D_DAY_FRAMES, LakeToStation3DDay } from "./acv/LakeToStation3DDay";
import { ChapterCard, FactCard, PlaceLabel, StampOverlay, TitleCard } from "./acv/Overlays";
import { RESERVOIR_FRAMES, ReservoirGauge } from "./acv/ReservoirGauge";
import { LAKE3D_NOIR_FRAMES, LakeToStation3DNoir } from "./acv/LakeToStation3DNoir";
import { KKLofiPlayer, KKLofiThumb } from "./acv/KKLofiPlayer";
import KK_COVERS from "./acv/kk_covers.json";
import type { SkinName } from "./acv/KKPlayers";
import { TwoDeathsMap } from "./acv/TwoDeathsMap";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <RegMaps />
      <RegWater />
      <RegIllus />
      <RegCards />
      <RegArchive />
      <RegArchive3 />
      <RegEarth />
      <RegStills />
      <RegDrone />
      <RegVeer />
      <RegVeerStrip />
      <RegVeerCalendar />
      <RegVeerLocatorV2 />
      <RegVeerFB1Killings />
      <RegVeerI06Chennai />
      <RegVeerCh3Maps />
      <RegVeerCh2TwoStates />
      <RegVeerIntroRecord />
      <RegVeerV9Maps />
      <Composition id="ACV-BuiltUpCount" component={BuiltUpCount} durationInFrames={192} fps={24} width={1920} height={1080} />
      <Composition id="CH00-BuiltUpMap" component={BuiltUpMap} durationInFrames={BUILTUP_MAP_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-LakeToStation3D" component={LakeToStation3D} durationInFrames={LAKE3D_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-LakeToStation3D-Noir" component={LakeToStation3DNoir} durationInFrames={LAKE3D_NOIR_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-LakeToStation3D-Day" component={LakeToStation3DDay} durationInFrames={LAKE3D_DAY_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ finish: "matte" as const }} />
      <Composition id="CH01-LakeToStation3D-DayGloss" component={LakeToStation3DDay} durationInFrames={LAKE3D_DAY_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ finish: "glossy" as const }} />
      <Composition id="CH01-LakeToStation3D-Day-Bare" component={LakeToStation3DDay} durationInFrames={LAKE3D_DAY_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ finish: "matte" as const, bare: true }} />
      <Composition id="CH01-Sampangi-Kanteerava-Day-Bare" component={LakeToStation3DDay} durationInFrames={LAKE3D_DAY_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ finish: "matte" as const, scene: "kanteerava/scene.json", place: "SAMPANGI", lakeName: "SAMPANGI LAKE", newName: "KANTEERAVA STADIUM", newSub: "ON THE OLD LAKE BED", step: "STADIUM", bare: true }} />
      <Composition id="CH01-Sampangi-Kanteerava-Day" component={LakeToStation3DDay} durationInFrames={LAKE3D_DAY_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ finish: "matte" as const, scene: "kanteerava/scene.json", place: "SAMPANGI", lakeName: "SAMPANGI LAKE", newName: "KANTEERAVA STADIUM", newSub: "ON THE OLD LAKE BED", step: "STADIUM" }} />
      <Composition id="CH01-S01-ChapterCard" component={ChapterCardPaper} durationInFrames={CH1_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-S02-NoRiver" component={NoRiverMap} durationInFrames={NORIVER_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-S04-TankChain" component={TankChain} durationInFrames={TANKS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH01-S09-City1973" component={City1973} durationInFrames={CITY1973_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH02-S01-ChapterCard" component={ChapterCardMagnet} durationInFrames={CH2_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH02-S02-Institutions" component={Institutions} durationInFrames={INST_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH02-S04-Timeline" component={Timeline2} durationInFrames={TIMELINE_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH02-S05-Population" component={Population} durationInFrames={POP_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH02-S07-Census" component={CensusSheet} durationInFrames={CENSUS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S01-ChapterCard" component={ChapterCardBuild} durationInFrames={CH3_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S03-BuiltSteps" component={BuiltSteps} durationInFrames={STEPS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S03-BuiltMap" component={BuiltMap} durationInFrames={BUILTMAP_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S10-TowerMap" component={TowerMap} durationInFrames={TOWERMAP_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S05-LakesVanish" component={LakesVanish} durationInFrames={LAKES_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S06-Edge" component={Edge} durationInFrames={EDGE_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S09-Boundary" component={Boundary} durationInFrames={BOUNDARY_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH03-S10-TowerLines" component={TowerLines} durationInFrames={TOWER_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S01-ChapterCard" component={ChapterCardStopped} durationInFrames={CH4_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S03-Vehicles" component={Vehicles} durationInFrames={VEH_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S04-OneKm" component={OneKm} durationInFrames={ONEKM_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S05-ORR" component={OrrStretch} durationInFrames={ORR_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S06-TwoClocks" component={TwoClocks} durationInFrames={CLOCKS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S08-Metro" component={Metro} durationInFrames={METRO_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH04-S09-Loop" component={RoadLoop} durationInFrames={LOOP_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH05-S01-ChapterCard" component={ChapterCardPause} durationInFrames={CH5_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH05-S03-Exodus" component={Exodus} durationInFrames={EXODUS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH05-S06-Rent" component={Rent} durationInFrames={RENT_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH05-S07-Languages" component={Languages} durationInFrames={LANG_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S01-ChapterCard" component={ChapterCardLedger} durationInFrames={CH6_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S02-RunTimeline" component={RunTimeline} durationInFrames={RUN_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S03-ManyHands" component={ManyHands} durationInFrames={HANDS_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S04-GrowthBill" component={GrowthBill} durationInFrames={BILL_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S05-Guarantees" component={Guarantees} durationInFrames={GUAR_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH06-S06-Prices" component={Prices} durationInFrames={PRICES_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S01-ChapterCard" component={ChapterCardThirst} durationInFrames={CH7_CARD_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S02-KaveriRoute" component={KaveriRoute} durationInFrames={KAVERI_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S03-UnderCity" component={UnderCity} durationInFrames={UNDER_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S05-Reservoir2023" component={Reservoir} durationInFrames={RES_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ mode: "2023" as const }} />
      <Composition id="CH07-S06-Borewells" component={Borewells} durationInFrames={BORE_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S07-Supply" component={Supply} durationInFrames={SUPPLY_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH07-S09-Reservoir2026" component={Reservoir} durationInFrames={RES_FRAMES} fps={24} width={1920} height={1080} defaultProps={{ mode: "2026" as const }} />
      <Composition id="CH08-S01-Monsoon" component={Monsoon} durationInFrames={MONSOON_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH08-S02-HowLong" component={HowLong} durationInFrames={HOWLONG_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH08-S03-CensusForm" component={CensusForm} durationInFrames={CENSUS27_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH08-S06-EndCard" component={EndCard} durationInFrames={END_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH00-S06-ReservoirGauge" component={ReservoirGauge} durationInFrames={RESERVOIR_FRAMES} fps={24} width={1920} height={1080} />
      <Composition id="CH00-S07-Title" component={TitleCard} durationInFrames={168} fps={24} width={1920} height={1080} defaultProps={{ solid: true }} />
      <Composition id="CH00-S07-TitleAlpha" component={TitleCard} durationInFrames={168} fps={24} width={1920} height={1080} defaultProps={{ solid: false }} />
      {/* Kannada Klub lofi singles */}
      <Composition id="KK-NaguEndhidhe-Lofi" component={KKLofiPlayer} durationInFrames={Math.ceil(224.4 * 24)} fps={24} width={1920} height={1080}
        defaultProps={{ audio: "kk_nagu.wav", bg: "kk_nagu_bg.png", art: "kk_nagu_art.jpg", titleKn: "ನಗು ಎಂದಿದೆ", titleEn: "Nagu Endhidhe", subtitle: "Lofi Rain Drive", durationSec: 224.4,
          glowPoints: [{ x: 1462, y: 736, r: 110 }, { x: 1890, y: 672, r: 100 }, { x: 948, y: 344, r: 70 }] }} />
      <Composition id="KK-NaguEndhidhe-Thumb" component={KKLofiThumb} durationInFrames={1} fps={24} width={1920} height={1080} defaultProps={{ bg: "kk_nagu_bg.png", fg: "kk_nagu_fg.png", titleKn: "ನಗು ಎಂದಿದೆ", kicker: "LOFI · RAIN DRIVE" }} />
      <Composition id="KK-RoadTrip-Thumb" component={KKLofiThumb} durationInFrames={1} fps={24} width={1920} height={1080} defaultProps={{ bg: "kk_roadtrip_bg.png", fg: "kk_roadtrip_fg.png", titleKn: "ಕನ್ನಡ ರೋಡ್ ಟ್ರಿಪ್", kicker: "40 MIN LOFI MIX", titleLeft: 96, titleTop: 120, titleSize: 150, kickerLeft: 112, kickerTop: 352, bold: true }} />
      {/* Kannada Klub lofi covers (config: src/acv/kk_covers.json; files in public/kkcv/) */}
      {KK_COVERS.map((c) => (
        <React.Fragment key={c.slug}>
          <Composition id={`KKCV-${c.slug}`} component={KKLofiPlayer} durationInFrames={Math.ceil(c.durationSec * 24)} fps={24} width={1920} height={1080}
            defaultProps={{ audio: `kkcv/${c.slug}.mp3`, bg: `kkcv/${c.slug}_bg.jpg`, art: `kkcv/${c.slug}_art.jpg`, titleKn: c.titleKn, titleEn: c.titleEn, subtitle: "Lofi Cover",
              durationSec: c.durationSec, glowPoints: c.glowPoints as { x: number; y: number; r: number }[], fx: c.fx as "rain" | "motes" | "none", origin: c.origin, skin: c.skin as SkinName, accent: c.accent }} />
          <Composition id={`KKCV-${c.slug}-Thumb`} component={KKLofiThumb} durationInFrames={1} fps={24} width={1920} height={1080}
            defaultProps={{ bg: `kkcv/${c.slug}_bg.jpg`, fg: `kkcv/${c.slug}_fg.png`, titleKn: c.titleKn, kicker: (c as { kicker?: string }).kicker ?? "LOFI COVER", bold: true,
              ...((c as { thumb?: object }).thumb ?? {}) }} />
          <Composition id={`KKCV-${c.slug}-Short`} component={KKLofiPlayer} durationInFrames={Math.round(c.short.seconds * 24)} fps={24} width={1080} height={1920}
            defaultProps={{ audio: `kkcv/${c.slug}.mp3`, bg: `kkcv/${c.slug}_bg.jpg`, art: `kkcv/${c.slug}_art.jpg`, titleKn: c.titleKn, titleEn: c.titleEn, subtitle: "Lofi Cover",
              durationSec: c.durationSec, glowPoints: [], fx: c.fx as "rain" | "motes" | "none", origin: "50% 40%", skin: c.skin as SkinName, accent: c.accent,
              short: true, focusX: c.short.focusX, audioStart: c.short.audioStart }} />
        </React.Fragment>
      ))}
      {/* overlays: render with alpha (ProRes 4444) */}
      <Composition id="TD-MontBlancMap" component={TwoDeathsMap} durationInFrames={144} fps={24} width={1088} height={1920} />
      <Composition id="OV-Fact" component={FactCard} durationInFrames={120} fps={24} width={1920} height={1080} defaultProps={{ kicker: "MAR 2024", big: "6,900", sub: "of 13,900 borewells ran dry" }} />
      <Composition id="OV-Stamp" component={StampOverlay} durationInFrames={96} fps={24} width={1920} height={1080} defaultProps={{ text: "SEP 2022" }} />
      <Composition id="OV-Place" component={PlaceLabel} durationInFrames={120} fps={24} width={1920} height={1080} defaultProps={{ name: "Outer Ring Road" }} />
      <Composition id="OV-Chapter" component={ChapterCard} durationInFrames={120} fps={24} width={1920} height={1080} defaultProps={{ n: "1", name: "The Garden", solid: false }} />
    </>
  );
};
