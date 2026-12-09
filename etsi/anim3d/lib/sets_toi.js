// Décors « style TOI » (09/12, longue modèle de Bryan) : des pièces PLEINES comme un décor 3D du commerce — beaucoup de
// meubles et d'objets, affiches, étagères, lumière chaude du jour par les fenêtres — et des places pour des figurants
// (info.extras). Même convention que sets.js : sol y = 0, les persos regardent vers +z (côté caméra).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel } from './core.js';
import { put } from './sets.js';
import { rng, sh, wallTex, floorTex, wood } from './paint.js';

const M = (t) => toon('#ffffff', { map: t, cache: false });

function poster(g, pos, rot, w, h, draw) {
  const t = canvasTex(Math.round(w * 400), Math.round(h * 400), draw);
  mesh(new THREE.PlaneGeometry(w, h), M(t), g, pos, rot);
}
function books(g, x0, y, z, len, seed, rotY = 0) {   // rangée de livres colorés sur une étagère
  const r = rng(seed), COLS = ['#d8433a', '#3a7ad8', '#e8b030', '#4aa86a', '#8a5ad8', '#e87a3a', '#2a3a6a', '#f4f0e0', '#3ab0b8'];
  const grp = new THREE.Group(); grp.position.set(x0, y, z); grp.rotation.y = rotY; g.add(grp);
  let x = 0;
  while (x < len - 0.05) {
    const w = 0.03 + r() * 0.035, h = 0.2 + r() * 0.1, lean = r() < 0.1 ? 0.25 : 0;
    mesh(box(w, h, 0.17), toon(COLS[Math.floor(r() * COLS.length)]), grp, [x + w / 2, h / 2, 0], [0, 0, lean]);
    x += w + 0.004 + (lean ? 0.04 : 0);
  }
}
function shelf(g, x, z, rotY, seed, { w = 1.6, h = 1.9, levels = 4, col = '#c8955a' } = {}) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.y = rotY; g.add(grp);
  const W = toon('#ffffff', { map: wood(col, seed), cache: false });
  mesh(box(w, h, 0.04), W, grp, [0, h / 2, -0.17]);
  for (const s of [-1, 1]) mesh(box(0.04, h, 0.36), W, grp, [s * (w / 2 - 0.02), h / 2, 0]);
  for (let i = 0; i <= levels; i++) mesh(box(w, 0.035, 0.36), W, grp, [0, 0.04 + i * (h - 0.08) / levels, 0]);
  for (let i = 0; i < levels; i++) books(grp, -w / 2 + 0.05, 0.06 + i * (h - 0.08) / levels, 0, w - 0.1, seed * 7 + i);
  return grp;
}
function chairPlastic(g, x, z, rotY, col) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.y = rotY; g.add(grp);
  mesh(box(0.42, 0.04, 0.4, 0.015), toon(col), grp, [0, 0.45, 0]);
  mesh(box(0.42, 0.34, 0.035, 0.015), toon(col), grp, [0, 0.72, -0.2], [-0.08, 0, 0]);
  for (const [a, b] of [[-0.18, -0.17], [0.18, -0.17], [-0.18, 0.17], [0.18, 0.17]]) mesh(cyl(0.012, 0.012, 0.45, 6), toon('#3a3a44'), grp, [a, 0.225, b]);
}
function desk2(g, x, z, seed) {   // table d'élève double (plateau bois clair, pieds métal) + affaires dessus
  const r = rng(seed);
  mesh(box(1.3, 0.04, 0.56, 0.01), toon('#ffffff', { map: wood('#d8b07a', seed), cache: false }), g, [x, 0.74, z]);
  mesh(box(1.22, 0.12, 0.04), toon('#8a8f9a'), g, [x, 0.66, z - 0.24]);
  for (const s of [-1, 1]) for (const dz of [-0.22, 0.22]) mesh(cyl(0.016, 0.016, 0.72, 6), toon('#5a5f6a'), g, [x + s * 0.6, 0.36, z + dz]);
  const top = 0.76, PAP = ['#ffffff', '#fff6d8', '#e8f4ff'];
  for (let i = 0; i < 2; i++) {
    const sx = x + (i ? 0.33 : -0.33);
    if (r() < 0.8) mesh(box(0.21, 0.004, 0.29), toon(PAP[Math.floor(r() * 3)], { ov: false }), g, [sx + (r() - 0.5) * 0.08, top, z + 0.04], [0, (r() - 0.5) * 0.5, 0]);
    if (r() < 0.6) put(g, 'pencil_case', [sx + 0.12, top, z - 0.12], r() * 2);
    if (r() < 0.5) put(g, 'book', [sx - 0.14, top + 0.004, z - 0.1], r());
  }
}

export const SETS_TOI = {
  // salle de classe de collège (comme la référence) : 3 colonnes de tables doubles sur 3 rangs, tableau vert, liège
  // couvert de feuilles, étagères de livres, affiches, grandes fenêtres lumineuses à gauche, néons, horloge, plantes.
  classroom_toi(g, v = 0) {
    const w = 10, d = 9, h = 3.2;
    const SUN = 'rgba(255,226,170,A)';
    const back = wallTex(w, h, { top: '#f6efe0', dado: '#9fc4c8', dadoH: 0.95, seed: 31, cracks: 0, damp: 0, dark: 0.18,
      lights: [{ x: 1.6, y: 1.6, r: 2.2, col: SUN, a: 0.25 }, { x: 4.2, y: 1.3, r: 1.8, col: SUN, a: 0.18 }] });
    const side = wallTex(d, h, { top: '#f2eadb', dado: '#98bcc0', dadoH: 0.95, seed: 32, cracks: 0, damp: 0, dark: 0.16 });
    const fl = floorTex(w, d, { c1: '#c9cdd2', c2: '#bcc0c6', tile: 0.6, seed: 9,
      pools: [{ x: 1.2, z: 3.2, r: 1.4, sx: 1.6, col: SUN, a: 0.36 }, { x: 1.2, z: 6.0, r: 1.4, sx: 1.6, col: SUN, a: 0.32 }] });
    mesh(new THREE.PlaneGeometry(w, d), M(fl), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#f2eee6'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, h), M(back), g, [0, h / 2, -d / 2]);
    mesh(new THREE.PlaneGeometry(w, h), M(back), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(side), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    // mur gauche : grandes fenêtres (ciel + arbres) entre trumeaux
    const sky = basic('#bfe4ff'); const skyMats = [sky];
    const outside = canvasTex(512, 384, (c, W, H) => { const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#9fd4ff'); gr.addColorStop(1, '#e8f6ff'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
      const r = rng(5); for (let i = 0; i < 14; i++) { c.fillStyle = ['#5aa84a', '#4a983a', '#78c05a'][i % 3]; c.beginPath(); c.arc(r() * W, H * 0.62 + r() * H * 0.2, 40 + r() * 50, 0, 7); c.fill(); }
      c.fillStyle = '#8a7a6a'; c.fillRect(0, H * 0.86, W, H * 0.14); });
    const winM = glow('#ffffff', { map: outside });
    const wallL = M(side);
    mesh(new THREE.PlaneGeometry(d, 0.9), wallL, g, [-w / 2, 0.45, 0], [0, Math.PI / 2, 0]);
    mesh(new THREE.PlaneGeometry(d, 0.5), wallL, g, [-w / 2, h - 0.25, 0], [0, Math.PI / 2, 0]);
    const wins = [-3.0, 0, 3.0];
    for (const z of wins) mesh(new THREE.PlaneGeometry(2.2, 1.8), winM, g, [-w / 2 + 0.01, 1.8, z], [0, Math.PI / 2, 0]);
    for (const z of [-4.5, -1.5, 1.5, 4.5]) mesh(new THREE.PlaneGeometry(0.8, 1.8), wallL, g, [-w / 2, 1.8, z], [0, Math.PI / 2, 0]);
    const frame = toon('#f4f4f0');
    for (const z of wins) { for (const dz of [-1.1, 0, 1.1]) mesh(box(0.08, 1.85, 0.06), frame, g, [-w / 2 + 0.04, 1.8, z + dz]);
      for (const y of [0.9, 1.8, 2.7]) mesh(box(0.08, 0.06, 2.25), frame, g, [-w / 2 + 0.04, y, z]);
      mesh(box(0.25, 0.05, 2.3), frame, g, [-w / 2 + 0.12, 0.9, z]); }
    for (const z of wins) for (let i = 0; i < 2; i++) put(g, 'plant', [-w / 2 + 0.2, 0.93, z - 0.6 + i * 1.2], 0, '', 0.8);
    // rayons de soleil (plans lumineux additifs)
    const ray = basic('#fff0c8', { transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    for (const z of wins) for (let i = 0; i < 3; i++) mesh(new THREE.PlaneGeometry(4.2, 0.7), ray, g, [-w / 2 + 1.9, 1.5 - i * 0.1, z - 0.5 + i * 0.5], [0, 0.3, -0.45]);
    // mur du fond : liège couvert de feuilles, affiches, étagères, horloge, casiers
    const z0 = -d / 2 + 0.01;
    const cork = canvasTex(700, 400, (c, W, H) => { c.fillStyle = '#c8955a'; c.fillRect(0, 0, W, H); const r = rng(3);
      for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '120,80,40' : '230,190,130'},0.35)`; c.fillRect(r() * W, r() * H, 3, 3); }
      const P = ['#ffffff', '#fff27a', '#ffb0c8', '#b0e0ff', '#c8ffb0', '#ffd090'];
      for (let i = 0; i < 16; i++) { const x = 20 + r() * (W - 120), y = 20 + r() * (H - 130), pw = 70 + r() * 50, ph = 80 + r() * 40; c.save(); c.translate(x + pw / 2, y + ph / 2); c.rotate((r() - 0.5) * 0.25);
        c.fillStyle = P[i % P.length]; c.fillRect(-pw / 2, -ph / 2, pw, ph); c.fillStyle = 'rgba(40,40,60,0.55)'; for (let k = 0; k < 5; k++) c.fillRect(-pw / 2 + 8, -ph / 2 + 14 + k * 13, pw - 16 - (k % 2) * 18, 4);
        c.fillStyle = ['#e83a3a', '#3a7ad8', '#2aa84a'][i % 3]; c.beginPath(); c.arc(0, -ph / 2 + 6, 6, 0, 7); c.fill(); c.restore(); }
      c.strokeStyle = '#8a5a2a'; c.lineWidth = 18; c.strokeRect(0, 0, W, H); });
    mesh(new THREE.PlaneGeometry(2.8, 1.6), M(cork), g, [-2.2, 1.75, z0 + 0.01]);
    shelf(g, 1.4, z0 + 0.2, 0, 41, { w: 1.7, h: 1.95 });
    shelf(g, 3.3, z0 + 0.2, 0, 43, { w: 1.7, h: 1.95, col: '#b8854a' });
    poster(g, [0.0, 2.15, z0 + 0.01], [0, 0, 0.02], 0.7, 0.95, (c, W, H) => { c.fillStyle = '#2a5ab8'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = `bold ${W * 0.18}px Montserrat, DejaVu Sans`; c.textAlign = 'center'; c.fillText('π', W / 2, H * 0.32);
      c.font = `bold ${W * 0.09}px Montserrat, DejaVu Sans`; c.fillText('3,14159…', W / 2, H * 0.5); c.fillText('a² + b² = c²', W / 2, H * 0.68); c.fillStyle = '#ffd84a'; c.fillRect(W * 0.1, H * 0.8, W * 0.8, H * 0.05); });
    poster(g, [4.45, 2.35, z0 + 0.01], [0, 0, -0.03], 0.8, 0.55, (c, W, H) => { c.fillStyle = '#7ac8ff'; c.fillRect(0, 0, W, H); const r = rng(8); c.fillStyle = '#4aa84a';
      for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(r() * W, r() * H, 30 + r() * 60, 20 + r() * 40, r(), 0, 7); c.fill(); } c.strokeStyle = '#fff'; c.lineWidth = 10; c.strokeRect(0, 0, W, H); });
    put(g, 'clock', [-0.2, 2.75, z0 + 0.05]);
    // casiers colorés sous le liège
    const LK = ['#e8503a', '#3a7ad8', '#f2b230', '#4aa86a'];
    for (let i = 0; i < 7; i++) { mesh(box(0.38, 0.8, 0.4, 0.02), toon(LK[i % 4]), g, [-3.4 + i * 0.4, 0.4, z0 + 0.22]); mesh(box(0.1, 0.03, 0.01), toon('#1a1a22', { ov: false }), g, [-3.4 + i * 0.4, 0.6, z0 + 0.43]); }
    // mur droit : tableau vert + bureau du prof
    const board = canvasTex(1100, 420, (c, W, H) => { c.fillStyle = '#2f5a42'; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.06)'; const rr = rng(77); for (let i = 0; i < 30; i++) c.fillRect(rr() * W, rr() * H, 160, 30);
      c.fillStyle = '#f4f4ec'; c.font = 'bold 54px Caveat, Montserrat, DejaVu Sans'; c.fillText(v % 2 ? 'Contrôle de maths' : 'Fractions', 60, 90);
      c.font = '44px Caveat, Montserrat, DejaVu Sans'; c.fillText('3/4 + 1/4 = 1', 80, 180); c.fillText('½ × 8 = 4', 80, 250); c.fillText('x + 3 = 7  →  x = 4', 520, 180);
      c.strokeStyle = '#f4f4ec'; c.lineWidth = 4; c.beginPath(); c.arc(800, 300, 60, 0, 7); c.stroke(); c.beginPath(); c.moveTo(740, 300); c.lineTo(860, 300); c.stroke(); });
    mesh(new THREE.PlaneGeometry(4.2, 1.6), M(board), g, [w / 2 - 0.02, 1.65, -0.5], [0, -Math.PI / 2, 0]);
    mesh(box(0.08, 0.06, 4.3), toon('#a08060'), g, [w / 2 - 0.06, 0.84, -0.5]);
    const tdesk = new THREE.Group(); tdesk.position.set(w / 2 - 1.4, 0, -1.8); tdesk.rotation.y = -Math.PI / 2; g.add(tdesk);
    mesh(box(1.6, 0.05, 0.8, 0.01), toon('#ffffff', { map: wood('#8a5a34', 21), cache: false }), tdesk, [0, 0.76, 0]);
    mesh(box(1.55, 0.7, 0.04), toon('#7a4e2c'), tdesk, [0, 0.38, -0.35]);
    for (const s of [-1, 1]) mesh(box(0.05, 0.74, 0.76), toon('#7a4e2c'), tdesk, [s * 0.76, 0.37, 0]);
    put(tdesk, 'book', [0.3, 0.79, 0], 0.3); put(tdesk, 'book', [0.32, 0.83, 0.02], -0.2); put(tdesk, 'cup', [-0.5, 0.79, 0.1]);
    // néons au plafond
    for (const x of [-2.5, 0, 2.5]) for (const z of [-2.5, 0.5, 3.0]) { mesh(box(1.3, 0.05, 0.3), glow('#fffbea'), g, [x, h - 0.03, z]); mesh(box(1.36, 0.03, 0.36), toon('#d8d8d8'), g, [x, h - 0.01, z]); }
    // tables doubles + chaises colorées (3 colonnes × 3 rangs)
    const CH = ['#e8823a', '#f2b230', '#e8823a', '#3a8ad8'];
    const cols = [-2.7, 0, 2.7], rows = [0.9, -0.7, -2.3];
    const seats = [];
    let k = 0;
    for (const z of rows) for (const x of cols) {
      desk2(g, x, z + 0.45, 100 + k);
      for (const s of [-1, 1]) { chairPlastic(g, x + s * 0.36, z - 0.08, 0, CH[(k + (s > 0 ? 1 : 0)) % CH.length]); seats.push([x + s * 0.36, z]); }
      if (k % 3 === 1) put(g, 'backpack', [x + 0.72, 0, z + 0.1], 0.6, '', 0.9);
      k++;
    }
    // places des personnages : hero au centre du 1er rang, voisin(e) à droite ; allées pour ceux qui sont debout
    const slots = { far_left: [-3.06, 0.9], left: [-1.35, 1.35], center: [-0.36, 0.9], right: [0.36, 0.9], far_right: [1.35, 1.35] };
    const used = [slots.far_left, slots.center, slots.right];
    const extras = seats.filter(([x, z]) => !used.some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1));
    // vraie lumière chaude du jour (fenêtres) + appoint
    const sun = new THREE.PointLight('#ffe0a8', 1.6, 12, 1.4); sun.position.set(-w / 2 + 1.2, 2.4, 0.5); g.add(sun);
    const fill = new THREE.PointLight('#fff4e0', 0.6, 10, 1.6); fill.position.set(1.5, 2.8, 2.5); g.add(fill);
    return { room: { w, d, h }, sky: skyMats, slots, seated: { far_left: true, center: true, right: true }, seatY: 0.45, surfaceY: 0.76, desks: true,
      extras, interior: true, mood: 'class_day' };
  },
};
export const SET_ALIASES_TOI = { classe_toi: 'classroom_toi', school_toi: 'classroom_toi' };
