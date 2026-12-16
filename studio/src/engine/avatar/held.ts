// Things held in the right hand: a furled umbrella, a notebook, a few toy blocks.
import * as THREE from "three";
import type { Avatar } from "./build";

export const attachHeld = (av: Avatar, prop: "umbrella" | "notebook" | "blocks" | "cookie" | "keys", color0?: string) => {
      const hand = av.handAnchor("R"), g = new THREE.Group(), col = color0 ?? (prop === "umbrella" ? "#f2c230" : prop === "notebook" ? "#2f8a3a" : "#e84a3a");
      const std = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8 });
      if (prop === "umbrella") {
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
