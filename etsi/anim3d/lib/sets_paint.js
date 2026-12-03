// Décors « peints à la main » (03/12, essai style Mr omi) : textures dessinées sur canvas avec la lumière, la crasse,
// les joints sombres et l'usure déjà peints dedans (references/reports/textures.md du skill), beaucoup d'objets, une
// vraie source de lumière chaude (la porte ouverte) et des appliques. Même convention que sets.js.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel } from './core.js';
import { put } from './sets.js';

const PX = 170;   // pixels de texture par mètre
const rng = (seed) => { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; };
const sh = (hex, k) => { const n = parseInt(hex.slice(1), 16); const c = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return `rgb(${c(n >> 16 & 255)},${c(n >> 8 & 255)},${c(n & 255)})`; };

/** Mur peint : haut + soubassement, cimaise, taches, fissures, éraflures, flaques de lumière (lights: [{x,y,r,col,a}] en m). */
function wallTex(w, h, { top, dado, dadoH = 1.0, seed = 1, lights = [], dark = 0.32 }) {
  return canvasTex(Math.round(w * PX), Math.round(h * PX), (c, W, H) => {
    const r = rng(seed), Y = (m) => H - m * PX, X = (m) => m * PX;
    c.fillStyle = top; c.fillRect(0, 0, W, H);
    c.fillStyle = dado; c.fillRect(0, Y(dadoH), W, H);
    // grandes taches de peinture (variation douce)
    for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * H, rr = 30 + r() * 120; const g = c.createRadialGradient(x, y, 0, x, y, rr);
      const k = r() < 0.5 ? 'rgba(0,0,20,' : 'rgba(255,250,230,'; g.addColorStop(0, k + (0.05 + r() * 0.06) + ')'); g.addColorStop(1, k + '0)'); c.fillStyle = g; c.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    // coups de pinceau horizontaux
    for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${0.025 + r() * 0.03})`; c.fillRect(r() * W, r() * H, 20 + r() * 90, 2 + r() * 3); }
    // cimaise : joint sombre + liseré clair
    c.fillStyle = '#2a2026'; c.fillRect(0, Y(dadoH) - 4, W, 7); c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, Y(dadoH) - 9, W, 4);
    // éraflures et traces de chaussures sur le soubassement
    for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(30,22,30,${0.15 + r() * 0.25})`; c.lineWidth = 1 + r() * 2; const x = r() * W, y = Y(0.05 + r() * 0.5); c.beginPath(); c.moveTo(x, y); c.lineTo(x + 10 + r() * 40, y + (r() - 0.5) * 8); c.stroke(); }
    // taches d'humidité brunes en haut
    for (let i = 0; i < 6; i++) { const x = r() * W, y = r() * H * 0.35, rr = 40 + r() * 90; const g = c.createRadialGradient(x, y, rr * 0.2, x, y, rr);
      g.addColorStop(0, 'rgba(110,80,40,0.28)'); g.addColorStop(0.8, 'rgba(110,80,40,0.16)'); g.addColorStop(0.86, 'rgba(70,50,25,0.12)'); g.addColorStop(1, 'rgba(110,80,40,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); }
    // fissures à l'encre
    for (let i = 0; i < 3; i++) { c.strokeStyle = '#2a2026'; c.lineWidth = 2.5; c.beginPath(); let x = r() * W, y = r() * H * 0.3; c.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 30; y += 12 + r() * 20; c.lineTo(x, y); } c.stroke(); }
    // ombre peinte en haut (sous le plafond) et en bas (au sol), coins assombris
    let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgba(20,10,50,${dark})`); g.addColorStop(0.25, 'rgba(20,10,50,0)'); g.addColorStop(0.9, 'rgba(20,10,50,0)'); g.addColorStop(1, `rgba(20,10,50,${dark})`); c.fillStyle = g; c.fillRect(0, 0, W, H);
    g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, `rgba(20,10,50,${dark * 0.8})`); g.addColorStop(0.12, 'rgba(20,10,50,0)'); g.addColorStop(0.88, 'rgba(20,10,50,0)'); g.addColorStop(1, `rgba(20,10,50,${dark * 0.8})`); c.fillStyle = g; c.fillRect(0, 0, W, H);
    // flaques de lumière peintes (porte ouverte, appliques)
    c.globalCompositeOperation = 'lighter';
    for (const L of lights) { const x = X(L.x), y = Y(L.y), rr = L.r * PX; const gg = c.createRadialGradient(x, y, 0, x, y, rr); gg.addColorStop(0, L.col.replace('A', String(L.a ?? 0.45))); gg.addColorStop(1, L.col.replace('A', '0')); c.fillStyle = gg; c.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    c.globalCompositeOperation = 'source-over';
    // plinthe sombre
    c.fillStyle = '#3a2c2a'; c.fillRect(0, H - 14, W, 14); c.fillStyle = '#1e1418'; c.fillRect(0, H - 16, W, 3);
  });
}

/** Carrelage peint : carreaux légèrement différents, joints presque noirs, usure, saleté, flaque de lumière. */
function floorTex(w, d, { c1, c2, tile = 0.45, seed = 3, pools = [] }) {
  return canvasTex(Math.round(w * PX), Math.round(d * PX), (c, W, H) => {
    const r = rng(seed), T = tile * PX;
    for (let j = 0; j * T < H; j++) for (let i = 0; i * T < W; i++) {
      c.fillStyle = sh((i + j) % 2 ? c1 : c2, 0.9 + r() * 0.18); c.fillRect(i * T, j * T, T, T);
      const g = c.createLinearGradient(i * T, j * T, i * T + T, j * T + T); g.addColorStop(0, 'rgba(255,255,255,0.08)'); g.addColorStop(1, 'rgba(0,0,0,0.08)'); c.fillStyle = g; c.fillRect(i * T, j * T, T, T);
      if (r() < 0.12) { c.strokeStyle = 'rgba(30,20,30,0.6)'; c.lineWidth = 2; c.beginPath(); c.moveTo(i * T + r() * T, j * T); c.lineTo(i * T + r() * T, j * T + T * (0.4 + r() * 0.6)); c.stroke(); }   // carreau fêlé
    }
    c.strokeStyle = '#231a22'; c.lineWidth = 3;
    for (let x = 0; x <= W; x += T) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); }
    for (let y = 0; y <= H; y += T) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
    for (let i = 0; i < 25; i++) { const x = r() * W, y = r() * H, rr = 20 + r() * 70; const g = c.createRadialGradient(x, y, 0, x, y, rr); g.addColorStop(0, 'rgba(40,30,20,0.18)'); g.addColorStop(1, 'rgba(40,30,20,0)'); c.fillStyle = g; c.fillRect(x - rr, y - rr, 2 * rr, 2 * rr); }
    // passage usé au milieu, saleté sur les bords
    let g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, 'rgba(30,20,40,0.35)'); g.addColorStop(0.2, 'rgba(30,20,40,0)'); g.addColorStop(0.8, 'rgba(30,20,40,0)'); g.addColorStop(1, 'rgba(30,20,40,0.35)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = 'lighter';
    for (const P of pools) { const x = P.x * PX, y = P.z * PX; c.save(); c.translate(x, y); c.scale(1, P.sy || 1); const rr = P.r * PX; const gg = c.createRadialGradient(0, 0, 0, 0, 0, rr); gg.addColorStop(0, P.col.replace('A', String(P.a ?? 0.5))); gg.addColorStop(0.6, P.col.replace('A', String((P.a ?? 0.5) * 0.45))); gg.addColorStop(1, P.col.replace('A', '0')); c.fillStyle = gg; c.fillRect(-rr, -rr, 2 * rr, 2 * rr); c.restore(); }
    c.globalCompositeOperation = 'source-over';
  });
}

const wood = (col, seed = 5, w = 128, h = 256) => canvasTex(w, h, (c, W, H) => {
  const r = rng(seed); c.fillStyle = col; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(30,15,10,${0.1 + r() * 0.2})`; c.lineWidth = 1 + r() * 2; const x = r() * W; c.beginPath(); c.moveTo(x, 0); c.bezierCurveTo(x + (r() - 0.5) * 20, H / 3, x + (r() - 0.5) * 20, 2 * H / 3, x + (r() - 0.5) * 10, H); c.stroke(); }
  c.strokeStyle = '#1e1214'; c.lineWidth = 5; c.strokeRect(10, 14, W - 20, H * 0.42); c.strokeRect(10, H * 0.52, W - 20, H * 0.44);   // panneaux moulurés
});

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
