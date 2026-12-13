// 13/12 Objets qui JOUENT dans le vrai décor (relevé TOI « toutes les langues » : le jus coule, le verre se remplit puis
// déborde, le pantalon est trempé). Chaque objet est un groupe posé sur une table (origine = pied du verre / de la tasse)
// avec userData.act(ts) appelé à chaque image, ts = temps depuis le début du plan.
// Spec d'un plan : "props3d": [{"kind": "act_pour" | "act_spill" | "act_fall" | "act_ring", "pos": [x, y, z], "rotY",
//   "color" (liquide), "overflow" (déborde), "sleeve" (couleur de la manche qui tient la bouteille), "at" (début de l'action, s),
//   "speed" (×), "name" (objet qui tombe, act_fall)}]
import { THREE, clamp, lerp, ease, easeOut } from './core.js';

const INK = '#2a2160';
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, ...o });
// contour encré comme les persos : copie de la forme, faces arrière, un peu plus grosse
function inked(geo, mat, scale = 1.06) {
  const g = new THREE.Group(), m = new THREE.Mesh(geo, mat), o = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }));
  o.scale.setScalar(scale); m.castShadow = true; g.add(o, m); g.userData.mesh = m; return g;
}
// main-moufle blanche + manche (comme les persos TOI) qui tient un objet par le côté
function gloveArm(sleeve = '#2f6fe0', _arm) {
  const g = new THREE.Group();
  const hand = inked(new THREE.SphereGeometry(0.05, 20, 14), std('#ffffff', { roughness: 0.8, emissive: '#ffffff', emissiveIntensity: 0.18 }), 1.12);
  hand.scale.set(1, 1.25, 0.85);
  const thumb = inked(new THREE.CapsuleGeometry(0.016, 0.03, 6, 10), std('#ffffff', { emissive: '#ffffff', emissiveIntensity: 0.18 }), 1.25);
  thumb.position.set(0.0, 0.01, 0.075); thumb.rotation.x = 1.2;
  const cuff = inked(new THREE.TorusGeometry(0.045, 0.012, 8, 20), std('#ffffff'), 1.1); cuff.position.set(0, 0, -0.05);
  g.add(hand, thumb, cuff); return g;
}
function glassCup(r = 0.04, h = 0.12) {
  const g = new THREE.Group();
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.86, h, 28, 1, true), std('#d8f0ff', { transparent: true, opacity: 0.18, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }));
  wall.position.y = h / 2; const rim = new THREE.Mesh(new THREE.TorusGeometry(r, 0.0025, 6, 28), std('#ffffff', { transparent: true, opacity: 0.7 })); rim.rotation.x = Math.PI / 2; rim.position.y = h;
  const base = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.86, r * 0.86, 0.008, 28), std('#cfe8f6', { transparent: true, opacity: 0.6 })); base.position.y = 0.004;
  g.add(wall, rim, base); return g;
}
function liquid(color) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.86, 1, 28), std(color, { roughness: 0.25, emissive: color, emissiveIntensity: 0.35 })); m.visible = false; return m; }
function puddle(color) { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 40), std(color, { roughness: 0.15, emissive: color, emissiveIntensity: 0.1, transparent: true, opacity: 0.92 })); m.rotation.x = -Math.PI / 2; m.position.y = 0.002; m.scale.setScalar(0.001); return m; }

function actPour(pr) {
  const g = new THREE.Group(), col = pr.color || '#f5b21f', sp = pr.speed || 1, at = pr.at ?? 0.15;
  const R = 0.04, H = 0.12, cup = glassCup(R, H), liq = liquid(col), pud = puddle(col);
  // bouteille (corps, épaule, goulot, étiquette) dans un pivot placé au-dessus du verre
  const piv = new THREE.Group(), bot = new THREE.Group();
  const body = inked(new THREE.CylinderGeometry(0.038, 0.038, 0.17, 24), std(col, { transparent: true, opacity: 0.88, roughness: 0.2 }), 1.05);
  body.position.y = -0.085;
  const shoulder = inked(new THREE.CylinderGeometry(0.014, 0.038, 0.05, 24), std(col, { transparent: true, opacity: 0.88, roughness: 0.2 }), 1.07); shoulder.position.y = 0.025;
  const neck = inked(new THREE.CylinderGeometry(0.014, 0.014, 0.035, 16), std('#e8e8ea'), 1.12); neck.position.y = 0.066;
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.0395, 0.0395, 0.07, 24, 1, true), std('#ffffff', { roughness: 0.7 })); label.position.y = -0.09;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0398, 0.0398, 0.018, 24, 1, true), std('#d8262a')); band.position.y = -0.075;
  bot.add(body, shoulder, neck, label, band);
  // 13/12 (Bryan : « bouteille qui se verse toute seule ») : vraie main qui SERRE la bouteille, doigts enroulés côté caméra
  const hand = new THREE.Group(); hand.position.set(0, -0.09, 0); bot.add(hand);
  const gl = () => std('#ffffff', { roughness: 0.8, emissive: '#ffffff', emissiveIntensity: 0.18 });
  const palm = inked(new THREE.SphereGeometry(0.05, 20, 14), gl(), 1.1); palm.scale.set(0.9, 1.35, 0.7); palm.position.set(-0.02, 0, -0.045); hand.add(palm);
  for (let f = 0; f < 3; f++) { const fi = inked(new THREE.TorusGeometry(0.047, 0.016, 8, 20, Math.PI * 0.95), gl(), 1.12);
    fi.rotation.x = Math.PI / 2; fi.rotation.z = -Math.PI * 0.05; fi.position.y = 0.03 - f * 0.032; hand.add(fi); }   // demi-anneaux devant la bouteille = doigts repliés
  const thumbP = inked(new THREE.CapsuleGeometry(0.014, 0.045, 6, 10), gl(), 1.2); thumbP.position.set(-0.045, 0.05, 0.01); thumbP.rotation.z = -0.5; hand.add(thumbP);
  const cuff = inked(new THREE.TorusGeometry(0.04, 0.012, 8, 20), std('#ffffff'), 1.1); cuff.position.set(-0.03, 0, -0.085); hand.add(cuff);
  const arm = inked(new THREE.CylinderGeometry(0.055, 0.065, 1, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05);
  bot.position.set(0, 0.0, 0); piv.add(bot); piv.position.set(-0.1, H + 0.2, 0);
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0075, 1, 10), std(col, { roughness: 0.2, emissive: col, emissiveIntensity: 0.15 })); stream.visible = false;
  const drips = [0, 1, 2].map(k => { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.009, 1, 8), std(col, { roughness: 0.2 })); d.visible = false; d.userData.a = k * 2.1 + 0.6; return d; });
  g.add(cup, liq, pud, piv, stream, ...drips, arm);
  const mouth = new THREE.Vector3(), hw = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), AD = new THREE.Vector3(-0.42, 0.5, -0.32);
  g.userData.act = (ts) => {
    const t = Math.max(0, (ts - at) * sp);
    const tilt = lerp(0.35, 2.05, ease(clamp(t / 0.45)));   // la bouteille se penche (20° → 118°)
    piv.rotation.z = tilt; piv.position.set(lerp(-0.16, -0.075, ease(clamp(t / 0.45))), H + lerp(0.26, 0.17, ease(clamp(t / 0.45))), 0);
    const flowing = t > 0.38;
    const level = flowing ? clamp((t - 0.38) / (pr.overflow ? 0.65 : 1.2)) * (pr.overflow ? 1 : 0.82) : 0;
    liq.visible = level > 0.01; liq.scale.set(R * 0.93, Math.max(0.001, level * H * 0.97), R * 0.93); liq.position.y = 0.008 + level * H * 0.97 / 2;
    g.updateMatrixWorld(true); neck.getWorldPosition(mouth); g.worldToLocal(mouth);
    if (t > 0.3) { piv.position.x -= mouth.x * clamp((t - 0.3) / 0.1); piv.position.z -= mouth.z; g.updateMatrixWorld(true); neck.getWorldPosition(mouth); g.worldToLocal(mouth); }   // le goulot arrive pile au-dessus du verre : le liquide tombe DROIT
    cuff.getWorldPosition(hw); g.worldToLocal(hw); { const d = AD.clone(), L = d.length(); arm.scale.set(1, L, 1); arm.position.copy(hw).add(d.clone().multiplyScalar(0.5)).add(new THREE.Vector3(-0.01, 0.03, 0)); arm.quaternion.setFromUnitVectors(up, d.normalize()); }
    stream.visible = flowing; if (flowing) { const end = new THREE.Vector3(mouth.x, 0.008 + level * H * 0.97, mouth.z), d = end.clone().sub(mouth), L = Math.max(0.01, d.length()); stream.scale.set(1, L, 1); stream.position.copy(mouth).add(d.clone().multiplyScalar(0.5)); stream.quaternion.setFromUnitVectors(up, d.normalize().negate()); }   // filet droit du goulot au fond du verre
    const ov = pr.overflow ? clamp((t - 1.0) / 1.3) : 0;   // ça déborde : coulures sur le verre + flaque qui s'étale
    pud.scale.setScalar(Math.max(0.001, easeOut(ov) * 0.2)); pud.position.x = 0.03 * ov;
    drips.forEach((d, k) => { const on = ov > 0.02 + k * 0.08; d.visible = on; if (on) { const L = H * clamp((ov - k * 0.08) * 3); d.scale.set(1, Math.max(0.001, L), 1); d.position.set(Math.cos(d.userData.a) * R * 0.98, H - L / 2, Math.sin(d.userData.a) * R * 0.98); } });
  };
  return g;
}

function actSpill(pr) {   // la tasse se renverse, le liquide s'étale sur la table
  const g = new THREE.Group(), col = pr.color || '#6b3a1e', at = pr.at ?? 0.3, sp = pr.speed || 1;
  const cupG = new THREE.Group(), c = inked(new THREE.CylinderGeometry(0.045, 0.038, 0.1, 24), std(pr.cup || '#f4f4f4', { roughness: 0.4 }), 1.06); c.position.y = 0.05;
  const handle = inked(new THREE.TorusGeometry(0.026, 0.008, 8, 16, Math.PI), std(pr.cup || '#f4f4f4'), 1.15); handle.position.set(0.048, 0.055, 0); handle.rotation.z = -Math.PI / 2;
  const top = new THREE.Mesh(new THREE.CircleGeometry(0.041, 24), std(col)); top.rotation.x = -Math.PI / 2; top.position.y = 0.09;
  cupG.add(c, handle, top); const piv = new THREE.Group(); piv.position.set(-0.04, 0, 0); cupG.position.x = 0.04; piv.add(cupG);
  const pud = puddle(col); g.add(piv, pud);
  g.userData.act = (ts) => { const t = Math.max(0, (ts - at) * sp); const k = easeOut(clamp(t / 0.35));
    piv.rotation.z = k * Math.PI / 2 * 0.98 + (t < 0.35 ? 0 : Math.sin((t - 0.35) * 20) * 0.04 * Math.exp(-(t - 0.35) * 6));
    top.visible = k < 0.5; const s = clamp((t - 0.25) / 1.2); pud.scale.set(Math.max(0.001, easeOut(s) * 0.24), Math.max(0.001, easeOut(s) * 0.15), 1); pud.position.set(-0.04 - easeOut(s) * 0.16, 0.002, 0); };
  return g;
}

function actFall(pr, makeProp) {   // un objet tombe sur la table et rebondit
  const g = new THREE.Group(), at = pr.at ?? 0.2, o = makeProp ? makeProp(pr.name || 'phone', pr.label || '') : new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.1), std('#c8402e'));
  g.add(o);
  g.userData.act = (ts) => { const t = Math.max(0, ts - at), h0 = pr.h ?? 0.7;
    let y; const T1 = Math.sqrt(2 * h0 / 9.8); if (t < T1) y = h0 - 4.9 * t * t; else { const tb = t - T1, v = 9.8 * T1 * 0.35, T2 = 2 * v / 9.8; y = tb < T2 ? v * tb - 4.9 * tb * tb : 0; }
    o.position.y = Math.max(0, ts < at ? h0 : y); o.rotation.z = t < T1 ? t * 3 : (pr.spin ?? 0.4); };
  return g;
}

function actRing(pr) {   // téléphone posé qui vibre, écran allumé
  const g = new THREE.Group(), at = pr.at ?? 0.1;
  const ph = inked(new THREE.BoxGeometry(0.075, 0.009, 0.15), std('#1d1d24', { roughness: 0.3 }), 1.04); ph.position.y = 0.005;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.135), new THREE.MeshBasicMaterial({ color: pr.screen || '#5fb8ff' })); scr.rotation.x = -Math.PI / 2; scr.position.y = 0.0105;
  g.add(ph, scr);
  g.userData.act = (ts) => { const on = ts > at, b = on && Math.floor((ts - at) * 2.2) % 2 === 0; g.rotation.y = (pr.rotY || 0) + (b ? Math.sin(ts * 90) * 0.05 : 0); g.position.x = g.userData.x0 + (b ? Math.sin(ts * 70) * 0.004 : 0); scr.material.color.set(on ? (pr.screen || '#5fb8ff') : '#0c0c10'); };
  return g;
}

export function buildAct(pr, makeProp) {
  const f = { act_pour: actPour, act_spill: actSpill, act_fall: actFall, act_ring: actRing }[pr.kind];
  if (!f) return null;
  const g = f(pr, makeProp); g.position.set(...pr.pos); g.userData.x0 = pr.pos[0]; if (pr.rotY && pr.kind !== 'act_ring') g.rotation.y = pr.rotY; if (pr.scale) g.scale.setScalar(pr.scale);
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.userData.real = true; } });
  g.userData.act(0); return g;
}
