// Décors « peints à la main » (03/12, essai style Mr omi) : textures dessinées sur canvas avec la lumière, la crasse,
// les joints sombres et l'usure déjà peints dedans (references/reports/textures.md du skill), beaucoup d'objets, une
// vraie source de lumière chaude (la porte ouverte) et des appliques. Même convention que sets.js.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel } from './core.js';
import { put } from './sets.js';
import { PX, rng, sh, wallTex, floorTex, wood } from './paint.js';

export const SETS_PAINT = {
  // palier de Julien, version peinte : couloir de HLM vert/crème, porte 94 ouverte (lumière chaude qui déborde au sol),
  // deux portes voisines bleu-vert, appliques, compteur électrique, extincteur, radiateur, affiche, poussette, chaussures
  landing_paint(g) {
    const w = 6.4, d = 4.6, h = 2.75;
    const DOOR = 'rgba(255,190,110,A)', LAMP = 'rgba(255,220,160,A)';
    const back = wallTex(w, h, { top: '#d8cba8', dado: '#5e8a7e', seed: 11, lights: [{ x: w / 2, y: 1.0, r: 1.6, col: DOOR, a: 0.32 }, { x: 0.9, y: 2.2, r: 0.9, col: LAMP, a: 0.3 }, { x: w - 0.9, y: 2.2, r: 0.9, col: LAMP, a: 0.3 }] });
    const side = wallTex(d, h, { top: '#cfc19c', dado: '#557f74', seed: 12, lights: [{ x: d * 0.55, y: 2.2, r: 1.0, col: LAMP, a: 0.3 }] });
    const front = wallTex(w, h, { top: '#cfc19c', dado: '#557f74', seed: 13 });
    const fl = floorTex(w, d, { c1: '#b9a88e', c2: '#a8977e', seed: 4, pools: [{ x: w / 2, z: 0.55, r: 1.4, sy: 1.25, col: DOOR, a: 0.38 }] });
    const M = (t) => toon('#ffffff', { map: t, cache: false });
    mesh(new THREE.PlaneGeometry(w, d), M(fl), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#b8b0a4'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, h), M(back), g, [0, h / 2, -d / 2]);
    mesh(new THREE.PlaneGeometry(w, h), M(front), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(side), g, [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(side), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    const z0 = -d / 2;
    // porte 94 ouverte : intérieur chaud (couloir de l'appartement peint) + chambranle épais
    const inside = canvasTex(256, 512, (c, W, H) => { const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#ffd49a'); gr.addColorStop(1, '#f0a860'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
      c.fillStyle = 'rgba(120,60,30,0.35)'; c.fillRect(0, H * 0.78, W, H * 0.22); c.fillStyle = '#7a4a2a'; c.fillRect(W * 0.62, H * 0.35, W * 0.3, H * 0.43);   // couloir + meuble
      c.fillStyle = '#5a8a4a'; c.beginPath(); c.arc(W * 0.25, H * 0.66, 26, 0, 7); c.fill(); c.fillStyle = '#8a4a2a'; c.fillRect(W * 0.2, H * 0.68, 22, 36);
      c.strokeStyle = '#3a2418'; c.lineWidth = 4; c.strokeRect(W * 0.62, H * 0.35, W * 0.3, H * 0.43); c.fillStyle = 'rgba(255,255,230,0.6)'; c.beginPath(); c.arc(W * 0.5, 30, 18, 0, 7); c.fill(); });
    mesh(new THREE.PlaneGeometry(1.0, 2.1), glow('#ffffff', { map: inside }), g, [0, 1.05, z0 - 0.02]);
    const fr = toon('#ffffff', { map: wood('#6a4a34', 7), cache: false });
    for (const [x, y, bw, bh] of [[-0.57, 1.08, 0.14, 2.24], [0.57, 1.08, 0.14, 2.24], [0, 2.2, 1.28, 0.14]]) mesh(box(bw, bh, 0.12), fr, g, [x, y, z0 + 0.03]);
    const door = new THREE.Group(); door.position.set(0.5, 0, z0 + 0.02); door.rotation.y = -1.15; g.add(door);
    mesh(box(0.98, 2.08, 0.06), toon('#ffffff', { map: wood('#7a4a32', 9), cache: false }), door, [-0.49, 1.04, 0]); mesh(sph(0.04, 10, 8), toon('#d8c890'), door, [-0.88, 1.0, 0.05]);
    textPanel(g, '94', 0.22, 0.17, { bg: '#1e1e26', fg: '#ffe8a0', pos: [0, 2.42, z0 + 0.02], size: 0.9 });
    textPanel(g, 'MOREL', 0.34, 0.11, { bg: '#e8d8a8', fg: '#1a1a22', pos: [0.82, 1.45, z0 + 0.02], size: 0.9 });
    // paillasson rayé + chaussures d'enfant + bottes
    const mat = canvasTex(256, 128, (c, W, H) => { c.fillStyle = '#7a4a2a'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9; i++) { c.fillStyle = i % 2 ? '#5a3220' : '#8a5a34'; c.fillRect(i * W / 9, 0, W / 18, H); } c.strokeStyle = '#2a1810'; c.lineWidth = 8; c.strokeRect(4, 4, W - 8, H - 8); c.fillStyle = '#e8c890'; c.font = 'bold 40px Montserrat, DejaVu Sans'; c.textAlign = 'center'; c.fillText('BIENVENUE', W / 2, H / 2 + 14); });
    mesh(box(0.95, 0.025, 0.55), toon('#ffffff', { map: mat, cache: false }), g, [0, 0.012, z0 + 0.45]);
    for (const [x, col] of [[0.78, '#e8527a'], [0.9, '#e8527a'], [-0.85, '#3a3a44'], [-0.98, '#3a3a44']]) mesh(box(0.1, 0.07, 0.2, 0.03), toon(col), g, [x, 0.035, z0 + 0.35]);
    // portes voisines bleu-vert avec numéros, judas, paillassons
    for (const [x, n] of [[-2.25, '93'], [2.25, '95']]) {
      for (const [dx, y, bw, bh] of [[-0.55, 1.06, 0.1, 2.2], [0.55, 1.06, 0.1, 2.2], [0, 2.16, 1.2, 0.1]]) mesh(box(bw, bh, 0.08), fr, g, [x + dx, y, z0 + 0.03]);
      mesh(box(1.0, 2.08, 0.05), toon('#ffffff', { map: wood('#3e6a72', 13 + x), cache: false }), g, [x, 1.04, z0 + 0.03]);
      mesh(sph(0.04, 10, 8), toon('#d8c890'), g, [x + 0.38, 1.0, z0 + 0.07]); mesh(cyl(0.02, 0.02, 0.02, 10), toon('#1a1a22'), g, [x, 1.55, z0 + 0.065], [Math.PI / 2, 0, 0]);
      textPanel(g, n, 0.18, 0.14, { bg: '#1e1e26', fg: '#e8e8e8', pos: [x, 2.36, z0 + 0.02], size: 0.9 });
      mesh(box(0.8, 0.02, 0.45), toon('#4a4a52'), g, [x, 0.01, z0 + 0.38]);
    }
    // appliques murales allumées (globe + flaque de lumière) et vraie lumière chaude de la porte
    for (const x of [-w / 2 + 0.9, w / 2 - 0.9]) { mesh(sph(0.11, 14, 10), glow('#fff2c8'), g, [x, 2.2, z0 + 0.12]); mesh(box(0.14, 0.05, 0.12), toon('#2a2a30'), g, [x, 2.08, z0 + 0.07]); }
    const pl = new THREE.PointLight('#ffb070', 1.4, 5, 1.8); pl.position.set(0, 1.4, z0 + 0.6); g.add(pl);
    const pl2 = new THREE.PointLight('#ffe0b0', 0.4, 4, 1.8); pl2.position.set(0, 2.4, 0.8); g.add(pl2);
    // compteur électrique, extincteur, radiateur, affiche de l'immeuble, boîte de dérivation et câbles
    mesh(box(0.5, 0.65, 0.12), toon('#c8c4b0'), g, [-w / 2 + 0.07, 1.6, -0.6], [0, Math.PI / 2, 0]); textPanel(g, '⚡', 0.15, 0.15, { bg: '#e8c23a', fg: '#1a1a1a', pos: [-w / 2 + 0.14, 1.75, -0.6], rot: [0, Math.PI / 2, 0], size: 1 });
    mesh(cyl(0.1, 0.1, 0.45, 16), toon('#d8302a'), g, [w / 2 - 0.15, 0.55, -1.2]); mesh(cyl(0.035, 0.035, 0.1, 8), toon('#1a1a1a'), g, [w / 2 - 0.15, 0.82, -1.2]); mesh(box(0.06, 0.2, 0.02), toon('#1a1a1a'), g, [w / 2 - 0.06, 0.8, -1.2]);
    for (let i = 0; i < 8; i++) mesh(box(0.07, 0.55, 0.07, 0.02), toon('#e8e4da'), g, [-w / 2 + 0.1, 0.45, 0.6 + i * 0.1]);
    const aff = canvasTex(256, 360, (c, W, H) => { c.fillStyle = '#f4f0e0'; c.fillRect(0, 0, W, H); c.fillStyle = '#c8302a'; c.fillRect(0, 0, W, 70); c.fillStyle = '#fff'; c.font = 'bold 34px Montserrat, DejaVu Sans'; c.textAlign = 'center'; c.fillText('AVIS', W / 2, 48);
      c.fillStyle = '#2a2a2a'; for (let i = 0; i < 9; i++) c.fillRect(24, 100 + i * 26, W - 48 - (i % 3) * 30, 9); c.strokeStyle = '#2a2026'; c.lineWidth = 6; c.strokeRect(0, 0, W, H); });
    mesh(new THREE.PlaneGeometry(0.42, 0.58), toon('#ffffff', { map: aff, cache: false }), g, [1.35, 1.6, z0 + 0.012], [0, 0, 0.05]);
    for (const x of [-1.25, 1.12]) mesh(box(0.03, 0.03, 0.03), toon('#c8c8c8'), g, [x + 0.2, 1.88, z0 + 0.02]);
    mesh(box(w - 0.4, 0.04, 0.04), toon('#8a8478'), g, [0, h - 0.18, z0 + 0.04]);   // goulotte de câbles
    // poussette pliée contre le mur + sac poubelle + plante fanée
    const pou = new THREE.Group(); pou.position.set(-1.45, 0, z0 + 0.35); pou.rotation.y = 0.2; g.add(pou);
    mesh(box(0.35, 0.5, 0.2, 0.05), toon('#3a4a7a'), pou, [0, 0.7, 0]); mesh(cyl(0.015, 0.015, 1.0, 6), toon('#2a2a30'), pou, [0, 0.55, -0.05], [0.2, 0, 0]);
    for (const x of [-0.12, 0.12]) mesh(new THREE.TorusGeometry(0.08, 0.02, 6, 14), toon('#1a1a1e'), pou, [x, 0.08, 0.05], [0, Math.PI / 2, 0]);
    put(g, 'trash_bag', [2.75, 0, 0.2], 0.4, '', 0.85);
    put(g, 'plant', [-2.85, 0, -1.6], 0, '', 0.8);
    return { room: { w, d, h }, sky: [], slots: { far_left: [-1.4, 0.4], left: [-0.6, 0.6], center: [0, -1.6], right: [0.9, 0.7], far_right: [1.7, 0.5] }, mood: 'gloomy', interior: true };
  },
};
