// Décors FORÊT peints (03/12) pour la vidéo longue « perdus dans la forêt » et les suivantes : sous-bois de sapins,
// campement (abri sous un sapin tombé + feu), ruisseau (et sa version en crue), clairière, départ de randonnée
// (parking + car scolaire + panneau), route forestière (gendarmerie, ambulance, gyrophares).
// Textures dessinées sur canvas (paint.js) : aiguilles, mousse, écorce, eau, joints sombres, lumière peinte.
// Même convention que sets.js : centré en (0,0,0), sol y = 0, caméra côté +z. Les ambiances (brouillard, nuit,
// orage) viennent de shot.mood (fog, night, storm, dusk) ; la pluie et les éclairs de shot.fx (rain, lightning).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel, tr } from './core.js';
import { put } from './sets.js';
import { PX, rng, sh, pool } from './paint.js';
import { tex, barkTex, needleTex, pine, birch, rock, fern, mushroom, log, campfire } from './forest_kit.js';
export { pine, birch, rock, log, campfire };

/** Sol de forêt : terre, aiguilles, mousse, feuilles mortes, cailloux, chemin optionnel (path = largeur en m le long de z). */
function groundTex(w, d, { seed = 1, base = '#4a5a2a', path = 0, pathCol = '#8a6a44', pools = [], wet = 0 }) {
  return canvasTex(Math.round(w * 40), Math.round(d * 40), (c, W, H) => {
    const r = rng(seed); c.fillStyle = base; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 260; i++) { const x = r() * W, y = r() * H, rr = 10 + r() * 50; const g = c.createRadialGradient(x, y, 0, x, y, rr);
      const col = ['rgba(90,120,40,', 'rgba(40,50,20,', 'rgba(120,90,50,', 'rgba(70,100,40,'][i % 4]; g.addColorStop(0, col + (0.25 + r() * 0.25) + ')'); g.addColorStop(1, col + '0)'); c.fillStyle = g; c.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    if (path) { const cx = W / 2; c.fillStyle = pathCol; c.beginPath(); c.moveTo(cx - path * 20, 0);
      for (let y = 0; y <= H; y += 20) c.lineTo(cx - path * 20 + Math.sin(y * 0.01) * 30, y); for (let y = H; y >= 0; y -= 20) c.lineTo(cx + path * 20 + Math.sin(y * 0.01) * 30, y); c.fill();
      for (let i = 0; i < 120; i++) { c.fillStyle = `rgba(60,40,25,${0.2 + r() * 0.3})`; c.beginPath(); c.ellipse(cx + (r() - 0.5) * path * 38, r() * H, 2 + r() * 4, 1.5 + r() * 3, r() * 3, 0, 7); c.fill(); } }
    for (let i = 0; i < 1600; i++) { c.strokeStyle = r() < 0.6 ? `rgba(130,90,50,${0.3 + r() * 0.4})` : `rgba(30,40,15,${0.3 + r() * 0.3})`; c.lineWidth = 1; const x = r() * W, y = r() * H, a = r() * 6.3, L = 3 + r() * 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L); c.stroke(); }   // aiguilles
    for (let i = 0; i < 90; i++) { c.fillStyle = ['#c86a2a', '#d8a03a', '#8a4a2a'][i % 3]; c.save(); c.translate(r() * W, r() * H); c.rotate(r() * 6); c.beginPath(); c.ellipse(0, 0, 4, 2.2, 0, 0, 7); c.fill(); c.restore(); }   // feuilles mortes
    for (let i = 0; i < 40; i++) { const x = r() * W, y = r() * H, s = 2 + r() * 4; c.fillStyle = '#8a8a84'; c.beginPath(); c.ellipse(x, y, s, s * 0.7, 0, 0, 7); c.fill(); c.strokeStyle = '#2a2420'; c.lineWidth = 1.2; c.stroke(); }   // cailloux cernés d'encre
    if (wet) { for (let i = 0; i < 18 * wet; i++) { const x = r() * W, y = r() * H; c.fillStyle = 'rgba(160,190,220,0.35)'; c.beginPath(); c.ellipse(x, y, 10 + r() * 30, 4 + r() * 10, 0, 0, 7); c.fill(); } }
    c.globalCompositeOperation = 'lighter';
    for (const P of pools) { const rr = P.r * 40; const gg = c.createRadialGradient(P.x * 40, P.z * 40, 0, P.x * 40, P.z * 40, rr); gg.addColorStop(0, P.col.replace('A', String(P.a ?? 0.5))); gg.addColorStop(1, P.col.replace('A', '0')); c.fillStyle = gg; c.fillRect(P.x * 40 - rr, P.z * 40 - rr, 2 * rr, 2 * rr); }
    c.globalCompositeOperation = 'source-over';
  });
}
const waterTex = (muddy) => tex('water' + muddy, 256, 256, (c, W, H) => {
  const r = rng(muddy ? 21 : 17); const base = muddy ? '#7a5a34' : '#3a7aa0';
  const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, sh(base, 0.8)); g.addColorStop(0.5, sh(base, 1.15)); g.addColorStop(1, sh(base, 0.8)); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 140; i++) { c.strokeStyle = muddy ? `rgba(220,190,140,${0.2 + r() * 0.3})` : `rgba(230,250,255,${0.25 + r() * 0.45})`; c.lineWidth = 1.5 + r() * 2.5; const x = r() * W, y = r() * H, L = 10 + r() * 40; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + L / 2, y - 4, x + L, y); c.stroke(); }
  if (muddy) for (let i = 0; i < 40; i++) { c.fillStyle = 'rgba(60,40,20,0.35)'; c.beginPath(); c.ellipse(r() * W, r() * H, 8 + r() * 20, 3 + r() * 6, 0, 0, 7); c.fill(); }
});
/** Toile de fond peinte : rangées de sapins de plus en plus pâles (perspective atmosphérique) + ciel. */
const backdropTex = (night, fog) => tex(`bd${night}${fog}`, 1024, 384, (c, W, H) => {
  const r = rng(night ? 31 : 29);
  const sky = c.createLinearGradient(0, 0, 0, H); if (night) { sky.addColorStop(0, '#0a1030'); sky.addColorStop(1, '#2a3a6a'); } else { sky.addColorStop(0, fog ? '#c8d0d4' : '#8ec8f0'); sky.addColorStop(1, fog ? '#e4e8e6' : '#e8f0e0'); }
  c.fillStyle = sky; c.fillRect(0, 0, W, H);
  if (night) for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(255,255,255,${0.4 + r() * 0.6})`; c.fillRect(r() * W, r() * H * 0.5, 2, 2); }
  const rows = night ? ['#2a3a5a', '#1e2c48', '#152038', '#0e1628'] : fog ? ['#b8c4c0', '#9aaaa4', '#7a8e86', '#5a7066'] : ['#8ab0a0', '#5a8a6a', '#3a6a4a', '#2a5038'];
  rows.forEach((col, k) => { const base = H * (0.45 + k * 0.14); c.fillStyle = col;
    for (let x = -20; x < W + 20; x += 14 + r() * 18) { const h = 60 + r() * 90 + k * 25, w = 18 + r() * 14 + k * 4; c.beginPath(); c.moveTo(x, base - h); c.lineTo(x - w, base + 10); c.lineTo(x + w, base + 10); c.fill(); }
    c.fillRect(0, base + 8, W, H); });
  c.strokeStyle = night ? 'rgba(0,0,10,0.5)' : 'rgba(20,30,20,0.25)'; c.lineWidth = 2; c.beginPath(); c.moveTo(0, H * 0.87); c.lineTo(W, H * 0.87); c.stroke();
});

/** Base commune des décors de forêt : sol peint, toile de fond, rangées de sapins à toutes les profondeurs. */
function forestBase(g, v, { seed = 1, path = 1.4, clearing = 0, dense = 1, ground = '#4a5a2a', pools = [], wet = 0, night = false, fog = false, extraZ = 0 } = {}) {
  const W = 40, D = 34;
  const gt = groundTex(W, D, { seed, base: ground, path, pools: pools.map(p => ({ ...p, x: p.x + W / 2, z: p.z + D / 2 })), wet });
  mesh(new THREE.PlaneGeometry(W, D), toon('#ffffff', { map: gt, cache: false }), g, [0, 0, -D / 2 + 8], [-Math.PI / 2, 0, 0]);
  const bd = toon('#ffffff', { map: backdropTex(night, fog), cache: false }); bd.userData = { ...(bd.userData || {}) };
  const back = mesh(new THREE.CylinderGeometry(26, 26, 18, 32, 1, true, Math.PI * 0.6, Math.PI * 1.8), basic('#ffffff', { map: backdropTex(night, fog), side: THREE.BackSide }), g, [0, 6, -2]);
  back.userData.noink = true;
  const r = rng(seed * 7 + 3);
  // rangées de sapins (premier plan sur les côtés, fond dense), en laissant le chemin / la clairière libres
  for (let i = 0; i < 70 * dense; i++) {
    const z = 3 - r() * 26 + extraZ, x = (r() - 0.5) * 30; const free = Math.abs(x) < path * 0.9 + (z > -6 ? 2.6 : 0.6) || Math.hypot(x, z + 2) < clearing;
    if (free) continue; pine(g, x, z, 5 + r() * 6, i + seed * 31);
  }
  for (let i = 0; i < 14; i++) { const x = (r() < 0.5 ? -1 : 1) * (2.6 + r() * 6), z = 2 - r() * 10; fern(g, x, z, 0.8 + r() * 0.6); if (i % 3 === 0) mushroom(g, x + 0.3, z + 0.2); }
  for (let i = 0; i < 8; i++) rock(g, (r() < 0.5 ? -1 : 1) * (2.4 + r() * 5), 1 - r() * 12, 0.5 + r() * 1.2, i + seed);
  const sky = [];
  return { sky, room: { w: 30, d: 14, h: 14 }, outdoor: true };
}

const SL = (z = 0.3, spread = 1) => ({ far_left: [-1.5 * spread, z], left: [-0.75 * spread, z], center: [0, z - 0.2], right: [0.75 * spread, z], far_right: [1.5 * spread, z] });

export const SETS_FOREST = {
  // sous-bois de sapins avec un sentier, un tronc couché « banc », des fougères, un panneau de balise orange
  forest_paint(g, v) {
    const info = forestBase(g, v, { seed: 3 + (v % 4), path: 1.2 });
    log(g, -1.8, -0.9, 3.2, 0.25, 0.24);
    pine(g, -3.2, 1.4, 9, 77); pine(g, 3.4, 0.8, 10, 78); birch(g, 2.6, -2.4, 5.5, 0.05);
    const balise = new THREE.Group(); balise.position.set(2.1, 0, -1.2); g.add(balise);
    mesh(box(0.08, 1.1, 0.08), toon('#7a5a3a'), balise, [0, 0.55, 0]); mesh(box(0.3, 0.3, 0.04), toon('#ff7a1a'), balise, [0, 1.05, 0.05]); mesh(box(0.15, 0.3, 0.041), toon('#ffffff'), balise, [0.075, 1.05, 0.051]);
    return { ...info, slots: SL(0.4), surfaceY: 0.46, mood: 'day' };
  },
  // campement : grand sapin tombé appuyé sur un rocher = toit, branches en biais, lit d'aiguilles, feu de camp, bouleau
  camp_paint(g, v) {
    const mode = v >= 100 ? v - 100 : 0, night = mode !== 1;   // 0 nuit + feu, 1 jour (braises), 2 nuit feu éteint (fumée)
    const info = forestBase(g, v, { seed: 11, path: 0, clearing: 4.5, night, pools: [{ x: 0.6, z: 0.4, r: 3.2, col: 'rgba(255,150,60,A)', a: 0.55 }] });
    rock(g, -2.6, -2.2, 2.6, 5);
    const tr0 = new THREE.Group(); tr0.position.set(-0.4, 0, -2.0); tr0.rotation.set(0, 0.15, 0.36); g.add(tr0);
    mesh(cyl(0.18, 0.26, 7, 10), toon('#ffffff', { map: barkTex() }), tr0, [0, 1.4, 0], [0, 0, Math.PI / 2 - 0.0]);
    const nm = toon('#ffffff', { map: needleTex('#2a6a3a') });
    for (let i = 0; i < 9; i++) { const b = new THREE.Group(); b.position.set(-2.2 + i * 0.5, 0, -1.55); b.rotation.set(-0.75, 0, (i % 2 - 0.5) * 0.1); g.add(b);   // branches en biais = mur de l'abri
      mesh(cyl(0.03, 0.04, 2.1, 6), toon('#5a3e2a'), b, [0, 1.0, 0]); mesh(new THREE.ConeGeometry(0.28, 1.6, 6), nm, b, [0, 1.05, 0.05], [0, 0, 0]); }
    mesh(new THREE.CircleGeometry(1.3, 20), toon('#8a5a2a'), g, [-0.9, 0.015, -1.2], [-Math.PI / 2, 0, 0]);   // lit d'aiguilles
    birch(g, 3.0, -1.6, 5.5, -0.06);
    const fire = campfire(g, 0.6, 0.4, { lit: mode === 0, dead: mode !== 0 });
    put(g, 'backpack', [-1.6, 0, -0.9], 0.4); put(g, 'backpack', [-0.3, 0, -1.3], -0.3);
    for (let i = 0; i < 5; i++) mesh(cyl(0.04, 0.05, 0.6, 6), toon('#6a4a32'), g, [2.0 + (i % 3) * 0.1, 0.05 + Math.floor(i / 3) * 0.09, 0.9 + (i % 3) * 0.06], [0, 0.2 * i, Math.PI / 2]);   // tas de bois
    return { ...info, slots: { far_left: [-1.5, -0.3], left: [-0.7, 0.2], center: [-0.3, -0.5], right: [1.6, 0.6], far_right: [2.2, -0.1] }, surfaceY: 0.2, mood: night ? 'night' : 'morning', tick: fire.userData.tick, seated: { left: true, center: true }, seatY: 0.25 };
  },
  // ruisseau : eau peinte qui coule (tick), rochers, tronc en travers, berges
  river_paint(g, v) { return river(g, v, false); },
  // même ruisseau en crue : eau marron large, arbres couchés, branches charriées
  river_flood(g, v) { return river(g, v, true); },
  // clairière ouverte : herbe, ciel visible, troncs coupés, place au centre pour un SOS en branches
  clearing_paint(g, v) {
    const info = forestBase(g, v, { seed: 21, path: 0, clearing: 7, ground: '#6a8a3a' });
    for (const [x, z] of [[-3, -1], [3.2, -2.2], [-2.2, 1.8]]) { mesh(cyl(0.3, 0.34, 0.4, 12), toon('#ffffff', { map: barkTex() }), g, [x, 0.2, z]); mesh(new THREE.CircleGeometry(0.3, 14), toon('#d8b088'), g, [x, 0.405, z], [-Math.PI / 2, 0, 0]); }
    for (let i = 0; i < 30; i++) { const a = i * 2.4, rr = 2 + (i % 5); mesh(new THREE.ConeGeometry(0.04, 0.3, 3), toon('#7aa84a'), g, [Math.cos(a) * rr, 0.15, Math.sin(a) * rr - 1]); }   // touffes d'herbe
    return { ...info, slots: SL(0.6, 1.2), mood: 'day' };
  },
  // départ de la course d'orientation : parking gravillonné, car scolaire jaune, panneau « Ne pas quitter les sentiers », carte
  trailhead_paint(g, v) {
    const info = forestBase(g, v, { seed: 41, path: 1.3, ground: '#5a6a34', extraZ: -4 });
    mesh(new THREE.PlaneGeometry(14, 6), toon('#ffffff', { map: tex('gravel', 256, 128, (c, W, H) => { const r = rng(4); c.fillStyle = '#a8a090'; c.fillRect(0, 0, W, H); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '60,55,50' : '230,225,210'},${0.3 + r() * 0.4})`; c.fillRect(r() * W, r() * H, 2, 2); } }), cache: false }), g, [0, 0.01, 0.4], [-Math.PI / 2, 0, 0]);
    // car scolaire
    const bus = new THREE.Group(); bus.position.set(-3.2, 0, -2.4); bus.rotation.y = 0.12; g.add(bus);
    mesh(box(5.2, 2.1, 2.2, 0.15), toon('#f2c12e'), bus, [0, 1.35, 0]); mesh(box(5.22, 0.25, 2.22), toon('#1a1a1a'), bus, [0, 0.35, 0]);
    for (let i = 0; i < 5; i++) mesh(box(0.8, 0.6, 0.02), basic('#9fd0ff'), bus, [-1.9 + i * 0.95, 1.75, 1.115]);
    mesh(box(0.02, 0.6, 1.8), basic('#9fd0ff'), bus, [2.61, 1.75, 0]); for (const x of [-1.6, 1.6]) for (const z of [-1.1, 1.1]) mesh(cyl(0.42, 0.42, 0.28, 16), toon('#1a1a1a'), bus, [x, 0.42, z], [Math.PI / 2, 0, 0]);
    textPanel(bus, tr('TRANSPORT SCOLAIRE', 'SCHOOL BUS'), 2.4, 0.3, { bg: '#1a1a1a', fg: '#f2c12e', pos: [0, 2.15, 1.115], size: 0.9 });
    // panneau de sentier
    const pan = new THREE.Group(); pan.position.set(1.9, 0, -0.9); g.add(pan);
    for (const x of [-0.5, 0.5]) mesh(box(0.1, 1.6, 0.1), toon('#6a4a32'), pan, [x, 0.8, 0]);
    textPanel(pan, tr('NE PAS QUITTER\nLES SENTIERS', 'DO NOT LEAVE\nTHE TRAILS'), 1.2, 0.6, { bg: '#2a6a3a', fg: '#ffffff', pos: [0, 1.35, 0.06], size: 0.8 });
    const carte = new THREE.Group(); carte.position.set(3.3, 0, -1.4); carte.rotation.y = -0.4; g.add(carte);
    mesh(box(0.1, 1.2, 0.1), toon('#6a4a32'), carte, [0, 0.6, 0]); put(carte, 'map', [0, 1.1, 0.06], 0, '', 2.4);
    for (let i = 0; i < 3; i++) put(g, 'backpack', [0.2 + i * 0.5, 0, 1.6 + (i % 2) * 0.3], i);
    return { ...info, slots: SL(0.8), mood: 'morning' };
  },
  // route forestière : gendarmerie + ambulance, gyrophares qui tournent (tick), barrière
  forest_road(g, v) {
    const info = forestBase(g, v, { seed: 51, path: 2.2, ground: '#4a5a2a', pathCol: '#7a7066' });
    const lights = [];
    const veh = (x, z, rot, col, band, label, beacon) => { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = rot; g.add(c);
      mesh(box(1.9, 1.6, 4.4, 0.12), toon(col), c, [0, 1.15, 0]); mesh(box(1.92, 0.25, 4.42), toon(band), c, [0, 0.95, 0]);
      mesh(box(1.7, 0.5, 0.02), basic('#9fd0ff'), c, [0, 1.6, 2.21]); for (const sx of [-0.85, 0.85]) for (const sz of [-1.4, 1.4]) mesh(cyl(0.36, 0.36, 0.25, 14), toon('#1a1a1a'), c, [sx, 0.36, sz], [0, 0, Math.PI / 2]);
      textPanel(c, label, 1.4, 0.28, { bg: band, fg: '#ffffff', pos: [0.961, 1.3, 0], rot: [0, Math.PI / 2, 0], size: 0.9 });
      const b = mesh(box(0.7, 0.14, 0.24), glow(beacon), c, [0, 2.02, 0.6]); b.userData.noink = true; const L = new THREE.PointLight(beacon, 0, 7, 1.6); L.position.set(0, 2.3, 0.6); c.add(L); lights.push([b, L, beacon]); };
    veh(-2.6, -1.6, 0.25, '#f4f4f8', '#1f3a8a', tr('GENDARMERIE', 'POLICE'), '#3a6aff');
    veh(2.8, -2.6, -0.3, '#f4f4f8', '#d8302a', tr('POMPIERS', 'RESCUE'), '#ff3a2a');
    mesh(box(3, 0.1, 0.1), toon('#e8e8e8'), g, [0, 0.9, -4.5]); mesh(box(0.1, 0.9, 0.1), toon('#d8302a'), g, [-1.5, 0.45, -4.5]);
    const tick = (t) => lights.forEach(([b, L, col], i) => { const on = Math.sin(t * 12 + i * 1.6) > 0; b.material.color.set(on ? col : '#3a3a44'); L.intensity = on ? 3 : 0; });
    return { ...info, slots: SL(0.9, 1.1), mood: v % 2 ? 'dusk' : 'day', tick };
  },
};

function river(g, v, flood) {
  const info = forestBase(g, v, { seed: flood ? 63 : 61, path: 0, ground: flood ? '#4a4a2a' : '#4a5a2a', wet: flood ? 3 : 1, extraZ: -3 });
  const wt = waterTex(flood).clone(); wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(6, 1); wt.needsUpdate = true;
  const wm = toon('#ffffff', { map: wt, cache: false });
  const width = flood ? 5.5 : 2.6, z = -2.2;
  const water = mesh(new THREE.PlaneGeometry(36, width), wm, g, [0, flood ? 0.12 : 0.05, z], [-Math.PI / 2, 0, 0]);
  for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(36, 0.5), toon('#5a4a32'), g, [0, 0.03, z + s * (width / 2 + 0.15)], [-Math.PI / 2, 0, 0]);   // berges boueuses
  const r = rng(flood ? 7 : 5);
  for (let i = 0; i < (flood ? 4 : 9); i++) rock(g, -6 + i * 1.5 + r(), z + (r() - 0.5) * width * 0.7, 0.5 + r() * 0.6, i + 40);
  const foam = [];
  for (let i = 0; i < 16; i++) { const f = mesh(new THREE.PlaneGeometry(0.4 + r() * 0.6, 0.06), basic(flood ? '#d8c8a0' : '#ffffff', { transparent: true, opacity: 0.8, depthWrite: false }), g, [(r() - 0.5) * 16, (flood ? 0.13 : 0.06), z + (r() - 0.5) * width * 0.8], [-Math.PI / 2, 0, 0]); f.userData.noink = true; foam.push([f, f.position.x]); }
  if (flood) { log(g, -2.5, z + 0.4, 5, 0.5, 0.3); log(g, 3.0, z - 0.8, 4, -0.3, 0.25); for (let i = 0; i < 6; i++) mesh(cyl(0.03, 0.05, 1.2, 5), toon('#5a3e2a'), g, [-4 + i * 1.6, 0.16, z + (r() - 0.5) * 3], [Math.PI / 2, r() * 3, 0]); }
  else log(g, 0.6, z, width + 1.4, Math.PI / 2 + 0.1, 0.2);   // tronc pour traverser
  const sp = flood ? 1.4 : 0.6;
  const tick = (t) => { wt.offset.x = -t * sp * 0.12; foam.forEach(([f, x0], i) => { f.position.x = ((x0 + 8 + t * sp * (0.8 + (i % 3) * 0.2)) % 16) - 8; }); };
  return { ...info, slots: SL(0.6), mood: flood ? 'gloomy' : 'day', tick };
}

export const SET_ALIASES_FOREST = { foret: 'forest_paint', forest: 'forest_paint', sous_bois: 'forest_paint', camp: 'camp_paint', campement: 'camp_paint', abri: 'camp_paint', shelter: 'camp_paint',
  river: 'river_paint', riviere: 'river_paint', ruisseau: 'river_paint', crue: 'river_flood', clairiere: 'clearing_paint', clearing: 'clearing_paint', parking: 'trailhead_paint', trailhead: 'trailhead_paint', route_forestiere: 'forest_road', camp_day: 'camp_paint', camp_dead: 'camp_paint', feu_eteint: 'camp_paint', forest_fog: 'forest_paint', brouillard: 'forest_paint', forest_night: 'forest_paint', forest_storm: 'forest_paint', camp_storm: 'camp_paint' };
export const ALIAS_MOOD_FOREST = { forest_fog: 'fog', brouillard: 'fog', forest_night: 'night', forest_storm: 'storm', camp_storm: 'storm' };
export const ALIAS_VARIANT_FOREST = { camp_day: 101, camp_dead: 102 };
