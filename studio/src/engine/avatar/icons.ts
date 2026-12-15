// Pictograms for thought clouds: small flat drawings on a transparent canvas (256x256), cached by name.
import * as THREE from "three";

const cache = new Map<string, THREE.CanvasTexture>();
const INK = "#2a2230";
type Draw = (g: CanvasRenderingContext2D, S: number) => void;
const disc = (g: CanvasRenderingContext2D, x: number, y: number, r: number, fill: string, stroke = INK, lw = 7) => { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = stroke; g.stroke(); } };
const ell = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, fill: string, stroke = INK, lw = 6) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = stroke; g.stroke(); } };
const rr = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number, fill: string, stroke = INK, lw = 6) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = stroke; g.stroke(); } };
const poly = (g: CanvasRenderingContext2D, pts: [number, number][], fill: string, stroke = INK, lw = 6) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = stroke; g.lineJoin = "round"; g.stroke(); } };

export const ICONS: Record<string, Draw> = {
  cookie: (g) => {
    disc(g, 128, 128, 88, "#d9a05a"); disc(g, 128, 128, 70, "#e0ac66", "#c98a3e", 4);
    for (const [x, y] of [[100, 100], [150, 96], [120, 140], [166, 140], [92, 150], [136, 176]]) ell(g, x, y, 11, 9, "#5a3320", "#3a2014", 2);
    g.globalCompositeOperation = "destination-out"; disc(g, 200, 70, 30, "#000", "#000", 0); g.globalCompositeOperation = "source-over";
  },
  ball: (g) => {
    disc(g, 128, 128, 88, "#ffffff");
    poly(g, [[128, 84], [166, 112], [152, 158], [104, 158], [90, 112]], INK, INK, 4);
    for (const [x, y] of [[128, 44], [212, 112], [180, 204], [76, 204], [44, 112]]) disc(g, x, y, 15, INK, INK, 0);
    g.strokeStyle = INK; g.lineWidth = 5; for (const [a, b, c, d] of [[128, 84, 128, 44], [166, 112, 212, 112], [152, 158, 180, 204], [104, 158, 76, 204], [90, 112, 44, 112]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke(); }
  },
  pancakes: (g) => {
    for (const [y, c] of [[190, "#c98a36"], [160, "#e0a64a"], [130, "#c98a36"]] as const) { rr(g, 40, y - 14, 176, 40, 20, c); }
    rr(g, 96, 84, 64, 34, 8, "#fff0a0", "#c9a830", 5);
    g.fillStyle = "#8a4a1e"; g.beginPath(); g.moveTo(60, 148); g.quadraticCurveTo(128, 120, 196, 148); g.lineTo(190, 170); g.quadraticCurveTo(128, 150, 66, 170); g.closePath(); g.fill();
  },
  zero: (g) => {
    rr(g, 12, 56, 232, 144, 28, "#fff8dc", "#2a7a3a", 10);
    g.fillStyle = "#2a7a3a"; g.font = "bold 104px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("0 zł", 128, 132, 210);
  },
  blocks: (g) => {
    rr(g, 30, 140, 90, 90, 12, "#e84a3a"); rr(g, 130, 140, 90, 90, 12, "#3a7ae8"); rr(g, 78, 50, 90, 90, 12, "#f2c230");
    g.fillStyle = "rgba(255,255,255,0.45)"; for (const [x, y] of [[48, 156], [148, 156], [96, 66]]) { disc(g, x + 10, y + 10, 9, "rgba(255,255,255,0.5)", "#000", 0); disc(g, x + 48, y + 10, 9, "rgba(255,255,255,0.5)", "#000", 0); }
  },
  cat: (g) => {
    poly(g, [[56, 120], [64, 44], [112, 86]], "#1a1a22", "#000", 5); poly(g, [[200, 120], [192, 44], [144, 86]], "#1a1a22", "#000", 5);
    disc(g, 128, 144, 80, "#1a1a22", "#000", 5);
    for (const x of [100, 156]) { ell(g, x, 134, 17, 21, "#f2e030", "#000", 3); ell(g, x, 134, 5, 17, "#000", "#000", 0); }
    poly(g, [[118, 160], [138, 160], [128, 172]], "#e08aa0", "#000", 2);
    g.strokeStyle = "#ddd"; g.lineWidth = 3; for (const s of [-1, 1]) for (const dy of [0, 12]) { g.beginPath(); g.moveTo(128 + s * 24, 172 + dy / 2); g.lineTo(128 + s * 70, 168 + dy); g.stroke(); }
  },
  ducks: (g) => {
    // the mayor in yellow swimming trunks with ducks, a rubber duck beside him
    disc(g, 108, 56, 30, "#e8b896", INK, 5); g.fillStyle = "#15110f"; g.beginPath(); g.moveTo(84, 66); g.quadraticCurveTo(108, 54, 132, 66); g.quadraticCurveTo(108, 80, 84, 66); g.fill();
    disc(g, 96, 48, 4, INK, INK, 0); disc(g, 120, 48, 4, INK, INK, 0);
    rr(g, 70, 88, 76, 58, 8, "#f4d8c0", INK, 5);
    rr(g, 68, 144, 80, 44, 8, "#f2d030", INK, 5);
    for (const [x, y] of [[88, 160], [112, 172], [130, 158]]) { disc(g, x, y, 7, "#fff", "#c8801c", 2); poly(g, [[x + 6, y - 2], [x + 14, y], [x + 6, y + 3]], "#f08a20", "#c8801c", 1); }
    rr(g, 76, 188, 24, 50, 6, "#e8b896", INK, 5); rr(g, 116, 188, 24, 50, 6, "#e8b896", INK, 5);
    rr(g, 44, 96, 26, 14, 6, "#e8b896", INK, 4); rr(g, 146, 96, 26, 14, 6, "#e8b896", INK, 4);
    // rubber duck
    ell(g, 206, 196, 34, 24, "#f8d820", "#c8a010", 5); disc(g, 226, 164, 18, "#f8d820", "#c8a010", 5); poly(g, [[240, 160], [256, 166], [240, 172]], "#f08a20", "#c8801c", 3); disc(g, 230, 160, 3, INK, INK, 0);
  },
  lips: (g) => {
    g.strokeStyle = "#4a4452"; g.lineWidth = 16; g.lineCap = "round"; g.beginPath(); g.moveTo(52, 150); g.quadraticCurveTo(128, 120, 204, 150); g.stroke();
    g.lineWidth = 6; for (let x = 70; x < 200; x += 22) { g.beginPath(); g.moveTo(x, 132); g.lineTo(x + 6, 168); g.stroke(); }
  },
  fists: (g) => {
    rr(g, 24, 80, 92, 100, 22, "#9a94a4", "#3a3444", 7); rr(g, 140, 80, 92, 100, 22, "#9a94a4", "#3a3444", 7);
    g.strokeStyle = "#3a3444"; g.lineWidth = 5; for (const x of [24, 140]) for (const k of [1, 2, 3]) { g.beginPath(); g.moveTo(x + k * 23, 80); g.lineTo(x + k * 23, 116); g.stroke(); }
  },
  smile: (g) => {
    g.strokeStyle = "#3a4a8a"; g.lineCap = "round"; g.lineWidth = 22;
    g.beginPath(); g.arc(74, 96, 26, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); g.beginPath(); g.arc(182, 96, 26, Math.PI * 1.1, Math.PI * 1.9); g.stroke();
    g.beginPath(); g.moveTo(40, 150); g.quadraticCurveTo(128, 260, 216, 150); g.stroke();
  },
  heart: (g) => { g.fillStyle = "#e84a6a"; g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.moveTo(128, 210); g.bezierCurveTo(20, 130, 50, 50, 128, 96); g.bezierCurveTo(206, 50, 236, 130, 128, 210); g.fill(); g.stroke(); },
  star: (g) => { const pts: [number, number][] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 40 : 90; pts.push([128 + Math.cos(a) * r, 132 + Math.sin(a) * r]); } poly(g, pts, "#f6cf2a", INK, 6); },
  note: (g) => { g.fillStyle = INK; ell(g, 90, 188, 34, 26, "#3a6ad8", INK, 6); g.fillRect(116, 56, 12, 130); g.beginPath(); g.moveTo(128, 56); g.quadraticCurveTo(190, 70, 180, 130); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); },
  sun: (g) => { g.strokeStyle = "#f0a020"; g.lineWidth = 10; g.lineCap = "round"; for (let i = 0; i < 10; i++) { const a = (i * Math.PI) / 5; g.beginPath(); g.moveTo(128 + Math.cos(a) * 66, 128 + Math.sin(a) * 66); g.lineTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); g.stroke(); } disc(g, 128, 128, 52, "#f8d030", "#f0a020", 6); },
  fish: (g) => { ell(g, 112, 128, 70, 44, "#4aa8e0", INK, 6); poly(g, [[170, 128], [232, 82], [232, 174]], "#3a88c0", INK, 6); disc(g, 78, 118, 8, "#fff", INK, 3); disc(g, 78, 118, 3, INK, INK, 0); },
  house: (g) => { rr(g, 56, 110, 144, 110, 6, "#e8c89a"); poly(g, [[40, 116], [128, 40], [216, 116]], "#c8503a", INK, 6); rr(g, 108, 150, 40, 70, 4, "#7a4a2a"); },
  dots: (g) => { for (const x of [60, 128, 196]) disc(g, x, 128, 18, "#6a6478", INK, 0); },
};
export const ICON_NAMES = ["cookie", "ball", "heart", "star", "note", "sun", "fish", "house"];

export const iconTexture = (name: string) => {
  let t = cache.get(name);
  if (!t) {
    const d = ICONS[name]; if (!d) throw new Error(`unknown icon "${name}". Known: ${Object.keys(ICONS).join(", ")}`);
    const c = document.createElement("canvas"); c.width = c.height = 256;
    const g = c.getContext("2d")!; g.lineJoin = "round"; d(g, 256);
    t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    cache.set(name, t);
  }
  return t;
};
