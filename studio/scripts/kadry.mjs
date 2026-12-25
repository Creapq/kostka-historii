// Kadry kontrolne z jednego filmu, jedną przeglądarką (szybciej niż `remotion still` po kolei).
// node scripts/kadry.mjs <projekt> <folder> [klatki… | ujęcia:0.5 …]   np. "a" = 3 kadry na ujęcie, "12:0.3" = ujęcie 12 w 30 %; NEW=1 przebudowuje paczkę, SC=skala
import { bundle } from "@remotion/bundler"; import { openBrowser, renderStill, selectComposition } from "@remotion/renderer"; import fs from "fs"; import path from "path";
const [p, out, ...q] = process.argv.slice(2), dir = `/tmp/bundle_kadry`; fs.mkdirSync(out, { recursive: true });
const F = JSON.parse(fs.readFileSync(`projects/${p}/final.json`)), S = F.shots.shots; delete F.audio;
let total = 0; const st = S.map((s) => { const a = total; total += s.frames; return a; });
if (process.env.NEW || !fs.existsSync(dir)) { fs.rmSync(dir, { recursive: true, force: true }); await bundle({ entryPoint: path.resolve("src/index.ts"), outDir: dir }); }
const len = (i) => S[i].frames, jobs = [];
for (const a of q) { if (a === "a") S.forEach((_, i) => [0.12, 0.5, 0.9].forEach((u) => jobs.push([i, Math.round(st[i] + u * len(i))]))); else if (a.includes(":")) { const [i, us] = a.split(":"); us.split(",").forEach((u) => jobs.push([+i - 1, Math.round(st[+i - 1] + +u * (len(+i - 1) - 1))])); } else { const f = +a; jobs.push([st.filter((x) => x <= f).length - 1, f]); } }
const base = "/opt/pw-browsers", executable = process.env.CHROME ?? fs.readdirSync(base).filter((x) => x.startsWith("chromium_headless_shell-")).flatMap((x) => fs.readdirSync(`${base}/${x}`).map((y) => `${base}/${x}/${y}/chrome-headless-shell`)).find((x) => fs.existsSync(x)) ?? null;
const opt = { chromiumOptions: { gl: process.env.GL ?? "swangle" }, browserExecutable: executable, timeoutInMilliseconds: 240000, logLevel: "error" };
const run = async () => { const browser = await openBrowser("chrome", opt), composition = await selectComposition({ serveUrl: dir, id: "Final", inputProps: F, puppeteerInstance: browser, ...opt }); let j; while ((j = jobs.shift())) { const [i, f] = j, output = `${out}/${String(i + 1).padStart(2, "0")}_${String(f).padStart(5, "0")}.jpeg`; try { await renderStill({ serveUrl: dir, composition, inputProps: F, output, frame: f, imageFormat: "jpeg", scale: +(process.env.SC ?? 0.4), puppeteerInstance: browser, ...opt }); } catch (e) { console.log("BŁĄD", output, String(e).slice(0, 300)); } } await browser.close({ silent: true }); };
await Promise.all(Array.from({ length: +(process.env.N ?? 4) }, run)); process.exit(0);
