// Décors 3D. BIBLIOTHÈQUE : pour un nouveau décor, ajouter une fonction dans SETS (et son nom dans library.json).
// Convention : le décor est centré en (0,0,0), sol y = 0, les personnages regardent vers +z (côté caméra).
// Chaque décor renvoie : { slots: {far_left..far_right: [x, z]}, seated: bool | {slot: true}, seatY, surfaceY,
//   room: {w, d, h} (la caméra reste dedans), sky: [matériaux des fenêtres], outdoor, wheel (volant…) }
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, textPanel, patternTex, rnd, tr, POST_ON } from './core.js';
import { wallTex, floorTex, plankTex } from './paint.js';
import { makeProp } from './props.js';
import { SETS_PATRON, SET_ALIASES_PATRON, ALIAS_VARIANT_PATRON } from './sets_patron.js';
import { SETS_PAINT } from './sets_paint.js';
import { SETS_QI, SET_ALIASES_QI } from './sets_qi.js';
import { SETS_FOREST, SET_ALIASES_FOREST, ALIAS_VARIANT_FOREST, ALIAS_MOOD_FOREST } from './sets_forest.js';
import { SETS_BUS, SET_ALIASES_BUS, ALIAS_VARIANT_BUS } from './sets_bus.js';
import { SETS_MAQUETTE, SET_ALIASES_MAQUETTE, ALIAS_VARIANT_MAQUETTE } from './sets_maquette.js';

const SLOT_X = { far_left: -1.5, left: -0.75, center: 0, right: 0.75, far_right: 1.5 };
export function slots(z = 0, spread = 1, zs = {}) { const o = {}; for (const k in SLOT_X) o[k] = [SLOT_X[k] * spread, zs[k] ?? z]; return o; }
export function put(g, name, pos, rotY = 0, label = '', scale = 1) { const p = makeProp(name, label); p.position.set(...pos); p.rotation.y = rotY; p.scale.setScalar(scale); g.add(p); return p; }

/** Pièce fermée : sol, 4 murs, plafond, fenêtres (ciel selon l'ambiance), plinthes. */
export function room(g, { w = 6, d = 5, h = 2.8, wall = '#e8d8c0', wall2, floor = ['planks', '#b8885a', '#9a6e46'], ceiling = '#f4f0e8', windows = [], lamp = true } = {}) {
  // décors « peints » (03/12, style validé par Bryan) : murs et sols dessinés avec usure, joints sombres et flaques de lumière
  const painted = POST_ON(), seed = Math.round(w * 13 + d * 7 + parseInt(wall.slice(1, 4), 16));
  const SUN = 'rgba(255,236,190,A)', LAMP = 'rgba(255,214,150,A)';
  const pools = windows.map((o) => o.wall === 'back' ? { x: w / 2 + (o.x || 0), z: 0.9, r: (o.w || 1.2) * 0.9, sy: 1.4, col: SUN, a: 0.3 }
    : { x: o.wall === 'left' ? 0.9 : w - 0.9, z: d / 2 + (o.x || 0), r: (o.w || 1.2) * 0.9, sx: 1.4, col: SUN, a: 0.3 });
  if (lamp) pools.push({ x: w / 2, z: d / 2, r: Math.min(w, d) * 0.45, col: LAMP, a: 0.22 });
  const fl = !painted ? patternTex(floor[0], floor[1], floor[2], [w / 1.5, d / 1.5])
    : floor[0] === 'planks' ? plankTex(w, d, { c1: floor[1], c2: floor[2], seed, pools })
    : floorTex(w, d, { c1: floor[1], c2: floor[2], tile: floor[0] === 'tiles' ? 0.5 : 0.4, seed, pools });
  mesh(new THREE.PlaneGeometry(w, d), toon('#ffffff', { map: fl, cache: false }), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
  mesh(new THREE.PlaneGeometry(w, d), toon(ceiling), g, [0, h, 0], [Math.PI / 2, 0, 0]);
  const wl = (len, col, s, lights) => toon('#ffffff', { map: wallTex(len, h, { top: col, dado: null, seed: s, cracks: 0, damp: 1, dark: 0.26, lights }), cache: false });
  const wlights = windows.filter(o => o.wall === 'back').map(o => ({ x: w / 2 + (o.x || 0), y: (o.y || 1.5) - 0.2, r: (o.w || 1.2) * 1.1, col: SUN, a: 0.18 }));
  const wm = painted ? wl(w, wall, seed + 1, wlights) : toon(wall), wm2 = painted ? wl(d, wall2 || wall, seed + 2, []) : toon(wall2 || wall);
  mesh(new THREE.PlaneGeometry(w, h), wm, g, [0, h / 2, -d / 2]);
  mesh(new THREE.PlaneGeometry(w, h), painted ? wl(w, wall, seed + 3, []) : wm, g, [0, h / 2, d / 2], [0, Math.PI, 0]);
  mesh(new THREE.PlaneGeometry(d, h), wm2, g, [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]);
  mesh(new THREE.PlaneGeometry(d, h), wm2, g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
  const pl = toon('#ffffff');
  mesh(box(w, 0.1, 0.03), pl, g, [0, 0.05, -d / 2 + 0.015]);
  const sky = [];
  for (const wdw of windows) {   // {wall:'back'|'left'|'right', x, y, w, h}
    const sm = basic('#9fd0ff'); sky.push(sm);
    const fr = new THREE.Group(); g.add(fr);
    if (wdw.wall === 'back') fr.position.set(wdw.x || 0, wdw.y || 1.5, -d / 2 + 0.01);
    else if (wdw.wall === 'left') { fr.position.set(-w / 2 + 0.01, wdw.y || 1.5, wdw.x || 0); fr.rotation.y = Math.PI / 2; }
    else { fr.position.set(w / 2 - 0.01, wdw.y || 1.5, wdw.x || 0); fr.rotation.y = -Math.PI / 2; }
    const ww = wdw.w || 1.2, wh = wdw.h || 1.1;
    mesh(new THREE.PlaneGeometry(ww, wh), sm, fr, [0, 0, 0.005]);
    const fm = toon('#f4f4f4');
    for (const [x, y, bw, bh] of [[0, wh / 2, ww + 0.1, 0.06], [0, -wh / 2, ww + 0.14, 0.08], [-ww / 2, 0, 0.06, wh], [ww / 2, 0, 0.06, wh], [0, 0, 0.04, wh]]) mesh(box(bw, bh, 0.05), fm, fr, [x, y, 0.02]);
  }
  if (lamp) mesh(cyl(0.25, 0.3, 0.06, 20), glow('#fff6dc'), g, [0, h - 0.03, 0]);
  return { sky, room: { w, d, h } };
}

/** Saleté : taches d'humidité, papier peint décollé, fissure, moisissure dans les coins (logements insalubres). */
export function grime(g, R, seed = 1) {
  const r = rnd(seed); const { w, d, h } = R;
  const stainTex = canvasTex(128, 128, (c) => { const gr = c.createRadialGradient(64, 64, 8, 64, 64, 64); gr.addColorStop(0, 'rgba(90,72,40,0.65)'); gr.addColorStop(0.7, 'rgba(110,90,50,0.35)'); gr.addColorStop(1, 'rgba(110,90,50,0)'); c.fillStyle = gr; c.fillRect(0, 0, 128, 128); });
  const sm = basic('#fff', { map: stainTex, transparent: true, depthWrite: false });
  for (let i = 0; i < 9; i++) { const s = 0.4 + r() * 0.9; mesh(new THREE.PlaneGeometry(s, s * (0.7 + r() * 0.8)), sm, g, [-w / 2 + 0.4 + r() * (w - 0.8), 0.4 + r() * (h - 0.6), -d / 2 + 0.012]); }
  for (let i = 0; i < 4; i++) { const s = 0.5 + r() * 0.6; mesh(new THREE.PlaneGeometry(s, s), sm, g, [-w / 2 + 0.012, h - 0.3 - r() * 0.4, -d / 2 + 0.4 + r() * (d - 0.8)], [0, Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(s, s), sm, g, [w / 2 - 0.012, 0.3 + r() * (h - 0.6), -d / 2 + 0.4 + r() * (d - 0.8)], [0, -Math.PI / 2, 0]); }
  for (let i = 0; i < 3; i++) mesh(new THREE.PlaneGeometry(0.35 + r() * 0.3, 0.25 + r() * 0.3), basic('#d8cfa8'), g, [-w / 2 + 0.5 + r() * (w - 1), 1.4 + r() * 0.8, -d / 2 + 0.015], [0, 0, r() - 0.5]);   // papier peint décollé
  const crack = canvasTex(64, 256, (c) => { c.strokeStyle = '#3a3024'; c.lineWidth = 3; c.beginPath(); let x = 32; c.moveTo(x, 0); for (let y = 16; y <= 256; y += 16) { x += (Math.sin(y * 0.7) * 12); c.lineTo(x, y); } c.stroke(); });
  mesh(new THREE.PlaneGeometry(0.25, 1.0), basic('#fff', { map: crack, transparent: true, depthWrite: false }), g, [-w / 2 + 1 + r() * 2, h - 0.55, -d / 2 + 0.014]);
  const mould = canvasTex(64, 64, (c) => { for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(30,40,30,${0.2 + Math.random() * 0.4})`; c.beginPath(); c.arc(Math.random() * 64, Math.random() * 64, 2 + Math.random() * 5, 0, 7); c.fill(); } });
  mesh(new THREE.PlaneGeometry(0.8, 0.6), basic('#fff', { map: mould, transparent: true, depthWrite: false }), g, [-w / 2 + 0.45, h - 0.3, -d / 2 + 0.016]);
}

export const SETS = {
  bedroom(g, v) {
    const r = room(g, { w: 6, d: 5, wall: v % 2 ? '#a8c8e8' : '#c8b8e8', windows: [{ wall: 'back', x: 1.2, y: 1.6 }] });
    put(g, 'bed', [-1.9, 0, -1.3], 0);
    put(g, 'desk', [1.6, 0, -2.1]); put(g, 'chair', [1.6, 0, -1.6], Math.PI); put(g, 'laptop', [1.45, 0.77, -2.15]); put(g, 'lamp', [2.0, 0.77, -2.2]);
    mesh(box(0.9, 0.6, 0.02), toon('#f4f4f4'), g, [-0.2, 1.7, -2.49]); textPanel(g, 'IFSTORM', 0.8, 0.5, { bg: '#1f5bff', fg: '#fff', pos: [-0.2, 1.7, -2.47] });
    mesh(cyl(0.9, 0.9, 0.01, 28), toon('#e86a6a'), g, [0.2, 0.005, 0.3]);
    put(g, 'plant', [2.6, 0, -1.0]);
    return { ...r, slots: slots(0.2), surfaceY: 0.77, bed: [-1.9, 0.5, -1.3] };
  },
  kitchen(g, v) {
    const r = room(g, { w: 6, d: 5, wall: '#f4e8c8', floor: ['checker', '#f4f4f4', '#d8d8e0'], windows: [{ wall: 'back', x: 0.4, y: 1.7, w: 1.0, h: 0.8 }] });
    mesh(box(4.4, 0.9, 0.65, 0.02), toon('#e86a4a'), g, [-0.4, 0.45, -2.15]); mesh(box(4.45, 0.05, 0.7), toon('#f4f4f4'), g, [-0.4, 0.92, -2.15]);
    for (let i = 0; i < 4; i++) mesh(box(0.9, 0.6, 0.35, 0.02), toon('#e86a4a'), g, [-2.0 + i * 1.1, 2.1, -2.3]);
    put(g, 'fridge', [2.4, 0, -2.0]);
    mesh(box(1.4, 0.05, 0.9, 0.02), toon('#c8a070'), g, [0, 0.78, 0.6]); for (const [x, z] of [[-0.6, 0.25], [0.6, 0.25], [-0.6, 0.95], [0.6, 0.95]]) mesh(box(0.05, 0.76, 0.05), toon('#9a7650'), g, [x, 0.38, z]);
    put(g, 'cup', [0.3, 0.8, 0.5]); put(g, 'bowl', [-0.3, 0.8, 0.7]);
    return { ...r, slots: slots(-0.1, 1, { left: -0.2, right: -0.2 }), surfaceY: 0.8 };
  },
  living_room(g, v) {
    const r = room(g, { w: 6.5, d: 5, wall: v % 2 ? '#e8c8a8' : '#d8e8c8', floor: ['planks', '#a0744a', '#86603c'], windows: [{ wall: 'left', x: -0.5, y: 1.55, w: 1.4, h: 1.2 }] });
    put(g, 'sofa', [0, 0, -1.7]); put(g, 'tv', [0, 0, 1.9], Math.PI); mesh(box(1.1, 0.4, 0.6, 0.03), toon('#7a5236'), g, [0, 0.2, -0.6]);
    put(g, 'plant', [2.7, 0, -2.0]); put(g, 'lamp', [-2.6, 0, -2.0], 0, '', 2.2);
    mesh(box(1.0, 0.7, 0.03), toon('#f4f0e0'), g, [1.6, 1.6, -2.48]); mesh(box(0.9, 0.6, 0.01), toon('#6aa8d8'), g, [1.6, 1.6, -2.46]);
    return { ...r, slots: slots(-0.2), sofa: { y: 0.45, z: -1.65 } };
  },
  school(g, v) {
    const r = room(g, { w: 8, d: 6, h: 3, wall: '#f4ecd0', floor: ['tiles', '#c8c0b0', '#b0a898'], windows: [{ wall: 'left', x: -1, w: 1.4 }, { wall: 'left', x: 1.2, w: 1.4 }] });
    mesh(box(3.2, 1.2, 0.04), toon('#2f5a3a'), g, [0, 1.6, -2.97]); mesh(box(3.4, 0.08, 0.1), toon('#9a7650'), g, [0, 0.98, -2.94]);
    textPanel(g, v % 2 ? tr('CONTRÔLE / LUNDI', 'TEST / MONDAY') : tr('Cours de maths', 'Math class'), 2.4, 0.6, { bg: '#2f5a3a', fg: '#f4f4f4', pos: [0, 1.7, -2.94], font: '' });
    for (let row = 0; row < 3; row++) for (let col = -1; col <= 1; col += 2) {
      const x = col * 1.3, z = -0.6 + row * 1.4;
      mesh(box(0.9, 0.04, 0.55, 0.01), toon('#c8a070'), g, [x, 0.72, z]); mesh(box(0.85, 0.7, 0.03), toon('#9a7650'), g, [x, 0.36, z - 0.25]);
      put(g, 'chair', [x, 0, z + 0.45], Math.PI, '', 0.95);
    }
    put(g, 'clock', [2.8, 2.1, -2.95]);
    return { ...r, slots: slots(0.35, 1.0, { far_left: 0.35, far_right: 0.35 }), seatY: 0.45, surfaceY: 0.74, desks: true };
  },
  hallway(g, v) {
    const r = room(g, { w: 8, d: 4, h: 3, wall: '#f4ecd0', floor: ['tiles', '#d8d0c0', '#c0b8a8'], lamp: false });
    const colors = ['#3a7ad8', '#d8433a', '#3aa86a', '#e8a01a'];
    for (let i = 0; i < 12; i++) { const c = colors[(i + v) % 4]; mesh(box(0.55, 1.8, 0.45, 0.02), toon(c), g, [-3.3 + i * 0.6, 0.9, -1.75]); mesh(box(0.3, 0.04, 0.01), toon('#1a1a22', { ov: false }), g, [-3.3 + i * 0.6, 1.5, -1.52]); }
    for (let i = 0; i < 3; i++) mesh(box(1.4, 0.05, 0.4), glow('#fff6dc'), g, [-2.5 + i * 2.5, 2.97, 0]);
    return { ...r, slots: slots(0.1) };
  },
  cafeteria(g, v) {
    const r = room(g, { w: 9, d: 7, h: 3.2, wall: '#f4e0b0', floor: ['checker', '#e8e0d0', '#c8c0b0'], windows: [{ wall: 'back', x: -2, w: 2 }, { wall: 'back', x: 2, w: 2 }] });
    for (const x of [-2.2, 2.2]) for (const z of [-1.6, 1.4]) {
      mesh(box(2.2, 0.05, 0.8, 0.02), toon('#e8e8f0'), g, [x, 0.74, z]); mesh(box(0.08, 0.72, 0.08), toon('#9a9aa0'), g, [x, 0.36, z]);
      for (const s of [-1, 1]) mesh(box(2.2, 0.05, 0.3), toon('#3a7ad8'), g, [x, 0.45, z + s * 0.6]);
      put(g, 'burger', [x - 0.4, 0.76, z]); put(g, 'glass', [x + 0.3, 0.76, z + 0.1]);
    }
    mesh(box(0.8, 0.05, 0.6), toon('#c8c8d0'), g, [0, 0.74, 0.0]); for (const s of [-1, 1]) mesh(box(0.8, 0.05, 0.25), toon('#d8433a'), g, [0, 0.45, s * 0.5]);
    put(g, 'pizza', [0.0, 0.76, 0.0], 0, '', 0.6); put(g, 'fries', [0.25, 0.76, -0.1]);
    return { ...r, slots: { far_left: [-0.9, 0.55], left: [-0.3, 0.5], center: [0, 0.5], right: [0.3, -0.5], far_right: [0.9, -0.5] }, seatY: 0.45, seated: true, surfaceY: 0.76, faceOpp: { right: true, far_right: true } };
  },
  car(g, v) {
    // Intérieur de voiture vu depuis le pare-brise (comme la vidéo de référence) : coincés dans la neige.
    // Repère : avant = +z (tableau de bord, caméra), arrière = -z. Conducteur (héros) à droite, x = +0.4.
    const w = 1.8, d = 3.0, h = 1.62, W2 = w / 2, sill = 0.86, top = 1.42;
    const body = toon('#c94a3c'), liner = toon('#d6cab4'), panel = toon('#6e5a4c'), trim = toon('#2b2b33'), dash = toon('#34343d'), dashTop = toon('#26262d');
    const seatM = toon('#3e4658'), seatIn = toon('#5d6a85'), chrome = toon('#c8ccd6');
    // sol (moquette) + ciel de toit + plafonnier
    mesh(new THREE.PlaneGeometry(w, d), toon('#ffffff', { map: patternTex('checker', '#3a3430', '#36302c', [6, 10]), cache: false }), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(box(w, 0.06, d, 0.03), liner, g, [0, h, 0]);
    mesh(box(0.28, 0.03, 0.14, 0.015), glow('#fff3c8'), g, [0, h - 0.04, -0.25]);
    // flancs : bas de porte, accoudoirs, poignées, bord de vitre, montants (vitres ouvertes sur l'extérieur)
    for (const s of [-1, 1]) {
      const x = s * W2;
      mesh(box(0.06, sill, d, 0.02), panel, g, [x, sill / 2, 0]);
      mesh(box(0.05, 0.05, d, 0.02), trim, g, [x - s * 0.02, sill + 0.02, 0]);
      mesh(box(0.06, h - top, d, 0.02), liner, g, [x, (h + top) / 2, 0]);
      for (const z of [0.25, -0.9]) {
        mesh(box(0.12, 0.06, 0.5, 0.03), toon('#5a4a3e'), g, [x - s * 0.08, 0.62, z]);
        mesh(box(0.03, 0.04, 0.12, 0.015), chrome, g, [x - s * 0.04, 0.74, z + 0.3]);
        mesh(box(0.02, 0.36, 0.7, 0.01), toon('#7c6656'), g, [x - s * 0.035, 0.42, z]);
      }
      for (const [z, wd] of [[1.42, 0.16], [-0.42, 0.14], [-1.42, 0.2]]) mesh(box(0.08, top - sill, wd, 0.03), liner, g, [x, (sill + top) / 2, z]);
      // ceinture de sécurité (sur le montant central)
      mesh(box(0.015, 0.75, 0.05), toon('#1e1e24'), g, [x - s * 0.06, 0.95, -0.36], [0, 0, s * 0.25]);
    }
    // arrière : plage arrière + lunette
    mesh(box(w, sill, 0.06, 0.02), panel, g, [0, sill / 2, -d / 2]);
    mesh(box(w, 0.04, 0.3), toon('#2e2a28'), g, [0, sill, -d / 2 + 0.15]);
    mesh(box(w, h - top, 0.06, 0.02), liner, g, [0, (h + top) / 2, -d / 2]);
    // tableau de bord (devant, côté caméra)
    mesh(box(w, 0.5, 0.45, 0.06), dash, g, [0, 0.62, 1.3]);
    mesh(box(w, 0.1, 0.6, 0.05), dashTop, g, [0, 0.9, 1.25]);
    mesh(box(0.42, 0.14, 0.2, 0.06), dashTop, g, [0.4, 0.98, 1.12]);                           // casquette des compteurs
    for (const dx of [-0.09, 0.09]) mesh(cyl(0.065, 0.065, 0.01, 24), glow('#7af0ff'), g, [0.4 + dx, 0.93, 1.03], [Math.PI / 2, 0, 0]);
    textPanel(g, '19:12', 0.2, 0.08, { bg: '#0a0a10', fg: '#7af0ff', pos: [0, 0.78, 1.065], rot: [0, Math.PI, 0], glowing: true });
    for (const x of [-0.7, -0.15, 0.15, 0.78]) { mesh(box(0.14, 0.07, 0.02, 0.01), trim, g, [x, 0.84, 1.07]); for (let i = 0; i < 3; i++) mesh(box(0.12, 0.008, 0.01), chrome, g, [x, 0.82 + i * 0.02, 1.06]); }
    mesh(box(0.5, 0.18, 0.01, 0.01), toon('#3d3d47'), g, [-0.45, 0.6, 1.07]);                  // boîte à gants
    mesh(new THREE.TorusGeometry(0.07, 0.01, 6, 12), chrome, g, [-0.45, 0.64, 1.065]);
    // volant (3 branches) + colonne
    const wheel = new THREE.Group(); wheel.position.set(0.4, 0.88, 0.82); wheel.rotation.x = -0.45; g.add(wheel);
    const wm = toon('#1c1c22');
    mesh(new THREE.TorusGeometry(0.18, 0.025, 10, 32), wm, wheel);
    mesh(cyl(0.05, 0.05, 0.04), wm, wheel, [0, 0, 0], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.03, 0.03, 0.01), chrome, wheel, [0, 0, -0.022], [Math.PI / 2, 0, 0]);
    for (const a of [0, Math.PI, -Math.PI / 2]) mesh(box(0.15, 0.03, 0.015), wm, wheel, [Math.cos(a) * 0.09, Math.sin(a) * 0.09, 0], [0, 0, a]);
    mesh(cyl(0.035, 0.04, 0.3), wm, g, [0.4, 0.8, 0.98], [1.1, 0, 0]);
    // console centrale : levier de vitesse, porte-gobelets, frein à main
    mesh(box(0.26, 0.42, 1.2, 0.05), dash, g, [0, 0.21, 0.55]);
    mesh(cyl(0.012, 0.012, 0.16), chrome, g, [0, 0.5, 0.75]); mesh(sph(0.035), trim, g, [0, 0.59, 0.75]);
    for (const z of [0.45, 0.3]) mesh(cyl(0.04, 0.04, 0.02), toon('#18181c'), g, [0, 0.42, z]);
    mesh(box(0.05, 0.04, 0.22, 0.02), trim, g, [0, 0.46, 0.08], [0.25, 0, 0]);
    put(g, 'bottle', [0, 0.42, 0.3], 0, '', 0.7);
    // sièges avant (assise, dossier avec insert, appui-tête sur tiges) + banquette arrière
    const seat = (x, z, wd) => {
      mesh(box(wd, 0.16, 0.55, 0.07), seatM, g, [x, 0.32, z]);
      const back = new THREE.Group(); back.position.set(x, 0.4, z - 0.27); back.rotation.x = -0.14; g.add(back);
      mesh(box(wd, 0.8, 0.16, 0.07), seatM, back, [0, 0.4, 0]);
      mesh(box(wd * 0.6, 0.62, 0.02, 0.01), seatIn, back, [0, 0.38, 0.08]);
      for (let i = 0; i < 4; i++) mesh(box(wd * 0.58, 0.01, 0.01), seatM, back, [0, 0.14 + i * 0.15, 0.092]);
      return back;
    };
    for (const x of [-0.4, 0.4]) { const b = seat(x, 0.15, 0.56); for (const dx of [-0.07, 0.07]) mesh(cyl(0.01, 0.01, 0.12), chrome, b, [dx, 0.85, 0]); mesh(box(0.3, 0.2, 0.12, 0.05), seatM, b, [0, 0.98, 0]); }
    const rb = seat(0, -0.95, 1.55);
    for (const x of [-0.45, 0.45]) mesh(box(0.28, 0.16, 0.1, 0.04), seatM, rb, [x, 0.88, -0.02]);
    put(g, 'backpack', [-0.42, 0.4, -0.95], 0.3, '', 0.8);
    put(g, 'blanket', [0.45, 0.4, -0.95], 0, '', 0.7);
    // DEHORS : la voiture est bloquée dans la neige (sol, congères contre les portières, sapins, route)
    const out = new THREE.Group(); g.add(out);
    const snowM = toon('#f2f6ff'), snowS = toon('#d6e2f4');
    mesh(new THREE.PlaneGeometry(80, 80), snowM, out, [0, -0.25, 0], [-Math.PI / 2, 0, 0]);
    // carrosserie visible par les vitres (bas de caisse, capot arrière)
    for (const s of [-1, 1]) mesh(box(0.1, 0.9, d + 0.6, 0.04), body, out, [s * (W2 + 0.09), 0.2, 0]);
    mesh(box(w + 0.3, 0.5, 0.8, 0.1), body, out, [0, 0.55, -d / 2 - 0.4]);
    mesh(box(w + 0.1, 0.12, 0.7, 0.06), snowM, out, [0, 0.85, -d / 2 - 0.4]);
    const R = rnd(7);
    for (let i = 0; i < 18; i++) { const s = i % 2 ? 1 : -1, z = -1.8 + (i >> 1) * 0.45; mesh(sph(0.45 + R() * 0.25, 12, 8), i % 3 ? snowM : snowS, out, [s * (W2 + 0.35 + R() * 0.2), 0.15 + R() * 0.25, z], [0, 0, 0], [1, 0.7, 1.2]); }
    for (let i = 0; i < 26; i++) { const a = R() * Math.PI * 2, r = 8 + R() * 14; put(out, 'pine', [Math.cos(a) * r, -0.25, Math.sin(a) * r - 3], 0, '', 1.4 + R() * 1.2); }
    for (let i = 0; i < 10; i++) mesh(sph(1 + R() * 1.5, 12, 8), snowS, out, [(R() - 0.5) * 30, -0.6, -8 - R() * 12], [0, 0, 0], [2, 0.6, 1]);
    // neige qui tombe dehors (3D, jamais dans l'habitacle)
    const N = 700, P = new Float32Array(N * 3), base = [];
    for (let i = 0; i < N; i++) { let x, z; do { x = (R() - 0.5) * 16; z = -R() * 14 + 2; } while (Math.abs(x) < W2 + 0.25 && z > -d / 2 - 0.2); base.push([x, R() * 6, z, R() * 6.28]); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
    const flake = canvasTex(32, 32, (c) => { const gr = c.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 32, 32); });
    const pm = new THREE.PointsMaterial({ size: 0.07, map: flake, transparent: true, depthWrite: false, color: '#ffffff' }); pm.userData.outlineParameters = { visible: false };
    const pts = new THREE.Points(geo, pm); pts.frustumCulled = false; out.add(pts);
    const tick = (t) => { for (let i = 0; i < N; i++) { const b = base[i]; P[i * 3] = b[0] + Math.sin(t * 0.8 + b[3]) * 0.15; P[i * 3 + 1] = ((b[1] - t * 0.6) % 6 + 6) % 6 - 0.2; P[i * 3 + 2] = b[2]; } geo.attributes.position.needsUpdate = true; };
    tick(0);
    return { sky: [], room: { w, d, h }, interior: true, tick, slots: { left: [-0.4, 0.2], right: [0.4, 0.2], far_left: [-0.45, -0.9], far_right: [0.45, -0.9], center: [0, -0.9] }, seated: true, seatY: 0.4, wheel: [0.4, 0.88, 0.82], small: true, charScale: 0.82 };
  },
  elevator(g, v) {
    const r = room(g, { w: 3.6, d: 3.4, h: 3.0, wall: '#8c9bb3', floor: ['checker', '#2b2f3d', '#353a4b'], ceiling: '#5d6678', lamp: false });
    mesh(box(1.6, 0.04, 1.0, 0.02), glow('#fff6dc'), g, [0, 2.97, 0]);
    mesh(cyl(0.035, 0.035, 3.3), toon('#d8dde6'), g, [0, 0.95, -1.58], [0, 0, Math.PI / 2]);
    const panel = new THREE.Group(); panel.position.set(1.77, 1.35, 0.55); panel.rotation.y = -Math.PI / 2; g.add(panel);
    mesh(box(0.42, 0.9, 0.05, 0.02), toon('#c5ccd8'), panel);
    for (let rr = 0; rr < 4; rr++) for (let c = 0; c < 2; c++) mesh(cyl(0.05, 0.05, 0.03), toon('#e9edf3'), panel, [-0.09 + c * 0.18, 0.28 - rr * 0.15, 0.035], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.075, 0.075, 0.035), toon('#f2b51c'), panel, [0, -0.33, 0.035], [Math.PI / 2, 0, 0]);
    textPanel(g, tr('RÈGLEMENT', 'RULES'), 0.6, 0.8, { bg: '#f4efe2', fg: '#1d4fa0', pos: [-1.78, 1.6, -0.55], rot: [0, Math.PI / 2, 0], size: 0.35 });
    return { ...r, slots: slots(-0.4, 0.95) };
  },
  street(g, v) {
    const night = v % 3 === 2;
    mesh(new THREE.PlaneGeometry(40, 8), toon('#3a3d48'), g, [0, 0, 3], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(40, 4), toon('#b8b0a8'), g, [0, 0.02, -1], [-Math.PI / 2, 0, 0]);
    for (let i = -10; i < 10; i++) mesh(box(1.2, 0.01, 0.12), toon('#f4f4f4', { ov: false }), g, [i * 2.4, 0.01, 4]);
    const cols = ['#e8b07a', '#c8d8e8', '#e8c8c8', '#b8d8b0', '#d8c0e8'];
    for (let i = -6; i <= 6; i++) {
      const hgt = 4 + ((i * 7 + v) % 3) * 1.5;
      mesh(box(3.6, hgt, 3), toon(cols[(i + 20) % 5]), g, [i * 3.8, hgt / 2, -4.6]);
      for (let k = 0; k < 3; k++) for (let j = 0; j < Math.floor(hgt / 1.6); j++) mesh(box(0.6, 0.7, 0.05), night ? glow('#ffd86a') : basic('#9fd0ff'), g, [i * 3.8 - 1 + k, 1.4 + j * 1.5, -3.08]);
    }
    for (let i = -3; i <= 3; i++) { put(g, 'tree', [i * 5 + 1.5, 0, -2.4], 0, '', 0.8); mesh(cyl(0.05, 0.05, 3), toon('#3a3a44'), g, [i * 5 - 1, 1.5, -2.2]); mesh(sph(0.15), glow('#fff3c0'), g, [i * 5 - 1, 3, -2.2]); }
    const sky = [basic('#9fd0ff', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    return { sky, room: { w: 30, d: 14, h: 12 }, outdoor: true, slots: slots(-0.3, 1.2) };
  },
  park(g, v) {
    const ground = ['#6ab84a', '#f4f8ff', '#f0d890', '#4a8a3a'][v % 4];
    mesh(new THREE.PlaneGeometry(60, 60), toon(ground), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(1.6, 30), toon('#d8c8a0'), g, [0, 0.01, 0], [-Math.PI / 2, 0, Math.PI / 2]);
    for (let i = 0; i < 16; i++) { const x = ((i * 37) % 24) - 12, z = -3 - ((i * 13) % 9); put(g, v % 4 === 1 || v % 4 === 3 ? 'pine' : 'tree', [x, 0, z], 0, '', 1 + (i % 3) * 0.25); }
    mesh(box(1.6, 0.06, 0.45, 0.02), toon('#9a6a3a'), g, [-2.2, 0.45, -1.3]); mesh(box(1.6, 0.4, 0.06), toon('#9a6a3a'), g, [-2.2, 0.75, -1.5]);
    const sky = [basic('#9fd0ff', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    return { sky, room: { w: 30, d: 14, h: 12 }, outdoor: true, slots: slots(0.2, 1.2) };
  },
  bus(g, v) {
    const r = room(g, { w: 2.5, d: 9, h: 2.4, wall: '#d8d8e0', floor: ['tiles', '#5a5a6a', '#4a4a5a'], lamp: false, windows: [{ wall: 'left', x: -2, w: 1.4, h: 0.8, y: 1.5 }, { wall: 'left', x: 0, w: 1.4, h: 0.8, y: 1.5 }, { wall: 'left', x: 2, w: 1.4, h: 0.8, y: 1.5 }, { wall: 'right', x: -2, w: 1.4, h: 0.8, y: 1.5 }, { wall: 'right', x: 0, w: 1.4, h: 0.8, y: 1.5 }, { wall: 'right', x: 2, w: 1.4, h: 0.8, y: 1.5 }] });
    for (let i = 0; i < 5; i++) for (const s of [-1, 1]) { mesh(box(0.8, 0.15, 0.5, 0.05), toon('#3a5ad8'), g, [s * 0.8, 0.45, -3 + i * 1.4]); mesh(box(0.8, 0.6, 0.12, 0.05), toon('#3a5ad8'), g, [s * 0.8, 0.8, -3.25 + i * 1.4]); }
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) mesh(cyl(0.02, 0.02, 1.5), toon('#e8c23a'), g, [s * 0.42, 1.2, -2.3 + i * 1.4]);
    return { ...r, slots: { far_left: [-0.8, -0.2], left: [-0.8, 1.2], center: [0, 0.5], right: [0.8, 1.2], far_right: [0.8, -0.2] }, seated: { far_left: true, left: true, right: true, far_right: true }, seatY: 0.5, scroll: true };
  },
  office(g, v) {
    const r = room(g, { w: 7, d: 5, wall: '#e0e4ea', floor: ['tiles', '#9aa0aa', '#8a909a'], windows: [{ wall: 'back', x: -1.5, w: 1.6 }, { wall: 'back', x: 1.5, w: 1.6 }] });
    for (const x of [-1.6, 1.6]) { put(g, 'desk', [x, 0, -0.9]); put(g, 'laptop', [x, 0.77, -1.0]); put(g, 'chair', [x, 0, -0.35], Math.PI); }
    put(g, 'plant', [3.0, 0, -2.0]);
    return { ...r, slots: slots(0.4), surfaceY: 0.77 };
  },
  party(g, v) {
    const info = SETS.living_room(g, v);
    for (let i = 0; i < 10; i++) mesh(sph(0.15, 10, 8), toon(['#ff5a8c', '#5ab8ff', '#ffd84a', '#7aff8a'][i % 4]), g, [-2.8 + i * 0.6, 2.4 + Math.sin(i) * 0.15, -2.3]);
    put(g, 'cake', [0, 0.4, -0.6], 0, tr('BRAVO', 'WELL DONE'));
    return { ...info, party: true };
  },
  // ---- série « Le monstre » (01/12) : logement insalubre, magasin, balcon de nuit ----
  slum_bedroom(g, v) {
    const r = room(g, { w: 5.5, d: 4.6, h: 2.6, wall: '#b8ae8a', wall2: '#a89e7a', floor: ['planks', '#6a5038', '#54402c'], ceiling: '#a8a088', windows: [{ wall: 'left', x: -0.6, y: 1.55, w: 1.0, h: 0.9 }], lamp: false });
    grime(g, r.room, 3);
    put(g, 'mattress', [-1.3, 0, -1.1], 0.1);
    put(g, 'beer_cans', [-0.2, 0, -0.4]); put(g, 'beer_cans', [-2.1, 0, 0.3], 1.3); put(g, 'beer_bottle', [-0.5, 0, -1.8]); put(g, 'beer_bottle', [0.4, 0, 0.6], 0, '', 1); put(g, 'beer_can_crushed', [1.1, 0, 0.9]);
    put(g, 'mirror_cracked', [1.4, 1.0, -2.28]); put(g, 'trash_bag', [2.3, 0, -1.7]); put(g, 'trash_bag', [2.5, 0, -1.2], 1, '', 0.8);
    put(g, 'bare_bulb', [0, 2.1, -0.3]);
    put(g, 'door', [2.74, 0, 0.6], -Math.PI / 2);
    mesh(box(1.0, 0.7, 0.03), toon('#3a3024'), g, [-1.3, 0.35, -2.28]);   // vieille caisse en guise de table de nuit
    return { ...r, slots: slots(0.1, 1, { far_left: -0.6 }), surfaceY: 0.2, bed: [-1.3, 0.2, -1.1], bedZ: 1.4, mood: 'gloomy' };
  },
  slum_kitchen(g, v) {
    const r = room(g, { w: 5.5, d: 4.6, h: 2.6, wall: '#c8bc90', floor: ['checker', '#bab4a0', '#8a8474'], windows: [{ wall: 'back', x: -0.6, y: 1.7, w: 0.9, h: 0.7 }], lamp: false });
    grime(g, r.room, 5);
    mesh(box(3.4, 0.9, 0.62, 0.02), toon('#7a6a52'), g, [-0.6, 0.45, -1.98]); mesh(box(3.45, 0.05, 0.66), toon('#9a9488'), g, [-0.6, 0.92, -1.98]);
    for (const x of [-2.0, -1.3, 0.1]) mesh(box(0.6, 0.7, 0.02), toon('#6a5a44'), g, [x, 0.45, -1.66]);
    mesh(box(0.7, 0.12, 0.45), toon('#c8ccd4'), g, [-0.9, 0.9, -1.98]); for (let i = 0; i < 4; i++) mesh(cyl(0.11, 0.09, 0.02, 16), toon(i % 2 ? '#e8e8e0' : '#d8d0b8'), g, [-1.0 + i * 0.05, 0.98 + i * 0.022, -1.98]);   // évier plein de vaisselle
    put(g, 'fridge', [1.8, 0, -1.95]); put(g, 'red_letter', [1.8, 1.35, -1.6]); g.children[g.children.length - 1].rotation.x = Math.PI / 2;
    put(g, 'beer_cans', [0.6, 0.95, -2.0], 0, '', 0.6);
    mesh(box(0.6, 0.04, 0.5), toon('#2a2a30'), g, [-0.1, 0.96, -1.98]); for (const [x, z] of [[-0.24, -2.08], [0.04, -2.08], [-0.24, -1.88], [0.04, -1.88]]) mesh(new THREE.TorusGeometry(0.07, 0.012, 6, 16), toon('#5a5a60', { ov: false }), g, [x, 0.985, z], [Math.PI / 2, 0, 0]);   // gazinière
    mesh(box(1.2, 0.05, 0.8, 0.02), toon('#8a6a48'), g, [-0.4, 0.75, 0.5]); for (const [x, z] of [[-0.95, 0.15], [0.15, 0.15], [-0.95, 0.85], [0.15, 0.85]]) mesh(box(0.05, 0.74, 0.05), toon('#6a4a30'), g, [x, 0.37, z]);
    if (v === 5) {   // cuisine nettoyée (partie 2) : plus de bières ni de sacs, dessin de la petite sur le frigo
      const d = put(g, 'kid_drawing', [1.8, 1.0, -1.585]); d.rotation.x = Math.PI / 2;
      for (let i = 0; i < 6; i++) mesh(sph(0.03, 6, 4), glow('#ffffff', { transparent: true, opacity: 0.7 }), g, [-1.5 + i * 0.6, 0.02, 0.8 - (i % 2) * 0.9]);
    } else { put(g, 'towel_bread', [-0.6, 0.78, 0.5]); put(g, 'beer_bottle', [-0.1, 0.78, 0.35]); put(g, 'trash_bag', [2.4, 0, -0.6]); }
    put(g, 'bare_bulb', [0, 2.1, 0]);
    return { ...r, slots: slots(-0.3, 0.9, { left: -0.4, right: -0.4 }), surfaceY: 0.78, mood: 'gloomy' };
  },
  slum_living(g, v) {
    const r = room(g, { w: 6, d: 4.8, h: 2.6, wall: '#b4aa88', floor: ['planks', '#6a5038', '#54402c'], windows: [], lamp: false });
    grime(g, r.room, 7);
    // baie vitrée vers le balcon (fond), ville de nuit derrière
    const night = glow('#1a2442'); mesh(new THREE.PlaneGeometry(1.8, 2.0), night, g, [1.3, 1.0, -2.39]); for (let i = 0; i < 14; i++) mesh(box(0.08, 0.1, 0.01), glow('#ffd86a'), g, [0.5 + (i * 0.37) % 1.6, 0.6 + ((i * 0.53) % 1.2), -2.38]);
    for (const [x, w2] of [[1.3, 0.05], [0.4, 0.06], [2.2, 0.06]]) mesh(box(w2, 2.05, 0.06), toon('#d8d8d0'), g, [x, 1.0, -2.36]);
    mesh(box(1.86, 0.06, 0.06), toon('#d8d8d0'), g, [1.3, 2.02, -2.36]); mesh(box(1.6, 0.05, 0.03), toon('#9a9aa0'), g, [1.3, 0.55, -2.34]);
    // vieux canapé troué
    mesh(box(1.8, 0.4, 0.8, 0.08), toon('#6a5a4a'), g, [-1.6, 0.25, -1.7]); mesh(box(1.8, 0.5, 0.2, 0.08), toon('#6a5a4a'), g, [-1.6, 0.65, -2.02]);
    for (const [x, y, z] of [[-1.9, 0.46, -1.5], [-1.2, 0.71, -1.91]]) mesh(new THREE.CircleGeometry(0.07, 10), basic('#e8dcc0'), g, [x, y, z], y < 0.5 ? [-Math.PI / 2, 0, 0] : [0, 0, 0]);
    // table du salon avec 3 assiettes
    mesh(box(1.4, 0.05, 0.8, 0.02), toon('#8a6a48'), g, [0, 0.72, 0.2]); for (const [x, z] of [[-0.62, -0.15], [0.62, -0.15], [-0.62, 0.55], [0.62, 0.55]]) mesh(box(0.05, 0.71, 0.05), toon('#6a4a30'), g, [x, 0.36, z]);
    if (v === 5) {   // salon nettoyé (partie 2) : sol qui brille, seau + serpillière, sacs fermés près de la porte
      put(g, 'mop_bucket', [-2.4, 0, 0.5], 0.4); put(g, 'trash_bag', [2.6, 0, 1.6]); put(g, 'trash_bag', [2.3, 0, 1.9], 1, '', 0.85); put(g, 'trash_bag', [2.7, 0, 2.0], 2, '', 0.9);
      const sh = basic('#ffffff', { transparent: true, opacity: 0.18, depthWrite: false }); for (let i = 0; i < 5; i++) mesh(new THREE.PlaneGeometry(0.9, 0.12), sh, g, [-1.8 + i * 0.9, 0.004, 1.2 - (i % 2) * 0.7], [-Math.PI / 2, 0, 0.5]);   // reflets du sol propre
    } else { put(g, 'beer_cans', [-1.4, 0, 0.6], 0.5, '', 0.8); put(g, 'trash_bag', [-2.6, 0, -0.4]); }
    put(g, 'bare_bulb', [0, 2.1, 0.2]);
    return { ...r, slots: slots(0.9, 0.9), surfaceY: 0.75, table: [0, 0.75, 0.2], mood: 'gloomy' };
  },
  balcony(g, v) {
    mesh(new THREE.PlaneGeometry(4, 1.6), toon('#8a8a90'), g, [0, 0, 0.2], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(14, 24), toon('#8a8270'), g, [0, -9, -0.6]);   // façade (descend jusqu'en bas)
    mesh(box(4, 0.15, 1.7), toon('#7a7a80'), g, [0, -0.075, 0.2]);   // dalle du balcon
    mesh(new THREE.PlaneGeometry(1.6, 2.0), glow('#ffe2a0'), g, [0.2, 1.0, -0.59]);   // porte-fenêtre éclairée
    for (const x of [-0.6, 0.2, 1.0]) mesh(box(0.06, 2.05, 0.06), toon('#d8d8d0'), g, [x, 1.0, -0.56]);
    for (let i = -10; i <= 10; i++) mesh(box(0.025, 1.0, 0.025), toon('#2a2a30'), g, [i * 0.18, 0.5, 0.98]);
    mesh(box(3.8, 0.05, 0.06), toon('#2a2a30'), g, [0, 1.0, 0.98]);
    // ville de nuit en contrebas
    for (let i = -8; i <= 8; i++) { const h = 3 + ((i * 7 + 30) % 5); const b = new THREE.Group(); b.position.set(i * 2.4, -6 + h / 2, 9 + (i % 3) * 3); g.add(b);
      mesh(box(2.0, h, 2.0), toon('#2a3048'), b); for (let k = 0; k < 6; k++) if ((i * 3 + k) % 3) mesh(box(0.3, 0.35, 0.02), glow('#ffd86a'), b, [-0.6 + (k % 3) * 0.6, -h / 2 + 1 + Math.floor(k / 3) * 1.2, -1.01]); }
    const sky = [basic('#1a2240', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    for (let i = 0; i < 30; i++) mesh(sph(0.05, 4, 3), glow('#ffffff'), g, [Math.sin(i * 7) * 25, 8 + (i * 3) % 10, 20 + Math.cos(i * 5) * 8]);
    return { sky, room: { w: 3.8, d: 1.6, h: 3 }, outdoor: true, slots: slots(0.45, 0.6), mood: 'night' };
  },
  grocery(g, v) {
    const r = room(g, { w: 7, d: 6, h: 3, wall: '#f4f0e6', floor: ['tiles', '#e8e4dc', '#c8c4bc'], windows: [{ wall: 'left', x: 0.8, y: 1.4, w: 2.0, h: 1.6 }] });
    put(g, 'shop_shelf', [-1.9, 0, -2.6]); put(g, 'shop_shelf', [-0.4, 0, -2.6]); put(g, 'beer_fridge', [1.6, 0, -2.6]); put(g, 'beer_fridge', [2.85, 0, -2.6]);
    put(g, 'bread_basket', [-2.8, 0.75, -0.9]); mesh(box(0.9, 0.75, 0.7, 0.02), toon('#a8783a'), g, [-2.8, 0.375, -0.9]);
    put(g, 'tomato_crate', [-2.8, 0.85, 0.2]); mesh(box(0.9, 0.85, 0.7, 0.02), toon('#a8783a'), g, [-2.8, 0.425, 0.2]);
    put(g, 'egg_carton', [-2.6, 0.86, 0.05], 0.3); put(g, 'cash_register', [2.2, 0, 1.2], -Math.PI / 2);
    for (let i = 0; i < 4; i++) mesh(box(1.0, 0.04, 0.3), glow('#ffffff'), g, [-2 + i * 1.4, 2.96, 0]);
    if (v === 7) {   // boulangerie (partie 3) : vitrine de brioches dorées sur le comptoir
      mesh(box(2.2, 0.9, 0.7, 0.03), toon('#c8945a'), g, [0, 0.45, 0.4]); mesh(box(2.2, 0.35, 0.7), basic('#e8f4ff', { transparent: true, opacity: 0.35 }), g, [0, 1.08, 0.4]);
      for (let i = 0; i < 6; i++) put(g, 'brioche', [-0.85 + i * 0.34, 0.91, 0.4], i);
      mesh(box(2.4, 0.04, 0.04), glow('#ffd89a'), g, [0, 1.3, 0.4]);
    }
    textPanel(g, v === 7 ? tr('BOULANGERIE', 'BAKERY') : tr('ÉPICERIE', 'GROCERY'), 1.6, 0.4, { bg: v === 7 ? '#a8642a' : '#d8302a', fg: '#fff', pos: [0, 2.55, -2.97] });
    return { ...r, slots: slots(0.4, 1) };
  },
  bathroom(g, v) {
    const r = room(g, { w: 4, d: 4, wall: '#d8f0f4', floor: ['tiles', '#f4f4f4', '#c8d8e0'] });
    mesh(box(1.0, 0.85, 0.5, 0.04), toon('#f4f4f4'), g, [0.6, 0.43, -1.75]); mesh(box(0.8, 0.9, 0.02), basic('#bfe6ff'), g, [0.6, 1.55, -1.98]);
    mesh(box(1.6, 0.6, 0.8, 0.1), toon('#f4f4f4'), g, [-1.1, 0.3, -1.5]);
    return { ...r, slots: slots(0.2, 0.8) };
  },
  // ---- « Le monstre » partie 2 (01/12) : salle de bain insalubre (douche à l'eau noire), entrée avec la porte d'entrée ----
  slum_bathroom(g, v) {   // v = 5 : la douche coule (filets d'eau noire sur le perso au centre)
    const r = room(g, { w: 3.6, d: 3.2, h: 2.5, wall: '#c8c4a8', floor: ['tiles', '#b8b4a4', '#8a8678'], ceiling: '#a8a490', lamp: false });
    const tiles = patternTex('tiles', '#d8dcc8', '#a8ac98', [5, 3]);
    mesh(new THREE.PlaneGeometry(3.6, 1.6), toon('#ffffff', { map: tiles, cache: false }), g, [0, 0.8, -1.585]);
    mesh(new THREE.PlaneGeometry(3.2, 1.6), toon('#ffffff', { map: tiles, cache: false }), g, [-1.785, 0.8, 0], [0, Math.PI / 2, 0]);
    grime(g, r.room, 11);
    // bac de douche + barre + rideau déchiré à pois, pommeau au-dessus du centre (z = -1.05)
    const SZ = -1.05;
    mesh(box(1.0, 0.08, 0.9, 0.02), toon('#e8e4da'), g, [0, 0.04, SZ]); mesh(new THREE.CircleGeometry(0.42, 24), basic('#3a322a', { transparent: true, opacity: 0.65 }), g, [0, 0.085, SZ], [-Math.PI / 2, 0, 0]);
    mesh(cyl(0.018, 0.018, 2.0, 8), toon('#c8ccd4'), g, [0.0, 1.0, -1.56]); mesh(cyl(0.018, 0.018, 0.5, 8), toon('#c8ccd4'), g, [0, 2.0, -1.33], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.08, 0.04, 0.06, 16), toon('#c8ccd4'), g, [0, 1.96, SZ]); mesh(cyl(0.07, 0.07, 0.005, 16), toon('#5a5a60', { ov: false }), g, [0, 1.93, SZ]);
    mesh(cyl(0.012, 0.012, 1.0, 8), toon('#c8ccd4'), g, [0.55, 2.15, SZ], [Math.PI / 2, 0, 0]);
    const dots = canvasTex(64, 64, (c) => { c.fillStyle = '#e8eef4'; c.fillRect(0, 0, 64, 64); c.fillStyle = '#5a9ad8'; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc((i * 23) % 64, (i * 37) % 64, 5, 0, 7); c.fill(); } c.fillStyle = 'rgba(110,90,50,0.35)'; c.fillRect(0, 48, 64, 16); }, [3, 3]);
    for (let i = 0; i < 5; i++) mesh(new THREE.PlaneGeometry(0.2, 1.5 - (i === 3 ? 0.5 : 0)), toon('#ffffff', { map: dots, cache: false, side: THREE.DoubleSide }), g, [0.55, 1.4 + (i === 3 ? 0.25 : 0), SZ - 0.4 + i * 0.19], [0, Math.PI / 2 + (i % 2 ? 0.25 : -0.25), 0]);
    if (v === 5) {   // filets d'eau noire + vapeur
      const wm = basic('#2a241e', { transparent: true, opacity: 0.55, depthWrite: false });
      for (let i = 0; i < 12; i++) { const a = i * 2.39, rr = 0.05 + (i % 4) * 0.06; mesh(cyl(0.006, 0.006, 1.85, 5), wm, g, [Math.cos(a) * rr, 1.0, SZ + Math.sin(a) * rr * 0.8]); }
      for (let i = 0; i < 10; i++) mesh(sph(0.04 + (i % 3) * 0.02, 8, 6), basic('#ffffff', { transparent: true, opacity: 0.18, depthWrite: false }), g, [Math.sin(i * 3) * 0.6, 1.4 + (i % 4) * 0.25, SZ + 0.3 + Math.cos(i * 2) * 0.3]);
    }
    // lavabo + miroir fêlé + rasoir, WC au fond à droite, ampoule nue
    mesh(box(0.6, 0.12, 0.42, 0.04), toon('#f0eee6'), g, [-1.3, 0.82, -1.35]); mesh(cyl(0.07, 0.09, 0.76, 12), toon('#f0eee6'), g, [-1.3, 0.38, -1.4]);
    mesh(cyl(0.012, 0.012, 0.14, 8), toon('#c8ccd4'), g, [-1.3, 0.95, -1.52]); put(g, 'mirror_cracked', [-1.3, 1.15, -1.57]); put(g, 'razor_foam', [-1.15, 0.88, -1.3], 0, '', 0.9);
    mesh(box(0.42, 0.42, 0.55, 0.12), toon('#f0eee6'), g, [1.3, 0.21, -1.25]); mesh(box(0.42, 0.42, 0.14, 0.04), toon('#f0eee6'), g, [1.3, 0.62, -1.5]); mesh(cyl(0.2, 0.2, 0.03, 18), toon('#e0dccc'), g, [1.3, 0.44, -1.15]);
    put(g, 'bare_bulb', [0.6, 2.0, 0.6]);
    return { ...r, slots: { far_left: [-1.2, 0.2], left: [-0.6, 0.2], center: [0, -1.05], right: [0.6, 0.3], far_right: [1.2, 0.3] }, surfaceY: 0.88, mood: 'gloomy' };
  },
  slum_entry(g, v) {   // entrée : porte d'entrée blindée (judas, chaîne, verrou), patères, chaussures, compteur, sac de voyage
    const r = room(g, { w: 3.6, d: 3.4, h: 2.6, wall: '#b8ae8a', floor: ['planks', '#6a5038', '#54402c'], ceiling: '#a8a088', lamp: false });
    grime(g, r.room, 13);
    const dg = new THREE.Group(); dg.position.set(0, 0, -1.68); g.add(dg);
    mesh(box(1.12, 2.18, 0.08, 0.01), toon('#5a3a26'), dg, [0, 1.09, 0]); for (const y of [0.55, 1.5]) mesh(box(0.8, 0.7, 0.02), toon('#4e3220'), dg, [0, y, 0.045]);
    for (const [x, y, w, h] of [[-0.62, 1.12, 0.1, 2.3], [0.62, 1.12, 0.1, 2.3], [0, 2.26, 1.34, 0.1]]) mesh(box(w, h, 0.1), toon('#e8e0cc'), dg, [x, y, 0.02]);
    mesh(cyl(0.022, 0.022, 0.02, 14), toon('#c8a83a'), dg, [0, 1.55, 0.05], [Math.PI / 2, 0, 0]); mesh(cyl(0.01, 0.01, 0.022, 10), basic('#0a0a10'), dg, [0, 1.55, 0.052], [Math.PI / 2, 0, 0]);   // judas
    mesh(box(0.06, 0.18, 0.04), toon('#c8a83a'), dg, [0.42, 1.0, 0.06]); mesh(sph(0.035, 10, 8), toon('#c8a83a'), dg, [0.42, 1.0, 0.1]);   // poignée
    mesh(box(0.1, 0.08, 0.05), toon('#9aa0aa'), dg, [0.42, 1.25, 0.06]); mesh(box(0.06, 0.04, 0.05), toon('#9aa0aa'), dg, [0.6, 1.35, 0.06]);   // verrou
    for (let i = 0; i < 7; i++) mesh(new THREE.TorusGeometry(0.018, 0.005, 6, 10), toon('#c8ccd4'), dg, [0.47 + i * 0.022, 1.36 - Math.sin(i / 6 * Math.PI) * 0.06, 0.08], [0, Math.PI / 2 * (i % 2), 0]);   // chaîne
    mesh(box(0.8, 0.02, 0.5), toon('#6a2a2a'), g, [0, 0.01, -1.3]); textPanel(g, tr('BIENVENUE', 'WELCOME'), 0.6, 0.16, { bg: '#6a2a2a', fg: '#c8a080', pos: [0, 0.022, -1.3], rot: [-Math.PI / 2, 0, 0] });
    // patères + vieux blouson, chaussures, compteur électrique, sac de voyage
    mesh(box(0.9, 0.06, 0.04), toon('#6a4a30'), g, [-1.79, 1.7, -0.6], [0, Math.PI / 2, 0]); for (let i = 0; i < 3; i++) mesh(cyl(0.012, 0.012, 0.08, 8), toon('#c8a83a'), g, [-1.74, 1.68, -0.9 + i * 0.3], [0, 0, Math.PI / 2]);
    mesh(box(0.12, 0.6, 0.45, 0.04), toon('#2a3a5a'), g, [-1.72, 1.35, -0.6]); mesh(box(0.12, 0.6, 0.35, 0.04), toon('#7a2a3a'), g, [-1.72, 1.4, -0.0]);
    for (let i = 0; i < 4; i++) mesh(box(0.11, 0.08, 0.26, 0.03), toon(['#3a2a1f', '#e8e4dc', '#c8302a', '#3a2a1f'][i]), g, [-1.6 + (i % 2) * 0.14, 0.04, 0.4 + Math.floor(i / 2) * 0.3], [0, 0.3 * (i % 3), 0]);
    mesh(box(0.4, 0.5, 0.14, 0.02), toon('#d8d4c4'), g, [1.4, 1.9, -1.64]); mesh(box(0.2, 0.08, 0.02), glow('#8acf8a'), g, [1.4, 1.98, -1.56]);
    if (v !== 6) put(g, 'duffel_bag', [0.95, 0, -1.2], -0.3);
    put(g, 'bare_bulb', [0, 2.15, -0.2]);
    return { ...r, slots: { far_left: [-1.1, 0.2], left: [-0.55, 0.1], center: [0, -0.3], right: [0.55, 0.1], far_right: [1.1, 0.2] }, mood: 'gloomy' };
  },
  // ---- série « TA crush » (01/12) : terrain de foot du lycée, porche de maison le soir, pont de nuit ----
  pitch(g, v) {   // terrain de foot du lycée : pelouse rayée, lignes, but, tribune avec élèves, grillage, bâtiment
    for (let i = 0; i < 12; i++) mesh(new THREE.PlaneGeometry(40, 2), toon(i % 2 ? '#5aa83e' : '#4e9a36'), g, [0, 0, 6 - i * 2], [-Math.PI / 2, 0, 0]);
    const ln = toon('#ffffff', { ov: false });
    mesh(box(30, 0.01, 0.1), ln, g, [0, 0.01, -5.5]); mesh(box(0.1, 0.01, 8), ln, g, [-8, 0.01, -1.5]);
    mesh(new THREE.RingGeometry(2.0, 2.1, 40), ln, g, [-8, 0.012, -1.5], [-Math.PI / 2, 0, 0]);
    for (const x of [-4, 4]) mesh(box(0.1, 0.01, 3.2), ln, g, [x, 0.01, -3.9]); mesh(box(8.1, 0.01, 0.1), ln, g, [0, 0.01, -2.3]);
    put(g, 'goal', [0, 0, -5.4], 0, '', 1.25);
    // tribune à gradins + élèves (capsules colorées)
    const cols = ['#e86a4a', '#4a8ad8', '#f2c12e', '#3aa85a', '#f07aa8', '#7b4bb3', '#1f5bff', '#e8e8ee'];
    for (let k = 0; k < 4; k++) { mesh(box(14, 0.4, 0.8), toon('#a8b0bc'), g, [0, 0.2 + k * 0.4, -8.2 - k * 0.8]); mesh(box(14, 0.06, 0.82), toon('#d8433a'), g, [0, 0.43 + k * 0.4, -8.2 - k * 0.8]);
      for (let i = 0; i < 16; i++) if ((i * 7 + k * 3) % 5) { const x = -6.5 + i * 0.85 + (k % 2) * 0.3, y = 0.46 + k * 0.4; mesh(cap(0.16, 0.3, 4, 10), toon(cols[(i + k * 3) % 8]), g, [x, y + 0.3, -8.2 - k * 0.8]); mesh(sph(0.15, 12, 10), toon('#f2c8a4'), g, [x, y + 0.72, -8.2 - k * 0.8]); } }
    // grillage + poteaux
    for (let i = -10; i <= 10; i++) mesh(cyl(0.04, 0.04, 2.4), toon('#5a6070'), g, [i * 2, 1.2, -6.6]);
    const net = canvasTex(64, 64, (c) => { c.strokeStyle = 'rgba(60,70,80,0.7)'; c.lineWidth = 2; for (let i = -64; i < 128; i += 12) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 64, 64); c.moveTo(i + 64, 0); c.lineTo(i, 64); c.stroke(); } }, [20, 1.5]);
    mesh(new THREE.PlaneGeometry(40, 2.4), basic('#ffffff', { map: net, transparent: true, depthWrite: false }), g, [0, 1.2, -6.62]);
    // bâtiment du lycée au fond
    mesh(box(24, 6, 3), toon('#e8d8b8'), g, [0, 3, -16]); for (let r2 = 0; r2 < 2; r2++) for (let i = -9; i <= 9; i++) mesh(box(0.9, 1.0, 0.05), basic('#9fd0ff'), g, [i * 1.3, 2 + r2 * 2.2, -14.47]);
    textPanel(g, tr('LYCÉE', 'HIGH SCHOOL'), 3.2, 0.7, { bg: '#1d4fa0', fg: '#fff', pos: [0, 5.3, -14.45] });
    for (let i = 0; i < 6; i++) put(g, 'tree', [-14 + i * 5.6, 0, -12.5], 0, '', 1.3);
    const sky = [basic('#9fd0ff', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    return { sky, room: { w: 20, d: 12, h: 10 }, outdoor: true, slots: slots(0.2, 1.2) };
  },
  front_door(g, v) {   // porche d'une maison le soir : façade en bardage, porte ouverte (lumière chaude), applique, marches, plantes
    mesh(new THREE.PlaneGeometry(30, 20), toon('#7a8a6a'), g, [0, 0, 4], [-Math.PI / 2, 0, 0]);   // pelouse
    mesh(box(1.8, 0.02, 4), toon('#b8aa98'), g, [0.9, 0.01, 1.6]);   // allée
    const siding = canvasTex(64, 64, (c) => { c.fillStyle = '#e8dcc4'; c.fillRect(0, 0, 64, 64); c.fillStyle = '#c8b8a0'; for (let y = 0; y < 64; y += 16) c.fillRect(0, y + 13, 64, 3); }, [8, 4]);
    mesh(new THREE.PlaneGeometry(14, 6), toon('#ffffff', { map: siding, cache: false }), g, [0, 3, -1.2]);
    mesh(new THREE.ConeGeometry(8.5, 2.6, 4, 1), toon('#8a3a2a'), g, [0, 7.2, -3.5], [0, Math.PI / 4, 0], [1, 1, 0.5]);   // toit
    mesh(box(3, 0.36, 1.2), toon('#b8b0a4'), g, [0.9, 0.18, -0.6]); mesh(box(3, 0.18, 0.4), toon('#b8b0a4'), g, [0.9, 0.09, 0.2]);   // marches
    // encadrement + porte ouverte + intérieur chaud
    mesh(new THREE.PlaneGeometry(1.1, 2.2), glow('#ffd89a'), g, [0.9, 1.46, -1.19]);
    for (const [x, y, w, h] of [[0.32, 1.46, 0.12, 2.3], [1.48, 1.46, 0.12, 2.3], [0.9, 2.62, 1.3, 0.14]]) mesh(box(w, h, 0.12), toon('#f4f0e8'), g, [x, y, -1.14]);
    const door = new THREE.Group(); door.position.set(1.44, 0.36, -1.15); door.rotation.y = -1.25; g.add(door);
    mesh(box(1.06, 2.16, 0.06, 0.01), toon('#2a4a7a'), door, [-0.53, 1.08, 0]); for (const y of [0.55, 1.45]) mesh(box(0.7, 0.6, 0.02), toon('#24406a'), door, [-0.53, y, 0.035]);
    mesh(sph(0.04, 10, 8), toon('#e8c23a'), door, [-0.95, 1.05, 0.06]);
    mesh(new THREE.PlaneGeometry(1.4, 2.2), basic('#ffd89a', { transparent: true, opacity: 0.25, depthWrite: false }), g, [0.9, 0.38, 0.4], [-Math.PI / 2, 0, 0]);   // flaque de lumière
    // fenêtre éclairée, applique, numéro, paillasson, plantes
    mesh(new THREE.PlaneGeometry(1.6, 1.2), glow('#ffe2a0'), g, [-2.4, 1.9, -1.19]); for (const [x, y, w, h] of [[-2.4, 2.5, 1.7, 0.08], [-2.4, 1.3, 1.8, 0.1], [-2.4, 1.9, 0.05, 1.2], [-3.2, 1.9, 0.06, 1.2], [-1.6, 1.9, 0.06, 1.2]]) mesh(box(w, h, 0.06), toon('#f4f0e8'), g, [x, y, -1.16]);
    for (const x of [-3.3, -1.5]) mesh(box(0.35, 1.3, 0.04), toon('#5a7a5a'), g, [x - (x < -2 ? 0.25 : -0.25), 1.9, -1.15]);   // volets
    mesh(box(0.14, 0.22, 0.12, 0.02), toon('#2a2a30'), g, [1.75, 2.3, -1.12]); mesh(sph(0.07, 10, 8), glow('#fff0b0'), g, [1.75, 2.28, -1.05]);
    textPanel(g, '12', 0.3, 0.22, { bg: '#2a2a30', fg: '#fff', pos: [2.05, 2.0, -1.17], size: 0.7 });
    mesh(box(0.9, 0.02, 0.5), toon('#8a5a3a'), g, [0.9, 0.37, -0.35]);
    for (const x of [-0.5, 2.3]) { mesh(cyl(0.2, 0.15, 0.35, 16), toon('#c86a3a'), g, [x, 0.18, -0.5]); mesh(sph(0.32, 12, 10), toon('#3a8a3a'), g, [x, 0.6, -0.5]); }
    for (let i = 0; i < 6; i++) put(g, 'tree', [-12 + i * 5, 0, -6], 0, '', 1.2);
    const sky = [basic('#3a4a7a', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    for (let i = 0; i < 25; i++) mesh(sph(0.05, 4, 3), glow('#ffffff'), g, [Math.sin(i * 7) * 25, 10 + (i * 3) % 10, -20 + Math.cos(i * 5) * 6]);
    return { sky, room: { w: 8, d: 6, h: 6 }, outdoor: true, slots: { far_left: [-1.0, 0.9], left: [-0.2, 0.9], center: [0.9, 0.9], right: [0.9, -0.3], far_right: [2.0, 0.9] }, mood: 'night' };
  },
  bridge(g, v) {   // pont de nuit : tablier, trottoir, garde-corps à balustres, lampadaires, fleuve qui scintille, ville au loin, lune
    mesh(new THREE.PlaneGeometry(30, 3), toon('#4a4e5a'), g, [0, 0, 1.6], [-Math.PI / 2, 0, 0]);   // chaussée
    mesh(box(30, 0.14, 1.6), toon('#9a948a'), g, [0, 0.07, -0.3]);   // trottoir
    for (let i = -14; i < 14; i++) mesh(box(1.2, 0.01, 0.1), toon('#e8e4c8', { ov: false }), g, [i * 2.2, 0.01, 1.7]);
    // garde-corps : main courante + balustres en pierre
    mesh(box(30, 0.12, 0.26, 0.02), toon('#b8b0a0'), g, [0, 1.06, -1.05]); mesh(box(30, 0.16, 0.3), toon('#a8a090'), g, [0, 0.22, -1.05]);
    for (let i = -40; i <= 40; i++) { mesh(cyl(0.05, 0.07, 0.8, 10), toon('#c8c0b0'), g, [i * 0.34, 0.66, -1.05]); }
    for (let i = -4; i <= 4; i++) mesh(box(0.34, 1.25, 0.36, 0.02), toon('#a8a090'), g, [i * 3.4, 0.62, -1.05]);   // piliers
    // lampadaires
    for (let i = -3; i <= 3; i++) { const x = i * 3.4 + 1.7; mesh(cyl(0.05, 0.07, 3.2, 10), toon('#2a2e3a'), g, [x, 1.6, -1.0]); mesh(box(0.5, 0.05, 0.05), toon('#2a2e3a'), g, [x, 3.15, -0.85]);
      mesh(cyl(0.12, 0.18, 0.22, 12), toon('#2a2e3a'), g, [x, 3.08, -0.65]); mesh(sph(0.12, 12, 8), glow('#fff2c0'), g, [x, 2.98, -0.65]);
      mesh(new THREE.CircleGeometry(1.0, 24), basic('#fff2c0', { transparent: true, opacity: 0.18, depthWrite: false }), g, [x, 0.16, -0.5], [-Math.PI / 2, 0, 0]); }
    // fleuve en contrebas + reflets
    mesh(new THREE.PlaneGeometry(80, 60), toon('#14204a'), g, [0, -5, -31], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 60; i++) mesh(box(0.4 + (i % 4) * 0.3, 0.01, 0.04), glow(i % 3 ? '#ffd86a' : '#fff2c0', { transparent: true, opacity: 0.55 }), g, [((i * 37) % 50) - 25, -4.98, -6 - ((i * 13) % 30)]);
    // ville sur l'autre rive
    for (let i = -12; i <= 12; i++) { const h = 4 + ((i * 7 + 40) % 6) * 1.4; const b = new THREE.Group(); b.position.set(i * 3.2, -5 + h / 2, -34 - (i % 3) * 2); g.add(b);
      mesh(box(2.8, h, 2.4), toon(['#26304e', '#2e2a48', '#223a4a'][(i + 12) % 3]), b);
      for (let k = 0; k < 12; k++) if ((i * 5 + k) % 3) mesh(box(0.35, 0.45, 0.02), glow('#ffd86a'), b, [-0.9 + (k % 4) * 0.6, -h / 2 + 1.2 + Math.floor(k / 4) * 1.4, 1.21]); }
    const sky = [basic('#121a38', { side: THREE.BackSide })]; mesh(sph(45, 16, 10), sky[0], g);
    mesh(sph(1.6, 20, 14), glow('#f4f0d8'), g, [9, 12, -38]); mesh(sph(2.6, 20, 14), basic('#f4f0d8', { transparent: true, opacity: 0.15, depthWrite: false }), g, [9, 12, -38.5]);
    for (let i = 0; i < 40; i++) mesh(sph(0.06, 4, 3), glow('#ffffff'), g, [Math.sin(i * 7) * 30, 8 + (i * 3) % 14, -36 + Math.cos(i * 5) * 4]);
    return { sky, room: { w: 10, d: 5, h: 6 }, outdoor: true, slots: slots(-0.3, 0.9), mood: 'night' };
  },
  // ---- « Le monstre » partie 3 (02/12) : chantier à l'aube (journaliers), devanture du bar « Chez Momo » la nuit ----
  construction_site(g, v) {   // chantier : dalle béton, échafaudage, immeuble en construction, grue, palettes de ciment, bétonnière, benne, palissade
    mesh(new THREE.PlaneGeometry(40, 30), toon('#8a8478'), g, [0, 0, 2], [-Math.PI / 2, 0, 0]);   // terre battue
    const slab = canvasTex(64, 64, (c) => { c.fillStyle = '#b8b4ac'; c.fillRect(0, 0, 64, 64); c.fillStyle = 'rgba(90,86,80,0.25)'; for (let i = 0; i < 25; i++) { c.beginPath(); c.arc(Math.random() * 64, Math.random() * 64, 1 + Math.random() * 4, 0, 7); c.fill(); } }, [6, 4]);
    mesh(new THREE.PlaneGeometry(12, 7), toon('#ffffff', { map: slab, cache: false }), g, [0, 0.01, -0.5], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 6; i++) mesh(new THREE.CircleGeometry(0.3 + (i % 3) * 0.2, 12), basic('#5a5448', { transparent: true, opacity: 0.4, depthWrite: false }), g, [-4 + i * 1.6, 0.015, 1.5 - (i % 2) * 2], [-Math.PI / 2, 0, 0]);   // flaques
    // immeuble en construction : poteaux + dalles + parpaings, fers à béton qui dépassent
    const B = new THREE.Group(); B.position.set(0, 0, -5); g.add(B);
    for (let f = 0; f < 4; f++) { mesh(box(9, 0.25, 4), toon('#a8a49c'), B, [0, f * 2.6 + 2.5, 0]); for (let i = -2; i <= 2; i++) mesh(box(0.3, 2.5, 0.3), toon('#b8b4ac'), B, [i * 2.1, f * 2.6 + 1.25, 1.8]);
      if (f < 2) mesh(box(9, 1.2, 0.2), toon('#9a948a'), B, [0, f * 2.6 + 0.6, -1.9]);
      for (let i = 0; i < 8; i++) mesh(cyl(0.015, 0.015, 0.9, 5), toon('#8a4a2a'), B, [-4 + i * 1.15, 10.8 + (i % 2) * 0.1, 1.8]); }
    // échafaudage devant l'immeuble (tubes + planches + filet vert)
    const sc = toon('#c8ccd4');
    for (let i = -3; i <= 3; i++) mesh(cyl(0.035, 0.035, 8, 8), sc, g, [i * 1.4, 4, -2.6]);
    for (let f = 1; f <= 3; f++) { mesh(cyl(0.035, 0.035, 8.6, 8), sc, g, [0, f * 2.4, -2.6], [0, 0, Math.PI / 2]); mesh(box(8.6, 0.05, 0.5), toon('#b8844a'), g, [0, f * 2.4 + 0.04, -2.85]); }
    mesh(new THREE.PlaneGeometry(8.6, 7.6), basic('#3a8a4a', { transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false }), g, [0, 4, -2.5]);
    // grue au loin
    const cr = toon('#f2c12e'); mesh(box(0.5, 16, 0.5), cr, g, [7, 8, -9]); mesh(box(14, 0.5, 0.5), cr, g, [3, 16, -9]); mesh(box(1.4, 1.0, 1.0), toon('#e8e4dc'), g, [7, 15.2, -8.6]); mesh(cyl(0.02, 0.02, 7, 4), toon('#2a2a30'), g, [-1, 12.5, -9]); mesh(box(0.6, 0.4, 0.6), toon('#5a5a60'), g, [-1, 9, -9]);
    // palettes de sacs de ciment, bétonnière orange, benne, brouette, panneau CHANTIER
    put(g, 'cement_pile', [-2.6, 0.1, -1.2], 0.2); put(g, 'cement_pile', [2.2, 0.1, -1.6], -0.3);
    const mx = new THREE.Group(); mx.position.set(3.4, 0, 0.3); mx.rotation.y = -0.6; g.add(mx);
    mesh(cyl(0.45, 0.25, 0.9, 18), toon('#e8682a'), mx, [0, 1.0, 0], [0.9, 0, 0]); mesh(box(0.9, 0.5, 0.7), toon('#3a3a40'), mx, [0, 0.4, -0.2]); for (const s2 of [-1, 1]) mesh(cyl(0.2, 0.2, 0.08, 14), toon('#1a1a1e'), mx, [s2 * 0.45, 0.2, -0.2], [0, 0, Math.PI / 2]);
    mesh(box(2.4, 1.0, 1.3, 0.03), toon('#2a5a9a'), g, [-4.4, 0.5, 0.2], [0, 0.4, 0]); for (let i = 0; i < 4; i++) mesh(box(0.4, 0.25, 0.3), toon(['#8a6a4a', '#5a5a60', '#a8a49c', '#6a4a30'][i]), g, [-4.8 + i * 0.3, 1.05, 0.1], [0.3 * i, i, 0]);
    textPanel(g, tr('CHANTIER INTERDIT AU PUBLIC', 'CONSTRUCTION SITE · KEEP OUT'), 2.2, 0.5, { bg: '#f2c12e', fg: '#1a1a1e', pos: [-3.5, 1.6, 2.9], rot: [0, Math.PI - 0.2, 0], size: 0.45 });
    // palissade grise au premier plan gauche/droite + projecteurs
    for (let i = 0; i < 8; i++) mesh(box(0.05, 2.0, 1.2), toon(i % 2 ? '#c8ccd4' : '#b8bcc4'), g, [-6.5, 1.0, 3 - i * 1.25]);
    for (const x of [-5, 5]) { mesh(cyl(0.05, 0.05, 3.2, 8), toon('#2a2a30'), g, [x, 1.6, -1.5]); mesh(box(0.5, 0.35, 0.2), toon('#2a2a30'), g, [x, 3.2, -1.4], [0.4, 0, 0]); mesh(new THREE.PlaneGeometry(0.42, 0.28), glow('#f4f8ff'), g, [x, 3.17, -1.29], [0.4, 0, 0]); }
    const sky = [basic('#7a8aaa', { side: THREE.BackSide })]; mesh(sph(45, 16, 10), sky[0], g);
    return { sky, room: { w: 12, d: 7, h: 9 }, outdoor: true, slots: slots(0.6, 1.1), mood: 'gloomy' };
  },
  bar_front(g, v) {   // devanture du bar « Chez Momo » la nuit : néon, vitrine chaude, terrasse avec piliers de bar, trottoir mouillé
    mesh(new THREE.PlaneGeometry(40, 20), toon('#2e3242'), g, [0, 0, 6], [-Math.PI / 2, 0, 0]);   // rue
    mesh(box(20, 0.14, 3.4), toon('#5a5e6a'), g, [0, 0.07, -0.2]);   // trottoir
    for (let i = 0; i < 10; i++) mesh(new THREE.PlaneGeometry(0.6 + (i % 3) * 0.4, 0.2), basic(i % 2 ? '#ff4a7a' : '#ffd86a', { transparent: true, opacity: 0.3, depthWrite: false }), g, [-4 + i * 0.9, 0.145, 0.4 + (i % 3) * 0.4], [-Math.PI / 2, 0, 0]);   // reflets sur le trottoir mouillé
    // façade + vitrine éclairée + porte + store rouge
    mesh(new THREE.PlaneGeometry(20, 9), toon('#4a3e38'), g, [0, 4.5, -1.9]);
    mesh(new THREE.PlaneGeometry(3.4, 1.8), glow('#ffb85a'), g, [-1.4, 1.3, -1.88]); mesh(new THREE.PlaneGeometry(1.0, 2.1), glow('#ffcf8a'), g, [1.3, 1.2, -1.88]);
    for (let i = 0; i < 5; i++) { mesh(cap(0.16, 0.3, 4, 8), toon('#1a1a24', { ov: false }), g, [-2.6 + i * 0.6, 0.95, -1.86]); mesh(sph(0.15, 10, 8), toon('#1a1a24', { ov: false }), g, [-2.6 + i * 0.6, 1.38, -1.86]); }   // silhouettes au comptoir
    for (const [x, y, w, h] of [[-1.4, 2.24, 3.6, 0.1], [-1.4, 0.36, 3.6, 0.14], [-3.15, 1.3, 0.1, 1.9], [0.35, 1.3, 0.1, 1.9], [1.3, 2.3, 1.2, 0.1], [0.75, 1.2, 0.1, 2.2], [1.85, 1.2, 0.1, 2.2]]) mesh(box(w, h, 0.08), toon('#2a1a14'), g, [x, y, -1.85]);
    const aw = canvasTex(64, 64, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#c8302a' : '#f4ece0'; c.fillRect(i * 8, 0, 8, 64); } }, [6, 1]);
    mesh(box(5.4, 0.06, 1.1), toon('#ffffff', { map: aw, cache: false }), g, [-0.5, 2.7, -1.35], [0.35, 0, 0]);
    // enseigne néon « CHEZ MOMO » + verre de bière en néon
    textPanel(g, 'CHEZ MOMO', 2.8, 0.6, { bg: '#1a0a14', fg: '#ff4a8a', pos: [-0.5, 3.4, -1.84], size: 0.8 });
    mesh(new THREE.PlaneGeometry(3.0, 0.8), basic('#ff4a8a', { transparent: true, opacity: 0.18, depthWrite: false }), g, [-0.5, 3.4, -1.8]);
    mesh(box(0.3, 0.42, 0.04), glow('#ffd86a'), g, [1.8, 3.4, -1.82]); mesh(box(0.3, 0.1, 0.04), glow('#ffffff'), g, [1.8, 3.65, -1.82]);
    // terrasse : 2 tables rondes, chaises, verres de bière, cendrier
    for (const [x, z] of [[-2.6, 0.2], [2.6, 0.5]]) { mesh(cyl(0.38, 0.38, 0.04, 20), toon('#c8ccd4'), g, [x, 0.86, z]); mesh(cyl(0.03, 0.03, 0.72, 8), toon('#5a5a60'), g, [x, 0.5, z]); mesh(cyl(0.22, 0.22, 0.03, 14), toon('#5a5a60'), g, [x, 0.155, z]);
      for (let k = 0; k < 2; k++) put(g, 'beer_glass', [x - 0.12 + k * 0.2, 0.88, z + 0.05 * k]); }
    // lampadaire + poubelle + vélo appuyé
    mesh(cyl(0.05, 0.07, 4, 10), toon('#2a2e3a'), g, [4.6, 2, 1.3]); mesh(sph(0.16, 12, 8), glow('#fff2c0'), g, [4.6, 4.0, 1.3]); mesh(new THREE.CircleGeometry(1.4, 24), basic('#fff2c0', { transparent: true, opacity: 0.14, depthWrite: false }), g, [4.6, 0.15, 1.3], [-Math.PI / 2, 0, 0]);
    put(g, 'trash', [-4.4, 0.14, -1.2]);
    // immeubles voisins avec fenêtres
    for (const x of [-7.5, 7.5]) { mesh(new THREE.PlaneGeometry(5, 12), toon('#3a3a4a'), g, [x, 6, -1.95]); for (let k = 0; k < 8; k++) if ((k * 5 + x) % 3) mesh(box(0.6, 0.7, 0.02), glow(k % 3 ? '#ffd86a' : '#9ab0d8'), g, [x - 1.4 + (k % 3) * 1.4, 2 + Math.floor(k / 3) * 2.4, -1.93]); }
    const sky = [basic('#121a38', { side: THREE.BackSide })]; mesh(sph(45, 16, 10), sky[0], g);
    return { sky, room: { w: 8, d: 5, h: 6 }, outdoor: true, slots: { far_left: [-2.2, 0.9], left: [-1.1, 0.9], center: [0, 0.9], right: [1.1, 0.9], far_right: [2.2, 0.9] }, mood: 'night' };
  },
  // ---- série « Tu te réveilles dans le corps de… » ép. 1 (02/12) : toilettes des garçons du collège ----
  school_toilets(g, v) {   // carrelage vert, 3 cabines (porte du milieu taguée), lavabos + long miroir, néon qui grésille, flaque, poubelle qui déborde
    const r = room(g, { w: 5, d: 4.2, h: 2.8, wall: '#cfd8cc', floor: ['tiles', '#c8ccc4', '#9aa098'], ceiling: '#d8dcd4', lamp: false });
    const tiles = patternTex('tiles', '#7fb89a', '#5a9478', [8, 2.4]);
    mesh(new THREE.PlaneGeometry(5, 1.5), toon('#ffffff', { map: tiles, cache: false }), g, [0, 0.75, -2.085]);
    for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(4.2, 1.5), toon('#ffffff', { map: tiles, cache: false }), g, [s * 2.485, 0.75, 0], [0, -s * Math.PI / 2, 0]);
    mesh(box(5, 0.06, 0.03), toon('#3a7a5a'), g, [0, 1.52, -2.08]);
    // trois cabines contre le mur du fond : cloisons, portes (celle du milieu fermée, taguée)
    const cab = toon('#d84a3a'), part = toon('#c8402f');
    for (let i = 0; i < 4; i++) mesh(box(0.04, 1.9, 1.2), part, g, [-2.4 + i * 1.0, 1.05, -1.5]);
    const graf = canvasTex(256, 380, (c, W, H) => {
      c.fillStyle = '#d84a3a'; c.fillRect(0, 0, W, H);
      c.font = '900 58px Montserrat, DejaVu Sans'; c.textAlign = 'center'; c.lineWidth = 3;
      c.fillStyle = '#1a1a22'; c.save(); c.translate(W / 2, 110); c.rotate(-0.12); c.fillText('LUCAS', 0, 0); c.restore();
      c.fillStyle = '#f4f4f4'; c.save(); c.translate(W / 2, 190); c.rotate(0.08); c.fillText('= 0', 0, 0); c.restore();
      c.strokeStyle = '#1a1a22'; c.lineWidth = 6; c.beginPath(); c.arc(W / 2, 290, 40, 0, 7); c.stroke(); c.beginPath(); c.arc(W / 2, 312, 18, Math.PI * 1.15, Math.PI * 1.85); c.stroke();
      c.fillStyle = '#1a1a22'; for (const s of [-1, 1]) { c.beginPath(); c.arc(W / 2 + s * 14, 278, 5, 0, 7); c.fill(); }
      c.fillStyle = '#2f6bd8'; c.font = '700 26px Montserrat, DejaVu Sans'; c.fillText('Dylan ★', 70, 360);
    });
    for (let i = 0; i < 3; i++) {
      const x = -1.9 + i * 1.0, open = i !== 1;
      const dg = new THREE.Group(); dg.position.set(x - 0.45, 0, -0.9); dg.rotation.y = open ? -1.1 : 0; g.add(dg);
      mesh(box(0.9, 1.75, 0.04, 0.01), cab, dg, [0.45, 1.0, 0]);
      if (!open) { mesh(new THREE.PlaneGeometry(0.86, 1.3), basic('#ffffff', { map: graf }), dg, [0.45, 1.05, 0.022]); mesh(box(0.06, 0.04, 0.03), toon('#c8ccd4'), dg, [0.8, 1.0, 0.03]); mesh(box(0.03, 0.03, 0.02), basic('#e8302a'), dg, [0.8, 1.06, 0.04]); }
      // cuvette au fond de la cabine
      mesh(box(0.38, 0.4, 0.5, 0.12), toon('#f4f4f0'), g, [x, 0.2, -1.8]); mesh(box(0.38, 0.4, 0.14, 0.04), toon('#f4f4f0'), g, [x, 0.6, -2.0]);
    }
    // lavabos + long miroir sur le mur de droite
    for (let i = 0; i < 2; i++) {
      const z = -0.5 + i * 1.1;
      mesh(box(0.42, 0.14, 0.55, 0.04), toon('#f4f4f0'), g, [2.25, 0.85, z]); mesh(cyl(0.06, 0.08, 0.78, 12), toon('#f4f4f0'), g, [2.3, 0.39, z]);
      mesh(cyl(0.012, 0.012, 0.16, 8), toon('#c8ccd4'), g, [2.4, 0.98, z], [0, 0, 0.6]);
    }
    mesh(box(0.03, 0.8, 2.2), toon('#a8acb4'), g, [2.48, 1.6, 0.05]); mesh(new THREE.PlaneGeometry(2.1, 0.72), basic('#cfe8ec'), g, [2.465, 1.6, 0.05], [0, -Math.PI / 2, 0]);
    const crack = canvasTex(128, 64, (c) => { c.strokeStyle = '#ffffff'; c.lineWidth = 2; c.beginPath(); c.moveTo(64, 32); for (const [a, b] of [[10, 4], [120, 10], [30, 60], [110, 58], [64, 0]]) { c.moveTo(64, 32); c.lineTo(a, b); } c.stroke(); });
    mesh(new THREE.PlaneGeometry(0.5, 0.25), basic('#fff', { map: crack, transparent: true, depthWrite: false }), g, [2.46, 1.7, -0.4], [0, -Math.PI / 2, 0]);
    // sèche-mains, fenêtre dépolie en hauteur, panneau, néon qui grésille, flaque, poubelle qui déborde, rouleaux par terre
    mesh(box(0.1, 0.3, 0.28, 0.04), toon('#e8e8ec'), g, [-2.44, 1.3, 0.2]);
    mesh(new THREE.PlaneGeometry(1.0, 0.4), basic('#e8f0f4'), g, [-2.48, 2.35, -0.6], [0, Math.PI / 2, 0]);
    textPanel(g, tr('GARÇONS', 'BOYS'), 0.6, 0.2, { bg: '#2f6bd8', fg: '#fff', pos: [-2.47, 2.0, 1.2], rot: [0, Math.PI / 2, 0] });
    for (let i = 0; i < 2; i++) { mesh(box(1.2, 0.05, 0.12), glow(v === 1 && i === 1 ? '#c8e8c8' : '#e8fff0'), g, [-0.6 + i * 1.6, 2.77, -0.3 + i * 0.6]); }
    mesh(new THREE.CircleGeometry(0.55, 24), basic('#b8d8e8', { transparent: true, opacity: 0.55, depthWrite: false }), g, [0.6, 0.004, 0.3], [-Math.PI / 2, 0, 0], [1.4, 1, 1]);
    mesh(cyl(0.18, 0.15, 0.5, 16), toon('#5a6a7a'), g, [1.9, 0.25, 1.3]); for (let i = 0; i < 5; i++) mesh(sph(0.07, 8, 6), toon('#f4f4f4'), g, [1.85 + (i % 3) * 0.06, 0.52 + (i % 2) * 0.05, 1.28 + (i % 2) * 0.05]);
    for (let i = 0; i < 3; i++) mesh(sph(0.06, 8, 6), toon('#f4f4f4'), g, [1.5 - i * 0.25, 0.05, 1.5 + (i % 2) * 0.2]);
    return { ...r, slots: { far_left: [-1.4, 0.4], left: [-0.7, 0.3], center: [0, 0.2], right: [0.7, 0.3], far_right: [1.4, 0.4] }, mood: 'gloomy' };
  },
  studio(g, v, color = '#5a6ad8') {   // décor neutre de repli / plans graphiques
    mesh(new THREE.PlaneGeometry(40, 40), toon(color), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const sky = [basic(color, { side: THREE.BackSide })]; mesh(sph(20, 16, 10), sky[0], g);
    return { sky, room: { w: 14, d: 10, h: 8 }, outdoor: true, slots: slots(0, 1.1), graphic: true };
  },
};
export const SET_ALIASES = {
  bedroom_night: 'bedroom', classroom: 'school', city: 'street', city_night: 'street', road: 'street', bus_stop: 'street',
  snow: 'park', beach: 'park', rooftop: 'street', hospital: 'office', lab: 'office', supermarket: 'grocery',
  cinema: 'living_room', stage: 'party', voiture: 'car', ascenseur: 'elevator', chambre: 'bedroom', cuisine: 'kitchen', salon: 'living_room',
  ecole: 'school', classe: 'school', couloir: 'hallway', cantine: 'cafeteria', rue: 'street', parc: 'park', bureau: 'office',
  plain: 'studio', black: 'studio', rays: 'studio', red_alert: 'studio', blue_rays: 'studio', dark: 'studio', dark_room: 'bedroom',
  space: 'studio', earth: 'studio', ocean: 'studio', desert: 'park', future_city: 'street',
  slum_living_clean: 'slum_living', slum_kitchen_clean: 'slum_kitchen', slum_bathroom_shower: 'slum_bathroom', slum_entry_empty: 'slum_entry', salle_de_bain_sale: 'slum_bathroom', entree: 'slum_entry', porte_entree: 'slum_entry',
  taudis: 'slum_bedroom', chambre_sale: 'slum_bedroom', cuisine_sale: 'slum_kitchen', salon_sale: 'slum_living', balcon: 'balcony', epicerie: 'grocery', magasin: 'grocery', shop: 'grocery', store: 'grocery',
  chantier: 'construction_site', construction: 'construction_site', bar: 'bar_front', chez_momo: 'bar_front', bakery: 'grocery', boulangerie: 'grocery',
  toilettes: 'school_toilets', toilets: 'school_toilets', wc_college: 'school_toilets',
  pont: 'bridge', terrain: 'pitch', foot: 'pitch', stade: 'pitch', porche: 'front_door', porte_maison: 'front_door', perron: 'front_door',
};
/** Variante imposée par l'alias (ex. snow → parc enneigé, city_night → rue de nuit). */
export const ALIAS_VARIANT = { bakery: 7, boulangerie: 7, slum_living_clean: 5, slum_kitchen_clean: 5, slum_bathroom_shower: 5, slum_entry_empty: 6, snow: 1, beach: 2, city_night: 2, bedroom_night: 1 };
export const ALIAS_MOOD = { city_night: 'night', bedroom_night: 'night', dark_room: 'lamp', red_alert: 'danger', dark: 'night' };
export const STUDIO_COLOR = { black: '#0a0a10', red_alert: '#7a0a0a', blue_rays: '#1a3a9a', rays: '#e8a01a', dark: '#1a1a2a', plain: '#5a6ad8', space: '#0a0a24', earth: '#0a0a24', ocean: '#1a5aa8' };

Object.assign(SETS, SETS_PATRON, SETS_PAINT, SETS_FOREST); Object.assign(SET_ALIASES, SET_ALIASES_FOREST); Object.assign(ALIAS_VARIANT, ALIAS_VARIANT_FOREST); Object.assign(ALIAS_MOOD, ALIAS_MOOD_FOREST);   // forêt (03/12)
Object.assign(SETS, SETS_QI); Object.assign(SET_ALIASES, SET_ALIASES_QI);   // série « QI infini » (09/12)
 Object.assign(SET_ALIASES, SET_ALIASES_PATRON); Object.assign(ALIAS_VARIANT, ALIAS_VARIANT_PATRON);   // série « Le patron tyran » (02/12)
Object.assign(SETS, SETS_BUS); Object.assign(SET_ALIASES, SET_ALIASES_BUS); Object.assign(ALIAS_VARIANT, ALIAS_VARIANT_BUS);   // « Le bus de 8h15 » (10/12)
Object.assign(SETS, SETS_MAQUETTE); Object.assign(SET_ALIASES, SET_ALIASES_MAQUETTE); Object.assign(ALIAS_VARIANT, ALIAS_VARIANT_MAQUETTE);   // « La maquette de ta ville » (12/12)

export function buildSet(name, variant) {
  const g = new THREE.Group();
  const key = SETS[name] ? name : (SET_ALIASES[name] || 'studio');
  const v = ALIAS_VARIANT[name] ?? variant;
  const info = key === 'studio' ? SETS.studio(g, v, STUDIO_COLOR[name] || '#5a6ad8') : SETS[key](g, v);
  info.key = key; info.missing = !SETS[name] && !SET_ALIASES[name]; info.mood = ALIAS_MOOD[name] || info.mood || '';
  if (name === 'snow') info.snow = true;
  return { group: g, info };
}
