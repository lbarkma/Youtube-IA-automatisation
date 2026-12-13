// 13/12 Lieux de la longue « Et si tu pouvais choisir ton ÂGE chaque matin ? » (même recette que sets_real2.js :
// modèles / textures / ciels CC0 Poly Haven + éléments construits, persos 2D posés dedans ; sol y = 0, caméra côté +z).
// Persos autour de l'origine : décor riche DERRIÈRE eux (-z) ET devant (+z) pour les contrechamps.
import { THREE, canvasTex } from './core.js';
import { model, pbr, plain, plane, boxR, wallWithHoles, firstTex, firstHdri } from './real.js';
import { rng } from './paint.js';
import { NEEDS_REAL } from './sets_real.js';

const std = (map, rough = 0.85) => { const m = new THREE.MeshStandardMaterial({ map, roughness: rough }); m.userData.outlineParameters = { visible: false }; return m; };
const glow = (color) => { const m = new THREE.MeshBasicMaterial({ color }); m.userData.outlineParameters = { visible: false }; return m; };
const ground = (g, tex, size, tint, tile = 4, y = 0, rough = 0.9) => plane(g, size, size, pbr(firstTex(tex), size, size, { tile, tint, rough }), [0, y, 0], [-Math.PI / 2, 0, 0]);
const label = (txt, { w = 1024, h = 160, bg = '#1a3f8a', fg = '#ffd23a', font = 'bold 96px sans-serif', y } = {}) =>
  std(canvasTex(w, h, (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.font = font; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2, y ?? H / 2 + 4); }), 0.6);
function sun(g, color, I, pos, half = 16) {
  const s = new THREE.DirectionalLight(color, I); s.position.set(...pos); s.target.position.set(0, 0, -1); g.add(s, s.target);
  s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: 70 });
  s.shadow.bias = -0.0004; s.shadow.normalBias = 0.03; s.shadow.radius = 4; return s;
}
const point = (g, color, I, dist, pos, decay = 1.5) => { const l = new THREE.PointLight(color, I, dist, decay); l.position.set(...pos); g.add(l); return l; };
const trees = (g, pts, R, tint = '#ffb070', h0 = 6.5) => pts.forEach(([x, z, k]) => model(g, 'island_tree_01', { pos: [x, -0.4, z], rotY: R() * 6, h: (h0 + R() * 2) * (k || 1), tint }));
// buisson / haie simple (si les modèles manquent)
const shrubs = (g, pts) => pts.forEach(([x, z], i) => model(g, ['shrub_01', 'shrub_02', 'shrub_03', 'shrub_04'][i % 4], { pos: [x, 0, z], h: 0.9 + (i % 3) * 0.25 }));
// façades d'immeubles au loin (ville)
function facades(g, pts) { for (const [x, z, r, h] of pts) { const o = model(g, 'modular_urban_apartments_facade', { pos: [x, 0, z], rotY: r, h: h || 12 }); if (!o) boxR(g, 10, h || 12, 0.5, plain('#c8b8a0', 0.8), [x, (h || 12) / 2, z], [0, r, 0]); } }
// grille à barreaux verticaux (20 cm entre deux barreaux : on passe de profil)
function bars(g, x0, x1, z, h = 2.2, gap = 0.2, col = '#2a5a3a', rotY = 0) {
  const grp = new THREE.Group(); grp.position.set((x0 + x1) / 2, 0, z); grp.rotation.y = rotY; g.add(grp); const L = x1 - x0, m = plain(col, 0.45, 0.6);
  const bar = new THREE.CylinderGeometry(0.014, 0.014, h, 6);
  for (let x = -L / 2; x <= L / 2 + 1e-3; x += gap) { const b = new THREE.Mesh(bar, m); b.position.set(x, h / 2, 0); b.castShadow = true; b.userData.real = true; grp.add(b);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.09, 6), m); tip.position.set(x, h + 0.04, 0); grp.add(tip); }
  for (const y of [0.12, h - 0.15]) boxR(grp, L, 0.04, 0.03, m, [0, y, 0]);
  for (let x = -L / 2; x <= L / 2 + 1e-3; x += 2.4) boxR(grp, 0.07, h + 0.1, 0.07, m, [x, (h + 0.1) / 2, 0]);
  return grp;
}
// guirlande d'ampoules entre deux points (fête, place)
function stringLights(g, a, b, n = 18, sag = 0.5, cols = ['#ffe08a', '#ff8a6a', '#8ad8ff', '#a8ff8a']) {
  const geo = new THREE.SphereGeometry(0.045, 8, 6);
  for (let i = 0; i <= n; i++) { const u = i / n, p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag, a[2] + (b[2] - a[2]) * u];
    const m = new THREE.Mesh(geo, glow(cols[i % cols.length])); m.position.set(...p); g.add(m); }
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), 4), plain('#222', 0.6)); cord.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag * 0.6, (a[2] + b[2]) / 2);
  cord.lookAt(b[0], b[1] - sag * 0.6, b[2]); cord.rotateX(Math.PI / 2); g.add(cord);
}
// lampion « lune » en papier (lumineux) sur un bâton
function lantern(g, x, y, z, col = '#ffd860', r = 0.16, stick = true) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), glow(col)); m.position.set(x, y, z); g.add(m);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), color: col, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending })); halo.scale.set(r * 4.5, r * 4.5, 1); halo.material.opacity = 0.35; halo.position.set(x, y, z); g.add(halo);
  if (stick) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.9, 4), plain('#6a4a2a', 0.7)); s.position.set(x, y - 0.45 - r, z); g.add(s); }
  return m;
}
let _halo = null;
function haloTex() { return _halo || (_halo = canvasTex(64, 64, (c, W, H) => { const gr = c.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, W / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, W, H); })); }
// feu d'artifice : gerbes de particules qui montent, éclatent, retombent et s'éteignent (t global)
function fireworks(g, { from = 0, center = [0, 14, -30], spread = 22, n = 7, period = 2.6 } = {}) {
  const R = rng(91), bursts = [];
  const cols = ['#ff4a4a', '#4aff7a', '#ffd84a', '#5ab4ff', '#ff6ae0', '#ffffff', '#ff9a3a'];
  for (let k = 0; k < n; k++) { const N = 140, pos = new Float32Array(N * 3), dirs = [];
    for (let i = 0; i < N; i++) { const th = R() * Math.PI * 2, ph = Math.acos(2 * R() - 1); dirs.push([Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)]); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const mat = new THREE.PointsMaterial({ color: cols[k % cols.length], size: 0.35, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true });
    mat.userData.outlineParameters = { visible: false };
    const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; g.add(pts);
    bursts.push({ pts, geo, mat, dirs, off: k * period / n * 1.7 + R() * 0.6, c: [center[0] + (R() - 0.5) * spread, center[1] + (R() - 0.3) * 6, center[2] + (R() - 0.5) * 8], sp: 5 + R() * 3, N });
  }
  const flash = point(g, '#ffd8a0', 0, 80, [center[0], center[1], center[2] + 10], 1.2);
  return (t) => { let fl = 0;
    for (const b of bursts) { const tt = t - from - b.off; if (tt < 0) { b.mat.opacity = 0; continue; }
      const age = tt % period, life = age / period; const p = b.geo.attributes.position.array, s = b.sp * (1 - Math.exp(-age * 2.2)) / 2.2 * 2.2;
      for (let i = 0; i < b.N; i++) { const d = b.dirs[i]; p[i * 3] = b.c[0] + d[0] * s; p[i * 3 + 1] = b.c[1] + d[1] * s - 1.6 * age * age; p[i * 3 + 2] = b.c[2] + d[2] * s; }
      b.geo.attributes.position.needsUpdate = true; b.mat.opacity = life < 0.08 ? life / 0.08 : Math.max(0, 1 - (life - 0.08) / 0.75); fl = Math.max(fl, b.mat.opacity); }
    flash.intensity = 1.4 * fl; };
}
// banc de bois (modèle ou repli)
const bench = (g, x, z, r = 0, h = 0.48) => model(g, 'painted_wooden_bench', { pos: [x, 0, z], rotY: r, h }) || boxR(g, 1.6, 0.45, 0.45, plain('#8a6a48', 0.7), [x, 0.22, z], [0, r, 0]);
const lamp = (g, x, z, h = 4.2, on = false) => { model(g, 'street_lamp_01', { pos: [x, 0, z], h }); if (on) { point(g, '#ffc878', 2.2, 9, [x, h - 0.4, z], 1.6); const b = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 8), glow('#ffe0a0')); b.position.set(x, h - 0.35, z); g.add(b); } };
// mur d'intérieur avec texture PBR
const wallM = (tex, W, H, tint) => pbr(firstTex(tex), W, H, { tile: 2.4, tint, nor: 0.5 });
// horloges murales (atelier d'horloger)
function clockFace(seed, col = '#f6efe0') {
  return canvasTex(256, 256, (c, W, H) => { const r = rng(seed); c.fillStyle = 'rgba(0,0,0,0)'; c.clearRect(0, 0, W, H); c.fillStyle = ['#8a5a2a', '#2a2a2a', '#b88a3a', '#6a2a2a'][seed % 4]; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 2, 0, 7); c.fill();
    c.fillStyle = col; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 18, 0, 7); c.fill(); c.fillStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(W / 2 + Math.cos(a) * 92 - 4, H / 2 + Math.sin(a) * 92 - 4, 8, 8); }
    c.strokeStyle = '#222'; c.lineCap = 'round'; c.lineWidth = 9; const a1 = r() * 7, a2 = r() * 7; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W / 2 + Math.cos(a1) * 55, H / 2 + Math.sin(a1) * 55); c.stroke();
    c.lineWidth = 5; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W / 2 + Math.cos(a2) * 80, H / 2 + Math.sin(a2) * 80); c.stroke(); });
}
const transparentStd = (map) => { const m = new THREE.MeshStandardMaterial({ map, transparent: true, roughness: 0.6 }); m.userData.outlineParameters = { visible: false }; return m; };

export const SETS_REAL3 = {
  // ------------------------------------------------------------------ stade municipal (pelouse, piste, panier de basket, grille à barreaux de 20 cm)
  stadium_real(g) {
    ground(g, ['grass_ground', 'leafy_grass', 'grass'], 70, '#b8d090', 3);
    const lines = canvasTex(1024, 1024, (c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 8; c.strokeRect(60, 140, 904, 744); c.beginPath(); c.moveTo(60, 512); c.lineTo(964, 512); c.stroke(); c.beginPath(); c.arc(512, 512, 110, 0, 7); c.stroke(); c.strokeRect(350, 140, 324, 140); c.strokeRect(350, 744, 324, 140); });
    plane(g, 24, 24, transparentStd(lines), [8, 0.006, 10], [-Math.PI / 2, 0, Math.PI / 2]);
    // piste d'athlétisme rouge qui passe entre les persos et la grille
    plane(g, 70, 3.2, pbr(firstTex(['asphalt_track', 'rubber_tiles']), 70, 3.2, { tile: 2, tint: '#d8563a', rough: 0.8 }), [0, 0.008, -2.1], [-Math.PI / 2, 0, 0]);
    for (const dz of [-1.0, 0, 1.0]) plane(g, 70, 0.05, glow('#f4f0ea'), [0, 0.012, -2.1 + dz], [-Math.PI / 2, 0, 0]);
    // panier de basket (poteau, planche, cercle, filet) avec le sac à dos accroché
    { const hp = new THREE.Group(); hp.position.set(-0.3, 0, -1.65); g.add(hp);
      boxR(hp, 0.14, 3.4, 0.14, plain('#2a3a5a', 0.4, 0.6), [0, 1.7, -0.6]); boxR(hp, 0.1, 0.1, 0.7, plain('#2a3a5a', 0.4, 0.6), [0, 3.3, -0.25]);
      boxR(hp, 1.8, 1.05, 0.05, plain('#f4f4f4', 0.3), [0, 3.45, 0.1]); for (const [w, h, y] of [[0.59, 0.05, 3.2], [0.59, 0.05, 3.62], [0.05, 0.45, 3.41]]) for (const dx of w < 0.1 ? [-0.27, 0.27] : [0]) boxR(hp, w, h, 0.06, plain('#e04a2a', 0.4), [dx, y, 0.13]);
      const rim = new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.015, 8, 24), plain('#e86a2a', 0.3, 0.6)); rim.rotation.x = Math.PI / 2; rim.position.set(0, 3.05, 0.4); hp.add(rim);
      const net = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.14, 0.4, 12, 3, true), new THREE.MeshStandardMaterial({ color: '#ffffff', wireframe: true })); net.material.userData.outlineParameters = { visible: false }; net.position.set(0, 2.85, 0.4); hp.add(net);
      const bag = new THREE.Group(); bag.position.set(0.05, 2.62, 0.43); bag.rotation.z = 0.15; hp.add(bag); boxR(bag, 0.32, 0.42, 0.18, plain('#8a2a2a', 0.8), [0, 0, 0]); boxR(bag, 0.24, 0.16, 0.06, plain('#6a1a1a', 0.8), [0, -0.08, 0.11]);
      for (const dx of [-0.08, 0.08]) boxR(bag, 0.03, 0.42, 0.02, plain('#3a1a1a', 0.8), [dx, 0.2, -0.1]); }
    // grille du stade (barreaux espacés de 20 cm) + portail fermé, route et maisons derrière
    bars(g, -30, 30, -3.95, 2.2, 0.2, '#2a5a3a');
    plane(g, 70, 7, pbr(firstTex(['clean_asphalt', 'asphalt_02']), 70, 7, { tile: 4, tint: '#b8b4ae' }), [0, 0.004, -8.5], [-Math.PI / 2, 0, 0]);
    for (let x = -30; x < 30; x += 3.4) plane(g, 1.6, 0.12, glow('#e8e4da'), [x, 0.01, -8.5], [-Math.PI / 2, 0, 0]);
    plane(g, 70, 2.5, pbr(firstTex(['concrete_tiles', 'square_brick_paving']), 70, 2.5, { tile: 1.5, tint: '#d8d0c4' }), [0, 0.006, -12.8], [-Math.PI / 2, 0, 0]);
    facades(g, [[-12, -15, 0, 11], [2, -15.5, 0, 13], [16, -15, 0, 10]]);
    lamp(g, -6, -11.5); lamp(g, 7, -11.5); model(g, 'fire_hydrant', { pos: [3.5, 0, -11.8], h: 0.7 }); model(g, 'concrete_road_barrier', { pos: [-14, 0, -6.2], h: 0.8 });
    // buts de foot sur la pelouse, projecteurs, banc de touche, club-house et petite tribune côté caméra (+z)
    for (const z of [0.5, 20]) { const gl = new THREE.Group(); gl.position.set(8 + (z > 1 ? 0 : 0), 0, z); g.add(gl); }
    { const gl = new THREE.Group(); gl.position.set(11, 0, 4); gl.rotation.y = -Math.PI / 2; g.add(gl); const w = plain('#f4f4f4', 0.3);
      boxR(gl, 0.1, 2.0, 0.1, w, [-2.5, 1.0, 0]); boxR(gl, 0.1, 2.0, 0.1, w, [2.5, 1.0, 0]); boxR(gl, 5.1, 0.1, 0.1, w, [0, 2.0, 0]);
      const net = new THREE.Mesh(new THREE.BoxGeometry(5, 2, 1.4, 20, 8, 6), new THREE.MeshStandardMaterial({ color: '#ffffff', wireframe: true, transparent: true, opacity: 0.6 })); net.material.userData.outlineParameters = { visible: false }; net.position.set(0, 1, -0.7); gl.add(net); }
    for (const [x, z] of [[-16, -3], [16, -3], [-16, 18], [16, 18]]) { boxR(g, 0.3, 12, 0.3, plain('#9aa0a8', 0.4, 0.6), [x, 6, z]); const hd = new THREE.Group(); hd.position.set(x, 12, z); hd.rotation.y = z > 0 ? Math.PI : 0; g.add(hd);   // pylônes d'éclairage
      boxR(hd, 2.4, 1.2, 0.25, plain('#6a7078', 0.4, 0.6), [0, 0, 0.15], [-0.3, 0, 0]); for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.CircleGeometry(0.22, 12), glow('#f4f6ff')); b.position.set(-0.8 + (i % 3) * 0.8, -0.25 + Math.floor(i / 3) * 0.5, 0.3); b.rotation.x = -0.3; hd.add(b); } }
    { const db = new THREE.Group(); db.position.set(7.5, 0, 2.6); db.rotation.y = -0.6; g.add(db);   // banc de touche abrité
      boxR(db, 3, 0.08, 1.0, plain('#2a6ad8', 0.4), [0, 2.0, 0], [0.1, 0, 0]); boxR(db, 3, 2.0, 0.06, plain('#cfe6f2', 0.1, 0.1), [0, 1.0, -0.5]);
      for (const dx of [-1.45, 1.45]) boxR(db, 0.08, 2.0, 1.0, plain('#2a6ad8', 0.4), [dx, 1.0, 0]); boxR(db, 2.8, 0.45, 0.4, plain('#3a3a3a', 0.6), [0, 0.22, -0.25]); }
    { const cb = new THREE.Group(); cb.position.set(-4, 0, 9); cb.rotation.y = Math.PI; g.add(cb);
      const holes = [{ x: -3, y: 1.0, w: 1.6, h: 1.3 }, { x: 3, y: 1.0, w: 1.6, h: 1.3 }];
      wallWithHoles(cb, 12, 3.4, pbr(firstTex(['painted_brick', 'brick_wall_02', 'brick']), 12, 3.4, { tile: 2, tint: '#f2ece0' }), holes, [0, 0, 0], 0);
      plane(cb, 12, 3.4, plain('#2a3440', 0.3), [0, 1.7, -0.3]); boxR(cb, 1.2, 2.2, 0.08, plain('#2a6ad8', 0.4), [0, 1.1, 0.04]);
      plane(cb, 6, 0.8, label('STADE MUNICIPAL', { bg: '#1f4a2a', fg: '#ffffff' }), [0, 2.9, 0.05]); boxR(cb, 12.4, 0.25, 0.6, plain('#c8c0b0', 0.6), [0, 3.45, 0.2]);
      plane(cb, 0.9, 1.2, label('TOURNOI U14', { w: 300, h: 400, bg: '#ffd23a', fg: '#1a1a1a', font: 'bold 44px sans-serif' }), [-4.6, 1.5, 0.05]); }
    for (let k = 0; k < 4; k++) { boxR(g, 7, 0.4, 0.8, plain('#c8ccd2', 0.5), [6, 0.2 + k * 0.4, 7.5 + k * 0.8]); boxR(g, 7, 0.06, 0.8, plain(['#e8503a', '#f2b230', '#3a7ad8', '#4aa86a'][k], 0.5), [6, 0.42 + k * 0.4, 7.5 + k * 0.8]); }
    model(g, 'football', { pos: [1.8, 0, -0.9], h: 0.22 }); model(g, 'plastic_crate_01', { pos: [3.0, 0, 0.0], h: 0.35 }); model(g, 'metal_trash_can', { pos: [-4.6, 0, 2.2], h: 0.6 });
    for (let i = 0; i < 8; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.25, 10), plain('#ff7a1a', 0.6)); c.position.set(5 + i * 0.9, 0.12, -0.4 + (i % 2) * 0.5); c.castShadow = true; g.add(c); }
    const R = rng(12); trees(g, [[-18, -16], [-9, -18], [10, -18], [20, -16], [-20, 8], [20, 12], [-12, 16], [14, 20]], R);
    sun(g, '#ffe2b8', 4.0, [-12, 11, 9], 18); g.add(new THREE.HemisphereLight('#d6e6ff', '#7a8a60', 0.6));
    const extras = [[6.5, 1.5], [7.2, 1.0], [8.0, 2.2], [9.4, 0.4], [5.0, 3.2], [10.6, 3.0], [-5.5, -0.5], [-6.2, 0.4], [-8.5, 2.0], [4.0, 8.1, 0.45], [5.2, 8.9, 0.85], [7.4, 8.1, 0.45], [8.6, 9.7, 1.25], [-11, -8.0], [-10.3, -8.4]];
    return { real: true, hdri: firstHdri(['stadium_01', 'kloofendal_48d_partly_cloudy_puresky', 'autumn_hockey']), env: 1.0, skyBg: true, room: null, sky: [],
      slots: SLOTS3.stadium_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: false, mood: 'real', exposure: 0.85, grade: { tintH: [-0.1, -0.01, 0.1], sat: [1.18, 1.18, 1.18] } };
  },

  // ------------------------------------------------------------------ cuisine de la maison (table, lustre, plan de travail, fenêtre sur le jardin)
  kitchen_real(g) {
    const w = 5.4, d = 5.0, h = 2.6;
    plane(g, w, d, pbr(firstTex(['floor_tiles_06', 'interior_tiles', 'floor_tiles_02']), w, d, { tile: 1.2, tint: '#efe4d2', rough: 0.35 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#fbf8f2', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    const W = (W2) => wallM(['painted_plaster_wall', 'plastered_wall', 'plaster'], W2, h, '#f4f0e6');
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    wallWithHoles(back, w, h, W(w), [{ x: 0.5, y: 1.1, w: 1.3, h: 1.0 }], [0, 0, 0], 0);
    for (const [x, y, ww, hh] of [[0.5, 1.1, 1.4, 0.06], [0.5, 2.1, 1.4, 0.06], [-0.15, 1.6, 0.06, 1.0], [1.15, 1.6, 0.06, 1.0], [0.5, 1.6, 0.045, 1.0]]) boxR(back, ww, hh, 0.12, plain('#f4f4f2', 0.4), [x, y, 0]);
    plane(back, 1.3, 1.0, plain('#9ccbe8', 0.2), [0.5, 1.6, -0.3]);   // jardin flou derrière
    // plan de travail + meubles bas / hauts + crédence carrelée + évier + four
    plane(back, w, 0.6, pbr(firstTex(['square_tiled_wall', 'rounded_square_tiled_wall', 'long_white_tiles']), w, 0.6, { tile: 0.6, tint: '#d8ecf0', rough: 0.2 }), [0, 1.2, 0.01]);
    boxR(g, w - 0.1, 0.88, 0.62, plain('#5a8a6a', 0.55), [0, 0.44, -d / 2 + 0.32]); boxR(g, w - 0.06, 0.05, 0.66, plain('#d8c8a8', 0.35), [0, 0.9, -d / 2 + 0.33]);
    for (let x = -w / 2 + 0.35; x < w / 2; x += 0.6) { boxR(g, 0.56, 0.8, 0.02, plain('#6a9a7a', 0.5), [x, 0.44, -d / 2 + 0.64]); boxR(g, 0.12, 0.02, 0.03, plain('#c8c8c8', 0.3, 0.8), [x, 0.75, -d / 2 + 0.66]); }
    for (const x of [-2.0, -1.4, 1.6, 2.2]) { boxR(g, 0.56, 0.7, 0.36, plain('#6a9a7a', 0.5), [x, 1.95, -d / 2 + 0.18]); }
    boxR(g, 0.6, 0.08, 0.4, plain('#c8ccd2', 0.2, 0.8), [0.5, 0.92, -d / 2 + 0.3]);
    model(g, 'electric_stove', { pos: [-1.2, 0, -d / 2 + 0.35], h: 0.92 }) || boxR(g, 0.6, 0.92, 0.6, plain('#e8e8e8', 0.3), [-1.2, 0.46, -d / 2 + 0.35]);
    { const fr = new THREE.Group(); fr.position.set(w / 2 - 0.4, 0, -d / 2 + 0.4); g.add(fr); boxR(fr, 0.7, 1.85, 0.65, plain('#f0f0ee', 0.3), [0, 0.925, 0]);
      boxR(fr, 0.03, 0.4, 0.04, plain('#9a9a9a', 0.3, 0.8), [-0.28, 1.3, 0.34]); for (let i = 0; i < 6; i++) boxR(fr, 0.08 + (i % 3) * 0.03, 0.08, 0.01, plain(['#e03a2e', '#ffd23a', '#2a6ad8', '#3ab86a'][i % 4], 0.6), [-0.15 + (i % 3) * 0.12, 1.1 + Math.floor(i / 3) * 0.2, 0.33]);
      plane(fr, 0.22, 0.3, label('LOU', { w: 128, h: 170, bg: '#fff', fg: '#e03a8a', font: 'bold 40px Caveat, sans-serif' }), [0.12, 1.5, 0.33]); }
    model(g, 'jug_01', { pos: [1.0, 0.93, -d / 2 + 0.3], h: 0.22 }); model(g, 'food_apple_01', { pos: [-0.3, 0.93, -d / 2 + 0.3], h: 0.08 }); model(g, 'potted_plant_04', { pos: [0.1, 1.15, -d / 2 + 0.12], h: 0.3 });
    // table + chaises (entre les persos et le plan de travail), lustre au-dessus (on s'y cogne à 30 ans)
    model(g, 'dining_table', { pos: [0.3, 0, -0.95], h: 0.76 }) || boxR(g, 1.4, 0.76, 0.85, plain('#a8784a', 0.5), [0.3, 0.38, -0.95]);
    for (const [x, z, r] of [[-0.55, -0.95, Math.PI / 2], [1.15, -0.95, -Math.PI / 2], [0.3, -1.6, 0]]) model(g, 'dining_chair_02', { pos: [x, 0, z], rotY: r, h: 0.85 });
    plane(g, 0.9, 0.5, std(canvasTex(256, 140, (c, W2, H2) => { c.fillStyle = '#f4e8d0'; c.fillRect(0, 0, W2, H2); c.strokeStyle = '#d84a3a'; c.lineWidth = 6; for (let i = 0; i < 8; i++) { c.beginPath(); c.moveTo(i * 36, 0); c.lineTo(i * 36, H2); c.stroke(); c.beginPath(); c.moveTo(0, i * 22); c.lineTo(W2, i * 22); c.stroke(); } }), 0.9), [0.3, 0.775, -0.95], [-Math.PI / 2, 0, 0]);
    model(g, 'tea_set_01', { pos: [0.1, 0.77, -0.9], h: 0.15 }); model(g, 'croissant', { pos: [0.55, 0.77, -1.0], h: 0.05 });
    { const L = new THREE.Group(); L.position.set(0.3, h, -0.95); g.add(L); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.7, 4), plain('#222', 0.5)); c.position.y = -0.35; L.add(c);
      const sh = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.24, 20, 1, true), plain('#e8a030', 0.6)); sh.position.y = -0.8; sh.material.side = THREE.DoubleSide; L.add(sh);
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), glow('#fff2c8')); b.position.y = -0.86; L.add(b); point(g, '#ffd8a0', 1.5, 5, [0.3, h - 0.95, -0.95]); }
    // murs latéraux + mur côté caméra (porte, calendrier, horloge, dessins de Lou, étagère à épices)
    plane(g, d, h, W(d), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, W(d), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr); plane(fr, w, h, W(w), [0, h / 2, 0]);
    boxR(fr, 0.9, 2.05, 0.05, plain('#b88a5e', 0.55), [1.6, 1.025, 0.03]); boxR(fr, 0.05, 0.05, 0.12, plain('#c8c8c8', 0.3, 0.8), [1.25, 1.0, 0.08]);
    plane(fr, 0.5, 0.7, label('DÉCEMBRE', { w: 256, h: 360, bg: '#fff', fg: '#d8382a', font: 'bold 40px sans-serif', y: 40 }), [-0.4, 1.6, 0.02]);
    model(g, 'wall_clock', { pos: [0.6, 2.0, d / 2 - 0.04], rotY: Math.PI, h: 0.35 });
    for (let i = 0; i < 3; i++) plane(fr, 0.32, 0.24, std(canvasTex(160, 120, (c, W2, H2) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W2, H2); c.strokeStyle = ['#e03a8a', '#2a6ad8', '#3ab86a'][i]; c.lineWidth = 6; c.beginPath(); c.arc(50, 60, 26, 0, 7); c.stroke(); c.beginPath(); c.moveTo(90, 100); c.lineTo(110, 30); c.lineTo(140, 100); c.stroke(); }), 0.9), [-1.6 + i * 0.4, 1.3 + (i % 2) * 0.1, 0.02], [0, 0, (i - 1) * 0.08]);
    boxR(g, 0.06, 0.04, 1.1, plain('#a8784a', 0.6), [-w / 2 + 0.12, 1.5, 0.5]); for (let i = 0; i < 7; i++) boxR(g, 0.06, 0.12, 0.06, plain(['#e03a2e', '#ffd23a', '#3ab86a', '#f4f4f4'][i % 4], 0.6), [-w / 2 + 0.12, 1.58, 0.05 + i * 0.15]);
    model(g, 'potted_plant_02', { pos: [-w / 2 + 0.4, 0, d / 2 - 0.4], h: 1.1 }); model(g, 'wicker_basket_01', { pos: [w / 2 - 0.4, 0, 1.4], h: 0.35 });
    sun(g, '#ffe8c8', 2.6, [2.5, 4, -9], 5); point(g, '#fff6ee', 1.2, 7, [0, h - 0.3, 1.0]); g.add(new THREE.AmbientLight('#f2f4ff', 0.5));
    plane(g, 1.0, 0.7, std(canvasTex(300, 210, (c, W2, H2) => { c.fillStyle = '#6a4a2a'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#9ac8e8'; c.fillRect(14, 14, W2 - 28, H2 - 28); c.fillStyle = '#3a8a4a'; c.fillRect(14, 120, W2 - 28, 76); c.fillStyle = '#f4f4f4'; for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(80 + i * 70, 110, 20, 0, 7); c.fill(); } }), 0.8), [w / 2 - 0.01, 1.6, -0.6], [0, -Math.PI / 2, 0]);
    model(g, 'vintage_cabinet_01', { pos: [w / 2 - 0.3, 0, 1.3], rotY: -Math.PI / 2, h: 1.7 });
    model(g, 'island_tree_01', { pos: [3, -1.5, -9], h: 7, tint: '#ffb070' });
    return { real: true, hdri: firstHdri(['residential_garden', 'pretoria_gardens', 'hotel_room']), env: 0.8, room: { w, d, h }, sky: [],
      slots: SLOTS3.kitchen_real, seated: {}, faceOpp: {}, extras: [], interior: true, mood: 'real', exposure: 0.85, grade: { tintH: [-0.22, -0.01, 0.2], sat: [1.65, 1.65, 1.7] } };
  },

  // ------------------------------------------------------------------ atelier de Papi (garage d'horloger : établi, mille horloges, étagères, voiture bâchée)
  workshop_real(g) {
    const w = 5.4, d = 5.2, h = 2.7;
    plane(g, w, d, pbr(firstTex(['concrete_floor', 'brushed_concrete', 'painted_concrete']), w, d, { tile: 2, tint: '#c8c0b4', rough: 0.7 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#d8d2c8', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    const W = (W2) => wallM(['painted_brick', 'concrete_block_wall', 'brick_wall_04'], W2, h, '#f6ecdc');
    plane(g, w, h, W(w), [0, h / 2, -d / 2]); plane(g, d, h, W(d), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, W(d), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr); plane(fr, w, h, W(w), [0, h / 2, 0]);
    for (let i = 0; i < 8; i++) boxR(fr, 4.0, 0.26, 0.04, plain('#8a949c', 0.5, 0.5), [-0.6, 0.2 + i * 0.29, 0.03]);   // porte de garage basculante
    // établi + lampe + loupe + petites pièces + réveils en réparation
    const bw = new THREE.Group(); bw.position.set(-0.2, 0, -d / 2 + 0.45); g.add(bw);
    boxR(bw, 2.6, 0.08, 0.8, plain('#8a6440', 0.6), [0, 0.92, 0]); for (const dx of [-1.2, 1.2]) for (const dz of [-0.32, 0.32]) boxR(bw, 0.08, 0.92, 0.08, plain('#6a4a2a', 0.6), [dx, 0.46, dz]);
    boxR(bw, 2.5, 0.6, 0.6, plain('#7a5a3a', 0.6), [0, 0.35, -0.05]); for (let i = 0; i < 4; i++) boxR(bw, 0.55, 0.12, 0.02, plain('#9a7a5a', 0.6), [-0.9 + i * 0.6, 0.5, 0.26]);
    model(bw, 'desk_lamp_arm_01', { pos: [0.95, 0.96, -0.1], h: 0.5 }); model(bw, 'magnifying_glass_01', { pos: [0.3, 0.96, 0.1], h: 0.05 }); model(bw, 'pocket_watch', { pos: [-0.2, 0.96, 0.15], h: 0.04 });
    model(bw, 'alarm_clock_01', { pos: [-0.6, 0.96, 0.05], h: 0.16 }); model(bw, 'alarm_clock_01', { pos: [0.6, 0.96, -0.15], rotY: 0.6, h: 0.13 }); model(bw, 'metal_toolbox', { pos: [-1.0, 0.96, -0.15], h: 0.25 });
    const R = rng(5); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.01 + R() * 0.012, 0.01 + R() * 0.012, 0.004, 10), plain(R() < 0.5 ? '#d8b860' : '#c8ccd2', 0.3, 0.9)); m.position.set(-0.5 + R() * 1.0, 0.965, -0.2 + R() * 0.45); bw.add(m); }
    point(g, '#ffe0a8', 1.4, 3, [0.75, 1.5, -d / 2 + 0.5]);
    // panneau d'outils + mur d'horloges
    plane(g, 2.4, 0.9, std(canvasTex(512, 200, (c, W2, H2) => { c.fillStyle = '#c8a878'; c.fillRect(0, 0, W2, H2); c.fillStyle = 'rgba(0,0,0,0.25)'; for (let y = 10; y < H2; y += 20) for (let x = 10; x < W2; x += 20) c.fillRect(x, y, 3, 3);
      c.strokeStyle = '#3a3a3a'; c.lineWidth = 8; c.lineCap = 'round'; for (let i = 0; i < 9; i++) { const x = 40 + i * 52; c.beginPath(); c.moveTo(x, 40); c.lineTo(x + (i % 2 ? 10 : -6), 150); c.stroke(); } }), 0.8), [-0.2, 1.65, -d / 2 + 0.02]);
    for (let i = 0; i < 14; i++) { const r = 0.12 + R() * 0.13, x = -2.4 + (i % 7) * 0.7 + R() * 0.15, y = 2.15 + Math.floor(i / 7) * 0.3 - (i % 2) * 0.1; if (Math.abs(x + 0.2) < 1.3 && y < 2.2) continue;
      const m = new THREE.Mesh(new THREE.CircleGeometry(r, 24), transparentStd(clockFace(i))); m.position.set(x, y, -d / 2 + 0.03); g.add(m); }
    for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 24), transparentStd(clockFace(20 + i))); m.position.set(-w / 2 + 0.03, 1.4 + (i % 2) * 0.45, -1.6 + Math.floor(i / 2) * 0.55); m.rotation.y = Math.PI / 2; g.add(m); }
    // étagères chargées, voiture bâchée, cartons, vélo d'enfant
    model(g, 'steel_frame_shelves_01', { pos: [w / 2 - 0.35, 0, -1.2], rotY: -Math.PI / 2, h: 2.0 }); model(g, 'cardboard_box_01', { pos: [w / 2 - 0.4, 1.0, -1.0], h: 0.3 });
    model(g, 'cardboard_box_01', { pos: [w / 2 - 0.45, 0, 0.6], h: 0.45 }); model(g, 'cardboard_box_01', { pos: [w / 2 - 0.5, 0.45, 0.65], rotY: 0.4, h: 0.35 });
    model(g, 'vintage_cabinet_01', { pos: [-w / 2 + 0.3, 0, 1.4], rotY: Math.PI / 2, h: 1.8 }); model(g, 'drawer_cabinet', { pos: [1.7, 0, -d / 2 + 0.35], h: 1.1 }); model(g, 'WoodenChair_01', { pos: [0.1, 0, -1.3], rotY: 0.3, h: 0.9 }); model(g, 'vintage_suitcase', { pos: [1.6, 0, 1.9], h: 0.35 }); model(g, 'Barrel_01', { pos: [-w / 2 + 0.4, 0, -0.2], h: 0.85 });
    boxR(g, 0.05, 0.02, 1.0, plain('#444', 0.5), [0.0, h - 0.04, -0.6]); { const t = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.05, 0.12), glow('#f4fbff')); t.position.set(0, h - 0.08, -0.6); g.add(t); }
    point(g, '#eef4ff', 2.2, 7, [0, h - 0.3, -0.4]); point(g, '#ffe8c8', 1.0, 6, [0, 1.8, 1.8]); g.add(new THREE.AmbientLight('#f2ece4', 0.6));
    return { real: true, hdri: firstHdri(['small_empty_room_3', 'photo_studio_loft_hall', 'hotel_room']), env: 0.6, room: { w, d, h }, sky: [],
      slots: SLOTS3.workshop_real, seated: {}, faceOpp: {}, extras: [], interior: true, mood: 'real', grade: { sat: [1.25, 1.22, 1.2] } };
  },

  // ------------------------------------------------------------------ parc (jour) : grand toboggan, balançoires, bancs, lac, arbres
  park_real(g) { return park(g, false); },
  // ------------------------------------------------------------------ parc la nuit : course aux lampions, lac, bois, tour en fer fermée par une grille
  park_night_real(g) { return park(g, true); },

  // ------------------------------------------------------------------ club de pétanque (terrain de gravier, club-house et sa photo de 1968, platanes)
  petanque_real(g) {
    ground(g, ['sparse_grass', 'grass_path_2', 'grass_ground'], 60, '#c8c090', 3);
    plane(g, 14, 6, pbr(firstTex(['concrete_floor', 'brushed_concrete', 'asphalt_02']), 14, 6, { tile: 1.5, tint: '#e2cfa8', rough: 1 }), [0, 0.006, -1.0], [-Math.PI / 2, 0, 0]);
    for (const [x, z, L, r] of [[0, -4.0, 14, 0], [0, 2.0, 14, 0], [-7, -1, 6, Math.PI / 2], [7, -1, 6, Math.PI / 2]]) boxR(g, L, 0.18, 0.1, plain('#8a6440', 0.7), [x, 0.09, z], [0, r, 0]);
    const R = rng(3), boule = new THREE.SphereGeometry(0.04, 14, 10);
    for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(boule, plain('#9aa0a8', 0.25, 0.95)); m.position.set(-1.5 + R() * 3, 0.04, -1.8 + R() * 1.6); m.castShadow = true; g.add(m); }
    { const m = new THREE.Mesh(new THREE.SphereGeometry(0.016, 10, 8), plain('#f2c12e', 0.5)); m.position.set(0.2, 0.016, -1.3); g.add(m); }
    // club-house (crépi, volets, tuiles) : porte, enseigne, panneau des tournois, photo de 1968 au mur (wall_p)
    const ch = new THREE.Group(); ch.position.set(-1.0, 0, -5.4); g.add(ch);
    wallWithHoles(ch, 10, 3.2, pbr(firstTex(['plastered_wall', 'patterned_plaster_wall', 'painted_plaster_wall']), 10, 3.2, { tile: 2.2, tint: '#f2dcb0' }), [{ x: 2.6, y: 1.0, w: 1.2, h: 1.2 }, { x: -3.4, y: 1.0, w: 1.2, h: 1.2 }], [0, 0, 0], 0);
    plane(ch, 10, 3.2, plain('#3a3028', 0.5), [0, 1.6, -0.3]);
    for (const x of [2.6, -3.4]) for (const s of [-1, 1]) boxR(ch, 0.55, 1.25, 0.05, plain('#3a7a8a', 0.5), [x + s * 0.9, 1.62, 0.05]);
    boxR(ch, 1.0, 2.1, 0.06, plain('#8a5a2a', 0.5), [0.0, 1.05, 0.03]); { const roof = new THREE.Mesh(new THREE.BoxGeometry(10.6, 0.15, 2.2), pbr(firstTex(['roof_tiles', 'ceramic_roof_01']), 10.6, 2.2, { tile: 1.2, tint: '#e0a080' })); roof.position.set(0, 3.45, 0.4); roof.rotation.x = 0.35; roof.castShadow = true; ch.add(roof); }
    plane(ch, 5, 0.7, label('CLUB DE PÉTANQUE', { bg: '#f4ead2', fg: '#1a3a6a', font: 'bold 92px serif' }), [0, 2.75, 0.05]);
    plane(ch, 0.9, 1.1, std(canvasTex(300, 360, (c, W2, H2) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#c0302a'; c.fillRect(0, 0, W2, 70); c.fillStyle = '#fff'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText('TOURNOI', W2 / 2, 50);
      c.fillStyle = '#333'; c.font = '26px sans-serif'; ['Samedi 14 h', 'Doublettes', 'Buvette'].forEach((t, i) => c.fillText(t, W2 / 2, 130 + i * 50)); }), 0.6), [1.2, 1.5, 0.05]);
    { const ph = new THREE.Group(); ph.position.set(-1.45, 1.55, 0.06); ch.add(ph); boxR(ph, 0.9, 0.7, 0.04, plain('#5a3a1a', 0.5), [0, 0, 0]);   // photo noir et blanc « Course du village, 1968 »
      plane(ph, 0.78, 0.58, std(canvasTex(320, 240, (c, W2, H2) => { c.fillStyle = '#d8d4c8'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#6a6a64'; c.fillRect(0, 150, W2, 90);
        for (let i = 0; i < 7; i++) { const x = 30 + i * 42, y = i === 3 ? 92 : 100; c.fillStyle = '#f2f0ea'; c.beginPath(); c.arc(x, y, 15, 0, 7); c.fill(); c.strokeStyle = '#2a2a2a'; c.lineWidth = 3; c.stroke(); c.fillStyle = i === 3 ? '#fafaf6' : '#4a4a48'; c.fillRect(x - 14, y + 15, 28, 50); }
        c.fillStyle = '#e8c860'; c.beginPath(); c.arc(156, 128, 7, 0, 7); c.fill(); c.fillStyle = '#2a2a2a'; c.font = 'italic 20px serif'; c.textAlign = 'center'; c.fillText('Course du village, 1968', W2 / 2, 230); }), 0.8), [0, 0, 0.025]); }
    // tables de buvette, bancs, platanes, lampadaires, vélo, panneau
    model(g, 'outdoor_table_chair_set_01', { pos: [4.5, 0, -3.6], h: 0.9 }); model(g, 'outdoor_table_chair_set_01', { pos: [-5.5, 0, 3.6], rotY: 1.2, h: 0.9 });
    bench(g, 3.2, 2.6, Math.PI); bench(g, -3.8, -3.4, 0); model(g, 'metal_trash_can', { pos: [5.8, 0, 2.6], h: 0.6 }); model(g, 'Barrel_01', { pos: [-5.0, 0, -4.6], h: 0.8 });
    trees(g, [[-7.5, -6.5, 1.3], [7.0, -6.8, 1.3], [-9, 4, 1.2], [8.5, 5, 1.2], [0, 8, 1.1], [-14, -10], [14, -9]], R, '#ffc890', 7);
    lamp(g, 6.4, -1.0); lamp(g, -6.8, 1.2); facades(g, [[-4, -20, 0, 10], [12, -19, -0.2, 9]]);
    sun(g, '#ffe4c0', 3.0, [-10, 9, 8], 16); g.add(new THREE.HemisphereLight('#d8e4ff', '#8a7a60', 0.65));
    const extras = [[1.4, -2.4], [2.1, -2.0], [-2.2, -2.3], [-2.8, -1.6], [3.2, -1.2], [4.6, -3.0, 0, 'sit'], [5.0, -4.1], [-3.4, 0.8], [-4.4, 3.0], [-5.8, 4.3]];
    return { real: true, hdri: firstHdri(['autumn_park', 'residential_garden', 'kloofendal_48d_partly_cloudy_puresky']), env: 0.95, skyBg: true, room: null, sky: [],
      slots: SLOTS3.petanque_real, seated: {}, faceOpp: {}, extras: extras.map(e => e.slice(0, 2)), extrasStand: true, interior: false, mood: 'real', grade: { tintH: [-0.09, -0.01, 0.08] } };
  },

  // ------------------------------------------------------------------ fête foraine de Noël (grand huit, grande roue, manège des escargots, stands, guirlandes)
  fair_real(g) {
    ground(g, ['clean_asphalt', 'asphalt_02'], 80, '#c8c0b8', 4);
    // grand huit derrière (rails rouges sur pylônes blancs), grande roue à droite
    { const pts = []; for (let i = 0; i <= 80; i++) { const u = i / 80; pts.push(new THREE.Vector3(-22 + u * 30, 4 + 9 * Math.abs(Math.sin(u * Math.PI * 2.2)) + 3 * Math.sin(u * 9), -18 + 4 * Math.sin(u * 6))); }
      const cv = new THREE.CatmullRomCurve3(pts); for (const off of [-0.5, 0.5]) { const tb = new THREE.Mesh(new THREE.TubeGeometry(cv, 240, 0.12, 8), plain('#d8302a', 0.35, 0.4)); tb.position.x = off * 0.0; tb.position.z = off; tb.castShadow = true; g.add(tb); }
      for (let i = 0; i <= 80; i += 4) { const p = pts[i]; boxR(g, 0.2, p.y, 0.2, plain('#f2f2f0', 0.4, 0.3), [p.x, p.y / 2, p.z]); }
      for (let i = 30; i < 36; i++) { const p = pts[i]; boxR(g, 1.0, 0.6, 1.2, plain(['#2a6ad8', '#ffd23a'][i % 2], 0.4), [p.x, p.y + 0.5, p.z]); } }
    { const fw = new THREE.Group(); fw.position.set(14, 0, -14); g.add(fw); const Rw = 8;
      const rim = new THREE.Mesh(new THREE.TorusGeometry(Rw, 0.15, 8, 64), plain('#f2f2f0', 0.4, 0.4)); rim.position.y = Rw + 1.5; fw.add(rim);
      for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, Rw, 5), plain('#f2f2f0', 0.4)); sp.position.set(Math.cos(a) * Rw / 2, Rw + 1.5 + Math.sin(a) * Rw / 2, 0); sp.rotation.z = a - Math.PI / 2; fw.add(sp);
        boxR(fw, 1.0, 1.0, 1.0, plain(['#e03a2e', '#ffd23a', '#2a6ad8', '#3ab86a'][i % 4], 0.45), [Math.cos(a) * Rw, Rw + 1.5 + Math.sin(a) * Rw - 0.7, 0]);
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), glow('#fff2c0')); b.position.set(Math.cos(a) * Rw, Rw + 1.5 + Math.sin(a) * Rw, 0.2); fw.add(b); }
      for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.25, Rw + 2.5, 8), plain('#f2f2f0', 0.4)); leg.position.set(s * 2.2, (Rw + 1.5) / 2, 0); leg.rotation.z = s * 0.25; fw.add(leg); } }
    // toise « 1,40 m » à l'entrée du grand huit (queue) + guérite à tickets
    { const tq = new THREE.Group(); tq.position.set(-1.6, 0, -1.9); g.add(tq); boxR(tq, 0.12, 1.9, 0.12, plain('#ffd23a', 0.4), [0, 0.95, 0]); boxR(tq, 0.7, 0.06, 0.06, plain('#e03a2e', 0.4), [0.35, 1.4, 0]);
      plane(tq, 0.6, 0.8, label('1,40 m', { w: 256, h: 340, bg: '#e03a2e', fg: '#ffffff', font: 'bold 70px sans-serif' }), [0, 1.85, 0.07]); }
    { const tb = new THREE.Group(); tb.position.set(-3.6, 0, -3.0); g.add(tb); boxR(tb, 1.6, 2.2, 1.4, plain('#e03a2e', 0.5), [0, 1.1, 0]); boxR(tb, 1.0, 0.6, 0.05, plain('#cfe6f2', 0.1), [0, 1.4, 0.71]);
      plane(tb, 1.7, 0.4, label('TICKETS', { w: 512, h: 120, bg: '#ffd23a', fg: '#d8302a', font: 'bold 80px sans-serif' }), [0, 2.35, 0.72]); }
    for (let i = 0; i < 10; i++) boxR(g, 0.05, 1.0, 0.05, plain('#c8ccd2', 0.3, 0.8), [-1.0 - i * 0.6, 0.5, -1.4]); boxR(g, 5.6, 0.05, 0.05, plain('#c8ccd2', 0.3, 0.8), [-3.7, 1.0, -1.4]);
    // stands à rayures (tir, barbe à papa, vin chaud) à droite, peluches géantes
    const stand = (x, z, r, txt, c1, c2) => { const s = new THREE.Group(); s.position.set(x, 0, z); s.rotation.y = r; g.add(s);
      boxR(s, 2.6, 1.0, 1.0, plain(c1, 0.5), [0, 0.5, 0]); boxR(s, 2.6, 0.06, 1.1, plain('#f4f4f4', 0.4), [0, 1.02, 0.02]);
      for (const dx of [-1.25, 1.25]) boxR(s, 0.08, 2.5, 0.08, plain('#f4f4f4', 0.4), [dx, 1.25, 0.45]);
      boxR(s, 2.6, 2.5, 0.05, plain(c2, 0.5), [0, 1.25, -0.5]);
      const aw = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.05, 1.3), std(canvasTex(256, 64, (c, W2, H2) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#ffffff' : c1; c.fillRect(i * 32, 0, 32, H2); } }), 0.6)); aw.position.set(0, 2.6, 0.25); aw.rotation.x = 0.3; aw.castShadow = true; s.add(aw);
      plane(s, 2.4, 0.45, label(txt, { w: 640, h: 120, bg: '#1a1a3a', fg: '#ffd23a', font: 'bold 70px sans-serif' }), [0, 2.2, -0.46]);
      for (let k = 0; k < 6; k++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), plain(['#ff7ab8', '#7ad8ff', '#ffd23a', '#9aff7a'][k % 4], 0.9)); p.position.set(-1.0 + k * 0.4, 1.5 + (k % 2) * 0.35, -0.4); s.add(p); } return s; };
    stand(3.2, -2.4, -0.3, 'TIR', '#2a6ad8', '#f2d23a'); stand(6.4, -0.6, -0.8, 'BARBE À PAPA', '#e04a8a', '#7ad8ff'); stand(-6.6, 1.0, 0.9, 'VIN CHAUD', '#8a2a2a', '#f2e0c0'); stand(5.4, 5.4, Math.PI + 0.4, 'CHURROS', '#f08a24', '#ffffff');
    // manège des escargots (plateau tournant)
    { const mg = new THREE.Group(); mg.position.set(-4.5, 0, 4.6); g.add(mg); boxR(mg, 0.1, 2.6, 0.1, plain('#f4f4f4', 0.4), [0, 1.3, 0]);
      const base = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 2.1, 0.3, 32), plain('#f2d23a', 0.5)); base.position.y = 0.15; mg.add(base);
      const top = new THREE.Mesh(new THREE.ConeGeometry(2.3, 0.9, 32), std(canvasTex(256, 64, (c, W2, H2) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? '#e03a2e' : '#ffffff'; c.fillRect(i * 16, 0, 16, H2); } }), 0.6)); top.position.y = 3.0; mg.add(top);
      const ring = new THREE.Group(); mg.add(ring); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, sn = new THREE.Group(); sn.position.set(Math.cos(a) * 1.4, 0.3, Math.sin(a) * 1.4); sn.rotation.y = -a; ring.add(sn);
        const shell = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.12, 10, 18), plain(['#3ab86a', '#ff7ab8', '#2a6ad8'][i % 3], 0.5)); shell.position.y = 0.35; shell.rotation.y = Math.PI / 2; sn.add(shell); boxR(sn, 0.18, 0.12, 0.6, plain('#f2c890', 0.6), [0, 0.1, 0]); }
      mg.userData.ring = ring; g.userData.carousel = ring; }
    // guirlandes, sapin décoré, lampadaires, cadeaux
    stringLights(g, [-8, 3.6, -1.5], [8, 3.6, -1.5], 26, 0.6); stringLights(g, [-8, 3.4, 3], [8, 3.4, 3], 26, 0.5); stringLights(g, [-6, 3.3, -6], [7, 3.6, -6], 22, 0.7);
    { const tr = new THREE.Group(); tr.position.set(1.0, 0, 7.5); g.add(tr); for (let k = 0; k < 4; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(1.6 - k * 0.32, 1.4, 16), plain('#1f6a3a', 0.8)); c.position.y = 0.9 + k * 0.85; c.castShadow = true; tr.add(c); }
      for (let i = 0; i < 24; i++) { const a = i * 2.4, y = 0.6 + (i / 24) * 3.2, r = 1.5 * (1 - (y - 0.4) / 3.8) + 0.1; const b = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), glow(['#ff4a4a', '#ffd84a', '#5ab4ff'][i % 3])); b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); tr.add(b); }
      const st = new THREE.Mesh(new THREE.OctahedronGeometry(0.25), glow('#ffd84a')); st.position.y = 4.4; tr.add(st); }
    lamp(g, -8, -4); lamp(g, 8.5, -4); lamp(g, -8, 7); model(g, 'metal_trash_can', { pos: [2.2, 0, 1.6], h: 0.6 });
    facades(g, [[-30, -32, 0.2, 14], [30, -30, -0.3, 12]]);
    const R = rng(21); trees(g, [[-20, -8], [-24, 6], [22, 4], [24, 16], [-14, 18]], R);
    sun(g, '#ffe6c4', 3.4, [-10, 10, 9], 20); g.add(new THREE.HemisphereLight('#d8e6ff', '#8a7a70', 0.6));
    const extras = [[-2.2, -1.9], [-2.8, -1.8], [-3.4, -1.9], [-4.0, -1.8], [-4.6, -1.9], [2.6, -1.4], [3.4, -1.3], [5.4, 0.2], [6.0, 0.6], [-5.8, 1.8], [-6.2, 2.5], [-2.8, 3.0], [-2.3, 3.4],
      [1.6, 4.2], [2.3, 4.0], [3.8, 3.0], [-0.6, -4.5], [0.4, -4.8], [4.6, -4.2]];
    return { real: true, hdri: firstHdri(['kloofendal_48d_partly_cloudy_puresky', 'autumn_park', 'qwantani_afternoon_puresky']), env: 1.0, skyBg: true, room: null, sky: [],
      slots: SLOTS3.fair_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: false, mood: 'real', grade: { sat: [1.25, 1.22, 1.2] },
      tick: (t) => { if (g.userData.carousel) g.userData.carousel.rotation.y = t * 0.9; } };
  },

  // ------------------------------------------------------------------ boulangerie de M. Kader (comptoir vitré, pains, viennoiseries, vitrine sur la rue)
  bakery_real(g) {
    const w = 5.6, d = 5.0, h = 2.9;
    plane(g, w, d, pbr(firstTex(['marble_mosaic_tiles', 'floor_tiles_04', 'marble_tiles']), w, d, { tile: 1.2, tint: '#f2e6d4', rough: 0.3 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#fbf6ec', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    const W = (W2, t = '#f4efe6') => wallM(['painted_plaster_wall', 'plastered_wall', 'plaster'], W2, h, t);
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back); plane(back, w, h, W(w), [0, h / 2, 0]);
    // étagères à pain (baguettes debout dans des paniers, boules, pains) derrière le comptoir
    for (let k = 0; k < 3; k++) boxR(back, 3.6, 0.05, 0.4, plain('#8a6440', 0.6), [-0.3, 0.9 + k * 0.5, 0.2]);
    const R = rng(8), bread = plain('#d89a4a', 0.7), crust = plain('#b8742a', 0.7);
    for (let k = 0; k < 3; k++) for (let i = 0; i < 9; i++) { const x = -1.95 + i * 0.41, y = 0.95 + k * 0.5;
      if (k === 2) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 8), i % 2 ? bread : crust); b.scale.set(1, 0.6, 1); b.position.set(x, y + 0.08, 0.22); b.castShadow = true; back.add(b); }
      else { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.3, 4, 8), i % 2 ? bread : crust); b.rotation.z = Math.PI / 2; b.position.set(x, y + 0.06, 0.22); back.add(b); } }
    { const bk = new THREE.Group(); bk.position.set(2.0, 0, 0.3); back.add(bk); model(bk, 'wicker_basket_01', { pos: [0, 0, 0], h: 0.5 }); for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.75, 4, 8), crust); b.position.set(-0.12 + (i % 3) * 0.12, 0.65, -0.08 + Math.floor(i / 3) * 0.08); b.rotation.z = (R() - 0.5) * 0.3; bk.add(b); } }
    plane(back, 1.4, 0.9, std(canvasTex(420, 270, (c, W2, H2) => { c.fillStyle = '#20302a'; c.fillRect(0, 0, W2, H2); c.strokeStyle = '#8a6440'; c.lineWidth = 14; c.strokeRect(0, 0, W2, H2); c.fillStyle = '#f4f0e6'; c.font = 'bold 34px Caveat, cursive'; c.textAlign = 'left';
      ['Baguette ....... 1,20', 'Croissant ...... 1,30', 'Pain au choc. ... 1,40', 'Chocolatine ;) ... 1,40', 'Sucette ........ 0,50'].forEach((t, i) => c.fillText(t, 26, 52 + i * 44)); }), 0.9), [0.4, 2.35, 0.02]);
    plane(back, 3.6, 0.5, label('BOULANGERIE · KADER', { w: 1200, h: 160, bg: '#7a2a2a', fg: '#ffe6b0', font: 'bold 90px serif' }), [-0.3, 2.62, 0.03]);
    // comptoir vitré + vitrine de viennoiseries et gâteaux + caisse
    { const ct = new THREE.Group(); ct.position.set(-0.2, 0, -0.12); g.add(ct);
      boxR(ct, 3.6, 0.95, 0.6, plain('#f2ece0', 0.4), [0, 0.475, 0]); boxR(ct, 3.6, 0.06, 0.66, plain('#3a2a20', 0.3), [0, 0.97, 0]);
      boxR(ct, 3.4, 0.45, 0.04, new THREE.MeshStandardMaterial({ color: '#dff0f8', transparent: true, opacity: 0.35, roughness: 0.05 }), [0, 1.22, 0.3]);
      for (let i = 0; i < 8; i++) model(ct, i % 3 === 2 ? 'strawberry_chocolate_cake' : 'croissant', { pos: [-1.5 + i * 0.42, 1.0, 0.05], rotY: R() * 3, h: i % 3 === 2 ? 0.12 : 0.05 });
      plane(ct, 3.4, 0.5, std(canvasTex(512, 80, (c, W2, H2) => { c.fillStyle = '#7a2a2a'; c.fillRect(0, 0, W2, H2); c.strokeStyle = '#e8c890'; c.lineWidth = 4; c.strokeRect(6, 6, W2 - 12, H2 - 12); }), 0.5), [0, 0.6, 0.305]);
      model(ct, 'CashRegister_01', { pos: [1.45, 0.98, -0.1], rotY: Math.PI, h: 0.3 }) || boxR(ct, 0.35, 0.25, 0.3, plain('#3a3a3a', 0.4), [1.45, 1.1, -0.1]);
      { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.22, 16), new THREE.MeshStandardMaterial({ color: '#f4fbff', transparent: true, opacity: 0.4 })); j.position.set(1.0, 1.11, 0.1); ct.add(j);
        for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), plain(['#ff4a6a', '#ffd23a', '#4ad87a'][i % 3], 0.4)); s.position.set(1.0 + Math.cos(i) * 0.04, 1.2 + (i % 2) * 0.03, 0.1 + Math.sin(i) * 0.04); ct.add(s); } } }
    // vitrine sur la rue (mur côté caméra, pour les contrechamps) + porte vitrée + lettrage
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr);
    wallWithHoles(fr, w, h, W(w, '#7a2a2a'), [{ x: 0.9, y: 0.5, w: 2.8, h: 1.9 }, { x: -1.8, y: 0, w: 1.0, h: 2.3 }], [0, 0, 0], 0);
    plane(fr, 2.8, 0.4, label('PAINS · VIENNOISERIES', { w: 1024, h: 140, bg: 'rgba(0,0,0,0)', fg: '#f4d890', font: 'bold 70px serif' }), [0.9, 2.05, 0.02]);
    plane(g, 20, 8, std(canvasTex(512, 200, (c, W2, H2) => { const gr = c.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, '#b8d4e8'); gr.addColorStop(0.6, '#e8dccc'); gr.addColorStop(1, '#9a948a'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      for (let i = 0; i < 6; i++) { c.fillStyle = ['#d8c0a0', '#c8a888', '#e8d8c0'][i % 3]; c.fillRect(i * 90, 40 - (i % 2) * 20, 80, 130); c.fillStyle = '#5a6a7a'; for (let k = 0; k < 6; k++) c.fillRect(i * 90 + 10 + (k % 2) * 34, 60 + Math.floor(k / 2) * 32, 22, 20); } }), 0.9), [0, 3, d / 2 + 4], [0, Math.PI, 0]);
    // côtés : présentoir à confiseries, horloge, plante, pain de mie
    plane(g, d, h, W(d), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, W(d), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    model(g, 'wall_clock', { pos: [-w / 2 + 0.04, 2.2, 0.8], rotY: Math.PI / 2, h: 0.4 }); model(g, 'painted_wooden_shelves', { pos: [w / 2 - 0.25, 0, 1.0], rotY: -Math.PI / 2, h: 1.6 });
    for (let i = 0; i < 8; i++) boxR(g, 0.14, 0.18, 0.1, plain(['#e03a2e', '#ffd23a', '#2a6ad8', '#e04a8a'][i % 4], 0.6), [w / 2 - 0.28, 0.5 + Math.floor(i / 4) * 0.45, 0.7 + (i % 4) * 0.2]);
    model(g, 'potted_plant_01', { pos: [-w / 2 + 0.4, 0, d / 2 - 0.5], h: 1.0 });
    for (const x of [-1.2, 0.6]) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.18, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), plain('#e8d8b8', 0.5)); p.rotation.x = Math.PI; p.position.set(x, h - 0.35, -0.6); g.add(p); point(g, '#fff0e0', 1.3, 5, [x, h - 0.5, -0.6]); }
    sun(g, '#fff0d8', 2.2, [2, 5, 9], 6); g.add(new THREE.AmbientLight('#fff2e0', 0.5));
    return { real: true, hdri: firstHdri(['hotel_room', 'reading_room', 'warm_restaurant_night']), env: 0.7, room: { w, d, h }, sky: [],
      slots: SLOTS3.bakery_real, seated: {}, faceOpp: {}, extras: [[1.9, 1.7], [-1.8, 1.9]], extrasStand: true, interior: true, mood: 'real', exposure: 0.78, grade: { tintH: [-0.16, -0.01, 0.16], sat: [1.25, 1.25, 1.25] } };
  },

  // ------------------------------------------------------------------ intérieur du bus (sièges, barres jaunes, fenêtres sur la ville qui défile)
  bus_real(g) {
    const w = 2.5, d = 11, h = 2.3;
    plane(g, w, d, pbr(firstTex(['rubber_tiles', 'old_linoleum_flooring_01', 'linoleum_brown']), w, d, { tile: 0.8, tint: '#8a8e96', rough: 0.8 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#e8eaee', 0.7), [0, h, 0], [Math.PI / 2, 0, 0]);
    for (const s of [-1, 1]) { const sd = new THREE.Group(); sd.position.set(s * w / 2, 0, 0); sd.rotation.y = -s * Math.PI / 2; g.add(sd);
      const holes = []; for (let z = -4.5; z <= 4.5; z += 1.5) holes.push({ x: z, y: 0.95, w: 1.35, h: 1.0 });
      wallWithHoles(sd, d, h, plain('#d8dce4', 0.6), holes, [0, 0, 0], 0); boxR(sd, d, 0.95, 0.05, plain('#3a6ab0', 0.5), [0, 0.475, 0.02]);
      for (const o of holes) boxR(sd, 0.06, 1.0, 0.08, plain('#2a2a2a', 0.4), [o.x - o.w / 2, 1.45, 0]); }
    // ville qui défile derrière les vitres (texture qui glisse avec le temps)
    const city = canvasTex(1024, 256, (c, W2, H2) => { const r = rng(4); const gr = c.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, '#a8c8e8'); gr.addColorStop(1, '#e8e0d0'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      for (let i = 0; i < 18; i++) { const x = i * 58, hh = 90 + r() * 120; c.fillStyle = ['#d8c0a0', '#c8a888', '#e8d8c0', '#b8b0a8'][i % 4]; c.fillRect(x, H2 - hh, 54, hh); c.fillStyle = '#5a6a7a'; for (let k = 0; k < 10; k++) c.fillRect(x + 6 + (k % 3) * 16, H2 - hh + 10 + Math.floor(k / 3) * 26, 10, 14); }
      c.fillStyle = '#3a7a3a'; for (let i = 0; i < 10; i++) { c.beginPath(); c.arc(r() * W2, H2 - 30, 26 + r() * 14, 0, 7); c.fill(); } }, [2, 1]);
    for (const s of [-1, 1]) { const m = std(city, 1); m.emissive = new THREE.Color('#ffffff'); m.emissiveMap = city; m.emissiveIntensity = 0.55; plane(g, d * 1.4, 2.0, m, [s * (w / 2 + 1.2), 1.2, 0], [0, -s * Math.PI / 2, 0]); }
    // sièges bleus en rangées, barres jaunes, poignées, bouton d'arrêt, écran « prochain arrêt »
    const seat = (x, z) => { const s = new THREE.Group(); s.position.set(x, 0, z); g.add(s); boxR(s, 0.48, 0.1, 0.45, plain('#2a4ab0', 0.8), [0, 0.45, 0]); boxR(s, 0.48, 0.6, 0.08, plain('#2a4ab0', 0.8), [0, 0.78, -0.22], [-0.1, 0, 0]); boxR(s, 0.06, 0.45, 0.3, plain('#9aa0a8', 0.3, 0.8), [0, 0.22, 0]);
      const pat = std(canvasTex(64, 64, (c, W2, H2) => { c.fillStyle = '#2a4ab0'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#ffd23a'; for (let i = 0; i < 12; i++) c.fillRect((i * 13) % 60, (i * 23) % 60, 5, 5); }), 0.9); plane(s, 0.44, 0.5, pat, [0, 0.8, -0.175], [-0.1, 0, 0]); };
    for (let z = -4.8; z <= 4.4; z += 0.85) { if (Math.abs(z - 0.25) < 0.4) continue; seat(-0.85, z); seat(-0.37, z); seat(0.85, z); }
    const yel = plain('#f2c12e', 0.35, 0.3);
    for (let z = -4.5; z <= 4.5; z += 1.7) { boxR(g, 0.045, h, 0.045, yel, [0.4, h / 2, z]); boxR(g, 0.045, h, 0.045, yel, [-0.1, h / 2, z + 0.85]); }
    for (const x of [-0.35, 0.35]) { const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, d, 6), yel); rail.rotation.x = Math.PI / 2; rail.position.set(x, h - 0.2, 0); g.add(rail);
      for (let z = -5; z < 5; z += 0.5) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.2, 4), plain('#444', 0.5)); st.position.set(x, h - 0.32, z); g.add(st); const hd = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 6, 12), plain('#f4f4f4', 0.5)); hd.position.set(x, h - 0.46, z); g.add(hd); } }
    for (const z of [-2.0, 1.6]) { boxR(g, 0.06, 0.04, 0.04, plain('#e03a2e', 0.3), [0.43, 1.2, z]); }
    plane(g, 0.9, 0.22, label('PROCHAIN ARRÊT : COLLÈGE', { w: 900, h: 220, bg: '#101418', fg: '#ff9a2a', font: 'bold 56px monospace' }), [0, h - 0.25, -5.4]);
    plane(g, 0.9, 0.22, label('LIGNE 4', { w: 900, h: 220, bg: '#101418', fg: '#ff9a2a', font: 'bold 80px monospace' }), [0, h - 0.25, 5.4], [0, Math.PI, 0]);
    boxR(g, w, h, 0.05, plain('#d8dce4', 0.6), [0, h / 2, -d / 2]); boxR(g, w, h, 0.05, plain('#d8dce4', 0.6), [0, h / 2, d / 2]);
    for (let z = -4; z <= 4; z += 2) { const t = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.03, 1.2), glow('#f4fbff')); t.position.set(0, h - 0.02, z); g.add(t); point(g, '#f4f8ff', 0.9, 4, [0, h - 0.2, z]); }
    sun(g, '#fff0d8', 2.4, [-6, 5, 2], 7); g.add(new THREE.AmbientLight('#eef2ff', 0.55));
    const extras = [[-0.85, -1.4, 0, 'sit'], [0.85, -2.2], [-0.37, -3.9], [0.85, 2.7], [-0.85, 3.4], [0.1, -3.0], [0.0, 2.0]];
    return { real: true, hdri: firstHdri(['urban_street_01', 'german_town_street', 'wide_street_01']), env: 0.8, room: { w, d, h }, sky: [],
      slots: SLOTS3.bus_real, seated: {}, faceOpp: {}, extras: extras.map(e => e.slice(0, 2)), extrasStand: true, interior: true, mood: 'real', exposure: 0.72, grade: { sat: [1.08, 1.1, 1.08] },
      tick: (t) => { city.offset.x = (t * 0.08) % 1; } };
  },

  // ------------------------------------------------------------------ gymnase (parquet, lignes, buts, tribunes pleines, tableau d'affichage « FINALE U14 »)
  gym_real(g) {
    const w = 24, d = 20, h = 8;
    plane(g, w, d, pbr(firstTex(['wood_floor', 'oak_wood_planks', 'wood_floor_deck']), w, d, { tile: 2, tint: '#e8d4b8', rough: 0.35 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const lines = canvasTex(1024, 1024, (c, W2, H2) => { c.clearRect(0, 0, W2, H2); c.strokeStyle = '#1f5ad8'; c.lineWidth = 9; c.strokeRect(60, 120, 904, 784); c.beginPath(); c.moveTo(512, 120); c.lineTo(512, 904); c.stroke(); c.beginPath(); c.arc(512, 512, 100, 0, 7); c.stroke();
      c.strokeStyle = '#e03a2e'; for (const x of [60, 964]) { c.beginPath(); c.arc(x, 512, 260, x < 500 ? -1.57 : 1.57, x < 500 ? 1.57 : 4.71); c.stroke(); } });
    plane(g, 18, 16, transparentStd(lines), [0, 0.005, -6], [-Math.PI / 2, 0, Math.PI / 2]);
    const Wm = (W2, H2) => wallM(['concrete_block_wall', 'painted_concrete', 'painted_brick'], W2, H2, '#e8e4dc');
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2 - 4); g.add(back);
    wallWithHoles(back, w, h, Wm(w, h), [-8, -3, 3, 8].map(x => ({ x, y: 5.2, w: 3.6, h: 2.0 })), [0, 0, 0], 0);
    plane(back, w, 2.0, plain('#1f5ad8', 0.5), [0, 1.0, 0.02]);
    plane(back, 6, 1.4, std(canvasTex(800, 200, (c, W2, H2) => { c.fillStyle = '#101418'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#ff3a2a'; c.font = 'bold 110px monospace'; c.textAlign = 'center'; c.fillText('2 - 2', W2 / 2, 130); c.fillStyle = '#ffd23a'; c.font = 'bold 40px sans-serif'; c.fillText('FINALE U14', W2 / 2, 185); }), 0.4), [0, 4.0, 0.05]);
    plane(back, 8, 1.0, label('TOURNOI DE NOËL', { bg: '#e03a2e', fg: '#ffffff' }), [-7, 3.0, 0.05]);
    for (const s of [-1, 1]) { const sd = new THREE.Group(); sd.position.set(s * w / 2, 0, -4); sd.rotation.y = -s * Math.PI / 2; g.add(sd); plane(sd, d + 8, h, Wm(d + 8, h), [0, h / 2, 0]); plane(sd, d + 8, 2.0, plain('#1f5ad8', 0.5), [0, 1.0, 0.02]); }
    // buts de hand/futsal aux deux bouts
    for (const x of [-9.5, 9.5]) { const gl = new THREE.Group(); gl.position.set(x, 0, -6); gl.rotation.y = x < 0 ? Math.PI / 2 : -Math.PI / 2; g.add(gl);
      const st = std(canvasTex(64, 16, (c) => { for (let i = 0; i < 4; i++) { c.fillStyle = i % 2 ? '#ffffff' : '#e03a2e'; c.fillRect(i * 16, 0, 16, 16); } }), 0.4);
      boxR(gl, 0.08, 2.0, 0.08, st, [-1.5, 1.0, 0]); boxR(gl, 0.08, 2.0, 0.08, st, [1.5, 1.0, 0]); boxR(gl, 3.1, 0.08, 0.08, st, [0, 2.0, 0]);
      const net = new THREE.Mesh(new THREE.BoxGeometry(3, 2, 1, 16, 8, 6), new THREE.MeshStandardMaterial({ color: '#ffffff', wireframe: true, transparent: true, opacity: 0.6 })); net.material.userData.outlineParameters = { visible: false }; net.position.set(0, 1, -0.5); gl.add(net); }
    // tribunes (côté caméra, le héros y est), gradins
    for (let k = 0; k < 6; k++) { boxR(g, 16, 0.42, 0.8, plain('#9aa0a8', 0.5, 0.2), [0, 0.21 + k * 0.42, 1.9 + k * 0.8]); boxR(g, 16, 0.08, 0.6, plain(['#e03a2e', '#ffd23a', '#2a6ad8'][k % 3], 0.5), [0, 0.46 + k * 0.42, 1.9 + k * 0.8]); }
    boxR(g, 16, 0.05, 0.05, plain('#c8ccd2', 0.3, 0.8), [0, 1.0, 1.45]); for (let x = -7.5; x <= 7.5; x += 1.5) boxR(g, 0.04, 1.0, 0.04, plain('#c8ccd2', 0.3, 0.8), [x, 0.5, 1.45]);
    boxR(g, w, h, 0.3, Wm(w, h), [0, h / 2, 7.4]);
    // plafond : poutres + projecteurs
    plane(g, w, d + 8, plain('#dcdcd8', 0.9), [0, h, -4], [Math.PI / 2, 0, 0]); for (let z = -14; z < 8; z += 3) boxR(g, w, 0.4, 0.2, plain('#9aa4ae', 0.5, 0.5), [0, h - 0.3, z]);
    for (const x of [-6, 0, 6]) for (const z of [-10, -4, 2]) { const t = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.08, 0.6), glow('#fbfdff')); t.position.set(x, h - 0.55, z); g.add(t); point(g, '#f4f6ff', 1.4, 16, [x, h - 1, z], 1.3); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.55)); { const s = sun(g, '#fff0d8', 1.6, [-8, 14, 6], 16); s.intensity = 1.2; }
    model(g, 'football', { pos: [-1.0, 0, -5.5], h: 0.22 });
    // figurants : joueurs sur le terrain, public dans les tribunes (y = hauteur de la marche)
    const extras = [[-3.5, -4.5], [-1.5, -6.5], [1.8, -5.0], [3.6, -7.0], [5.5, -4.2], [-5.8, -6.8], [0.2, -8.5], [7.8, -6.0]];
    for (let k = 1; k < 5; k++) for (let i = 0; i < 7; i++) { const x = -6.5 + i * 2.1 + (k % 2) * 0.7; if (Math.abs(x) < 1.2 && k < 3) continue; extras.push([x, 1.9 + k * 0.8, 0.0 + k * 0.42]); }
    return { real: true, hdri: firstHdri(['school_hall', 'photo_studio_loft_hall', 'empty_play_room']), env: 0.7, room: { w, d: d + 8, h }, sky: [],
      slots: SLOTS3.gym_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: true, mood: 'real', grade: { tintH: [-0.06, -0.01, 0.06], sat: [0.95, 0.95, 0.95] } };
  },

  // ------------------------------------------------------------------ place du village la nuit : sapin, scène, arche d'arrivée, guirlandes, feu d'artifice
  plaza_night_real(g) {
    ground(g, ['patterned_paving', 'square_brick_paving', 'rectangular_paving'], 70, '#a8a098', 2.5);
    facades(g, [[-14, -14, 0.25, 12], [0, -17, 0, 13], [14, -14, -0.25, 12], [-18, 6, Math.PI / 2, 11], [18, 6, -Math.PI / 2, 11]]);
    // fenêtres allumées (façades) : rectangles lumineux devant les façades
    const R = rng(17); for (let i = 0; i < 40; i++) { const x = -16 + R() * 32, y = 2 + R() * 9, z = -13.6 - Math.abs(x) * 0.0; const m = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.9), glow(R() < 0.5 ? '#ffcf7a' : '#ffe8b0')); m.position.set(x, y, Math.abs(x) > 8 ? -13.2 : -16.6); g.add(m); }
    // arche d'arrivée + estrade + table de l'organisatrice
    { const ar = new THREE.Group(); ar.position.set(0, 0, -3.4); g.add(ar); for (const s of [-1, 1]) boxR(ar, 0.3, 3.6, 0.3, plain('#e03a2e', 0.5), [s * 3.0, 1.8, 0]);
      plane(ar, 6.3, 0.9, label('ARRIVÉE · COURSE AUX LAMPIONS', { w: 1400, h: 200, bg: '#e03a2e', fg: '#ffffff', font: 'bold 84px sans-serif' }), [0, 3.4, 0.16]);
      stringLights(ar, [-3, 3.9, 0.2], [3, 3.9, 0.2], 16, 0.2); }
    { const tb = new THREE.Group(); tb.position.set(1.6, 0, -2.2); g.add(tb); boxR(tb, 1.6, 0.75, 0.7, plain('#f4f4f4', 0.6), [0, 0.375, 0]); model(tb, 'clipboard', { pos: [-0.3, 0.76, 0], h: 0.03 }); model(tb, 'Megaphone_01', { pos: [0.5, 0.76, 0], h: 0.15 }); }
    // grand sapin illuminé, chalets de Noël, lampadaires allumés, guirlandes au-dessus de la place
    { const tr = new THREE.Group(); tr.position.set(-5.5, 0, -6.5); g.add(tr); for (let k = 0; k < 5; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(2.6 - k * 0.45, 1.8, 18), plain('#1a5a32', 0.8)); c.position.y = 1.1 + k * 1.15; c.castShadow = true; tr.add(c); }
      for (let i = 0; i < 50; i++) { const a = i * 2.4, y = 0.6 + (i / 50) * 5.6, r = 2.4 * (1 - (y - 0.4) / 6.4) + 0.1; const b = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), glow(['#ff4a4a', '#ffd84a', '#5ab4ff', '#ffffff'][i % 4])); b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); tr.add(b); }
      const st = new THREE.Mesh(new THREE.OctahedronGeometry(0.35), glow('#ffd84a')); st.position.y = 6.9; tr.add(st); point(g, '#ffc878', 3, 12, [-5.5, 3, -4.5]); }
    for (const [x, z, r] of [[6.5, -5, -0.5], [9.5, -2, -1.0], [-9.5, -1, 1.0]]) { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = r; g.add(c); boxR(c, 2.4, 2.2, 1.8, pbr(firstTex(['wood_planks', 'old_wood_floor']), 2.4, 2.2, { tile: 1, tint: '#c8945a' }), [0, 1.1, 0]);
      const rf = new THREE.Mesh(new THREE.ConeGeometry(1.9, 1.0, 4), plain('#f4f4f4', 0.8)); rf.position.y = 2.7; rf.rotation.y = Math.PI / 4; c.add(rf); boxR(c, 2.0, 0.8, 0.05, glow('#ffd890'), [0, 1.3, 0.91]); stringLights(c, [-1.2, 2.2, 0.95], [1.2, 2.2, 0.95], 10, 0.1); }
    for (const [x, z] of [[-3.5, 1.5], [3.5, 1.5], [-8, -8], [8, -8], [0, 6]]) lamp(g, x, z, 4.2, true);
    stringLights(g, [-9, 5.5, -9], [9, 5.5, -9], 30, 1.0); stringLights(g, [-9, 5.2, 2], [9, 5.2, 2], 30, 0.8); stringLights(g, [-9, 5.5, -9], [-9, 5.2, 2], 18, 0.6); stringLights(g, [9, 5.5, -9], [9, 5.2, 2], 18, 0.6);
    // lampions au sol / dans les mains des enfants
    for (const [x, z] of [[-2.2, -1.6], [-2.8, -0.8], [2.4, -0.6], [3.0, -1.4], [-1.4, -4.6], [0.8, -5.0], [4.2, -3.8], [-4.0, -3.0], [5.2, 0.8], [-5.0, 0.6]]) lantern(g, x + 0.38, 1.75, z + 0.05, ['#ffd860', '#ff9a5a', '#ff7ab8', '#9ad8ff'][Math.floor(Math.abs(x * 7)) % 4], 0.11);
    const fw = fireworks(g, { from: 0, center: [0, 15, -26], spread: 26, n: 8 });
    g.add(new THREE.HemisphereLight('#4a5a8a', '#2a2030', 0.55)); point(g, '#ffd8a0', 2.4, 14, [0, 4.5, 1.5]);
    const moon = new THREE.DirectionalLight('#9ab4ff', 0.9); moon.position.set(8, 12, 6); moon.castShadow = true; moon.shadow.mapSize.set(1024, 1024); Object.assign(moon.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 50 }); g.add(moon, moon.target);
    const extras = [[-2.2, -1.7], [-2.8, -0.9], [2.4, -0.7], [3.0, -1.5], [-1.4, -4.7], [0.8, -5.1], [4.2, -3.9], [-4.0, -3.1], [5.2, 0.7], [-5.0, 0.5], [-6.5, -2.5], [6.8, -1.8], [-3.6, -6.0], [2.8, -7.0], [-0.8, -7.6], [4.8, -6.2]];
    return { real: true, hdri: firstHdri(['cobblestone_street_night', 'modern_buildings_night', 'rooftop_night']), env: 0.45, skyBg: true, room: null, sky: [],
      slots: SLOTS3.plaza_night_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: false, mood: 'real', exposure: 0.9, night: true, grade: { tintH: [-0.08, -0.01, 0.08] }, tick: fw };
  },
};

// parc commun jour / nuit : toboggan + jeux (zone origine), lac à gauche, bois et tour en fer au fond (nuit)
function park(g, night) {
  ground(g, ['grass_ground', 'leafy_grass', 'grass'], 80, night ? '#6a7a6a' : '#c0d498', 3);
  // allée de gravier qui passe devant les persos et part vers le fond
  plane(g, 2.4, 60, pbr(firstTex(['grass_path_2', 'concrete_floor', 'brushed_concrete']), 2.4, 60, { tile: 2, tint: night ? '#8a8478' : '#e2d6be' }), [1.6, 0.006, -6], [-Math.PI / 2, 0, 0.12]);
  plane(g, 40, 2.2, pbr(firstTex(['grass_path_2', 'concrete_floor']), 40, 2.2, { tile: 2, tint: night ? '#8a8478' : '#e2d6be' }), [0, 0.007, 2.6], [-Math.PI / 2, 0, 0]);
  // lac à gauche (eau sombre et brillante) + berge de pierres + barque
  const lake = new THREE.Mesh(new THREE.CircleGeometry(9, 48), new THREE.MeshStandardMaterial({ color: night ? '#1a2a3a' : '#4a7a8a', roughness: 0.05, metalness: 0.4, envMapIntensity: 1.4 }));
  lake.material.userData.outlineParameters = { visible: false }; lake.rotation.x = -Math.PI / 2; lake.scale.set(1.3, 1, 1); lake.position.set(-17, 0.02, -7); lake.userData.real = true; g.add(lake);
  for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2, s = new THREE.Mesh(new THREE.DodecahedronGeometry(0.25 + (i % 3) * 0.08), plain('#8a8478', 0.9)); s.position.set(-17 + Math.cos(a) * 11.7, 0.08, -7 + Math.sin(a) * 9); s.castShadow = true; g.add(s); }
  { const bt = new THREE.Group(); bt.position.set(-10, 0.05, -9); bt.rotation.y = 0.6; g.add(bt); const hull = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.4, 2.4, 12, 1, false, 0, Math.PI), plain('#c8402e', 0.6)); hull.rotation.z = Math.PI / 2; hull.rotation.y = Math.PI / 2; bt.add(hull); }
  const R = rng(night ? 31 : 13);
  // bois : massif d'arbres au fond et à droite
  trees(g, [[-4, -14], [-8, -16], [0, -18], [5, -15], [9, -17], [13, -12], [16, -6], [17, 3], [-16, 10], [-6, 14], [6, 14], [14, 12], [-2, -24], [8, -24], [-12, -20], [3, -10, 0.9], [-5, -9, 0.9]], R, night ? '#7a8a7a' : '#ffb070', 7);
  shrubs(g, [[4.5, -3], [5.2, -2.2], [-4.8, 2], [-5.6, 3.1], [7, 4], [-3, -6], [6.5, -7]]);
  if (!night) {
    // aire de jeux : GRAND toboggan (échelle, plateforme, toit, glissière), balançoires, tourniquet ; sol amortissant
    plane(g, 9, 7, pbr(firstTex(['rubber_tiles', 'rubber']), 9, 7, { tile: 1, tint: '#e86a4a' }), [-1.2, 0.008, -3.0], [-Math.PI / 2, 0, 0]);
    const tb = new THREE.Group(); tb.position.set(-1.6, 0, -3.2); g.add(tb); const pole = plain('#2a6ad8', 0.4, 0.3);
    for (const [x, z] of [[-0.6, -0.6], [0.6, -0.6], [-0.6, 0.6], [0.6, 0.6]]) boxR(tb, 0.1, 3.6, 0.1, pole, [x, 1.8, z]);
    boxR(tb, 1.3, 0.08, 1.3, plain('#ffd23a', 0.5), [0, 2.4, 0]); for (const s of [-1, 1]) boxR(tb, 1.3, 0.5, 0.05, plain('#3ab86a', 0.5), [0, 2.7, s * 0.65]);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(1.1, 0.8, 4), plain('#e03a2e', 0.5)); roof.position.y = 4.0; roof.rotation.y = Math.PI / 4; tb.add(roof);
    for (let k = 0; k < 7; k++) boxR(tb, 0.6, 0.05, 0.08, plain('#c8ccd2', 0.3, 0.8), [-0.95, 0.3 + k * 0.32, 0], [0, Math.PI / 2, 0]); for (const dz of [-0.3, 0.3]) boxR(tb, 0.06, 2.6, 0.06, plain('#c8ccd2', 0.3, 0.8), [-1.0, 1.25, dz], [0, 0, -0.18]);
    { const pts = []; for (let i = 0; i <= 30; i++) { const u = i / 30; pts.push(new THREE.Vector3(0.65 + u * 3.4, 2.4 - 2.15 * (u * u * (3 - 2 * u)) + 0.05, Math.sin(u * Math.PI) * 0.6)); }
      const cv = new THREE.CatmullRomCurve3(pts); const sl = new THREE.Mesh(new THREE.TubeGeometry(cv, 60, 0.32, 12, false), plain('#ffd23a', 0.3)); sl.scale.set(1, 1, 1); sl.castShadow = true; tb.add(sl); }
    { const sw = new THREE.Group(); sw.position.set(3.4, 0, -5.0); g.add(sw); for (const s of [-1, 1]) { boxR(sw, 0.1, 2.6, 0.1, pole, [s * 1.6, 1.3, -0.5], [0.2, 0, 0]); boxR(sw, 0.1, 2.6, 0.1, pole, [s * 1.6, 1.3, 0.5], [-0.2, 0, 0]); }
      boxR(sw, 3.4, 0.1, 0.1, pole, [0, 2.5, 0]); for (const x of [-0.7, 0.7]) { for (const dx of [-0.2, 0.2]) boxR(sw, 0.015, 1.9, 0.015, plain('#9aa0a8', 0.3, 0.8), [x + dx, 1.55, 0]); boxR(sw, 0.5, 0.05, 0.2, plain('#e03a2e', 0.5), [x, 0.6, 0]); } }
    { const tn = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.12, 24), plain('#3ab86a', 0.5)); tn.position.set(-4.6, 0.25, -1.8); g.add(tn); }
    bench(g, 2.1, -0.3, -Math.PI / 2 + 0.3); bench(g, -3.6, 1.2, 0.4); bench(g, 5.5, 1.8, Math.PI);
    // kiosque à glaces + poubelles + lampadaires + panneau du parc
    { const k = new THREE.Group(); k.position.set(5.8, 0, -1.2); k.rotation.y = -0.9; g.add(k); boxR(k, 1.6, 1.1, 1.0, plain('#f4f4f4', 0.5), [0, 0.55, 0]); boxR(k, 0.08, 2.4, 0.08, plain('#c8ccd2', 0.3, 0.8), [0, 1.2, 0]);
      const um = new THREE.Mesh(new THREE.ConeGeometry(1.4, 0.6, 16), std(canvasTex(256, 64, (c, W2, H2) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? '#ffffff' : '#ff7ab8'; c.fillRect(i * 16, 0, 16, H2); } }), 0.6)); um.position.y = 2.5; k.add(um);
      plane(k, 1.4, 0.35, label('GLACES', { w: 512, h: 128, bg: '#ff7ab8', fg: '#ffffff', font: 'bold 84px sans-serif' }), [0, 0.8, 0.51]); }
    model(g, 'metal_trash_can', { pos: [3.0, 0, 0.9], h: 0.6 }); lamp(g, -2.6, 2.0); lamp(g, 4.4, -6);
    plane(g, 1.4, 0.9, label('PARC DES TILLEULS', { w: 640, h: 400, bg: '#1f4a2a', fg: '#f4f0e6', font: 'bold 70px serif' }), [0.4, 1.4, 3.85]);
    facades(g, [[-20, -30, 0.2, 12], [22, -28, -0.3, 12]]);
    sun(g, '#ffe2b8', 3.8, [-12, 11, 8], 18); g.add(new THREE.HemisphereLight('#d6e6ff', '#7a8a60', 0.6));
    const extras = [[-0.2, -3.6], [0.6, -4.4], [-3.4, -2.4], [3.0, -4.6], [3.9, -4.7], [-4.2, -1.6], [5.0, 0.3], [6.4, 0.6], [-2.8, 0.6, 0, 'sit'], [7.5, -3.5], [-6.2, -4.5]];
    return { real: true, hdri: firstHdri(['autumn_park', 'pretoria_gardens', 'kloofendal_48d_partly_cloudy_puresky']), env: 1.0, skyBg: true, room: null, sky: [],
      slots: SLOTS3.park_real, seated: {}, faceOpp: {}, extras: extras.map(e => e.slice(0, 2)), extrasStand: true, interior: false, mood: 'real', grade: { tintH: [-0.06, -0.01, 0.06] } };
  }
  // ---- NUIT : tour en fer (pylône à treillis + échelle + plateforme), grille à barreaux et cadenas, lampions, lampadaires, feu d'artifice après minuit
  const tw = new THREE.Group(); tw.position.set(0, 0, -5.4); g.add(tw); const iron = plain('#5a5a62', 0.5, 0.7), H = 10, B = 1.1, T = 1.1;   // 13/12 tour droite (l'échelle suit la face avant, les persos grimpent devant les entretoises)
  const legX = (y) => B - (B - T) * (y / H);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const p0 = new THREE.Vector3(sx * B, 0, sz * B), p1 = new THREE.Vector3(sx * T, H, sz * T); const L = p0.distanceTo(p1);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, L, 6), iron); leg.position.copy(p0.clone().add(p1).multiplyScalar(0.5)); leg.lookAt(p1); leg.rotateX(Math.PI / 2); leg.castShadow = true; tw.add(leg); }
  for (let y = 0.8; y < H; y += 1.6) { const a = legX(y), b2 = legX(Math.min(H, y + 1.6));
    for (const [ax, az, bx, bz] of [[-1, 1, 1, 1], [-1, -1, 1, -1], [-1, -1, -1, 1], [1, -1, 1, 1]]) { const p0 = new THREE.Vector3(ax * a, y, az * a), p1 = new THREE.Vector3(bx * a, y, bz * a);
      const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, p0.distanceTo(p1), 5), iron); hb.position.copy(p0.clone().add(p1).multiplyScalar(0.5)); hb.lookAt(p1); hb.rotateX(Math.PI / 2); tw.add(hb);
      const q0 = new THREE.Vector3(ax * a, y, az * a), q1 = new THREE.Vector3(bx * b2, Math.min(H, y + 1.6), bz * b2); const xb = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, q0.distanceTo(q1), 5), iron); xb.position.copy(q0.clone().add(q1).multiplyScalar(0.5)); xb.lookAt(q1); xb.rotateX(Math.PI / 2); tw.add(xb); } }
  boxR(tw, 2 * T + 0.3, 0.1, 2 * T + 0.3, iron, [0, H, 0]); for (const s of [-1, 1]) { boxR(tw, 2 * T + 0.3, 0.6, 0.04, iron, [0, H + 0.35, s * (T + 0.15)]); boxR(tw, 0.04, 0.6, 2 * T + 0.3, iron, [s * (T + 0.15), H + 0.35, 0]); }
  { const lad = new THREE.Group(); lad.position.set(0, 0, T + 0.12); tw.add(lad); for (const dx of [-0.24, 0.24]) boxR(lad, 0.04, H + 0.4, 0.04, plain('#7a7a82', 0.4, 0.8), [dx, (H + 0.4) / 2, 0]);
    for (let y = 0.3; y < H; y += 0.32) boxR(lad, 0.48, 0.03, 0.03, plain('#7a7a82', 0.4, 0.8), [0, y, 0]); }
  const red = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), glow('#ff3a2a')); red.position.set(0, H + 0.9, 0); tw.add(red);
  // grille ronde autour de la tour (barreaux de 20 cm) + portail cadenassé + panneau « ACCÈS INTERDIT DEPUIS 1990 »
  bars(g, -2.6, 2.6, -2.75, 2.0, 0.2, '#3a3a44');
  for (const s of [-1, 1]) bars(g, -1.4, 1.4, 0, 2.0, 0.2, '#3a3a44', s * Math.PI / 2).position.set(s * 2.6, 0, -4.15);
  { const pad = new THREE.Group(); pad.position.set(0.3, 1.0, -2.68); g.add(pad); boxR(pad, 0.12, 0.14, 0.05, plain('#b89a3a', 0.3, 0.9), [0, 0, 0]); const sh = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.012, 6, 12, Math.PI), plain('#c8ccd2', 0.3, 0.9)); sh.position.y = 0.07; pad.add(sh); }
  plane(g, 0.8, 0.55, label('ACCÈS INTERDIT · 1990', { w: 512, h: 340, bg: '#f4f4f0', fg: '#d8302a', font: 'bold 54px sans-serif' }), [-1.3, 1.5, -2.72]);
  // lampadaires allumés le long de l'allée, guirlande, lampions des coureurs, banderole de la course
  for (const [x, z] of [[3.2, 1.0], [-3.0, 3.0], [3.6, -9], [-2.6, -10], [6.5, 4], [-7.5, 0.5]]) lamp(g, x, z, 4.0, true);
  stringLights(g, [-3.0, 3.6, 3.0], [3.2, 3.6, 1.0], 16, 0.4, ['#ffd860', '#ff9a5a']);
  plane(g, 4.0, 0.6, label('COURSE AUX LAMPIONS', { w: 1200, h: 180, bg: '#1a3a8a', fg: '#ffd860', font: 'bold 96px sans-serif' }), [0.1, 3.2, 2.1], [0, 0, 0]);
  const LC = ['#ffd860', '#ff9a5a', '#ff7ab8', '#9ad8ff', '#a8ff8a'];
  const lpos = [[2.8, -0.4], [3.4, 0.5], [-2.6, 1.6], [-3.2, 0.9], [4.4, 2.6], [-4.6, 2.2], [1.9, 3.6], [-1.6, 4.4], [5.6, -1.4], [-5.4, -0.6], [0.6, 5.4], [6.2, 1.6]];
  lpos.forEach(([x, z], i) => lantern(g, x + 0.38, 1.75, z + 0.05, LC[i % LC.length], 0.11));
  // la lune jaune « Lou + son adulte » coincée tout en haut de la tour
  { const ln = lantern(tw, 0.55, H + 0.55, 0.7, '#ffe070', 0.22, false); }
  const fw = fireworks(g, { from: (window.SPEC || {}).fireworks_from ?? 1e9, center: [0, 18, -34], spread: 28, n: 8 });
  // lumière de nuit : lune bleue (ombres), lampadaires chauds, reflet du lac
  const moon = new THREE.DirectionalLight('#8aa8ff', 1.1); moon.position.set(10, 16, 8); moon.target.position.set(0, 0, -3); g.add(moon, moon.target);
  moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -16, right: 16, top: 20, bottom: -16, near: 1, far: 60 }); moon.shadow.bias = -0.0004;
  g.add(new THREE.HemisphereLight('#6a7aba', '#2a2a3a', 1.1)); point(g, '#ffd8a0', 2.6, 12, [0.5, 2.5, 1.5]); point(g, '#ffd8a0', 1.6, 10, [-2, 2.5, -1.5]); point(g, '#ffe0a0', 1.4, 12, [0, 8, -3.5], 1.2);
  const extras = lpos.map(([x, z]) => [x, z]).concat([[-1.2, -0.6], [1.2, -1.2], [6.8, -3.0], [-6.6, -2.6], [2.4, 6.4], [-3.4, 6.2]]);
  return { real: true, hdri: firstHdri(['dikhololo_night', 'satara_night', 'rooftop_night']), env: 0.35, skyBg: true, room: null, sky: [],
    slots: SLOTS3.park_night_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: false, mood: 'real', exposure: 1.35, night: true, towerH: H, tick: fw };
}

export const SLOTS3 = {
  stadium_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], hoop: [-0.3, -0.9], fence_in: [0, -3.2], fence_out: [0, -4.6], bench: [2.2, 0.6] },
  kitchen_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -1.6], table: [0.2, 0.2], stove: [-1.2, -1.4], door_k: [1.9, 1.2], chair: [-0.7, 0.4] },
  workshop_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -1.6], bench_w: [-0.2, -0.9], door_w: [1.7, 1.4] },
  park_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], slide: [-0.8, -1.4], bench_p: [2.0, 0.4], path: [0.6, 1.8] },
  petanque_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], pitch: [0, -1.2], wall_p: [-1.6, -2.6] },
  fair_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], queue: [-0.8, -1.2], booth: [1.8, -0.8] },
  bakery_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -1.6], counter_b: [-0.2, -0.7], door_b: [1.7, 1.6] },
  bus_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [0.3, 1.2], d: [-0.3, 1.3], far: [0, -3], seat_l: [-0.55, 0.2], aisle_b: [0.15, 0.6], seat_r: [0.55, -0.6] },
  gym_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], stand: [0, 1.2], court: [0, -3.5] },
  park_night_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], tower_gate: [0, -2.4], tower_top: [0, -3.6], ladder: [0.12, -3.98], path_n: [0.6, 1.4], lake_n: [-2.2, 0.8] },
  plaza_night_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], stage_p: [0, -1.5] },
};
const OUT = ['island_tree_01', 'painted_wooden_bench', 'metal_trash_can', 'street_lamp_01', 'shrub_01', 'shrub_02', 'shrub_03', 'shrub_04', 'modular_urban_apartments_facade'];
NEEDS_REAL.stadium_real = { models: [...OUT, 'football', 'plastic_crate_01', 'flood_lights', 'fire_hydrant', 'concrete_road_barrier'], textures: 'ALL', hdris: ['stadium_01', 'kloofendal_48d_partly_cloudy_puresky'] };
NEEDS_REAL.kitchen_real = { models: ['electric_stove', 'dining_table', 'dining_chair_02', 'jug_01', 'food_apple_01', 'potted_plant_04', 'potted_plant_02', 'tea_set_01', 'croissant', 'wall_clock', 'wicker_basket_01', 'island_tree_01'], textures: 'ALL', hdris: ['residential_garden', 'pretoria_gardens'] };
NEEDS_REAL.workshop_real = { models: ['desk_lamp_arm_01', 'magnifying_glass_01', 'pocket_watch', 'alarm_clock_01', 'metal_toolbox', 'steel_frame_shelves_01', 'cardboard_box_01', 'covered_car', 'vintage_suitcase', 'Barrel_01'], textures: 'ALL', hdris: ['small_empty_room_3', 'photo_studio_loft_hall'] };
NEEDS_REAL.park_real = { models: [...OUT], textures: 'ALL', hdris: ['autumn_park', 'pretoria_gardens'] };
NEEDS_REAL.park_night_real = { models: [...OUT], textures: 'ALL', hdris: ['dikhololo_night', 'satara_night'] };
NEEDS_REAL.petanque_real = { models: [...OUT, 'outdoor_table_chair_set_01', 'Barrel_01'], textures: 'ALL', hdris: ['autumn_park', 'residential_garden'] };
NEEDS_REAL.fair_real = { models: [...OUT], textures: 'ALL', hdris: ['kloofendal_48d_partly_cloudy_puresky', 'autumn_park'] };
NEEDS_REAL.bakery_real = { models: ['wicker_basket_01', 'croissant', 'strawberry_chocolate_cake', 'CashRegister_01', 'wall_clock', 'painted_wooden_shelves', 'potted_plant_01'], textures: 'ALL', hdris: ['hotel_room', 'reading_room'] };
NEEDS_REAL.bus_real = { models: [], textures: 'ALL', hdris: ['urban_street_01', 'german_town_street'] };
NEEDS_REAL.gym_real = { models: ['football'], textures: 'ALL', hdris: ['school_hall', 'photo_studio_loft_hall'] };
NEEDS_REAL.plaza_night_real = { models: [...OUT, 'clipboard', 'Megaphone_01'], textures: 'ALL', hdris: ['cobblestone_street_night', 'modern_buildings_night'] };
export const SET_ALIASES_REAL3 = { stade_real: 'stadium_real', cuisine_real: 'kitchen_real', atelier_real: 'workshop_real', parc_real: 'park_real', parc_nuit_real: 'park_night_real',
  boulangerie_real: 'bakery_real', gymnase_real: 'gym_real', fete_foraine_real: 'fair_real', place_nuit_real: 'plaza_night_real' };
