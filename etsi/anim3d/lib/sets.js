// Décors 3D. BIBLIOTHÈQUE : pour un nouveau décor, ajouter une fonction dans SETS (et son nom dans library.json).
// Convention : le décor est centré en (0,0,0), sol y = 0, les personnages regardent vers +z (côté caméra).
// Chaque décor renvoie : { slots: {far_left..far_right: [x, z]}, seated: bool | {slot: true}, seatY, surfaceY,
//   room: {w, d, h} (la caméra reste dedans), sky: [matériaux des fenêtres], outdoor, wheel (volant…) }
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, textPanel, patternTex } from './core.js';
import { makeProp } from './props.js';

const SLOT_X = { far_left: -1.5, left: -0.75, center: 0, right: 0.75, far_right: 1.5 };
function slots(z = 0, spread = 1, zs = {}) { const o = {}; for (const k in SLOT_X) o[k] = [SLOT_X[k] * spread, zs[k] ?? z]; return o; }
function put(g, name, pos, rotY = 0, label = '', scale = 1) { const p = makeProp(name, label); p.position.set(...pos); p.rotation.y = rotY; p.scale.setScalar(scale); g.add(p); return p; }

/** Pièce fermée : sol, 4 murs, plafond, fenêtres (ciel selon l'ambiance), plinthes. */
function room(g, { w = 6, d = 5, h = 2.8, wall = '#e8d8c0', wall2, floor = ['planks', '#b8885a', '#9a6e46'], ceiling = '#f4f0e8', windows = [], lamp = true } = {}) {
  const fl = patternTex(floor[0], floor[1], floor[2], [w / 1.5, d / 1.5]);
  mesh(new THREE.PlaneGeometry(w, d), toon('#ffffff', { map: fl, cache: false }), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
  mesh(new THREE.PlaneGeometry(w, d), toon(ceiling), g, [0, h, 0], [Math.PI / 2, 0, 0]);
  const wm = toon(wall), wm2 = toon(wall2 || wall);
  mesh(new THREE.PlaneGeometry(w, h), wm, g, [0, h / 2, -d / 2]);
  mesh(new THREE.PlaneGeometry(w, h), wm, g, [0, h / 2, d / 2], [0, Math.PI, 0]);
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
    textPanel(g, v % 2 ? 'CONTRÔLE / LUNDI' : 'Cours de maths', 2.4, 0.6, { bg: '#2f5a3a', fg: '#f4f4f4', pos: [0, 1.7, -2.94], font: '' });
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
    // intérieur de voiture, vue depuis le pare-brise (comme la vidéo de référence)
    const w = 1.8, d = 3.0, h = 1.62;
    const shell = toon('#3a3d4a');
    mesh(new THREE.PlaneGeometry(w, d), toon('#2a2c36'), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#5a5d6a'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    const sky = [basic('#9fd0ff'), basic('#9fd0ff'), basic('#9fd0ff'), basic('#9fd0ff')];
    // vitres latérales + lunette arrière + pare-brise (côté caméra)
    for (const s of [-1, 1]) { mesh(new THREE.PlaneGeometry(d, h * 0.45), sky[s > 0 ? 0 : 1], g, [s * w / 2, h * 0.7, 0], [0, -s * Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(d, h * 0.5), shell, g, [s * w / 2, h * 0.25, 0], [0, -s * Math.PI / 2, 0]); }
    mesh(new THREE.PlaneGeometry(w, h * 0.45), sky[2], g, [0, h * 0.72, -d / 2]); mesh(new THREE.PlaneGeometry(w, h * 0.5), shell, g, [0, h * 0.25, -d / 2]);
    mesh(new THREE.PlaneGeometry(w, h * 0.5), sky[3], g, [0, h * 0.75, d / 2 + 0.2], [0, Math.PI, 0]);
    // tableau de bord
    mesh(box(w, 0.35, 0.55, 0.08), toon('#2a2c36'), g, [0, 0.75, 1.15]);
    textPanel(g, '19:12', 0.16, 0.06, { bg: '#0a0a10', fg: '#7af0ff', pos: [0, 0.86, 0.872], rot: [0, Math.PI, 0], glowing: true });
    // volant côté conducteur (x = +0.4, siège « right »)
    const wheel = new THREE.Group(); wheel.position.set(0.4, 0.88, 0.75); wheel.rotation.x = -0.45; g.add(wheel);
    mesh(new THREE.TorusGeometry(0.17, 0.022, 8, 24), toon('#1a1a22'), wheel); mesh(cyl(0.03, 0.03, 0.34), toon('#1a1a22'), wheel, [0, 0, 0], [0, 0, Math.PI / 2]);
    mesh(cyl(0.03, 0.03, 0.35), toon('#1a1a22'), g, [0.4, 0.78, 0.92], [1.1, 0, 0]);
    // sièges avant + banquette arrière
    const seatM = toon('#2f3240');
    for (const x of [-0.4, 0.4]) { mesh(box(0.55, 0.15, 0.55, 0.06), seatM, g, [x, 0.32, 0.15]); mesh(box(0.55, 0.75, 0.15, 0.06), seatM, g, [x, 0.7, -0.15], [-0.12, 0, 0]); mesh(box(0.3, 0.2, 0.1, 0.04), seatM, g, [x, 1.18, -0.2]); }
    mesh(box(1.5, 0.15, 0.5, 0.06), seatM, g, [0, 0.32, -0.95]); mesh(box(1.5, 0.7, 0.15, 0.06), seatM, g, [0, 0.65, -1.25]);
    put(g, 'backpack', [-0.4, 0.4, -0.95], 0.3, '', 0.8);
    mesh(box(0.08, 0.06, 0.03), toon('#1a1a22'), g, [0, 1.25, 0.85]);   // rétroviseur
    // dehors : sapins + neige au loin (visibles par les vitres)
    const out = new THREE.Group(); g.add(out);
    mesh(new THREE.PlaneGeometry(60, 60), toon(v % 2 ? '#f4f8ff' : '#7a9a6a'), out, [0, -0.2, 0], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; put(out, 'pine', [Math.cos(a) * (6 + (i % 3) * 2), -0.2, Math.sin(a) * (6 + (i % 3) * 2)], 0, '', 1.6); }
    return { sky, room: { w, d, h }, interior: true, slots: { left: [-0.4, 0.2], right: [0.4, 0.2], far_left: [-0.45, -0.9], far_right: [0.45, -0.9], center: [0, -0.9] }, seated: true, seatY: 0.4, wheel: [0.4, 0.88, 0.75], small: true, charScale: 0.82 };
  },
  elevator(g, v) {
    const r = room(g, { w: 3.6, d: 3.4, h: 3.0, wall: '#8c9bb3', floor: ['checker', '#2b2f3d', '#353a4b'], ceiling: '#5d6678', lamp: false });
    mesh(box(1.6, 0.04, 1.0, 0.02), glow('#fff6dc'), g, [0, 2.97, 0]);
    mesh(cyl(0.035, 0.035, 3.3), toon('#d8dde6'), g, [0, 0.95, -1.58], [0, 0, Math.PI / 2]);
    const panel = new THREE.Group(); panel.position.set(1.77, 1.35, 0.55); panel.rotation.y = -Math.PI / 2; g.add(panel);
    mesh(box(0.42, 0.9, 0.05, 0.02), toon('#c5ccd8'), panel);
    for (let rr = 0; rr < 4; rr++) for (let c = 0; c < 2; c++) mesh(cyl(0.05, 0.05, 0.03), toon('#e9edf3'), panel, [-0.09 + c * 0.18, 0.28 - rr * 0.15, 0.035], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.075, 0.075, 0.035), toon('#f2b51c'), panel, [0, -0.33, 0.035], [Math.PI / 2, 0, 0]);
    textPanel(g, 'RÈGLEMENT', 0.6, 0.8, { bg: '#f4efe2', fg: '#1d4fa0', pos: [-1.78, 1.6, -0.55], rot: [0, Math.PI / 2, 0], size: 0.35 });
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
    put(g, 'cake', [0, 0.4, -0.6], 0, 'BRAVO');
    return { ...info, party: true };
  },
  bathroom(g, v) {
    const r = room(g, { w: 4, d: 4, wall: '#d8f0f4', floor: ['tiles', '#f4f4f4', '#c8d8e0'] });
    mesh(box(1.0, 0.85, 0.5, 0.04), toon('#f4f4f4'), g, [0.6, 0.43, -1.75]); mesh(box(0.8, 0.9, 0.02), basic('#bfe6ff'), g, [0.6, 1.55, -1.98]);
    mesh(box(1.6, 0.6, 0.8, 0.1), toon('#f4f4f4'), g, [-1.1, 0.3, -1.5]);
    return { ...r, slots: slots(0.2, 0.8) };
  },
  studio(g, v, color = '#5a6ad8') {   // décor neutre de repli / plans graphiques
    mesh(new THREE.PlaneGeometry(40, 40), toon(color), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const sky = [basic(color, { side: THREE.BackSide })]; mesh(sph(20, 16, 10), sky[0], g);
    return { sky, room: { w: 14, d: 10, h: 8 }, outdoor: true, slots: slots(0, 1.1), graphic: true };
  },
};
export const SET_ALIASES = {
  bedroom_night: 'bedroom', classroom: 'school', city: 'street', city_night: 'street', road: 'street', bus_stop: 'street',
  forest: 'park', snow: 'park', beach: 'park', rooftop: 'street', hospital: 'office', lab: 'office', supermarket: 'cafeteria',
  cinema: 'living_room', stage: 'party', voiture: 'car', ascenseur: 'elevator', chambre: 'bedroom', cuisine: 'kitchen', salon: 'living_room',
  ecole: 'school', classe: 'school', couloir: 'hallway', cantine: 'cafeteria', rue: 'street', parc: 'park', bureau: 'office',
  plain: 'studio', black: 'studio', rays: 'studio', red_alert: 'studio', blue_rays: 'studio', dark: 'studio', dark_room: 'bedroom',
  space: 'studio', earth: 'studio', ocean: 'studio', desert: 'park', future_city: 'street',
};
/** Variante imposée par l'alias (ex. snow → parc enneigé, city_night → rue de nuit). */
export const ALIAS_VARIANT = { snow: 1, beach: 2, forest: 3, city_night: 2, bedroom_night: 1 };
export const ALIAS_MOOD = { city_night: 'night', bedroom_night: 'night', dark_room: 'lamp', red_alert: 'danger', dark: 'night' };
export const STUDIO_COLOR = { black: '#0a0a10', red_alert: '#7a0a0a', blue_rays: '#1a3a9a', rays: '#e8a01a', dark: '#1a1a2a', plain: '#5a6ad8', space: '#0a0a24', earth: '#0a0a24', ocean: '#1a5aa8' };

export function buildSet(name, variant) {
  const g = new THREE.Group();
  const key = SETS[name] ? name : (SET_ALIASES[name] || 'studio');
  const v = ALIAS_VARIANT[name] ?? variant;
  const info = key === 'studio' ? SETS.studio(g, v, STUDIO_COLOR[name] || '#5a6ad8') : SETS[key](g, v);
  info.key = key; info.missing = !SETS[name] && !SET_ALIASES[name]; info.mood = ALIAS_MOOD[name] || '';
  if (name === 'snow') info.snow = true;
  return { group: g, info };
}
