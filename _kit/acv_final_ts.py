"""Write the kit's FINAL look (the neon golden-orange glow filters, 20 Dec 16:15) as a TypeScript module for Remotion,
so Remotion comps (CH10 S09 calendar, S05/S15 locators) glow exactly like the HyperFrames overlays (one source of truth:
acv_routes.GLOW_DEFS). Run after any change to the glow:  python -I acv_final_ts.py
Remotion side: import { GLOW_DEFS, glowDefs } from "./veerFinal"; render glowDefs(frame) once per frame (moves the grain
every 2 frames, like acv_cards.build does)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acv_routes as R  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "acv-remotion", "src", "acv", "veer", "veerFinal.ts")
ts = ("// Written by motion/_kit/acv_final_ts.py from acv_routes.GLOW_DEFS (do not edit by hand).\n"
      "// The film's neon golden-orange glow (user, 20 Dec 16:15: approved): filters acvGlowDate, acvGlowDay, acvGlowLine, acvGrain.\n"
      f"export const GLOW_DEFS = {R.json.dumps(R.GLOW_DEFS) if hasattr(R, 'json') else __import__('json').dumps(R.GLOW_DEFS)};\n"
      "// the grain in the outer glow moves every 2 frames (a new feTurbulence seed)\n"
      "export const glowDefs = (frame: number) => { let i = 0; const s = Math.floor(frame / 2);\n"
      "  return GLOW_DEFS.replace(/seed=\"\\d+\"/g, () => `seed=\"${1 + ((s * 7919 + (i++) * 131) % 9973)}\"`); };\n")
open(OUT, "w", encoding="utf-8").write(ts)
print("wrote", OUT, len(ts))
