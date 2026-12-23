// Turns a story file + word timestamps into the render input for the Final composition.
//   npx tsx scripts/build-video.ts projects/<name>
// Reads   projects/<name>/story.json  (shots with word cues instead of frame counts)
//         projects/<name>/words.json  (from scripts/align.py)
//         projects/<name>/cast.json   (the characters; optional)
// Writes  projects/<name>/final.json  { shots, captions, audio }   -> render input
//         projects/<name>/sounds.json [{ t, type }]                 -> for scripts/mix_audio.py --sounds
//   shots 28+ frames long without their own camera.punch get punch-ins, every cut and every change of face gets a quiet sound,
//   every place gets an ambience. "energy": false (story or shot) switches this off.
//
// Timing rules measured on the reference:
//   - a caption switches on the frame of its word's onset and holds until the next word;
//   - a shot starts on the frame of its cue word's onset (cuts and caption switches share a frame);
//   - the picture holds for endHoldFrames after the last word; mix_audio.py lets the music play on under it and fade out.
// In story.json a shot gives `cue` (index of its first word). Inside a shot, times may be written relative to it:
//   camera key { "u": 0..1 }      -> fraction of the shot's length   (or "f": local frames, also negative for a whip-in)
//   clip       { "word": index }  -> starts on that word            (or "at": local frames)
//   face       { "word": index }  -> swaps on that word             (or "f": local frames)
// Sound:
//   shot  "sound": "hit" | "whoosh"                -> a sound on the shot's first frame
//   story "soundWords": [{ "afterWord": i, "text": "WHOOSH", "sound": "whoosh" }]
//         -> a caption that is shown but not spoken, placed in the pause after word i, with its sound.
//            "delay" (seconds after that word ends) sets the moment by hand, also for the silent last picture.
//            A shot may start on it with "cueSound": k (index into soundWords) instead of "cue",
//            or at a moment of its own, "cueTime": seconds (a fight without words, projects/nikt).
import fs from "node:fs";
import path from "node:path";
import { shotsFile } from "../src/schema/shots";
import { EMOTION } from "../src/engine/anim/life";

const dir = process.argv[2];
if (!dir) { console.error("usage: npx tsx scripts/build-video.ts projects/<name>"); process.exit(1); }
const story = JSON.parse(fs.readFileSync(path.join(dir, "story.json"), "utf8"));
const { words, speech_end } = JSON.parse(fs.readFileSync(path.join(dir, "words.json"), "utf8")) as { speech_end: number; words: { w: string; t: number; end: number; emph?: boolean }[] };
const FPS = 30, HOLD = story.endHoldFrames ?? 32; // 1.08 s of silent picture, as on the reference
const SOUNDS = ["hit", "whoosh"];
const checkWord = (i: number) => { if (!Number.isInteger(i) || i < 0 || i >= words.length) throw new Error(`word index ${i} out of range (0..${words.length - 1})`); };
const frameOf = (i: number) => { checkWord(i); return Math.round(words[i].t * FPS); };
const total = Math.round(speech_end * FPS) + HOLD;

const langFile = path.join(dir, "jezyk.txt"), polish = !fs.existsSync(langFile) || !/^en/i.test(fs.readFileSync(langFile, "utf8").trim()); // Polish "i" stays small
const names: string[] = story.names ?? [], caps: string[] = story.sfx ?? [];
const captionText = (spoken: string) => {
  const bare = spoken.replace(/[^\p{L}\p{N}'’-]/gu, "").replace(/’/g, "'"), low = bare.toLowerCase();
  if (caps.some((x) => x.toLowerCase() === low)) return bare.toUpperCase();
  const name = names.find((x) => x.toLowerCase() === low);
  if (name) return name;
  if (!polish && (low === "i" || low.startsWith("i'"))) return "I" + low.slice(1);
  return low;
};
const captions = words.map((w, i) => ({ w: captionText(w.w), f: frameOf(i), ...(w.emph ? { e: true } : {}) })).filter((c) => c.w);
if (captions.length && captions[0].f > 0) captions[0].f = Math.min(captions[0].f, 2); // nothing blank at the start

// caption-only sound words sit in the pause after a spoken word
const sounds: { t: number; type: string; dur?: number; gain?: number }[] = [];
const soundFrames: number[] = (story.soundWords ?? []).map((s: { afterWord: number; text: string; sound?: string; delay?: number }, k: number) => {
  checkWord(s.afterWord);
  const next = s.afterWord + 1 < words.length ? words[s.afterWord + 1].t : speech_end, gap = next - words[s.afterWord].end;
  if (gap < 0.5 && s.delay === undefined) console.warn(`soundWords[${k}] "${s.text}": the pause after word ${s.afterWord} is only ${gap.toFixed(2)} s; the reference left about 1 s. Ask the narrator for a longer pause there.`);
  const t = words[s.afterWord].end + (s.delay ?? Math.min(0.15, Math.max(0, gap * 0.25))), f = Math.round(t * FPS);
  captions.push({ w: s.text.toUpperCase(), f, e: true });
  if (s.sound) { if (!SOUNDS.includes(s.sound)) throw new Error(`soundWords[${k}]: unknown sound "${s.sound}". Known: ${SOUNDS.join(", ")}`); sounds.push({ t: f / FPS, type: s.sound }); }
  return f;
});
captions.sort((a, b) => a.f - b.f);

const starts: number[] = story.shots.map((s: { id: string; cue?: number; cueSound?: number; cueTime?: number }, i: number) => {
  if (i === 0) return 0;
  if (s.cueSound !== undefined) { if (soundFrames[s.cueSound] === undefined) throw new Error(`shot ${s.id}: cueSound ${s.cueSound} is not in soundWords`); return soundFrames[s.cueSound]; }
  if (s.cueTime !== undefined) return Math.round(s.cueTime * FPS);
  if (s.cue === undefined) throw new Error(`shot ${s.id}: needs "cue" (a word index) or "cueSound"`);
  return frameOf(s.cue);
});
starts.forEach((f, i) => { if (i && f <= starts[i - 1]) throw new Error(`shot ${story.shots[i].id}: starts at frame ${f}, not after the previous shot (frame ${starts[i - 1]}). Cues must increase.`); });

const shots = story.shots.map((s: any, i: number) => {
  const start = starts[i], frames = (i + 1 < starts.length ? starts[i + 1] : total) - start;
  if (frames < 3) throw new Error(`shot ${s.id}: only ${frames} frames long`);
  const local = (w: number) => frameOf(w) - start;
  const { cue, cueSound, cueTime, sound, ...rest } = s;
  if (sound) { if (!SOUNDS.includes(sound)) throw new Error(`shot ${s.id}: unknown sound "${sound}". Known: ${SOUNDS.join(", ")}`); sounds.push({ t: start / FPS, type: sound }); }
  // recorded sounds: "sfx": [{ type, word | at (local frames), dur: seconds | "shot" (a looped background layer), gain: dB, lead: seconds }]
  // lead = start that many seconds BEFORE the named frame (a riser as long as its lead ends exactly on the cut)
  for (const x of (rest.sfx ?? []) as any[]) {
    if (!SOUNDS.includes(x.type) && !fs.existsSync(path.join("sfx", `${x.type}.wav`))) throw new Error(`shot ${s.id}: sound "${x.type}" is not built in and sfx/${x.type}.wav does not exist (run scripts/sfx_fetch.py)`);
    const f0 = Math.max(0, x.word !== undefined ? local(x.word) : (x.at ?? 0));
    const dur = x.dur === "shot" ? (frames - f0) / FPS : x.dur;
    sounds.push({ t: Math.max(0, (start + f0) / FPS - (x.lead ?? 0)), type: x.type, ...(dur ? { dur } : {}), ...(x.gain ? { gain: x.gain } : {}) });
  }
  delete rest.sfx;
  return {
    ...rest, frames,
    actors: (s.actors ?? []).map((a0: any) => {
      const { to, talk, path, ...a } = a0;
      // "talk": true = every word of the shot, or [firstWord, lastWord]; the mouth moves from each word's start to its end
      let talkOut: number[][] | undefined;
      if (talk) {
        const w0 = Array.isArray(talk) ? talk[0] : 0, w1 = Array.isArray(talk) ? talk[1] : words.length - 1;
        talkOut = [];
        for (let w = Math.max(0, w0); w <= Math.min(words.length - 1, w1); w++) {
          const f0 = frameOf(w) - start, f1 = Math.round(words[w].end * FPS) - start;
          if (f1 > 0 && f0 < frames) talkOut.push([Math.max(0, f0), Math.min(frames, Math.max(f0 + 3, f1))]);
        }
      }
      // "to": [x, z] = walk there over the whole shot; "path": [{ u | f | word, pos }] for anything else
      const pathOut = path ? path.map((k: any) => ({ f: k.word !== undefined ? local(k.word) : k.u !== undefined ? Math.round(k.u * (frames - 1)) : k.f, pos: k.pos }))
        : to ? [{ f: 0, pos: a.pos }, { f: frames - 1, pos: to }] : undefined;
      return {
      ...a, ...(talkOut?.length ? { talk: talkOut } : {}), ...(pathOut ? { path: pathOut } : {}),
      clips: a.clips?.map((c: any) => ({ clip: c.clip, at: c.word !== undefined ? local(c.word) : c.at })),
      faces: a.faces?.map((f: any) => ({ v: f.v, f: f.word !== undefined ? local(f.word) : f.f })),
    }; }),
    camera: { ...s.camera, keys: s.camera.keys.map((k: any) => { const { u, ...r } = k; return u !== undefined ? { ...r, f: Math.round(u * (frames - 1)) } : k; }) },
  };
});
// ---- energy pass (Michał 22.12.2026: "szybciej, bardziej dopaminowo, zbliżenia, efekty dźwiękowe") ----
const AMBIENCE: Record<string, [string, number]> = { sunnyStreet: ["ulica", -8], tabletPlaza: ["ulica", -8], waterCourtyard: ["ulica", -8], kitchen: ["dom", -10], funfair: ["lunapark", -8], beach: ["morze", -8], forest: ["las", -9], school: ["klasa", -11], shop: ["sklep", -11], winter: ["jarmark", -9] };
const REACT: Record<string, [string, number]> = { shock: ["bum", -7], joy: ["dzyn", -11], laugh: ["boing", -12], worry: ["zjazd", -12], anger: ["lup", -9], smug: ["plum", -11] };
const has = (type: string) => SOUNDS.includes(type) || fs.existsSync(path.join("sfx", `${type}.wav`));
const put = (t: number, type: string, gain: number, room = 0.18, dur?: number) => { // quiet extra sound, unless another one already plays there
  if (!has(type) || (!dur && sounds.some((x) => !x.dur && Math.abs(x.t - t) < room))) return;
  sounds.push({ t: Math.max(0, t), type, gain, ...(dur ? { dur } : {}) });
};
if (story.energy !== false) shots.forEach((s: any, i: number) => {
  if (story.shots[i].energy === false) return;
  const n = s.frames, t0 = starts[i] / FPS, faces = s.actors[0]?.faces ?? [], cam = s.camera;
  const whip = cam.keys.some((k: any) => k.f < 0 && cam.keys.length > 2), moves = !!s.actors[0]?.path;
  const change = faces.find((f: any) => f.f >= 9 && f.f <= n - 12)?.f as number | undefined;
  if (!cam.punch && s.actors.length) {
    const punch: { f: number; z: number; ease?: string }[] = whip ? [{ f: 0, z: 1 }] : [{ f: -1, z: 1.09 }, { f: 5, z: 1, ease: "easeOutCubic" }]; // every cut lands with a small settle
    if (n >= 28 && !moves) {
      // jump closer on the change of face, else on the stressed word nearest the middle, else in the middle
      const inShot = words.map((w, k) => ({ f: frameOf(k) - starts[i], e: w.emph })).filter((w) => w.f >= 9 && w.f <= n - 12);
      const near = (l: { f: number }[]) => [...l].sort((a, b) => Math.abs(a.f - n / 2) - Math.abs(b.f - n / 2))[0]?.f;
      const at = change ?? near(inShot.filter((w) => w.e)) ?? near(inShot) ?? Math.round(n / 2);
      const z = s.actors.length > 1 ? 1.24 : 1.17;
      punch.push({ f: at - 1, z: 1 }, { f: at + 3, z, ease: "backOut" });
      if (n - at > 48) punch.push({ f: at + 32, z: z + 0.03, ease: "linear" }, { f: at + 36, z: 1.02, ease: "easeOutCubic" });
      put(t0 + at / FPS, "whoosh_quick", -9);
    }
    cam.punch = punch;
  }
  if (i) put(t0, i % 2 ? "swisz" : "whoosh_quick", -12);
  for (const a of s.actors.slice(0, 2)) (a.faces ?? []).forEach((f: any, k: number) => {
    const r = REACT[EMOTION[f.v] ?? ""];
    if (r && (k > 0 || i % 3 === 0)) put(t0 + (f.f + 2) / FPS, r[0], r[1], 0.3);
  });
  if ((EMOTION[faces.find((f: any) => f.f === change)?.v ?? ""] === "shock") && !cam.shake) cam.shake = [{ f0: change, f1: change! + 9, ampDeg: [0.5, 0.5], mode: "alt", decay: 0.72 }];
  const amb = AMBIENCE[s.set];
  if (amb && !/NIGHT|RAIN/.test(s.look)) put(t0, amb[0], amb[1], 0, n / FPS);
});
shots.forEach((s: any) => delete s.energy);
// music mood per stretch of the film: story.music [{ cue, mood }] or worked out from the faces (at least 7 s per stretch)
const MOODS = ["zwawa", "napiecie", "ciepla", "frytki"];
let music: { t: number; mood: string }[];
if (story.music) music = story.music.map((m: any) => { if (!MOODS.includes(m.mood)) throw new Error(`music mood "${m.mood}"? Known: ${MOODS.join(", ")}`); return { t: (m.cue ? frameOf(m.cue) : 0) / FPS, mood: m.mood }; });
else {
  const tense = shots.map((s: any) => s.actors.some((a: any) => (a.faces ?? []).some((f: any) => ["scream", "hollowShock", "grittedAngry"].includes(f.v))) ? 1 : 0);
  music = [{ t: 0, mood: "zwawa" }];
  shots.forEach((_: any, i: number) => {
    const w = tense.slice(Math.max(0, i - 2), i + 3), mood = i > 2 && w.reduce((a: number, b: number) => a + b, 0) >= 3 ? "napiecie" : "zwawa", last = music[music.length - 1], t = starts[i] / FPS;
    if (mood !== last.mood && t - last.t >= 7 && speech_end - t > 10) music.push({ t, mood });
  });
  if (speech_end > 40) { const k = starts.findIndex((f) => f / FPS > speech_end - 9); if (k > 0 && starts[k] / FPS - music[music.length - 1].t > 5) music.push({ t: starts[k] / FPS, mood: "ciepla" }); }
}
fs.writeFileSync(path.join(dir, "music.json"), JSON.stringify(music, null, 1));

const castPath = path.join(dir, "cast.json");
const cast = fs.existsSync(castPath) ? JSON.parse(fs.readFileSync(castPath, "utf8")) : undefined;
const file = shotsFile.parse({ fps: FPS, width: story.width ?? 720, height: story.height ?? 960, shots, cast });
for (const s of file.shots) for (const a of s.actors) if (cast && !cast[a.character]) throw new Error(`shot ${s.id}: character "${a.character}" is not in cast.json (${Object.keys(cast).join(", ")})`);
fs.writeFileSync(path.join(dir, "final.json"), JSON.stringify({ shots: file, captions, audio: story.audio }, null, 1));
// where the film takes place: scene_check.py compares it with the films before (every film happens somewhere else)
const placeFile = path.join(dir, "miejsce.json"), screen: Record<string, number> = {};
for (const s of shots) screen[s.set] = (screen[s.set] ?? 0) + s.frames;
const placesUsed = Object.keys(screen).sort((a, b) => screen[b] - screen[a]);
const since = fs.existsSync(placeFile) ? JSON.parse(fs.readFileSync(placeFile, "utf8")).data : new Date().toISOString();
if (!/^(_|probka|example)/.test(path.basename(dir))) fs.writeFileSync(placeFile, JSON.stringify({ miejsce: placesUsed[0], miejsca: placesUsed, data: since }) + "\n");
sounds.sort((a, b) => a.t - b.t);
fs.writeFileSync(path.join(dir, "sounds.json"), JSON.stringify(sounds, null, 1));
const lens = shots.map((s: any) => s.frames / FPS);
console.log(`${shots.length} shots, ${captions.length} captions, ${sounds.length} sounds, ${total} frames (${(total / FPS).toFixed(2)} s); shot lengths ${lens.map((x: number) => x.toFixed(2)).join(", ")} s; mean ${(lens.reduce((a: number, b: number) => a + b, 0) / lens.length).toFixed(2)} s`);
