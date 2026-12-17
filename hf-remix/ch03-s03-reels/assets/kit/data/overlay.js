/* Overlay mode (user, 2026-12-18: "stick to creating the overlays"): the shot renders with a TRANSPARENT background,
   to sit over footage (ComfyUI clips) in Premiere. No black page, no panel fill, no vignette, no grain (grain goes on in
   the edit). The year keyboard stays as the film's clock, on a soft dark scrim so it reads over any picture.
   Load after kit.css; call OV.on() before C1.setup(). For stills, add ?bg=<image url> to the page to preview over a
   picture (never used in renders). */
window.OV = (() => {
  const css = `
    html, body, #root { background: transparent !important; }
    #vig, #grain { display: none !important; }
    #c1panel { background: transparent !important; }
    #c1edge { display: none !important; }
    #ovscrim { position:absolute; left:0; top:820px; width:1920px; height:260px; pointer-events:none;
      background: linear-gradient(180deg, rgba(5,6,8,0) 0%, rgba(5,6,8,0.62) 42%, rgba(5,6,8,0.78) 100%); }
    #ovtop { position:absolute; left:0; top:0; width:1920px; height:150px; pointer-events:none;
      background: linear-gradient(180deg, rgba(5,6,8,0.55) 0%, rgba(5,6,8,0) 100%); }
    #bar { text-shadow: 0 1px 6px rgba(0,0,0,0.8); }
    #ovbg { position:absolute; inset:0; background-size:cover; background-position:center; }`;
  function on() {
    document.head.insertAdjacentHTML("beforeend", `<style>${css}</style>`);
    const st = document.getElementById("stage");
    st.insertAdjacentHTML("afterbegin", `<div id="ovtop"></div><div id="ovscrim"></div>`);
    const bg = new URLSearchParams(location.search).get("bg") || window.OV_PREVIEW_BG;
    if (bg) st.insertAdjacentHTML("afterbegin", `<div id="ovbg" style="background-image:url('${bg}')"></div>`);
  }
  // the two colours of the film + cream; glass panels for cards over footage
  const A = "#ffc857", B = "#2d5b7c", B2 = "#5f8fb3", CREAM = "#ece6da";
  function glass(c, x, y, w, h, r, o = {}) {
    c.save(); c.beginPath(); c.roundRect(x, y, w, h, r);
    const g = c.createLinearGradient(x, y, x, y + h);
    g.addColorStop(0, o.top || "rgba(24,38,52,0.78)"); g.addColorStop(1, o.bot || "rgba(8,12,18,0.82)");
    c.fillStyle = g; c.fill();
    c.lineWidth = o.lw || 1.5; c.strokeStyle = o.edge || "rgba(140,180,210,0.28)"; c.stroke();
    c.restore();
  }
  return { on, glass, A, B, B2, CREAM };
})();
