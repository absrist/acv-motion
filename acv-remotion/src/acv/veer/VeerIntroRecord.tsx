// Veerappan cold open, scene 6: the record card, 8 July 1999 (2026-12-22, Mac). A typed card on the dark desk (the desk and the paper
// are the newspaper kit's: _kit/acv_news.py), Special Elite, an amber marker on the plan. The date is its own layer (user, 22 Dec):
// gold, top left, no box, on the dark desk so it reads. No source number on screen (Supreme Court, Abdul Karim vs State of
// Karnataka, 7 Nov 2000: goes in the description). public/veer/news_desk.jpg and news_paper.jpg are copies of the ones acv_news.build()
// makes in assets/media (bought textures, not synced: copy them there on each machine). 8 s. Layers: all, plate (desk + card), dates.
import React from "react";
import { AbsoluteFill, Composition, interpolate, staticFile, useCurrentFrame } from "remotion";
import { useFonts } from "./VeerLocator";
import { glowDefs } from "./veerFinal";
import { FPS, NEON, clamp01, ramp } from "./VeerLocatorV2";
const N = 8 * FPS;
const LINES: { t: string; hl?: boolean }[] = [{ t: "KARNATAKA'S POLICE CHIEF" }, { t: "WARNS TAMIL NADU:" }, { t: "VEERAPPAN PLANS TO KIDNAP", hl: true }, { t: "RAJKUMAR AT GAJANUR", hl: true }];
type L = "all" | "plate" | "dates";
export const VeerIntroRecord: React.FC<{ layer?: L }> = ({ layer = "all" }) => {
  useFonts();
  const f = useCurrentFrame(); const plate = layer !== "dates", dates = layer !== "plate";
  const z = interpolate(f, [0, N], [1.0, 1.045]); const inn = ramp(f, 0, 14);
  return (
    <AbsoluteFill style={{ background: plate ? "#050807" : "transparent", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: 0, height: 0 }} dangerouslySetInnerHTML={{ __html: glowDefs(f) }} />
      {plate ? <AbsoluteFill style={{ transform: `scale(${z})`, opacity: inn }}>
        <img src={staticFile("veer/news_desk.jpg")} style={{ position: "absolute", width: 1920, height: 1080, objectFit: "cover", filter: "brightness(.95)" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 1000px 620px at 50% 56%, rgba(255,190,110,.10) 0%, rgba(255,170,90,.03) 55%, rgba(0,0,0,0) 80%)" }} />
        <div style={{ position: "absolute", left: 360, top: 290, width: 1200, height: 580, transform: "rotate(-1.1deg)", boxShadow: "0 26px 60px rgba(0,0,0,.75), 0 4px 10px rgba(0,0,0,.6)", borderRadius: 5, overflow: "hidden" }}>
          <img src={staticFile("veer/news_paper.jpg")} style={{ position: "absolute", width: 1500, height: 1000, left: -140, top: -190, filter: "brightness(.80) saturate(.8)" }} />
          <div style={{ position: "absolute", left: 90, right: 90, top: 74, height: 5, borderTop: "2px solid rgba(40,34,28,.6)", borderBottom: "1px solid rgba(40,34,28,.45)" }} />
          <div style={{ position: "absolute", left: 90, right: 90, bottom: 74, borderTop: "1px solid rgba(40,34,28,.45)" }} />
          <div style={{ position: "absolute", left: 0, top: 0, width: 1200, height: 580, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 20 }}>
            {LINES.map((l, i) => { const w = clamp01((f - 52 - (i - 2) * 16) / 16); return (
              <div key={i} style={{ position: "relative", fontFamily: "Special Elite", fontSize: 54, lineHeight: 1.12, color: "#1b1815", letterSpacing: ".03em", whiteSpace: "nowrap", padding: "6px 16px 0", opacity: clamp01((f - 8 - i * 7) / 8) }}>
                {l.hl ? <div style={{ position: "absolute", left: 0, top: 2, height: 62, width: `${w * 100}%`, background: "rgba(244,163,64,.62)", mixBlendMode: "multiply", borderRadius: 3 }} /> : null}
                <span style={{ position: "relative" }}>{l.t}</span>
              </div>); })}
          </div>
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,.38) 100%)" }} />
        </div>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 54%, rgba(0,0,0,0) 52%, rgba(0,0,0,.6) 100%)" }} />
      </AbsoluteFill> : null}
      {plate ? <AbsoluteFill style={{ backgroundImage: `url(${staticFile("veer/grain.png")})`, backgroundPosition: `${(f * 37) % 256}px ${(f * 61) % 256}px`, opacity: 0.10, mixBlendMode: "overlay" }} /> : null}
      {dates ? <div style={{ ...NEON, left: 70, top: 52, fontSize: 50, letterSpacing: ".06em", filter: "url(#acvGlowDate)", opacity: inn }}>8 July 1999</div> : null}
    </AbsoluteFill>
  );
};
export const RegVeerIntroRecord: React.FC = () => (<>{(["all", "plate", "dates"] as L[]).map((l) => <Composition key={l} id={`VEER-INTRO-S06-Record-v1-${l}`} component={VeerIntroRecord} defaultProps={{ layer: l }} durationInFrames={N} fps={FPS} width={1920} height={1080} />)}</>);
