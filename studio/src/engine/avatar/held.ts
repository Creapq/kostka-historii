// Things held in the right hand: a furled umbrella, a notebook, a few toy blocks.
import * as THREE from "three";
import type { Avatar } from "./build";

export const attachHeld = (av: Avatar, prop: "umbrella" | "notebook" | "blocks" | "cookie" | "keys" | "jacket" | "tray" | "boot" | "paper" | "suitcase" | "ball" | "jar" | "jarOpen" | "bags" | "fries" | "gift" | "pawn" | "donut" | "lantern" | "trousers" | "mug" | "bottle" | "pizzaHeld" | "cucumber" | "cucumberBit" | "cucumberTiny" | "cucumberTinyBit", color0?: string) => {
      const hand = av.handAnchor("R"), g = new THREE.Group(), col = color0 ?? (prop === "umbrella" ? "#f2c230" : prop === "notebook" ? "#2f8a3a" : prop === "boot" ? "#3a2a22" : prop === "tray" ? "#b8bcc4" : "#e84a3a");
      const std = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8 });
      if (prop.startsWith("cucumber")) { // film „kac” (28.12.2026): a pickled cucumber held up like a torch; Bit = one end bitten off; Tiny = in a giant's fingers
        const bit = prop.endsWith("Bit"), skin = new THREE.MeshPhysicalMaterial({ color: "#4a8a2a", roughness: 0.45, clearcoat: 0.5 });
        const L = bit ? 0.75 : 1.3, c = new THREE.Mesh(new THREE.CapsuleGeometry(0.24, L, 6, 14), skin); c.position.y = bit ? -0.18 : 0; g.add(c);
        for (let i = 0; i < 14; i++) { const a = i * 2.4, y = -L / 2 + (L * ((i * 5) % 14)) / 14 - (bit ? 0.18 : 0); const w = new THREE.Mesh(new THREE.SphereGeometry(0.045, 6, 4), std("#2f6a1a")); w.position.set(Math.cos(a) * 0.235, y, Math.sin(a) * 0.235); g.add(w); }
        if (bit) { const cut = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.03, 16), std("#cfe8a0")); cut.position.y = L / 2 - 0.16; g.add(cut); }
        g.position.set(0, -0.45, 0.55); g.rotation.x = 0.35; if (prop.includes("Tiny")) g.scale.setScalar(0.45);
      } else if (prop === "bottle") { // ogorek (28.12.2026): a small bottle of water, blue cap and a blue label
        const shiny = (c: string, o: THREE.MeshPhysicalMaterialParameters = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.1, clearcoat: 1, ...o });
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 1.3, 20), shiny("#cfefff", { emissive: new THREE.Color("#7ac8ff"), emissiveIntensity: 0.15 }));
        const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.34, 0.35, 20), shiny("#cfefff")); neck.position.y = 0.82;
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.2, 16), shiny("#1a6ad8")); cap.position.y = 1.08;
        const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.45, 20), shiny("#2a8af0")); lab.position.y = -0.05;
        g.add(body, neck, cap, lab); g.position.set(0, -0.6, 0.45);
      } else if (prop === "pizzaHeld") { // ogorek: the rescued pizza carried flat on the palm, smiling
        const m = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.45, clearcoat: 0.4 });
        const crust = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.2, 32), m("#e0a24a"));
        const sauce = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.88, 0.06, 32), m("#e8342a")); sauce.position.y = 0.12;
        g.add(crust, sauce);
        for (const [x, z] of [[-0.45, 0.2], [0.5, -0.3], [0.1, 0.55], [-0.2, -0.5]] as const) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 16), m("#b8241c")); p.position.set(x, 0.16, z); g.add(p); }
        g.rotation.x = -0.9; g.position.set(0, -0.75, 0.9);
      } else if (prop === "mug") { // film „polnoc” (26.12.2026): a big red mug of cocoa with a handle, held upright by the side
        const shiny = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.35, clearcoat: 0.6 });
        const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.44, 0.95, 24, 1, true), shiny(color0 ?? "#e2262e")); (cup.material as THREE.Material).side = THREE.DoubleSide;
        const base = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.06, 24), shiny(color0 ?? "#e2262e")); base.position.y = -0.45;
        const cocoa = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.04, 24), new THREE.MeshStandardMaterial({ color: "#7a4a2a", roughness: 0.5 })); cocoa.position.y = 0.36;
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.045, 8, 28), shiny("#ffffff")); rim.rotation.x = Math.PI / 2; rim.position.y = 0.475;
        const handle = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.07, 8, 16, Math.PI * 1.2), shiny(color0 ?? "#e2262e")); handle.position.set(0, 0.02, -0.52); handle.rotation.set(0, Math.PI / 2, -Math.PI * 0.6);
        const dot = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8), shiny("#ffffff")); dot.position.set(0, 0.05, 0.47); dot.scale.set(1, 1, 0.35);
        g.add(cup, base, cocoa, rim, handle, dot); g.position.set(0, -0.55, 0.45);
      } else if (prop === "donut") { // film „jutro”: a round doughnut with pink icing and sprinkles, held up by the side
        const shiny = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.4, clearcoat: 0.5 });
        const dough = new THREE.Mesh(new THREE.SphereGeometry(0.62, 24, 16), shiny("#d8924a")); dough.scale.set(1, 0.62, 1);
        const icing = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2.3), shiny(color0 ?? "#ff8ac0")); icing.scale.set(1, 0.62, 1); icing.position.y = 0.04;
        g.add(dough, icing);
        for (let i = 0; i < 10; i++) { const a = i * 2.4, r = 0.15 + 0.3 * ((i * 7) % 10) / 10, sp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.05, 0.05), std(["#ffffff", "#ffd24a", "#3fcf7a", "#2fa8ff"][i % 4])); sp.position.set(Math.cos(a) * r, 0.37 - r * 0.25, Math.sin(a) * r); sp.rotation.y = a; g.add(sp); }
        g.rotation.x = 1.0; g.position.set(0, -0.2, 0.75);
      } else if (prop === "lantern") { // film „jutro”: a sat-on paper lantern, flat as a pancake: crumpled gold disc with red bands and a bent hook
        const paper = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.55, clearcoat: 0.3, side: THREE.DoubleSide });
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.0, 0.26, 12, 1), paper(color0 ?? "#ffc23a")); body.rotation.set(Math.PI / 2, 0, 0.2);
        for (const [y, sc] of [[0.15, 0.82], [-0.15, 0.84]] as const) { const band = new THREE.Mesh(new THREE.TorusGeometry(sc, 0.06, 6, 20), paper("#e8303c")); band.position.z = y; band.scale.set(1, 0.92, 1); g.add(band); }
        for (let i = 0; i < 5; i++) { const fold = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.7 - Math.abs(i - 2) * 0.3, 0.3), paper("#e0a020")); fold.position.set(-0.6 + i * 0.3, 0, 0); fold.rotation.z = 0.25 * Math.sin(i * 2.1); g.add(fold); }
        const hook = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.04, 6, 12, Math.PI * 1.3), paper("#3a3a44")); hook.position.set(0.15, 1.1, 0); hook.rotation.z = 0.6; g.add(hook, body);
        g.position.set(0, -0.6, 0.7); g.rotation.set(0.1, 0, 0);
      } else if (prop === "gift") { // potrzasanie (22.12.2026): a small wrapped present (green by default) with a gold ribbon and bow
        const shiny = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.35, clearcoat: 0.6 });
        const box = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.85, 0.85), shiny(color0 ?? "#2fae5a")); g.add(box);
        for (const [sx, sz] of [[1.03, 0.2], [0.2, 0.88]] as const) { const r = new THREE.Mesh(new THREE.BoxGeometry(sx, 0.88, sz), shiny("#f2c230")); g.add(r); }
        for (const s of [-1, 1]) { const loop = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.06, 8, 16), shiny("#f2c230")); loop.position.set(s * 0.15, 0.55, 0); loop.rotation.set(0, 0, s * 0.5); g.add(loop); }
        g.position.set(0, -0.55, 0.45);
      } else if (prop === "fries") { // a plain red carton of fries, no logo; tilted so it reads upright with the forearm raised
        const shiny = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.45, clearcoat: 0.4, side: THREE.DoubleSide });
        const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0.72, 1.35); s.quadraticCurveTo(0, 0.95, -0.72, 1.35); s.closePath();
        const carton = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2 }), shiny(color0 ?? "#e8202c")); carton.position.z = -0.25; g.add(carton);
        for (const x of [-0.42, -0.14, 0.14, 0.42]) { const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.98, 0.64), shiny("#fff6e4")); stripe.position.set(x * 1.08, 0.5, 0); stripe.rotation.z = -x * 0.32; g.add(stripe); }
        for (let i = 0; i < 17; i++) { const h = 1.1 + 0.35 * Math.abs(Math.sin(i * 2.7)), f = new THREE.Mesh(new THREE.BoxGeometry(0.15, h, 0.15), shiny(i % 3 ? "#ffd04a" : "#f6b92e")); f.position.set(-0.52 + (i % 6) * 0.21, 1.1 + h * 0.25, -0.16 + Math.floor(i / 6) * 0.16); f.rotation.set(0.1 * Math.sin(i * 3), i, 0.13 * Math.sin(i * 1.9) - 0.12 * (0.52 - (i % 6) * 0.21)); g.add(f); }
        g.position.set(0, -0.15, 0.35); g.rotation.x = 0.8;
      } else if (prop === "umbrella") {
        const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 4.4, 8), std("#4a3a30")); pole.position.y = 0.0;
        const canopy = new THREE.Mesh(new THREE.ConeGeometry(0.55, 3.0, 12), std(col)); canopy.position.y = 0.9; canopy.rotation.z = 0;
        const hook = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.07, 6, 10, Math.PI), std("#4a3a30")); hook.position.set(0.3, -2.2, 0); hook.rotation.z = Math.PI;
        g.add(pole, canopy, hook); g.position.set(0, 0.0, 0.5); g.rotation.x = -0.25;
      } else if (prop === "notebook") {
        const nb = new THREE.Mesh(new THREE.BoxGeometry(1.15, 1.5, 0.18), std(col)); const pg = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.35, 0.1), std("#f4f0e0")); pg.position.z = 0.1;
        const band = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.5, 0.2), std("#1a4a22")); band.position.x = -0.5;
        g.add(nb, pg, band); g.position.set(0, 0.1, 0.55); g.rotation.set(-0.3, 0.2, 0);
      } else if (prop === "cookie") {
        const ck = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.22, 16), std("#d9a05a")); ck.rotation.x = Math.PI / 2 - 0.5;
        for (const [x, y] of [[-0.25, 0.2], [0.25, 0.3], [0.1, -0.3], [-0.3, -0.25]]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.1), std("#4a2a18")); c.position.set(x, y, 0.2); ck.add(c); c.rotation.x = -Math.PI / 2; c.position.set(x, 0.12, y); }
        g.add(ck); g.position.set(0, 0.2, 0.9);
      } else if (prop === "jacket") { // a puffy jacket held by the collar: body, two hanging sleeves, a zip
        const body = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.9, 0.45), std(col)); body.position.y = -0.85;
        const zip = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.7, 0.06), std("#2a2a30")); zip.position.set(0, -0.85, 0.25);
        const collar = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.3, 0.55), std("#2a2a30")); collar.position.y = 0.15;
        for (const sx of [-1, 1]) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 1.7, 0.42), std(col)); sl.position.set(sx * 0.98, -0.95, 0); sl.rotation.z = sx * 0.12; g.add(sl); }
        g.add(body, zip, collar); g.position.set(0, -0.1, 0.62);
      } else if (prop === "trousers") { // a folded-over pair of trousers held by the waistband (film „wszystkie”)
        const cloth = std(col), belt = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.28, 0.5), std("#3a3f52")); belt.position.y = -0.05; g.add(belt);
        for (const sx of [-1, 1]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(0.68, 1.9, 0.42), cloth); leg.position.set(sx * 0.38, -1.1, 0); leg.rotation.z = sx * 0.07; const hem = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.16, 0.46), std("#2f6dff")); hem.position.set(sx * 0.45, -2.0, 0); g.add(leg, hem); }
        g.position.set(0, -0.1, 0.62);
      } else if (prop === "tray") { // a tray held in front with three steaming mugs
        const tr = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.12, 1.3), std(col)); g.add(tr);
        [-0.75, 0, 0.75].forEach((x, i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.24, 0.55, 14), std(["#e84a3a", "#3a7ae8", "#f2c230"][i])); m.position.set(x, 0.34, 0); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 12), std("#7a4a22")); t.position.set(x, 0.6, 0); g.add(m, t); });
        g.position.set(-0.6, 0.15, 1.0);
      } else if (prop === "suitcase") { // a small travel case carried by the handle
        const cs = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.2, 0.6), std(col)); cs.position.y = -1.2;
        const hd = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.12, 0.12), std("#2a2a30")); hd.position.y = -0.55;
        const bd = new THREE.Mesh(new THREE.BoxGeometry(1.74, 0.12, 0.64), std("#f2c230")); bd.position.y = -1.2;
        g.add(cs, hd, bd); g.position.set(0, 0.1, 0.1);
      } else if (prop === "paper") { // a sheet with music notes, held up in the right hand
        const pg = new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.0, 0.06), std("#fbf6e6")); pg.position.y = 0.5;
        for (const y of [0.1, 0.45, 0.8, 1.15]) { const ln = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.05, 0.02), std("#3a3a48")); ln.position.set(0, y, 0.04); g.add(ln); }
        for (const [x, y] of [[-0.35, 0.28], [0.1, 0.62], [0.45, 0.98]]) { const nt = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), std("#1a1a22")); nt.position.set(x, y, 0.05); g.add(nt); }
        g.add(pg); g.position.set(0.1, 0.3, 0.6); g.rotation.set(-0.15, 0, 0);
      } else if (prop === "boot") { // a big snowy boot held by the shaft
        const shaft = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.3, 0.8), std(col)); shaft.position.y = -0.55;
        const foot = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.55, 1.5), std(col)); foot.position.set(0, -1.0, 0.4);
        const snow = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.14, 1.56), std("#f2f6fc")); snow.position.set(0, -1.32, 0.4);
        g.add(shaft, foot, snow); g.position.set(0, 0.1, 0.55);
      } else if (prop === "pawn") { // a chess pawn held up between the fingers (film „lampka”): foot, body, collar, round head
        const m = new THREE.MeshPhysicalMaterial({ color: color0 ?? "#f6f0e2", roughness: 0.3, clearcoat: 0.7 });
        const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.4, 0.16, 20), m);
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.28, 0.55, 20), m); body.position.y = 0.35;
        const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.07, 20), m); collar.position.y = 0.64;
        const head = new THREE.Mesh(new THREE.SphereGeometry(0.22, 20, 14), m); head.position.y = 0.86;
        g.add(foot, body, collar, head); g.position.set(0, -0.2, 0.55);
      } else if (prop === "ball") { // a red play ball held in the hand
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.62, 24, 16), new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.35, clearcoat: 0.6 }));
        const band = new THREE.Mesh(new THREE.TorusGeometry(0.63, 0.06, 8, 28), std("#f6f2ea")); band.rotation.y = Math.PI / 2;
        g.add(b, band); g.position.set(0, -0.45, 0.75);
      } else if (prop === "jar" || prop === "jarOpen") { // a jar of pickles: glassy green body, pickles inside, a red lid (jarOpen: no lid)
        const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 1.5, 24), new THREE.MeshPhysicalMaterial({ color: "#bfe8c0", roughness: 0.1, transmission: 0, transparent: true, opacity: 0.55, clearcoat: 1 }));
        const brine = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.56, 1.2, 20), std("#9ac85a")); brine.position.y = -0.1;
        for (const [x, z, ry] of [[-0.25, 0.2, 0.3], [0.22, 0.25, -0.4], [0, -0.25, 0.1]]) { const p = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.7, 4, 10), std("#3f7a2a")); p.position.set(x, -0.05, z + 0.12); p.rotation.set(0.1, ry, 0.15); g.add(p); }
        const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.58, 0.16, 24), std("#d8ecd8")); neck.position.y = 0.82;
        g.add(glass, brine, neck);
        if (prop === "jar") { const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.24, 24), new THREE.MeshPhysicalMaterial({ color: col === "#e84a3a" ? "#d8302a" : col, roughness: 0.3, clearcoat: 0.6 })); lid.position.y = 1.0; g.add(lid); }
        g.position.set(0, -0.6, 0.85);
      } else if (prop === "bags") { // a shopping bag with a baguette and greens sticking out
        const bag = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.3, 0.7), std(color0 ?? "#e8c88a")); bag.position.y = -1.05;
        const bread = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 1.0, 4, 10), std("#d89a4a")); bread.position.set(-0.25, -0.2, 0); bread.rotation.z = 0.25;
        const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8), std("#4aa850")); leaf.position.set(0.3, -0.35, 0);
        g.add(bag, bread, leaf); g.position.set(0, 0.1, 0.2);
      } else if (prop === "keys") {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.06, 6, 14), new THREE.MeshStandardMaterial({ color: "#b8bcc4", roughness: 0.3, metalness: 0.6 })); ring.rotation.y = Math.PI / 2; g.add(ring);
        ["#d8b03a", "#b8bcc4", "#d8b03a", "#9a8a6a", "#b8bcc4", "#d8b03a"].forEach((c, i) => { const k = new THREE.Group(); const a = (i / 6) * Math.PI * 2 + 0.4; k.position.set(0, -Math.cos(a) * 0.42 - 0.42, Math.sin(a) * 0.42); k.rotation.x = a * 0.6;
          const sh = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.8, 0.12), std(c)); sh.position.y = -0.42; const hd = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.3, 0.34), std(c)); hd.position.set(0, -0.82, 0.1); k.add(sh, hd); g.add(k); });
        g.position.set(0, -0.2, 0.55);
      } else {
        [["#e84a3a", 0, 0], ["#3a7ae8", 0.62, 0], ["#f2c230", 0.3, 0.62]].forEach(([c, x, y]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 0.6), std(c as string)); b.position.set(x as number, y as number, 0); g.add(b); });
        g.position.set(-0.2, 0.2, 0.5);
      }
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
};
