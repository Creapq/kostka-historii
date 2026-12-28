// Flat hand-drawn face decals. Coordinates are (u, v) in the head's front bounding square (0..1, origin top-left),
// measured on the reference: eye centres (0.33, 0.44) / (0.67, 0.44), eye radius 0.115, mouth centre (0.5, 0.85),
// line width 0.022. A face is a combination of eyes + brows + mouth; expressions are named combinations.
export type Eyes = "open" | "closedWavy" | "arcs" | "hollow" | "halfLid" | "chevron" | "dots" | "lines" | "sharp";
export type Brows = "none" | "soft" | "angry" | "worried" | "oneArch" | "raised";
export type Mouth = "smallD" | "bigD" | "frown" | "dash" | "smirk" | "grit" | "teethGrid" | "zigzag" | "smileU" | "wideU" | "o" | "scream" | "wavy";
export type FaceSpec = { eyes: Eyes; brows?: Brows; mouth: Mouth; look?: [number, number]; cheeks?: boolean };
/** per-frame changes laid over an expression: a talking mouth, a blink, where the eyes look */
export type FaceOpts = { mouth?: Mouth; blink?: boolean; look?: [number, number]; gear?: string };
const LOCKED_MOUTHS: Mouth[] = ["scream", "grit", "teethGrid", "zigzag"]; // too specific to be replaced by a talking mouth
const BLINKABLE: Eyes[] = ["open", "halfLid", "hollow", "dots", "sharp"];
export const faceKey = (name: string, o?: FaceOpts) => name + (o?.mouth ?? "") + (o?.blink ? "b" : "") + (o?.look ? o.look.join(",") : "") + (o?.gear ?? "");

export const EXPRESSIONS: Record<string, FaceSpec> = {
  neutralTalk: { eyes: "open", mouth: "smallD" }, // E01
  laugh: { eyes: "closedWavy", brows: "raised", mouth: "bigD" }, // E02
  bigHappy: { eyes: "open", brows: "raised", mouth: "bigD" }, // E03
  angryTalk: { eyes: "open", brows: "angry", mouth: "smallD" }, // E04
  angryFrown: { eyes: "open", brows: "angry", mouth: "frown" }, // E05
  smug: { eyes: "halfLid", brows: "oneArch", mouth: "smirk" }, // E06
  hollowShock: { eyes: "open", brows: "raised", mouth: "o" }, // E07; było "hollow": czarne, puste oczy w zbliżeniach (pokretlo, 21.12)
  deadpan: { eyes: "lines", mouth: "wavy" }, // E08
  blank: { eyes: "open", mouth: "dash" }, // E09
  worried: { eyes: "open", brows: "worried", mouth: "frown", look: [0.03, 0] }, // E10
  disgust: { eyes: "chevron", mouth: "o", cheeks: true }, // E11
  scream: { eyes: "open", brows: "worried", mouth: "scream" }, // E12
  nervous: { eyes: "open", brows: "worried", mouth: "zigzag" }, // E13
  grittedAngry: { eyes: "open", brows: "angry", mouth: "teethGrid" }, // E14
  happyArcs: { eyes: "arcs", brows: "raised", mouth: "smileU", cheeks: false }, // E15
  dotSmile: { eyes: "dots", mouth: "wideU" }, // E16
  eyesClosedTalk: { eyes: "lines", mouth: "smallD" },
  mouthSmall: { eyes: "open", brows: "raised", mouth: "o" },
  cool: { eyes: "sharp", brows: "angry", mouth: "dash" }, // calm and sure of himself (zero, 22.12)
  coolSmirk: { eyes: "sharp", brows: "angry", mouth: "smirk" },
  coolAngry: { eyes: "sharp", brows: "angry", mouth: "grit" },
  sad: { eyes: "open", brows: "worried", mouth: "dash", look: [0, 0.045] }, // grief, eyes down (ostatni)
  brave: { eyes: "open", brows: "angry", mouth: "dash" }, // made up his mind (wszystkie)
  awe: { eyes: "open", brows: "raised", mouth: "smallD", look: [0, -0.045] }, // looking up at something huge
  softSmile: { eyes: "open", brows: "soft", mouth: "smileU" },
  yawn: { eyes: "lines", brows: "soft", mouth: "scream" }, // wide sleepy yawn (wulkan)
};

const INK = "#0b0b0b";

/** draw a face on a square canvas of side S (transparent background) */
export const drawFace = (g: CanvasRenderingContext2D, S: number, base: FaceSpec, opts: FaceOpts = {}) => {
  const spec: FaceSpec = { ...base };
  if (opts.mouth && !LOCKED_MOUTHS.includes(spec.mouth)) spec.mouth = opts.mouth;
  if (opts.blink && BLINKABLE.includes(spec.eyes)) spec.eyes = "lines";
  if (opts.look) spec.look = opts.look;
  const RED = (opts.gear ?? "").split("|").includes("r1"), WHITE = RED ? "#ffd6d6" : "#fff";
  const P = (u: number) => u * S, iris = (opts.gear ?? "").split("|").find((x) => x[0] === "i")?.slice(1);
  // soft depth under the drawing: blush on the cheeks and a small nose shadow (round 3: faces read flat without them)
  for (const cx of [0.2, 0.8]) { const bl = g.createRadialGradient(P(cx), P(0.68), 0, P(cx), P(0.68), P(0.12)); bl.addColorStop(0, "rgba(232,96,96,0.30)"); bl.addColorStop(1, "rgba(232,96,96,0)"); g.fillStyle = bl; g.fillRect(P(cx - 0.13), P(0.55), P(0.26), P(0.26)); }
  g.strokeStyle = "rgba(90,45,30,0.45)"; g.lineWidth = 0.02 * S; g.lineCap = "round"; g.beginPath(); g.moveTo(P(0.47), P(0.645)); g.quadraticCurveTo(P(0.5), P(0.67), P(0.53), P(0.645)); g.stroke();
  const lw = 0.03 * S; // bolder than the 0.022 first measured: thin lines vanished in medium and wide shots
  g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = lw; g.strokeStyle = INK; g.fillStyle = INK;
  const ex = [0.33, 0.67], ey = 0.44, er = 0.142; // 21.12: bigger eyes, the mimika has to read in medium shots
  const [lx, ly] = spec.look ?? [0, 0];
  const line = (pts: [number, number][]) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(P(x), P(y)) : g.moveTo(P(x), P(y)))); g.stroke(); };

  ex.forEach((cx, i) => {
    const side = i === 0 ? -1 : 1; // -1 = viewer's left eye
    switch (spec.eyes) {
      case "open":
        g.fillStyle = WHITE; g.beginPath(); g.arc(P(cx), P(ey), P(er), 0, Math.PI * 2); g.fill(); g.stroke();
        { // big glossy iris (thumbnail style): dark brown to black, two catch-lights
          const ix = P(cx + lx), iy = P(ey + ly), ir = P(0.079);
          const irg = g.createRadialGradient(ix, iy + ir * 0.3, ir * 0.1, ix, iy, ir);
          irg.addColorStop(0, iris ?? "#8a5430"); irg.addColorStop(0.45, iris ?? "#4a2614"); irg.addColorStop(0.62, "#140a06"); irg.addColorStop(1, INK);
          g.fillStyle = irg; g.beginPath(); g.arc(ix, iy, ir, 0, Math.PI * 2); g.fill();
          g.fillStyle = "#fff"; g.beginPath(); g.arc(ix - P(0.026), iy - P(0.028), P(0.026), 0, Math.PI * 2); g.fill();
          g.beginPath(); g.arc(ix + P(0.02), iy + P(0.022), P(0.009), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        }
        break;
      case "sharp": { // narrowed, slanted: a heavy upper lid, a bright iris cut by it
        const eye = () => { g.beginPath(); g.moveTo(P(cx - side * 0.125), P(ey + 0.025)); g.lineTo(P(cx + side * 0.13), P(ey - 0.065)); g.quadraticCurveTo(P(cx + side * 0.13), P(ey + 0.09), P(cx), P(ey + 0.095)); g.quadraticCurveTo(P(cx - side * 0.09), P(ey + 0.09), P(cx - side * 0.125), P(ey + 0.025)); g.closePath(); };
        g.fillStyle = WHITE; eye(); g.fill(); g.save(); g.clip();
        g.fillStyle = iris ?? "#5a3420"; g.beginPath(); g.arc(P(cx + lx), P(ey + 0.025 + ly), P(0.066), 0, Math.PI * 2); g.fill(); g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + 0.025 + ly), P(0.03), 0, Math.PI * 2); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx + lx - 0.02), P(ey + 0.005 + ly), P(0.015), 0, Math.PI * 2); g.fill(); g.restore();
        g.lineWidth = lw * 0.8; eye(); g.stroke(); g.lineWidth = lw * 1.7; line([[cx - side * 0.135, ey + 0.025], [cx + side * 0.145, ey - 0.072]]); g.lineWidth = lw; g.fillStyle = INK;
        break;
      }
      case "hollow":
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx), P(ey), P(0.16), 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx + 0.02), P(ey - 0.02), P(0.025), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
      case "halfLid":
        g.fillStyle = WHITE; g.beginPath(); g.arc(P(cx), P(ey), P(er), -0.05 * Math.PI, 1.05 * Math.PI); g.closePath(); g.fill(); g.stroke();
        g.fillStyle = INK; g.beginPath(); g.arc(P(cx + lx), P(ey + 0.04), P(0.042), 0, Math.PI * 2); g.fill();
        break;
      case "closedWavy":
        g.beginPath(); g.moveTo(P(cx - 0.1), P(ey)); g.quadraticCurveTo(P(cx - 0.04), P(ey - 0.05), P(cx), P(ey - 0.015));
        g.quadraticCurveTo(P(cx + 0.05), P(ey + 0.02), P(cx + 0.1), P(ey + 0.02 * -side)); g.stroke();
        break;
      case "lines":
        g.beginPath(); g.moveTo(P(cx - 0.08), P(ey)); g.quadraticCurveTo(P(cx), P(ey + 0.012), P(cx + 0.08), P(ey - 0.004)); g.stroke();
        break;
      case "arcs":
        g.beginPath(); g.moveTo(P(cx - 0.1), P(ey + 0.03)); g.quadraticCurveTo(P(cx), P(ey - 0.1), P(cx + 0.1), P(ey + 0.03)); g.stroke();
        break;
      case "chevron": // viewer's left eye is "<", right eye is ">"  (points outward)
        g.strokeStyle = "#3a1f14";
        line([[cx - side * 0.08, ey - 0.07], [cx + side * 0.09, ey], [cx - side * 0.08, ey + 0.07]]);
        g.strokeStyle = INK;
        break;
      case "dots":
        g.beginPath(); g.ellipse(P(cx), P(ey), P(0.034), P(0.052), 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.arc(P(cx - 0.01), P(ey - 0.02), P(0.011), 0, Math.PI * 2); g.fill(); g.fillStyle = INK;
        break;
    }
    if (RED && (spec.eyes === "open" || spec.eyes === "halfLid" || spec.eyes === "sharp")) { // ogorek: bloodshot, red veins and a red rim under the eye
      g.save(); g.strokeStyle = "rgba(220,30,40,0.9)"; g.lineWidth = 0.008 * S;
      for (const [a, l] of [[0.2, 0.05], [2.9, 0.05], [3.5, 0.04], [-0.4, 0.04]] as const) { const x0 = cx + Math.cos(a) * er * 0.95, y0 = ey + Math.sin(a) * er * 0.95; g.beginPath(); g.moveTo(P(x0), P(y0)); g.quadraticCurveTo(P(x0 - Math.cos(a) * l * 0.5 + 0.01), P(y0 - Math.sin(a) * l * 0.5 + 0.01), P(x0 - Math.cos(a) * l), P(y0 - Math.sin(a) * l)); g.stroke(); }
      g.strokeStyle = "rgba(230,40,50,0.75)"; g.lineWidth = 0.02 * S; g.beginPath(); g.arc(P(cx), P(ey), P(er + 0.012), 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); g.restore(); g.strokeStyle = INK; g.fillStyle = INK;
    }
    g.lineWidth = lw * 1.8;
    switch (spec.brows ?? "soft") {
      case "soft": { // default: a soft tapered brown brow, so every face reads alive
        g.save(); g.strokeStyle = "#2a160e"; g.lineWidth = lw * 1.7;
        g.beginPath(); g.moveTo(P(cx - side * 0.1), P(ey - er - 0.035)); g.quadraticCurveTo(P(cx - side * 0.01), P(ey - er - 0.085), P(cx + side * 0.1), P(ey - er - 0.05)); g.stroke();
        g.restore(); break;
      }
      case "raised": { // surprise, joy: high round arches
        g.save(); g.strokeStyle = "#2a160e"; g.lineWidth = lw * 1.7;
        g.beginPath(); g.moveTo(P(cx - 0.1), P(ey - er - 0.05)); g.quadraticCurveTo(P(cx), P(ey - er - 0.14), P(cx + 0.1), P(ey - er - 0.05)); g.stroke();
        g.restore(); break;
      }
      case "angry": line([[cx + side * 0.12, ey - er - 0.08], [cx - side * 0.09, ey - er + 0.035]]); break;
      case "worried": line([[cx + side * 0.11, ey - er - 0.005], [cx - side * 0.07, ey - er - 0.07]]); break;
      case "oneArch":
        if (i === 1) { g.beginPath(); g.moveTo(P(cx - 0.09), P(ey - er - 0.05)); g.quadraticCurveTo(P(cx), P(ey - er - 0.13), P(cx + 0.09), P(ey - er - 0.06)); g.stroke(); }
        break;
    }
    g.lineWidth = lw;
  });

  const mx = 0.5, my = 0.85;
  const openD = (w: number, h: number) => {
    g.fillStyle = INK; g.beginPath(); g.moveTo(P(mx - w / 2), P(my - h / 2));
    g.lineTo(P(mx + w / 2), P(my - h / 2));
    g.quadraticCurveTo(P(mx + w / 2), P(my + h * 0.75), P(mx), P(my + h * 0.62));
    g.quadraticCurveTo(P(mx - w / 2), P(my + h * 0.75), P(mx - w / 2), P(my - h / 2)); g.closePath(); g.fill(); g.stroke();
    g.save(); g.clip();
    g.fillStyle = "#fff"; g.fillRect(P(mx - w / 2), P(my - h / 2), P(w), P(h * 0.33));
    g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + h * 0.62), P(w * 0.3), P(h * 0.3), 0, 0, Math.PI * 2); g.fill();
    g.restore(); g.fillStyle = INK;
  };
  // 21.12 (Michał: mimika ma być TOP): mouths were tiny lines under the chin; draw them larger and bolder, a bit higher
  const MS = spec.mouth === "scream" ? 1 : spec.mouth === "bigD" ? 1.12 : 1.38;
  g.save(); g.translate(P(mx), P(my - 0.02)); g.scale(MS, MS); g.translate(-P(mx), -P(my));
  switch (spec.mouth) {
    case "smallD": openD(0.24, 0.14); break;
    case "bigD": openD(0.38, 0.22); break;
    case "frown": g.beginPath(); g.moveTo(P(mx - 0.08), P(my + 0.03)); g.quadraticCurveTo(P(mx), P(my - 0.05), P(mx + 0.08), P(my + 0.03)); g.stroke(); break;
    case "dash": line([[mx - 0.05, my], [mx + 0.05, my]]); break;
    case "wavy": g.beginPath(); g.moveTo(P(mx), P(my)); g.quadraticCurveTo(P(mx + 0.03), P(my - 0.02), P(mx + 0.05), P(my)); g.quadraticCurveTo(P(mx + 0.08), P(my + 0.02), P(mx + 0.1), P(my)); g.stroke(); break;
    case "smirk": g.beginPath(); g.moveTo(P(mx - 0.07), P(my + 0.01)); g.quadraticCurveTo(P(mx + 0.02), P(my + 0.04), P(mx + 0.09), P(my - 0.035)); g.stroke(); break;
    case "grit":
      g.fillStyle = "#fff"; g.beginPath(); g.roundRect(P(mx - 0.07), P(my - 0.035), P(0.14), P(0.07), P(0.02)); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(P(mx - 0.06), P(my)); g.quadraticCurveTo(P(mx - 0.02), P(my - 0.015), P(mx + 0.02), P(my + 0.005)); g.quadraticCurveTo(P(mx + 0.045), P(my + 0.012), P(mx + 0.06), P(my)); g.stroke();
      g.fillStyle = INK; break;
    case "teethGrid":
      g.fillStyle = "#fff"; g.beginPath(); g.roundRect(P(mx - 0.1), P(my - 0.05), P(0.2), P(0.1), P(0.025)); g.fill(); g.stroke();
      line([[mx - 0.1, my], [mx + 0.1, my]]);
      for (let k = -1.5; k <= 1.5; k++) line([[mx + k * 0.04, my - 0.05], [mx + k * 0.04, my + 0.05]]);
      g.fillStyle = INK; break;
    case "zigzag": line([[mx - 0.06, my], [mx - 0.03, my - 0.025], [mx, my + 0.015], [mx + 0.03, my - 0.025], [mx + 0.06, my]]); break;
    case "smileU": g.beginPath(); g.moveTo(P(mx - 0.07), P(my - 0.02)); g.quadraticCurveTo(P(mx), P(my + 0.06), P(mx + 0.07), P(my - 0.02)); g.stroke(); break;
    case "wideU": { // open grin: dark inside, a row of upper teeth, a pink tongue
      g.fillStyle = INK; g.beginPath(); g.moveTo(P(mx - 0.12), P(my - 0.035)); g.quadraticCurveTo(P(mx), P(my - 0.005), P(mx + 0.12), P(my - 0.035));
      g.quadraticCurveTo(P(mx + 0.02), P(my + 0.13), P(mx - 0.12), P(my - 0.035)); g.closePath(); g.fill(); g.stroke();
      g.save(); g.clip(); g.fillStyle = "#fff"; g.fillRect(P(mx - 0.12), P(my - 0.04), P(0.24), P(0.035));
      g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + 0.07), P(0.05), P(0.03), 0, 0, Math.PI * 2); g.fill(); g.restore();
      g.fillStyle = INK; break;
    }
    case "o": g.beginPath(); g.ellipse(P(mx), P(my), P(0.045), P(0.055), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(my + 0.02), P(0.025), P(0.022), 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INK; break;
    case "scream": {
      const w = 0.44, h = 0.36, y0 = my - 0.19;
      g.fillStyle = "#6a1626"; g.beginPath(); g.moveTo(P(mx - w * 0.36), P(y0)); g.lineTo(P(mx + w * 0.36), P(y0));
      g.quadraticCurveTo(P(mx + w * 0.56), P(y0 + h * 0.5), P(mx + w / 2), P(y0 + h)); g.lineTo(P(mx - w / 2), P(y0 + h));
      g.quadraticCurveTo(P(mx - w * 0.56), P(y0 + h * 0.5), P(mx - w * 0.36), P(y0)); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = "#e88aa0"; g.beginPath(); g.ellipse(P(mx), P(y0 + h * 0.76), P(w * 0.3), P(h * 0.2), 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#fff";
      for (let k = -2; k <= 2; k++) {
        g.fillRect(P(mx + k * 0.062 - 0.026), P(y0 + 0.012), P(0.052), P(0.06));
        g.fillRect(P(mx + k * 0.078 - 0.03), P(y0 + h - 0.062), P(0.06), P(0.05));
      }
      g.fillStyle = INK; break;
    }
  }
  g.restore();
  if (spec.cheeks) {
    g.beginPath(); g.arc(P(0.3), P(0.8), P(0.035), Math.PI * 0.6, Math.PI * 1.4); g.stroke();
    g.beginPath(); g.arc(P(0.7), P(0.8), P(0.035), -Math.PI * 0.4, Math.PI * 0.4); g.stroke();
  }
  // face gear: "m#rrggbb" moustache, "g#rrggbb" glasses (separated by "|")
  for (const part of (opts.gear ?? "").split("|").filter(Boolean)) {
    const col = part.slice(1);
    if (part[0] === "m") {
      g.fillStyle = col; g.beginPath(); g.moveTo(P(0.5), P(0.7));
      g.quadraticCurveTo(P(0.4), P(0.66), P(0.27), P(0.72)); g.quadraticCurveTo(P(0.2), P(0.78), P(0.25), P(0.79));
      g.quadraticCurveTo(P(0.36), P(0.77), P(0.5), P(0.76)); g.quadraticCurveTo(P(0.64), P(0.77), P(0.75), P(0.79));
      g.quadraticCurveTo(P(0.8), P(0.78), P(0.73), P(0.72)); g.quadraticCurveTo(P(0.6), P(0.66), P(0.5), P(0.7)); g.closePath(); g.fill();
    }
    if (part[0] === "l") { // eyelashes: three curved flicks at the outer top of each open eye
      g.strokeStyle = INK; g.lineWidth = 0.024 * S; g.lineCap = "round";
      ex.forEach((cx, i) => {
        const side = i === 0 ? -1 : 1;
        for (let k = 0; k < 3; k++) {
          const a = -Math.PI / 2 + side * (0.55 + k * 0.32), x0 = cx + Math.cos(a) * er, y0 = ey + Math.sin(a) * er;
          g.beginPath(); g.moveTo(P(x0), P(y0)); g.quadraticCurveTo(P(x0 + side * 0.03), P(y0 - 0.02), P(x0 + side * 0.05 + Math.cos(a) * 0.02), P(y0 - 0.035 + k * 0.012)); g.stroke();
        }
      });
    }
    if (part[0] === "f") { // freckles (film „jutro”): a little cluster of dots on each cheek
      g.fillStyle = col;
      for (const cx of [0.27, 0.73]) for (const [dx, dy, r] of [[-0.05, 0.0, 0.012], [0.0, -0.02, 0.011], [0.05, 0.005, 0.012], [-0.02, 0.035, 0.01], [0.03, 0.04, 0.011]]) { g.beginPath(); g.arc(P(cx + dx), P(0.66 + dy), P(r), 0, Math.PI * 2); g.fill(); }
    }
    if (part[0] === "b") { // eye bags (kac): two soft dark crescents under the eyes
      g.strokeStyle = col; g.lineCap = "round";
      for (const cx of [0.33, 0.67]) for (const [dy, w, a] of [[0.12, 0.03, 0.85], [0.165, 0.02, 0.55]] as const) { g.globalAlpha = a; g.lineWidth = w * S; g.beginPath(); g.arc(P(cx), P(0.41 + dy), P(0.115), Math.PI * 0.22, Math.PI * 0.78); g.stroke(); }
      g.globalAlpha = 1;
    }
    if (part[0] === "s") { // stubble: fine dots along the jaw and chin, below the mouth
      g.fillStyle = col; g.globalAlpha = 0.55;
      for (let i = 0; i < 90; i++) { const a = Math.PI * (0.12 + 0.76 * ((i * 0.618) % 1)), r = 0.3 + 0.12 * ((i * 0.37) % 1), x = 0.5 + Math.cos(a) * r * 0.95, y = 0.62 + Math.sin(a) * r * 0.75; if (y < 0.8 && Math.abs(x - 0.5) < 0.2) continue; g.beginPath(); g.arc(P(x), P(Math.min(y, 0.97)), P(0.008), 0, Math.PI * 2); g.fill(); }
      g.globalAlpha = 1;
    }
    if (part[0] === "d" || part[0] === "k") { // sunglasses: dark round lenses with a shine; "k" = slid down to the tip of the nose
      const y = part[0] === "d" ? 0.44 : 0.6, r = part[0] === "d" ? 0.165 : 0.12;
      for (const cx of [0.33, 0.67]) { g.fillStyle = col; g.beginPath(); g.ellipse(P(cx), P(y), P(r), P(r * 0.86), 0, 0, Math.PI * 2); g.fill(); g.strokeStyle = "#1a1a1a"; g.lineWidth = 0.026 * S; g.stroke(); g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.ellipse(P(cx - r * 0.35), P(y - r * 0.35), P(r * 0.28), P(r * 0.14), -0.6, 0, Math.PI * 2); g.fill(); }
      g.strokeStyle = "#1a1a1a"; g.lineWidth = 0.026 * S; g.beginPath(); g.moveTo(P(0.33 + r), P(y - 0.02)); g.quadraticCurveTo(P(0.5), P(y - 0.06), P(0.67 - r), P(y - 0.02)); g.stroke();
    }
    if (part[0] === "g") {
      g.strokeStyle = col; g.lineWidth = 0.028 * S;
      for (const cx of [0.33, 0.67]) { g.beginPath(); g.arc(P(cx), P(0.44), P(0.17), 0, Math.PI * 2); g.stroke(); }
      line([[0.5 - 0.0, 0.43], [0.5, 0.43]]); g.beginPath(); g.moveTo(P(0.455), P(0.42)); g.lineTo(P(0.545), P(0.42)); g.stroke();
      g.fillStyle = "rgba(190,220,255,0.18)"; for (const cx of [0.33, 0.67]) { g.beginPath(); g.arc(P(cx), P(0.44), P(0.16), 0, Math.PI * 2); g.fill(); }
    }
  }
};
