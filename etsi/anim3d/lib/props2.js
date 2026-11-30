// Objets 3D ajoutés pour la série « Le monstre » (01/12) : misère, cuisine, courses. Fusionnés dans PROPS (props.js).
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, rnd, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };

// étiquette de canette de bière (vert, bandeau doré, « BIÈRE »)
const canTex = () => tex('can', 256, 128, (c, W, H) => {
  c.fillStyle = '#2f7a3a'; c.fillRect(0, 0, W, H); c.fillStyle = '#e8c23a'; c.fillRect(0, H * 0.38, W, H * 0.26);
  c.fillStyle = '#1a3a1a'; c.font = `900 ${H * 0.22}px Montserrat, DejaVu Sans`; c.textAlign = 'center'; c.textBaseline = 'middle';
  for (const x of [W * 0.25, W * 0.75]) c.fillText(tr('BIÈRE', 'BEER'), x, H * 0.51);
  c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(W * 0.05, 0, W * 0.04, H);
});
function can(g, pos = [0, 0, 0], rot = [0, 0, 0], crushed = 0) {
  const p = new THREE.Group(); p.position.set(...pos); p.rotation.set(...rot); g.add(p);
  const h = 0.12 * (1 - crushed * 0.45);
  mesh(cyl(0.033, 0.033, h, 18), T('#ffffff', { map: canTex() }), p, [0, h / 2, 0], [0, 0, 0], [1 + crushed * 0.25, 1, 1 - crushed * 0.35]);
  mesh(cyl(0.028, 0.033, 0.012, 18), T('#c8ccd4'), p, [0, h + 0.006, 0], [0, 0, 0], [1 + crushed * 0.25, 1, 1 - crushed * 0.35]);
  mesh(box(0.02, 0.003, 0.012), T('#9aa0aa', { ov: false }), p, [0.006, h + 0.013, 0]);
  return p;
}
// tache / salissure (disque sombre aplati)
function stain(g, pos, r, color = '#6a5a3a', rot = [-Math.PI / 2, 0, 0], op = 0.55) {
  return mesh(new THREE.CircleGeometry(r, 18), basic(color, { transparent: true, opacity: op, depthWrite: false }), g, pos, rot);
}

const letterTex = () => tex('red_letter', 256, 360, (c, W, H) => {
  c.fillStyle = '#fbfaf4'; c.fillRect(0, 0, W, H); c.fillStyle = '#d8302a'; c.fillRect(0, 0, W, H * 0.2);
  c.fillStyle = '#fff'; c.font = `900 ${H * 0.065}px Montserrat, DejaVu Sans`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(tr('DERNIER', 'FINAL'), W / 2, H * 0.07); c.fillText(tr('AVERTISSEMENT', 'NOTICE'), W / 2, H * 0.14);
  c.fillStyle = '#9a9aa0'; for (let i = 0; i < 9; i++) c.fillRect(W * 0.12, H * (0.28 + i * 0.06), W * (i % 3 === 2 ? 0.5 : 0.76), H * 0.018);
  c.fillStyle = '#d8302a'; c.font = `900 ${H * 0.08}px Montserrat, DejaVu Sans`; c.fillText('-1 240 €', W / 2, H * 0.88);
  c.strokeStyle = '#d8302a'; c.lineWidth = 6; c.strokeRect(W * 0.08, H * 0.8, W * 0.84, H * 0.15);
});
const towelTex = () => tex('towel', 128, 128, (c, W) => {
  c.fillStyle = '#f2ece0'; c.fillRect(0, 0, W, W); c.fillStyle = 'rgba(200,60,50,0.75)';
  for (let i = 0; i < 8; i += 2) { c.fillRect(i * 16, 0, 16, W); c.fillRect(0, i * 16, W, 16); }
  c.fillStyle = 'rgba(90,70,40,0.35)'; c.beginPath(); c.arc(80, 50, 22, 0, 7); c.fill();
});
const crustTex = () => tex('crust', 256, 128, (c, W, H) => {
  c.fillStyle = '#c07a30'; c.fillRect(0, 0, W, H); const R = rnd(7);
  for (let i = 0; i < 260; i++) { c.fillStyle = R() < 0.5 ? 'rgba(120,60,20,0.35)' : 'rgba(240,200,120,0.35)'; c.fillRect(R() * W, R() * H, 2 + R() * 4, 1 + R() * 3); }
  c.fillStyle = 'rgba(90,45,15,0.5)'; for (let i = 0; i < 5; i++) { c.beginPath(); c.ellipse(30 + i * 48, H / 2, 6, 26, 0.5, 0, 6.3); c.fill(); }
});
const crumbTex = () => tex('crumb', 128, 128, (c, W, H) => {
  c.fillStyle = '#b8742c'; c.beginPath(); c.arc(W / 2, H / 2, W / 2, 0, 6.3); c.fill(); c.fillStyle = '#eedcb0'; c.beginPath(); c.arc(W / 2, H / 2, W / 2 - 9, 0, 6.3); c.fill();
  const R = rnd(11); c.fillStyle = '#c8aa78'; for (let i = 0; i < 26; i++) { c.beginPath(); c.ellipse(20 + R() * 88, 20 + R() * 88, 2 + R() * 6, 2 + R() * 4, R() * 3, 0, 6.3); c.fill(); }
  c.strokeStyle = '#a88a58'; c.lineWidth = 2; c.beginPath(); c.moveTo(40, 30); c.lineTo(60, 64); c.lineTo(52, 96); c.stroke();
});
const ecgTex = () => tex('ecg', 512, 320, (c, W, H) => {
  c.fillStyle = '#06140e'; c.fillRect(0, 0, W, H);
  c.strokeStyle = 'rgba(40,120,80,0.25)'; c.lineWidth = 1; for (let x = 0; x < W; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y < H; y += 32) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.strokeStyle = '#3cff8a'; c.lineWidth = 6; c.shadowColor = '#3cff8a'; c.shadowBlur = 14; c.beginPath(); c.moveTo(0, 170);
  const pts = [[40, 170], [60, 170], [72, 120], [84, 230], [96, 150], [110, 170], [170, 170], [182, 150], [194, 190], [206, 170]]; for (const [x, y] of pts) c.lineTo(x, y); c.lineTo(W, 170); c.stroke();
  c.shadowBlur = 0; c.fillStyle = '#ff4a4a'; c.font = '900 64px sans-serif'; c.textAlign = 'right'; c.fillText('0', W - 24, 76); c.font = '900 26px sans-serif'; c.fillText('BPM', W - 24, 108);
  c.fillStyle = '#3cff8a'; c.textAlign = 'left'; c.font = '900 26px sans-serif'; c.fillText('ECG  II', 20, 40);
});
const mirrorTex = () => tex('mirror_cracked', 256, 320, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#dfeef6'); gr.addColorStop(0.5, '#b8cfdc'); gr.addColorStop(1, '#8fa8b8');
  c.fillStyle = gr; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.5)'; c.save(); c.translate(W * 0.25, 0); c.rotate(0.5); c.fillRect(0, 0, 18, H * 1.4); c.fillRect(34, 0, 8, H * 1.4); c.restore();
  c.strokeStyle = '#2a3440'; c.lineWidth = 3; const cx = W * 0.62, cy = H * 0.38;
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + 0.3; let x = cx, y = cy; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 4; k++) { x += Math.cos(a + (k % 2 ? 0.25 : -0.2)) * 34; y += Math.sin(a + (k % 2 ? 0.25 : -0.2)) * 34; c.lineTo(x, y); } c.stroke(); }
  c.beginPath(); c.arc(cx, cy, 22, 0, 7); c.stroke(); c.beginPath(); c.arc(cx, cy, 50, 0.3, 2.2); c.stroke();
  c.fillStyle = 'rgba(80,70,50,0.35)'; c.beginPath(); c.arc(W * 0.15, H * 0.85, 30, 0, 7); c.fill();
});
const boxTex = (key, bg, fg, txt) => tex(key, 128, 160, (c, W, H) => {
  c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.fillRect(W * 0.1, H * 0.35, W * 0.8, H * 0.3);
  c.fillStyle = bg; c.font = `900 ${H * 0.13}px Montserrat, DejaVu Sans`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2, H * 0.5);
});
function scrambled(g, y, r, s = 1) {   // œufs brouillés : grumeaux jaunes + morceaux de tomate + persil
  const R = rnd(7 * s);
  for (let i = 0; i < 14; i++) { const a = R() * 6.28, d = R() * r; mesh(sph(0.022 + R() * 0.018, 8, 6), T(i % 3 ? '#f6d24a' : '#fbe58a', { ov: false }), g, [Math.cos(a) * d, y, Math.sin(a) * d], [0, 0, 0], [1.3, 0.55, 1.1]); }
  for (let i = 0; i < 5; i++) { const a = R() * 6.28, d = R() * r * 0.8; mesh(box(0.022, 0.012, 0.022), T('#d8302a', { ov: false }), g, [Math.cos(a) * d, y + 0.012, Math.sin(a) * d], [0, R(), 0]); }
  for (let i = 0; i < 4; i++) { const a = R() * 6.28, d = R() * r * 0.7; mesh(box(0.008, 0.004, 0.008), T('#3a9a4a', { ov: false }), g, [Math.cos(a) * d, y + 0.02, Math.sin(a) * d]); }
}

export const PROPS2 = {
  beer_can: (g) => { can(g); },
  beer_can_crushed: (g) => { can(g, [0, 0.03, 0], [Math.PI / 2, 0, 0.4], 1); },
  // tas de canettes écrasées et debout (sol de la chambre, table…)
  beer_cans: (g) => { const R = rnd(3); for (let i = 0; i < 9; i++) { const a = R() * 6.28, d = 0.08 + R() * 0.38; const lying = i % 3 !== 0; can(g, [Math.cos(a) * d, lying ? 0.033 : 0, Math.sin(a) * d], lying ? [Math.PI / 2, 0, R() * 6.28] : [0, R() * 6, 0], lying ? 0.6 + R() * 0.4 : 0); } },
  beer_bottle: (g) => { const m = T('#6a3a12'); mesh(cyl(0.035, 0.035, 0.16, 16), m, g, [0, 0.08, 0]); mesh(cyl(0.014, 0.035, 0.06, 16), m, g, [0, 0.19, 0]); mesh(cyl(0.014, 0.014, 0.04, 12), m, g, [0, 0.24, 0]); mesh(cyl(0.017, 0.017, 0.01, 12), T('#e8c23a'), g, [0, 0.265, 0]); mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.06, 16, 1, true), T('#f4e8c8', { ov: false }), g, [0, 0.08, 0]); },
  bread_loaf: (g) => { mesh(cap(0.045, 0.5, 8, 16), T('#e0a050'), g, [0, 0.045, 0], [0, 0, Math.PI / 2], [1, 1, 0.85]); for (let i = 0; i < 4; i++) mesh(box(0.06, 0.008, 0.02), T('#f4d08a', { ov: false }), g, [-0.18 + i * 0.12, 0.085, 0], [0, 0.5, 0]); },
  // bout de baguette rassis : croûte dorée texturée, grignes, tranche de mie trouée et sèche, miettes
  bread_stale: (g) => {
    const crust = T('#ffffff', { map: crustTex() });
    mesh(cap(0.055, 0.2, 10, 20), crust, g, [0, 0.05, 0], [0, 0, Math.PI / 2], [1, 1, 0.82]);
    for (let i = 0; i < 3; i++) mesh(box(0.07, 0.004, 0.022, 0.002), T('#e8b868', { ov: false }), g, [-0.08 + i * 0.075, 0.0915, 0], [0, 0.6, 0]);
    mesh(cyl(0.05, 0.05, 0.006, 22), T('#ffffff', { map: crumbTex(), ov: false }), g, [0.128, 0.05, 0], [0, 0, Math.PI / 2], [1, 1, 0.82]);
    for (const [x, z, r] of [[0.2, 0.06, 0.008], [0.17, -0.07, 0.006], [0.24, -0.02, 0.01], [-0.05, 0.08, 0.006], [0.1, 0.09, 0.007]]) mesh(sph(r, 6, 5), T('#d8a860', { ov: false }), g, [x, r * 0.6, z]);
  },
  // pain caché sous un torchon à carreaux, sur une assiette ébréchée : le torchon est replié, le bout de pain dépasse
  towel_bread: (g) => {
    mesh(cyl(0.24, 0.2, 0.025, 28), T('#e8e4da'), g, [0, 0.012, 0]); mesh(cyl(0.17, 0.17, 0.002, 28), T('#d8d2c4', { ov: false }), g, [0, 0.026, 0]);
    const b = new THREE.Group(); b.position.set(0.02, 0.026, 0); b.rotation.y = 0.25; g.add(b); PROPS2.bread_stale(b);
    const cloth = T('#ffffff', { map: towelTex(), side: THREE.DoubleSide });
    mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.26, 18, 1, true, -Math.PI / 2, Math.PI), cloth, g, [-0.07, 0.07, 0.01], [Math.PI / 2, 0, Math.PI / 2 + 0.25]);   // pan qui recouvre la moitié du pain
    mesh(box(0.3, 0.006, 0.26), cloth, g, [-0.12, 0.03, 0.04], [0, 0.25, 0.04]);   // reste du torchon à plat
    mesh(box(0.12, 0.006, 0.26), cloth, g, [-0.24, 0.06, 0.02], [0, 0.25, -0.5]);   // bord relevé
  },
  // moniteur cardiaque d'hôpital : ligne plate, 0 BPM (la mort du héros)
  heart_monitor: (g) => {   // compact (posé / « big ») : écran + poignée + câbles
    mesh(box(0.5, 0.36, 0.14, 0.03), T('#d8dce2'), g, [0, 0.2, 0]); mesh(box(0.44, 0.28, 0.01), basic('#ffffff', { map: ecgTex() }), g, [0, 0.21, 0.071]);
    mesh(box(0.3, 0.03, 0.03, 0.01), T('#9aa0a8'), g, [0, 0.4, 0]); mesh(box(0.36, 0.02, 0.18), T('#6a7078'), g, [0, 0.01, 0]);
    mesh(sph(0.018, 10, 8), glow('#ff3030'), g, [0.2, 0.05, 0.072]); for (let i = 0; i < 3; i++) mesh(box(0.04, 0.02, 0.01), T('#4a5058', { ov: false }), g, [-0.16 + i * 0.06, 0.05, 0.072]);
  },
  egg: (g) => { mesh(sph(0.025, 14, 10), T('#f6efe2'), g, [0, 0.03, 0], [0, 0, 0], [0.85, 1.15, 0.85]); },
  egg_carton: (g) => { mesh(box(0.2, 0.05, 0.13, 0.01), T('#c8b48a'), g, [0, 0.025, 0]); for (let i = 0; i < 6; i++) mesh(sph(0.026, 12, 8), T('#f6efe2'), g, [-0.065 + (i % 3) * 0.065, 0.055, i < 3 ? -0.032 : 0.032], [0, 0, 0], [0.85, 1.1, 0.85]); const lid = new THREE.Group(); lid.position.set(0, 0.05, -0.065); lid.rotation.x = -1.9; g.add(lid); mesh(box(0.2, 0.012, 0.13), T('#c8b48a'), lid, [0, 0, 0.065]); },
  tomato: (g) => { mesh(sph(0.04, 16, 12), T('#e0342a'), g, [0, 0.036, 0], [0, 0, 0], [1, 0.85, 1]); for (let i = 0; i < 5; i++) mesh(box(0.03, 0.004, 0.008), T('#3a9a3a', { ov: false }), g, [Math.cos(i * 1.26) * 0.012, 0.07, Math.sin(i * 1.26) * 0.012], [0, -i * 1.26, 0]); mesh(cyl(0.004, 0.004, 0.015), T('#3a7a3a'), g, [0, 0.078, 0]); },
  tomatoes: (g) => { for (const [x, z] of [[0, 0], [0.075, 0.02], [0.035, -0.06]]) { const p = new THREE.Group(); p.position.set(x, 0, z); g.add(p); PROPS2.tomato(p); } },
  // poêle avec œufs brouillés (fumée gérée par fx « steam »)
  frying_pan: (g) => { mesh(cyl(0.15, 0.12, 0.04, 28), T('#2a2a30'), g, [0, 0.02, 0]); mesh(cyl(0.135, 0.135, 0.005, 28), T('#3a3a44', { ov: false }), g, [0, 0.036, 0]); mesh(cap(0.014, 0.22, 4, 8), T('#1a1a1e'), g, [0.27, 0.04, 0], [0, 0, Math.PI / 2 - 0.08]); scrambled(g, 0.045, 0.1, 1); },
  // assiette d'œufs brouillés (+ tranche de pain)
  plate_eggs: (g) => { mesh(cyl(0.12, 0.1, 0.02, 28), T('#f8f8f8'), g, [0, 0.01, 0]); mesh(cyl(0.085, 0.085, 0.004, 28), T('#e8eef2', { ov: false }), g, [0, 0.021, 0]); scrambled(g, 0.03, 0.06, 2); mesh(box(0.08, 0.018, 0.05, 0.008), T('#e8b060'), g, [0.07, 0.03, 0.04], [0, 0.6, 0]); },
  // lettre de relance rouge « DERNIER AVERTISSEMENT »
  red_letter: (g) => { mesh(new THREE.PlaneGeometry(0.21, 0.297), basic('#fff', { map: letterTex(), side: THREE.DoubleSide }), g, [0, 0.003, 0], [-Math.PI / 2, 0, 0]); mesh(box(0.215, 0.002, 0.3), T('#e8e4da'), g, [0, 0.001, 0]); },
  // miroir fêlé (mural, se pose debout)
  mirror_cracked: (g) => { mesh(box(0.56, 0.72, 0.03, 0.01), T('#6a4a2a'), g, [0, 0.36, 0]); mesh(new THREE.PlaneGeometry(0.48, 0.64), basic('#fff', { map: mirrorTex() }), g, [0, 0.36, 0.017]); },
  // matelas posé par terre, taché, drap froissé
  mattress: (g) => { mesh(box(1.4, 0.18, 2.0, 0.05), T('#d8cfb4'), g, [0, 0.09, 0]); for (const [x, z, r] of [[-0.3, 0.2, 0.18], [0.35, -0.5, 0.12], [0.1, 0.6, 0.09]]) stain(g, [x, 0.181, z], r, '#9a8458'); mesh(box(1.0, 0.08, 0.9, 0.04), T('#8a96a8'), g, [0.1, 0.2, 0.35], [0.05, 0.2, 0.04]); mesh(box(0.55, 0.1, 0.35, 0.05), T('#e8e2d0'), g, [-0.25, 0.23, -0.75]); },
  trash_bag: (g) => { const m = T('#22242a'); mesh(sph(0.22, 16, 12), m, g, [0, 0.2, 0], [0, 0, 0], [1, 0.95, 0.9]); mesh(sph(0.15, 12, 10), m, g, [0.08, 0.36, 0.02]); mesh(cyl(0.02, 0.05, 0.08, 8), m, g, [0.08, 0.5, 0.02]); for (const s of [-1, 1]) mesh(box(0.06, 0.02, 0.01), m, g, [0.08 + s * 0.035, 0.55, 0.02], [0, 0, s * 0.8]); },
  // sac de courses en papier : baguette, œufs, tomates
  shopping_bag: (g) => { mesh(box(0.28, 0.32, 0.17, 0.01), T('#c89a5a'), g, [0, 0.16, 0]); mesh(box(0.281, 0.04, 0.171), T('#a87a3a', { ov: false }), g, [0, 0.3, 0]); const b = new THREE.Group(); b.position.set(-0.05, 0.2, 0); b.rotation.z = 0.35; g.add(b); PROPS2.bread_loaf(b); const t = new THREE.Group(); t.position.set(0.07, 0.3, 0.03); g.add(t); PROPS2.tomato(t); },
  mustard_jar: (g) => { mesh(cyl(0.035, 0.035, 0.08, 14), basic('#f4e8b0', { transparent: true, opacity: 0.7 }), g, [0, 0.04, 0]); mesh(cyl(0.032, 0.032, 0.02, 14), T('#c89a2a', { ov: false }), g, [0, 0.012, 0]); mesh(cyl(0.037, 0.037, 0.02, 14), T('#d8302a'), g, [0, 0.09, 0]); },
  // frigo ouvert et vide : quelques bières et un pot de moutarde, lumière froide
  fridge_empty: (g) => {
    const w = T('#e8e4d8'); mesh(box(0.7, 1.8, 0.04), w, g, [0, 0.9, -0.31]); for (const s of [-1, 1]) mesh(box(0.04, 1.8, 0.65), w, g, [s * 0.33, 0.9, 0]); mesh(box(0.7, 0.04, 0.65), w, g, [0, 1.78, 0]); mesh(box(0.7, 0.06, 0.65), w, g, [0, 0.03, 0]);
    mesh(new THREE.PlaneGeometry(0.62, 1.7), glow('#eaf6ff'), g, [0, 0.9, -0.288]);
    for (const y of [0.45, 0.9, 1.35]) mesh(box(0.62, 0.012, 0.55), basic('#cfe6f4', { transparent: true, opacity: 0.6 }), g, [0, y, 0]);
    for (const x of [-0.18, -0.1, 0.12]) can(g, [x, 0.906, -0.05]);
    const j = new THREE.Group(); j.position.set(0.15, 1.356, 0.05); g.add(j); PROPS2.mustard_jar(j);
    stain(g, [0, 0.457, 0.1], 0.08, '#b89a5a', [-Math.PI / 2, 0, 0], 0.6);
    const door = new THREE.Group(); door.position.set(0.35, 0, 0.33); door.rotation.y = -1.25; g.add(door); mesh(box(0.7, 1.8, 0.06, 0.03), T('#e8e4d8'), door, [0.35, 0.9, 0]); mesh(box(0.62, 0.02, 0.06), T('#d8d4c8'), door, [0.35, 1.0, -0.06]);
    const L = new THREE.Group(); L.position.set(0.35, 1.25, 0.035); door.add(L); PROPS2.red_letter(L); L.rotation.x = Math.PI / 2; L.scale.setScalar(0.9);
  },
  bare_bulb: (g) => { mesh(cyl(0.004, 0.004, 0.5), T('#1a1a1a'), g, [0, 0.25, 0]); mesh(cyl(0.02, 0.02, 0.04), T('#3a3a3a'), g, [0, 0.0, 0]); mesh(sph(0.05, 14, 10), glow('#fff2b0'), g, [0, -0.05, 0]); },
  // sac de voyage préparé en cachette
  duffel_bag: (g) => { mesh(cap(0.16, 0.36, 6, 16), T('#3a4a6a'), g, [0, 0.17, 0], [0, 0, Math.PI / 2], [1, 1, 0.85]); for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.11, 0.015, 6, 14, Math.PI), T('#22283a'), g, [s * 0.1, 0.32, 0], [0, 0, 0]); mesh(box(0.6, 0.012, 0.01), T('#c8c8d0', { ov: false }), g, [0, 0.33, 0.06]); mesh(box(0.15, 0.06, 0.02), T('#f07aa8'), g, [0.12, 0.34, 0.08], [0, 0, 0.4]); },
  coins: (g) => { for (let i = 0; i < 5; i++) mesh(cyl(0.012, 0.012, 0.003, 14), T(i % 2 ? '#e8c23a' : '#c8ccd4'), g, [(i - 2) * 0.02, 0.002 + (i % 3) * 0.003, (i % 2) * 0.01], [0.1 * i, 0, 0]); },
  // caisse de tomates du magasin
  tomato_crate: (g) => { mesh(box(0.5, 0.18, 0.35, 0.01), T('#b88a5a'), g, [0, 0.09, 0]); const R = rnd(5); for (let i = 0; i < 12; i++) { const p = new THREE.Group(); p.position.set(-0.18 + (i % 4) * 0.12, 0.14, -0.1 + Math.floor(i / 4) * 0.1); p.rotation.y = R() * 6; g.add(p); PROPS2.tomato(p); } },
  // présentoir de pain
  bread_basket: (g) => { mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.16, 20, 1, true), T('#a8783a', { side: THREE.DoubleSide }), g, [0, 0.08, 0]); mesh(cyl(0.24, 0.24, 0.01, 20), T('#8a6030'), g, [0, 0.005, 0]); for (let i = 0; i < 5; i++) { const b = new THREE.Group(); b.position.set(-0.12 + i * 0.06, 0.12, 0); b.rotation.set(0.9, 0, (i - 2) * 0.15); b.scale.setScalar(0.85); g.add(b); PROPS2.bread_loaf(b); } },
  // armoire réfrigérée de bières (magasin)
  beer_fridge: (g) => { for (const s2 of [-1, 1]) mesh(box(0.04, 2.0, 0.6), T('#2a2e3a'), g, [s2 * 0.6, 1.0, 0]); mesh(box(1.2, 2.0, 0.04), T('#2a2e3a'), g, [0, 1.0, -0.28]); mesh(box(1.2, 0.08, 0.6), T('#2a2e3a'), g, [0, 0.04, 0]); mesh(box(1.12, 1.84, 0.5), glow('#e8f6ff', { side: THREE.BackSide }), g, [0, 1.0, 0.06]); for (let r = 0; r < 4; r++) { mesh(box(1.08, 0.015, 0.45), T('#9aa6b8'), g, [0, 0.2 + r * 0.45, 0.06]); for (let i = 0; i < 9; i++) for (const z of [-0.05, 0.12]) can(g, [-0.46 + i * 0.115, 0.21 + r * 0.45, z]); } mesh(new THREE.PlaneGeometry(1.08, 1.8), basic('#bfe6ff', { transparent: true, opacity: 0.12, depthWrite: false }), g, [0, 1.0, 0.31]); for (const x of [-0.56, 0, 0.56]) mesh(box(0.04, 1.84, 0.04), T('#2a2e3a'), g, [x, 1.0, 0.31]); mesh(box(0.03, 0.4, 0.04), T('#c8ccd4'), g, [-0.05, 1.0, 0.34]); mesh(box(1.22, 0.2, 0.62), T('#d8302a'), g, [0, 2.0, 0]); },
  // rayon d'épicerie garni de boîtes colorées
  shop_shelf: (g) => { const m = T('#c8ccd4'); mesh(box(1.4, 1.7, 0.04), m, g, [0, 0.85, -0.2]); for (const y of [0.1, 0.55, 1.0, 1.45]) mesh(box(1.4, 0.03, 0.42), m, g, [0, y, 0]); const cols = ['#e86a4a', '#4a8ad8', '#f2c12e', '#3aa85a', '#f07aa8', '#7b4bb3']; const R = rnd(9); for (const y of [0.115, 0.565, 1.015, 1.465]) for (let i = 0; i < 9; i++) { const h = 0.18 + R() * 0.15; mesh(box(0.12, h, 0.16, 0.01), T(cols[Math.floor(R() * cols.length)]), g, [-0.6 + i * 0.15, y + h / 2, 0.02]); } },
  cash_register: (g) => { mesh(box(1.4, 0.95, 0.6, 0.03), T('#5a6a7a'), g, [0, 0.475, 0]); mesh(box(1.45, 0.04, 0.65), T('#e8e8ee'), g, [0, 0.96, 0]); mesh(box(0.35, 0.18, 0.3, 0.02), T('#2a2a30'), g, [0.35, 1.07, 0]); mesh(new THREE.PlaneGeometry(0.22, 0.1), glow('#5ad1ff'), g, [0.35, 1.2, 0.07], [-0.4, 0, 0]); mesh(box(0.6, 0.01, 0.5), T('#1a1a1e', { ov: false }), g, [-0.3, 0.985, 0]); },
};
export const PROP_ALIASES2 = {
  canette: 'beer_can', canettes: 'beer_cans', biere: 'beer_bottle', bieres: 'beer_cans', beer: 'beer_can', pain: 'bread_loaf', baguette: 'bread_loaf',
  pain_dur: 'bread_stale', torchon: 'towel_bread', oeuf: 'egg', oeufs: 'egg_carton', eggs: 'egg_carton', tomate: 'tomato', poele: 'frying_pan', pan: 'frying_pan',
  assiette: 'plate_eggs', plate: 'plate_eggs', lettre_rouge: 'red_letter', facture: 'red_letter', bill: 'red_letter', miroir: 'mirror_cracked', mirror: 'mirror_cracked',
  moniteur: 'heart_monitor', ecg: 'heart_monitor', monitor: 'heart_monitor', matelas: 'mattress', sac_poubelle: 'trash_bag', sac_courses: 'shopping_bag', groceries: 'shopping_bag', moutarde: 'mustard_jar', frigo_vide: 'fridge_empty',
  ampoule: 'bare_bulb', sac_voyage: 'duffel_bag', valise: 'duffel_bag', pieces: 'coins',
};
