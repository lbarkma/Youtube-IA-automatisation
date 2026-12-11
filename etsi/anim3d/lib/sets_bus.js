// Décors 3D de la série « Le bus de 8h15 » (10/12) : pont de la D12 un matin de givre (rambarde métallique rouge et
// blanche, fleuve gris en contrebas, rive enneigée) ; variante 1 = l'accident : rambarde arrachée, bus scolaire qui
// bascule par-dessus le bord. Même convention que sets.js (centré en 0, sol y = 0, persos tournés vers +z).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, tr } from './core.js';
import { put, slots, SETS } from './sets.js';

const F = 'Montserrat, DejaVu Sans';
const frostTex = () => canvasTex(256, 128, (c, W, H) => {
  c.fillStyle = '#9ca2ac'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { c.fillStyle = `rgba(240,248,255,${0.15 + (i % 5) * 0.08})`; c.fillRect((i * 53) % W, (i * 29) % H, 2 + (i % 4) * 3, 1 + (i % 3)); }
}, [6, 2]);

function railing(g, z, gapFrom = 99, gapTo = 99) {
  const red = toon('#d8302a'), white = toon('#f4f4f4'), post = toon('#8a8e98');
  for (let i = -15; i < 15; i++) {
    const x0 = i, x1 = i + 1; if (x1 > gapFrom && x0 < gapTo) continue;
    mesh(box(1.0, 0.12, 0.08, 0.02), i % 2 ? red : white, g, [x0 + 0.5, 1.0, z]);
    mesh(box(1.0, 0.1, 0.08, 0.02), i % 2 ? white : red, g, [x0 + 0.5, 0.55, z]);
    mesh(box(0.1, 1.1, 0.1, 0.02), post, g, [x0, 0.55, z]);
  }
}

export const SETS_BUS = {
  bridge_frost(g, v) {
    const crash = v % 2 === 1;
    // tablier : chaussée givrée, ligne centrale, trottoir, bord en béton
    mesh(new THREE.PlaneGeometry(30, 3.6), toon('#ffffff', { map: frostTex(), cache: false }), g, [0, 0, 0.6], [-Math.PI / 2, 0, 0]);
    for (let i = -7; i < 7; i++) mesh(box(1.2, 0.01, 0.12), toon('#f4f4f4', { ov: false }), g, [i * 2.2, 0.01, 0.6]);
    mesh(box(30, 0.16, 1.1), toon('#b8b8b4'), g, [0, 0.08, -1.7]);
    mesh(box(30, 0.6, 0.3), toon('#8a8a86'), g, [0, -0.3, -2.35]);
    mesh(box(30, 0.6, 0.3), toon('#8a8a86'), g, [0, -0.3, 2.55]);
    railing(g, -2.2, crash ? -0.4 : 99, crash ? 3.6 : 99);
    // panneau D12
    mesh(cyl(0.05, 0.05, 2.2, 8), toon('#8a8e98'), g, [-4.2, 1.1, -1.9]);
    const sign = canvasTex(160, 96, (c, W, H) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#e8b81a'; c.fillRect(8, 8, W - 16, H - 16); c.fillStyle = '#1a1a1a'; c.font = `900 52px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('D12', W / 2, H / 2 + 3); });
    mesh(new THREE.PlaneGeometry(0.8, 0.48), basic('#ffffff', { map: sign }), g, [-4.2, 2.3, -1.88]);
    // fleuve gris en contrebas, berge enneigée et sapins, ville au loin dans la brume
    mesh(new THREE.PlaneGeometry(90, 60), toon('#56687a'), g, [0, -6, -32], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 50; i++) mesh(box(0.6 + (i % 4) * 0.4, 0.01, 0.05), basic('#c8d8e8', { transparent: true, opacity: 0.5 }), g, [((i * 37) % 60) - 30, -5.98, -5 - ((i * 13) % 26)]);
    mesh(new THREE.PlaneGeometry(90, 14), toon('#eef4fa'), g, [0, -5.5, -40], [-Math.PI / 2 + 0.25, 0, 0]);
    for (let i = 0; i < 18; i++) put(g, 'pine', [-28 + i * 3.3, -5.4, -37 - (i % 3) * 2], 0, '', 2.2 + (i % 3) * 0.4);
    for (let i = -10; i <= 10; i++) { const h = 5 + ((i * 7 + 40) % 5) * 1.6; mesh(box(3, h, 2.4), toon(['#8a96a6', '#9aa4b2', '#7e8a9a'][(i + 10) % 3]), g, [i * 3.4, -5 + h / 2, -48]); }
    const sky = [basic('#cfdcea', { side: THREE.BackSide })]; mesh(sph(55, 16, 10), sky[0], g);
    if (crash) {
      // morceaux de rambarde tordus qui pendent dans le vide, éclats de béton
      mesh(box(1.4, 0.12, 0.08), toon('#d8302a'), g, [-0.6, 0.6, -2.5], [0.3, 0.4, -0.9]);
      mesh(box(1.2, 0.12, 0.08), toon('#f4f4f4'), g, [3.9, 0.4, -2.6], [-0.2, -0.5, 1.0]);
      for (let i = 0; i < 10; i++) mesh(box(0.15, 0.1, 0.12), toon('#a8a8a4'), g, [0.2 + (i * 0.41) % 3.2, 0.06, -1.2 - (i % 3) * 0.25], [i, i * 2, 0]);
      for (let i = 0; i < 3; i++) mesh(box(3.5, 0.01, 0.1), toon('#2a2a2a', { ov: false }), g, [1.4 + i * 0.3, 0.012, 0.4 - i * 0.6], [-Math.PI / 2, 0, 0.5 + i * 0.1]);   // traces de pneus
      // le bus bascule de côté par-dessus le bord : flanc jaune « TRANSPORT SCOLAIRE » face caméra, toit vers le fleuve
      const tilt = new THREE.Group(); tilt.position.set(0.8, 0.1, -2.6); tilt.rotation.x = -0.62; tilt.rotation.z = -0.12; g.add(tilt);
      put(tilt, 'school_bus', [0, -0.2, -1.2], 0, '', 0.8);
    }
    return { sky, room: { w: 12, d: 7, h: 8 }, outdoor: true, slots: slots(0.9, 1.1), mood: 'morning' };
  },
};
// intérieur du bus avec les persos DEBOUT dans l'allée, près de l'avant (le décor « bus » assoit tout le monde au fond)
SETS_BUS.bus_stand = (g, v) => {
  const r = SETS.bus(g, v);
  return { ...r, seated: false, slots: { far_left: [-0.6, 2.6], left: [-0.38, 2.9], center: [0, 2.8], right: [0.38, 2.9], far_right: [0.6, 2.6] } };
};
// intérieur de voiture de police vu de face (caméra au tableau de bord), sièges BAS pour ne cacher personne :
// lunette arrière sur la forêt qui défile, vitres latérales, grille de séparation, gyrophare qui teinte le plafond
SETS_BUS.police_car = (g, v) => {
  const W = 2.4, D = 3.2, H = 1.9;
  const forest = canvasTex(512, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9fb0c0'); gr.addColorStop(1, '#d8e0e6'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const x = (i * 41) % w, th = 90 + (i * 37) % 90; c.fillStyle = i % 2 ? '#2a5a3a' : '#1e4a2e'; c.beginPath(); c.moveTo(x, h - 30 - th); c.lineTo(x - 26, h - 30); c.lineTo(x + 26, h - 30); c.fill(); }
    c.fillStyle = '#6a6a62'; c.fillRect(0, h - 30, w, 30); });
  mesh(new THREE.PlaneGeometry(W, D), toon('#2a2a30'), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
  mesh(new THREE.PlaneGeometry(W, D), toon('#4a4a52'), g, [0, H, 0], [Math.PI / 2, 0, 0]);
  mesh(new THREE.PlaneGeometry(W, H), toon('#3a3a44'), g, [0, H / 2, -D / 2]);
  mesh(new THREE.PlaneGeometry(W * 0.8, 0.7), basic('#ffffff', { map: forest }), g, [0, 1.25, -D / 2 + 0.01]);   // lunette arrière
  for (const s of [-1, 1]) { mesh(new THREE.PlaneGeometry(D, H), toon('#34343c'), g, [s * W / 2, H / 2, 0], [0, -s * Math.PI / 2, 0]);
    mesh(new THREE.PlaneGeometry(1.6, 0.6), basic('#ffffff', { map: forest }), g, [s * (W / 2 - 0.01), 1.25, -0.2], [0, -s * Math.PI / 2, 0]); }
  // banquette arrière basse + dossier bas (sous les épaules), ceintures
  mesh(box(W - 0.1, 0.42, 0.7, 0.05), toon('#1e1e24'), g, [0, 0.21, -0.9]); mesh(box(W - 0.1, 0.45, 0.16, 0.05), toon('#26262e'), g, [0, 0.62, -1.22]);
  // grille de séparation police derrière les persos (haut du dossier)
  for (let i = -6; i <= 6; i++) mesh(cyl(0.012, 0.012, 0.5, 6), toon('#9a9aa4'), g, [i * 0.18, 1.1, -1.3]);
  mesh(box(W - 0.2, 0.03, 0.03), toon('#9a9aa4'), g, [0, 1.35, -1.3]);
  mesh(box(0.5, 0.05, 0.2), glow('#3a6aff'), g, [-0.5, H - 0.03, -0.6]); mesh(box(0.5, 0.05, 0.2), glow('#ff3a3a'), g, [0.5, H - 0.03, -0.6]);
  const sky = [basic('#c8d4dc')];
  return { sky, room: { w: W, d: D, h: H }, slots: { far_left: [-0.75, -0.75], left: [-0.45, -0.75], center: [0, -0.75], right: [0.45, -0.75], far_right: [0.75, -0.75] }, seated: true, seatY: 0.42, mood: 'gloomy' };
};
export const SET_ALIASES_BUS = { bridge_crash: 'bridge_frost', pont_givre: 'bridge_frost', pont_d12: 'bridge_frost' };
export const ALIAS_VARIANT_BUS = { bridge_crash: 1 };
