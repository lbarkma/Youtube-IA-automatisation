// Objets 3D ajoutés pour la série « TA crush » (01/12) : téléphone avec la note « 47 raisons », mot déchiré,
// téléphone qui filme (REC), affiche de soirée, ballon de foot. Fusionnés dans PROPS (props.js).
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

// écran : application Notes « Pourquoi j'aime Léa » (47 raisons)
const notesTex = () => tex('notes', 300, 600, (c, W, H) => {
  c.fillStyle = '#fffbe8'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#f2c12e'; c.fillRect(0, 0, W, 64);
  c.fillStyle = '#1a1a22'; c.font = `700 24px ${F}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(tr('‹ Notes', '‹ Notes'), 14, 34);
  c.font = `900 30px ${F}`; c.fillText(tr('Pourquoi', 'Why I love'), 18, 106); c.fillText(tr("j'aime Léa ♥", 'Léa ♥'), 18, 142);
  c.font = `600 21px ${F}`; c.fillStyle = '#3a3a44';
  const L = tr(['1. Son rire', '2. Ses taches de rousseur', '3. Elle dit merci au bus', '4. Elle chante faux', '5. Ses chaussures rouges', '…'], ['1. Her laugh', '2. Her freckles', '3. She thanks the bus driver', '4. She sings off-key', '5. Her red shoes', '…']);
  L.forEach((l, i) => c.fillText(l, 18, 196 + i * 40));
  c.fillStyle = '#d8302a'; c.font = `900 40px ${F}`; c.fillText(tr('47. TOUT.', '47. EVERYTHING.'), 18, 470);
  c.strokeStyle = '#e8dca8'; c.lineWidth = 1; for (let y = 176; y < H - 20; y += 40) { c.beginPath(); c.moveTo(10, y); c.lineTo(W - 10, y); c.stroke(); }
});
// écran : caméra qui filme, point rouge REC
const recTex = () => tex('rec', 600, 300, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#1a2448'); gr.addColorStop(1, '#0a0e1e'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 14; i++) { c.fillStyle = `rgba(255,216,106,${0.5 + (i % 3) * 0.15})`; c.beginPath(); c.arc(30 + i * 42, H * 0.62 + Math.sin(i) * 10, 5, 0, 7); c.fill(); }
  c.fillStyle = '#2a3058'; c.fillRect(0, H * 0.7, W, H * 0.3);
  // deux silhouettes au milieu (eux, sur le pont)
  for (const [x, col] of [[W * 0.44, '#1f5bff'], [W * 0.56, '#1e6b5a']]) { c.fillStyle = col; c.fillRect(x - 18, H * 0.5, 36, 70); c.fillStyle = '#f0c8a8'; c.beginPath(); c.arc(x, H * 0.43, 24, 0, 7); c.fill(); }
  c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 4;
  for (const [x, y, sx, sy] of [[20, 20, 1, 1], [W - 20, 20, -1, 1], [20, H - 20, 1, -1], [W - 20, H - 20, -1, -1]]) { c.beginPath(); c.moveTo(x, y + sy * 34); c.lineTo(x, y); c.lineTo(x + sx * 34, y); c.stroke(); }
  c.fillStyle = '#ff2a2a'; c.beginPath(); c.arc(48, 52, 13, 0, 7); c.fill();
  c.fillStyle = '#fff'; c.font = `900 30px ${F}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('REC  00:07', 72, 53);
});
// papier du mot : écriture manuscrite bleue, bord bas déchiré
const noteTex = () => tex('torn_note', 320, 260, (c, W, H) => {
  c.fillStyle = '#fdfdf6'; c.fillRect(0, 0, W, H);
  c.strokeStyle = '#a8c8ef'; c.lineWidth = 2; for (let y = 50; y < H; y += 44) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.strokeStyle = '#ef8a8a'; c.beginPath(); c.moveTo(36, 0); c.lineTo(36, H); c.stroke();
  c.fillStyle = '#1d3fa0'; c.font = `italic 700 38px ${F}`; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  tr(['Minuit.', 'Le pont.', 'Il faut que…'], ['Midnight.', 'The bridge.', 'We have to…']).forEach((l, i) => c.fillText(l, 50, 44 + i * 44));
});
// affiche de soirée
const flyerTex = () => tex('flyer', 300, 420, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#7a2ad8'); gr.addColorStop(1, '#ff4a8c'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 30; i++) { c.fillStyle = ['#ffd84a', '#5ad1ff', '#fff'][i % 3]; c.beginPath(); c.arc((i * 71) % W, (i * 113) % H, 4 + (i % 4), 0, 7); c.fill(); }
  c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 64px ${F}`; c.fillText(tr('SOIRÉE', 'PARTY'), W / 2, H * 0.3);
  c.fillStyle = '#ffd84a'; c.font = `900 40px ${F}`; c.fillText(tr('CE SOIR', 'TONIGHT'), W / 2, H * 0.5); c.fillText('21H', W / 2, H * 0.62);
  c.fillStyle = '#fff'; c.font = `700 22px ${F}`; c.fillText(tr('chez Théo', "at Théo's"), W / 2, H * 0.8);
});

function phoneBody(g, w = 0.078, h = 0.16, col = '#20222c') {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
  mesh(cyl(0.0035, 0.0035, 0.002, 10), T('#3a3a44', { ov: false }), g, [0, h - 0.008, 0.0065], [Math.PI / 2, 0, 0]);   // caméra avant
  mesh(box(0.003, 0.02, 0.004), T('#3a3a44'), g, [w / 2 + 0.001, h * 0.7, 0]);   // bouton latéral
}

export const PROPS3 = {
  // téléphone, écran = note « Pourquoi j'aime Léa · 47 raisons »
  phone_notes: (g) => { phoneBody(g); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: notesTex() }), g, [0, 0.08, 0.0068]); },
  // téléphone tenu à l'horizontale qui filme (point rouge REC, coque rose)
  phone_rec: (g) => {
    const p = new THREE.Group(); p.position.set(0, 0.045, 0); p.rotation.z = Math.PI / 2; g.add(p);
    mesh(box(0.08, 0.165, 0.012, 0.012), T('#f07aa8'), p, [0, 0, 0]);
    mesh(new THREE.PlaneGeometry(0.152, 0.07), glow('#ffffff', { map: recTex() }), g, [0, 0.045, 0.0068]);
    for (const [x, y] of [[-0.06, 0.03], [-0.06, 0.012]]) mesh(cyl(0.007, 0.007, 0.004, 14), T('#1a1a22'), g, [x, y + 0.02, -0.007], [Math.PI / 2, 0, 0]);   // objectifs au dos
    mesh(sph(0.006, 8, 6), glow('#ffffff'), g, [-0.04, 0.07, -0.007]);   // flash
  },
  // mot plié puis déplié, bas déchiré en dents de scie
  torn_note: (g) => {
    const w = 0.16, h = 0.13, s = new THREE.Shape(); s.moveTo(-w / 2, h / 2); s.lineTo(w / 2, h / 2); s.lineTo(w / 2, -h / 2 + 0.01);
    for (let i = 0; i <= 10; i++) s.lineTo(w / 2 - i * w / 10, -h / 2 + (i % 2 ? 0.0 : 0.018) + Math.sin(i * 2.3) * 0.006);
    s.lineTo(-w / 2, h / 2);
    const geo = new THREE.ShapeGeometry(s); const uv = geo.attributes.uv; const pos = geo.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + w / 2) / w, (pos.getY(i) + h / 2) / h);
    mesh(geo, basic('#ffffff', { map: noteTex(), side: THREE.DoubleSide }), g, [0, 0.004, 0], [-Math.PI / 2, 0, 0.08]);
    mesh(box(0.002, 0.002, h * 0.9), T('#d8d4c4', { ov: false }), g, [0.0, 0.006, 0], [0, 0.08, 0]);   // pli
  },
  // affiche de la soirée de Théo (se pose debout, contre un casier ou un mur)
  party_flyer: (g) => { mesh(box(0.31, 0.43, 0.004), T('#ffffff'), g, [0, 0.215, 0]); mesh(new THREE.PlaneGeometry(0.3, 0.42), basic('#ffffff', { map: flyerTex() }), g, [0, 0.215, 0.003]);
    for (const [x, y] of [[-0.13, 0.41], [0.13, 0.41]]) mesh(box(0.05, 0.02, 0.002), basic('#e8dca8', { transparent: true, opacity: 0.8 }), g, [x, y, 0.005], [0, 0, x > 0 ? -0.5 : 0.5]); },
  // ballon de foot à pentagones
  football: (g) => { mesh(sph(0.11, 24, 18), T('#f8f8f8'), g, [0, 0.11, 0]);
    const n = [[0, 1, 0], [0.89, 0.45, 0], [-0.89, 0.45, 0], [0.28, 0.45, 0.85], [-0.28, 0.45, -0.85], [0.72, -0.45, 0.52], [-0.72, -0.45, -0.52], [0, -1, 0], [0.28, -0.45, -0.85], [-0.28, -0.45, 0.85], [0.72, 0.45, -0.52], [-0.72, 0.45, 0.52]];
    for (const [x, y, z] of n) { const v = new THREE.Vector3(x, y, z).normalize(); const m = mesh(new THREE.CircleGeometry(0.036, 5), T('#1a1a22', { ov: false, side: THREE.DoubleSide }), g, [v.x * 0.1105, 0.11 + v.y * 0.1105, v.z * 0.1105]); m.lookAt(v.x * 2, 0.11 + v.y * 2, v.z * 2); } },
};
export const PROP_ALIASES3 = {
  note_47: 'phone_notes', notes: 'phone_notes', telephone_note: 'phone_notes', mot: 'torn_note', mot_dechire: 'torn_note', note: 'torn_note',
  rec: 'phone_rec', filme: 'phone_rec', camera_phone: 'phone_rec', affiche: 'party_flyer', flyer: 'party_flyer', ballon: 'football', soccer_ball: 'football',
};
