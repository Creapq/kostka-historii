// Preview sheets for authoring a video: they work with any cast (pass { cast } as props, or the default cast is used).
//   sheet.cast  — every character in a row, turning 12 degrees per frame
//   sheet.faces — every expression on the first character
//   sheet.clips — every clip on the first character, all starting at frame 0
import * as THREE from "three";
import defaultCast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { clips, evalClip } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { attachHeld } from "../avatar/held";
import { attachDial } from "../avatar/dial";
import { EXPRESSIONS } from "../avatar/faces";
import { buildCat } from "../vfx";
import { dayRig, programs, type Engine } from "../Engine";

const castOf = (props: Record<string, unknown>) => castFile.parse(props.cast ?? defaultCast);
/** lay items out in rows facing the camera and frame them all */
const grid = (e: Engine, n: number, perRow: number, dx: number, dz: number, place: (i: number, x: number, z: number) => void) => {
  const rows = Math.ceil(n / perRow);
  for (let i = 0; i < n; i++) place(i, ((i % perRow) - (Math.min(n, perRow) - 1) / 2) * dx, -Math.floor(i / perRow) * dz);
  const w = Math.min(n, perRow) * dx, depth = rows * dz;
  const dist = Math.max(w / (2 * Math.tan((47 * Math.PI) / 360) * (e.width / e.height)), 12) + depth * 0.6;
  e.camera.position.set(0, 6 + rows * 2.2, dist);
  e.camera.lookAt(0, 2.2, -depth * 0.4);
};

const labelSprite = (text: string) => {
  const c = document.createElement("canvas"); c.width = 512; c.height = 128;
  const g = c.getContext("2d")!; g.fillStyle = "rgba(20,20,28,0.85)"; g.fillRect(0, 0, 512, 128);
  g.fillStyle = "#fff"; g.font = "bold 72px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, 68, 490);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, transparent: true, fog: false })); sp.scale.set(4.2, 1.05, 1); sp.renderOrder = 10; return sp;
};

// props: { cast, names?: {id: label}  (adds a name tag under each character), still?: true (no turning), cat?: true (adds the cat) }
programs.add("sheet.cast", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), ids = Object.keys(cast);
  const names = (props.names ?? null) as Record<string, string> | null, still = !!props.still, withCat = !!props.cat;
  const avatars: Avatar[] = [];
  grid(e, ids.length + (withCat ? 1 : 0), Number(props.perRow ?? 5), 4.4, Number(props.rowGap ?? 6.5), (i, x, z) => {
    if (i < ids.length) {
      const a = new Avatar(cast[ids[i]], "neutralTalk");
      a.root.position.set(x, 0, z); a.root.scale.setScalar(cast[ids[i]].scale ?? 1);
      const hold = (props.hold ?? {}) as Record<string, string>; if (hold[ids[i]]) attachHeld(a, hold[ids[i]] as "umbrella" | "notebook" | "blocks");
      const dials = (props.dials ?? {}) as Record<string, number>; if (dials[ids[i]]) attachDial(a, { v: dials[ids[i]] })(0);
      e.scene.add(a.root);
      avatars.push(a);
      if (names) { const l = labelSprite(names[ids[i]] ?? ids[i]); l.position.set(x, -0.9, z + 2); e.scene.add(l); }
    } else {
      const cat = buildCat({ pos: [x, z], yaw: 0, size: 1 }); cat.update(0); e.scene.add(cat.object);
      if (names) { const l = labelSprite(names.kot ?? "Kot"); l.position.set(x, -0.9, z + 2); e.scene.add(l); }
    }
  });
  return (frame) => { if (!still) avatars.forEach((a) => (a.root.rotation.y = THREE.MathUtils.degToRad(frame * 12))); };
});

programs.add("sheet.faces", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), def = cast[Object.keys(cast)[0]], names = Object.keys(EXPRESSIONS);
  // heads only, close enough to read every drawing; order matches Object.keys(EXPRESSIONS): left to right, top to bottom
  names.forEach((n, i) => {
    const a = new Avatar(def, n);
    a.showOnlyHead();
    a.root.position.set(((i % 6) - 2.5) * 1.9, -Math.floor(i / 6) * 1.9, 0);
    e.scene.add(a.root);
  });
  const rows = Math.ceil(names.length / 6), cy = 4.55 - ((rows - 1) * 1.9) / 2;
  e.camera.fov = 30;
  e.camera.updateProjectionMatrix();
  e.camera.position.set(0, cy, 17.5);
  e.camera.lookAt(0, cy, 0);
  return () => {};
});

programs.add("sheet.clips", (e, props) => {
  dayRig(e.scene, 30);
  const cast = castOf(props), def = cast[Object.keys(cast)[0]], ids = clips.ids().filter((c) => c !== "rest");
  const avatars: { a: Avatar; clip: string }[] = [];
  grid(e, ids.length, 4, 5.2, 7.5, (i, x, z) => {
    const a = new Avatar(def, "neutralTalk");
    a.root.position.set(x, 0, z);
    a.root.rotation.y = 0.35;
    e.scene.add(a.root);
    avatars.push({ a, clip: ids[i] });
  });
  return (frame) => avatars.forEach(({ a, clip }) => a.setPose(evalClip(clip, frame)));
});
