// Build report/executive_brief.pptx from report/brief_content.json (written by build_brief.py).
// Every text box, KPI card and table is native and editable; charts are the validated chart images.
// Run: node python/build_pptx.js  (apply_theme.js writes the colour theme into the file)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");
const { applyTheme } = require(process.env.PPTX_SKILL ? process.env.PPTX_SKILL + "/scripts/apply_theme.js" : "./apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(ROOT, "report", "brief_content.json"), "utf8"));
const C = { gold: "8A5E08", bar: "C98A12", char: "2E3238", band: "F2F3F5", line: "DCDFE4", tint: "FBF3E0", brick: "B5432A",
            brickTint: "F8E6E1", brickInk: "9A3520", ink: "23262B", sub: "3D424A", white: "FFFFFF", iconAlert: "F6D5CD" };
const HEAD = "Bookman Old Style", BODY = "Arial";
const THEME = { name: "Pizza mustard", headFontFace: HEAD, bodyFontFace: BODY,
  colors: { dk1: C.ink, lt1: C.white, dk2: C.char, lt2: C.band, accent1: C.bar, accent2: "EDD39C", accent3: C.brick,
            accent4: C.char, accent5: C.line, accent6: C.sub, hlink: C.gold, folHlink: C.sub } };
const PW = 16, PH = 15.2, MX = 0.6, CW = PW - 2 * MX;

async function iconPng(name, color) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="256" height="256" fill="none" stroke="#${color}" ` +
              `stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${D.icons[name]}</svg>`;
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, color: C.ink, valign: "top" }, o));
}

function band(slide, pg, h, withLede) {
  slide.background = { color: "FFFDF8" };
  text(slide, pg.where, { x: MX, y: 0.38, w: 8, h: 0.3, fontSize: 11, bold: true, color: C.gold });
  text(slide, [{ text: "Prepared by ", options: {} }, { text: "Charity Umoh", options: { bold: true, breakLine: true } },
               { text: "Business Analyst, Business Intelligence" }],
       { x: PW - MX - 4, y: 0.38, w: 4, h: 0.5, fontSize: 11, align: "right" });
  text(slide, pg.title, { x: MX, y: 0.85, w: 14, h: pg.title.length > 75 ? 1.05 : 0.6, fontFace: HEAD, fontSize: 26, bold: true, valign: "middle", objectName: "Headline" });
  if (withLede) text(slide, pg.lede, { x: MX, y: pg.title.length > 75 ? 2.05 : 1.6, w: 13.6, h: 0.7, fontSize: 12.5, lineSpacingMultiple: 1.15 });
}

async function kpi(slide, k, x, y, w, h, big) {
  slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.06, fill: { color: k.alert ? C.brickTint : C.white }, line: { type: "none" },
                                objectName: `KPI ${k.label}` });
  slide.addShape("rect", { x, y, w: 0.07, h, fill: { color: k.alert ? C.brick : C.bar }, line: { type: "none" } });
  slide.addShape("ellipse", { x: x + w - 0.52, y: y + 0.14, w: 0.38, h: 0.38, fill: { color: k.alert ? C.iconAlert : C.tint }, line: { type: "none" } });
  slide.addImage({ data: await iconPng(k.icon, k.alert ? C.brickInk : C.gold), x: x + w - 0.455, y: y + 0.205, w: 0.25, h: 0.25, altText: k.label });
  text(slide, k.label, { x: x + 0.24, y: y + 0.16, w: w - 0.85, h: 0.26, fontSize: 11.5, bold: true });
  text(slide, k.value, { x: x + 0.24, y: y + (big ? 0.55 : 0.44), w: w - 0.35, h: 0.46, fontSize: big ? 25 : 22, bold: true,
                         color: k.alert ? C.brickInk : C.char });
  text(slide, k.sub, { x: x + 0.24, y: y + (big ? 1.05 : 0.92), w: w - 0.35, h: 0.25, fontSize: 10.5 });
}

function card(slide, c, x, y, w, h, story, twoLine) {
  const tH = twoLine ? 0.52 : 0.3, off = twoLine ? 0.22 : 0;
  slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.08, fill: { color: C.white }, line: { color: C.line, width: 1.25 },
                                objectName: `Visual ${c.kicker} ${c.title}` });
  slide.addShape("rect", { x: x + 0.02, y: y + h - story, w: w - 0.04, h: story - 0.03, fill: { color: c.alert ? C.brickTint : C.tint },
                           line: { type: "none" } });
  text(slide, c.kicker, { x: x + 0.2, y: y + 0.13, w: w - 0.4, h: 0.22, fontSize: 10.5, bold: true, color: c.alert ? C.brickInk : C.gold });
  text(slide, c.title, { x: x + 0.2, y: y + 0.36, w: w - 0.4, h: tH, fontFace: HEAD, fontSize: 13.5, bold: true, valign: "top" });
  text(slide, c.sub, { x: x + 0.2, y: y + 0.68 + off, w: w - 0.4, h: 0.22, fontSize: 9.5, color: C.sub });
  const top = y + 0.95 + off, avail = h - story - 1.0 - off, iw = Math.min(w - 0.3, avail / c.aspect), ih = iw * c.aspect;
  slide.addImage({ path: path.join(ROOT, "images", "dashboard", c.img), x: x + (w - iw) / 2, y: top, w: iw, h: ih, altText: c.title });
  text(slide, c.story, { x: x + 0.2, y: y + h - story + 0.06, w: w - 0.4, h: story - 0.14, fontSize: 10.5, valign: "middle" });
}

function footer(slide, t, n) {
  text(slide, t, { x: MX, y: PH - 0.4, w: 12.8, h: 0.25, fontSize: 9, color: C.sub });
  text(slide, `Page ${n} of 3`, { x: PW - MX - 1.5, y: PH - 0.4, w: 1.5, h: 0.25, fontSize: 9, color: C.sub, align: "right" });
}

(async () => {
  const pres = new pptxgen();
  pres.defineLayout({ name: "BRIEF", width: PW, height: PH });
  pres.layout = "BRIEF";
  pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
  pres.author = "Charity Umoh";
  pres.title = "Pizza Sales Analytics";

  // Page 1: KPI rail on the left, six visuals in two columns
  {
    const pg = D.pages[0], s = pres.addSlide();
    band(s, pg, 2.62, true);
    const y0 = 2.8, railW = 2.95, bottom = PH - 0.55;
    s.addShape("roundRect", { x: MX, y: y0, w: railW, h: bottom - y0, rectRadius: 0.1, fill: { color: "F9EFD6" }, line: { type: "none" },
                              objectName: "KPI base" });
    const kh = (bottom - y0 - 0.15 * 2 - 0.12 * 5) / 6;
    for (let i = 0; i < 6; i++) await kpi(s, pg.kpis[i], MX + 0.15, y0 + 0.15 + i * (kh + 0.12), railW - 0.3, kh, true);
    const gx = MX + railW + 0.2, gw = (PW - MX - gx - 0.15) / 2, gh = (bottom - y0 - 0.15 * 2) / 3;
    pg.cards.forEach((c, i) => card(s, c, gx + (i % 2) * (gw + 0.15), y0 + Math.floor(i / 2) * (gh + 0.15), gw, gh, 0.86, c.title.length > 48));
    footer(s, D.footers[0], 1);
  }

  // Page 2: three callouts, then Top 5 and Bottom 5 side by side for revenue, pizzas sold and orders
  {
    const pg = D.pages[1], s = pres.addSlide();
    band(s, pg, 3.85, true);
    const kw = (CW - 0.32) / 3;
    for (let i = 0; i < 3; i++) await kpi(s, pg.kpis[i], MX + i * (kw + 0.16), 2.62, kw, 1.2, false);
    const gw = (CW - 0.16) / 2;
    const y0 = 4.12, bottom = PH - 0.55, gh = (bottom - y0 - 0.15 * 2) / 3;
    pg.cards.forEach((c, i) => card(s, c, MX + (i % 2) * (gw + 0.16), y0 + Math.floor(i / 2) * (gh + 0.15), gw, gh, 0.7));
    footer(s, D.footers[1], 2);
  }

  // Page 3: findings and proposed actions, how it was built, weakest pizzas, data model
  {
    const pg = D.pages[2], s = pres.addSlide();
    band(s, pg, 2.1, false);
    text(s, "Finding", { x: MX + 0.2, y: 2.35, w: 4.5, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true });
    text(s, "Proposed action", { x: MX + 5.25, y: 2.35, w: 6, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true });
    let y = 2.78;
    for (const p of pg.pairs) {
      const h = 0.68;
      s.addShape("roundRect", { x: MX, y, w: CW, h, rectRadius: 0.06, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
      s.addShape("rect", { x: MX + 0.02, y: y + 0.02, w: 5.05, h: h - 0.04, fill: { color: p.alert ? C.brickTint : C.tint }, line: { type: "none" } });
      text(s, p.finding, { x: MX + 0.2, y, w: 4.7, h, fontSize: 11.5, bold: true, valign: "middle" });
      text(s, p.action, { x: MX + 5.25, y, w: CW - 5.45, h, fontSize: 11.5, valign: "middle" });
      y += h + 0.1;
    }
    const y2 = y + 0.2, colW = (CW - 0.3) / 2;
    text(s, "How I built it", { x: MX, y: y2, w: colW, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true });
    text(s, pg.how.map((h, i) => ({ text: h, options: { breakLine: i < pg.how.length - 1, paraSpaceAfter: 6 } })),
         { x: MX, y: y2 + 0.48, w: colW, h: 1.7, fontSize: 11.5, lineSpacingMultiple: 1.1 });
    const ty = y2 + 2.35;
    text(s, "Five lowest earning pizza types", { x: MX, y: ty, w: colW, h: 0.32, fontFace: HEAD, fontSize: 14.5, bold: true });
    text(s, "Ranked by revenue, with pizzas sold and orders", { x: MX, y: ty + 0.33, w: colW, h: 0.25, fontSize: 10, color: C.sub });
    const hdr = ["Pizza", "Category", "Pizzas sold", "Orders", "Revenue"].map((t, i) => ({ text: t,
      options: { bold: true, fill: { color: "F3E3BF" }, align: i > 1 ? "right" : "left" } }));
    const rows = pg.weak.map(r => r.map((t, i) => ({ text: t, options: { align: i > 1 ? "right" : "left", fill: { color: C.white } } })));
    s.addTable([hdr, ...rows], { x: MX, y: ty + 0.65, w: colW, colW: [2.3, 1.3, 1.2, 1.0, 1.2].map(v => v * colW / 7.0),
      fontFace: BODY, fontSize: 10.5, color: C.ink, rowH: 0.3, margin: [0.03, 0.12, 0.03, 0.12],
      border: { type: "solid", color: C.line, pt: 0.75 }, objectName: "Five lowest earning pizzas" });
    const mx = MX + colW + 0.3, mw = colW - 0.5, mh = mw * D.model_aspect;
    s.addShape("roundRect", { x: mx, y: y2, w: colW, h: 1.2 + mh + 0.3, rectRadius: 0.08, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
    text(s, "Data model", { x: mx + 0.25, y: y2 + 0.18, w: colW - 0.5, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true });
    text(s, "Star schema as it appears in Power BI model view: one fact table of pizza lines, three dimensions, one-to-many relationships.",
         { x: mx + 0.25, y: y2 + 0.62, w: colW - 0.5, h: 0.45, fontSize: 10, color: C.sub });
    s.addImage({ path: path.join(ROOT, "images", "model_pizza.png"), x: mx + 0.25, y: y2 + 1.2, w: mw, h: mh, altText: "Data model" });
    footer(s, D.footers[2], 3);
  }

  const out = path.join(ROOT, "report", "executive_brief.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
