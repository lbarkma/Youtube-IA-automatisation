// Objets 3D de la série « QI infini » (09/12) : bouton du gaz ouvert à fond avec une trace de gant, maison en
// « rayons X » (nuage de gaz rouge au rez-de-chaussée), traces de pas qui brillent dans le givre.
// Même convention que props.js : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const F = 'Montserrat, DejaVu Sans';

// façade de la cuisinière : 3 boutons, celui du milieu tourné sur MAX, empreinte de gant grise dessus
const knobPanelTex = () => canvasTex(512, 256, (c, W, H) => {
  c.fillStyle = '#eceae4'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#d4d0c8'; c.fillRect(0, H - 24, W, 24);
  c.font = `800 22px ${F}`; c.textAlign = 'center'; c.fillStyle = '#5a5a60';
  for (const [x, lab] of [[96, '0'], [256, 'MAX'], [416, '0']]) c.fillText(lab, x, 44);
  c.fillStyle = '#d8302a'; c.font = `900 26px ${F}`; c.fillText(tr('GAZ', 'GAS'), 256, H - 36);
});
// empreinte de gant (paume + 4 doigts), texture transparente
const gloveTex = () => canvasTex(256, 256, (c, W, H) => {
  c.clearRect(0, 0, W, H); c.fillStyle = 'rgba(40,40,46,0.55)';
  c.beginPath(); c.ellipse(128, 160, 54, 62, 0, 0, 7); c.fill();
  for (const [x, y, r] of [[78, 78, -0.35], [112, 62, -0.12], [148, 62, 0.12], [182, 78, 0.35]]) { c.save(); c.translate(x, y); c.rotate(r); c.beginPath(); c.ellipse(0, 0, 15, 40, 0, 0, 7); c.fill(); c.restore(); }
  c.strokeStyle = 'rgba(20,20,24,0.5)'; c.lineWidth = 3; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(90 + i * 9, 130); c.lineTo(84 + i * 10, 200); c.stroke(); }
});

function knob(g, x, angle, red) {
  const k = new THREE.Group(); k.position.set(x, 0.1, 0.012); g.add(k);
  mesh(cyl(0.032, 0.036, 0.03, 24), T(red ? '#2a2a30' : '#3a3a42'), k, [0, 0, 0.015], [Math.PI / 2, 0, 0]);
  const ptr = new THREE.Group(); ptr.rotation.z = angle; k.add(ptr);
  mesh(box(0.012, 0.05, 0.012), red ? glow('#ff3a2a') : T('#e8e8ea'), ptr, [0, 0.012, 0.034]);
  return k;
}

export const PROPS_QI = {
  // gros plan : façade de cuisinière, bouton du gaz du milieu tourné à fond + trace de gant (label inutilisé)
  gas_knob: (g) => {
    mesh(box(0.42, 0.2, 0.02, 0.01), T('#ffffff', { map: knobPanelTex() }), g, [0, 0.1, 0]);
    knob(g, -0.14, 0, false); const k = knob(g, 0, -2.4, true); knob(g, 0.14, 0, false);
    mesh(new THREE.PlaneGeometry(0.075, 0.075), basic('#ffffff', { map: gloveTex(), transparent: true, depthWrite: false }), k, [0.004, 0.006, 0.033]);
    // fuite : petites bouffées vertes au-dessus
    for (const [x, y, r] of [[-0.05, 0.24, 0.03], [0.04, 0.27, 0.025], [0.0, 0.31, 0.02]]) mesh(sph(r, 12, 10), basic('#8aff6a', { transparent: true, opacity: 0.35, depthWrite: false }), g, [x, y, 0.02]);
  },
  // maison en « rayons X » : murs bleus translucides, étage + rez-de-chaussée, nuage de gaz rouge en bas, lit à l'étage
  house_xray: (g) => {
    const wall = basic('#7ad8ff', { transparent: true, opacity: 0.28, depthWrite: false });
    const edge = glow('#bff0ff');
    mesh(box(0.5, 0.42, 0.34), wall, g, [0, 0.21, 0]);
    mesh(new THREE.ConeGeometry(0.4, 0.2, 4), basic('#7ad8ff', { transparent: true, opacity: 0.35, depthWrite: false }), g, [0, 0.52, 0], [0, Math.PI / 4, 0]);
    for (const [x, y, z, w, h, d] of [[0, 0.21, 0.171, 0.5, 0.006, 0.006], [0, 0.0, 0.171, 0.5, 0.006, 0.006], [0, 0.42, 0.171, 0.5, 0.006, 0.006], [-0.25, 0.21, 0.171, 0.006, 0.42, 0.006], [0.25, 0.21, 0.171, 0.006, 0.42, 0.006]]) mesh(box(w, h, d), edge, g, [x, y, z]);
    for (const [x, y, r] of [[-0.12, 0.1, 0.09], [0.06, 0.09, 0.1], [0.16, 0.11, 0.07], [-0.02, 0.14, 0.08]]) mesh(sph(r, 14, 12), basic('#ff3a2a', { transparent: true, opacity: 0.55, depthWrite: false }), g, [x, y, 0.02]);
    mesh(box(0.14, 0.03, 0.08), T('#f4f4f4'), g, [-0.12, 0.24, 0.05]); mesh(box(0.05, 0.03, 0.08), T('#3a8ad8'), g, [0.1, 0.24, 0.05]);
  },
  // ta maison qui explose : façade beige, flammes qui sortent des fenêtres et du toit, fumée noire, débris
  house_burning: (g) => {
    mesh(box(0.9, 0.62, 0.5), T('#e8dcc4'), g, [0, 0.31, 0]); mesh(new THREE.ConeGeometry(0.72, 0.36, 4), T('#8a3a2a'), g, [0, 0.8, 0], [0, Math.PI / 4, 0], [1, 1, 0.6]);
    mesh(box(0.2, 0.34, 0.02), T('#2a4a7a'), g, [0.18, 0.17, 0.26]);
    for (const [x, y] of [[-0.25, 0.42], [0.25, 0.42], [-0.25, 0.16]]) mesh(new THREE.PlaneGeometry(0.2, 0.16), glow('#ffcf4a'), g, [x, y, 0.255]);
    for (const [x, y, h, c] of [[-0.25, 0.5, 0.32, '#ff7a1a'], [0.25, 0.5, 0.36, '#ffb41a'], [-0.25, 0.22, 0.26, '#ff4a1a'], [-0.1, 0.95, 0.5, '#ff7a1a'], [0.15, 0.92, 0.42, '#ffb41a'], [0.32, 0.85, 0.3, '#ff4a1a'], [-0.32, 0.86, 0.34, '#ffb41a']]) mesh(new THREE.ConeGeometry(0.09, h, 10), glow(c), g, [x, y + h / 2, 0.27]);
    for (const [x, y, r] of [[-0.15, 1.35, 0.16], [0.12, 1.45, 0.2], [0.35, 1.3, 0.13], [-0.35, 1.25, 0.12], [0.0, 1.65, 0.22]]) mesh(sph(r, 12, 10), T('#2a2a30'), g, [x, y, 0.1]);
    for (let i = 0; i < 9; i++) mesh(box(0.05, 0.03, 0.04), T(i % 2 ? '#8a3a2a' : '#e8dcc4'), g, [Math.cos(i * 0.7) * (0.55 + (i % 3) * 0.1), 0.5 + (i % 4) * 0.22, 0.3], [i, i * 2, 0]);
  },
  // chien couché face caméra (museau, oreilles tombantes, yeux, collier rouge, queue), cœur rouge au-dessus
  dog_face: (g) => {
    const fur = T('#c8823a'), light = T('#f0d0a0'), dark = T('#5a3a20');
    mesh(sph(0.2, 18, 14), fur, g, [0, 0.16, -0.12], [0, 0, 0], [1.1, 0.75, 1.6]);   // corps couché
    for (const x of [-0.11, 0.11]) mesh(cap(0.045, 0.16, 6, 10), fur, g, [x, 0.05, 0.12], [Math.PI / 2, 0, 0]);   // pattes avant
    mesh(sph(0.15, 18, 14), fur, g, [0, 0.33, 0.12]);   // tête
    mesh(sph(0.08, 14, 10), light, g, [0, 0.29, 0.24], [0, 0, 0], [1.1, 0.8, 1]);   // museau
    mesh(sph(0.032, 10, 8), T('#1a1a1e'), g, [0, 0.32, 0.31]);   // truffe
    for (const x of [-0.06, 0.06]) { mesh(sph(0.03, 10, 8), T('#ffffff'), g, [x, 0.39, 0.25]); mesh(sph(0.017, 8, 6), T('#1a1a1e'), g, [x, 0.39, 0.275]); }
    for (const s of [-1, 1]) mesh(sph(0.07, 12, 10), dark, g, [s * 0.15, 0.3, 0.1], [0, 0, s * 0.3], [0.55, 1.4, 0.5]);   // oreilles
    mesh(new THREE.TorusGeometry(0.11, 0.018, 8, 20), T('#d8302a'), g, [0, 0.22, 0.1], [Math.PI / 2, 0, 0]);   // collier
    mesh(cap(0.025, 0.14, 6, 8), fur, g, [0.2, 0.2, -0.38], [0.6, 0, -0.9]);   // queue
    mesh(sph(0.05, 12, 10), glow('#ff2a4a'), g, [-0.06, 0.53, 0.1], [0, 0, 0], [1, 1, 0.6]); mesh(sph(0.05, 12, 10), glow('#ff2a4a'), g, [0.06, 0.53, 0.1], [0, 0, 0], [1, 1, 0.6]); mesh(new THREE.ConeGeometry(0.085, 0.1, 16), glow('#ff2a4a'), g, [0, 0.46, 0.1], [Math.PI, 0, 0]);   // cœur
  },
  // traces de pas qui brillent dans le givre (vue de dessus, alignées vers le fond)
  frost_footprints: (g) => {
    const m = basic('#bff4ff', { transparent: true, opacity: 0.9, depthWrite: false });
    for (let i = 0; i < 12; i++) { const side = i % 2 ? 0.14 : -0.14; const p = mesh(new THREE.CircleGeometry(0.1, 14), m, g, [side, 0.015, 1.6 - i * 0.55], [-Math.PI / 2, 0, 0], [0.75, 1.5, 1]); p.renderOrder = 2; }
  },
};
export const PROP_ALIASES_QI = { bouton_gaz: 'gas_knob', gaz: 'gas_knob', maison_rayons_x: 'house_xray', xray: 'house_xray', traces_givre: 'frost_footprints', maison_en_feu: 'house_burning', footprints: 'frost_footprints' };
