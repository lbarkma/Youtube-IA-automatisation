// Textures « peintes à la main » partagées (03/12, style Mr omi) : murs, sols, bois, écorce, herbe, eau…
// Utilisées par room() de sets.js (tous les décors intérieurs) et par sets_paint.js / sets_forest.js.
import { canvasTex } from './core.js';

export const PX = 170;   // pixels de texture par mètre
export const rng = (seed) => { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; };
export const sh = (hex, k) => { const n = parseInt(hex.slice(1), 16); const c = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return `rgb(${c(n >> 16 & 255)},${c(n >> 8 & 255)},${c(n & 255)})`; };

/** Mur peint : haut + soubassement, cimaise, taches, fissures, éraflures, flaques de lumière (lights: [{x,y,r,col,a}] en m). */
export function wallTex(w, h, { top, dado, dadoH = 1.0, seed = 1, lights = [], dark = 0.32, cracks = 3, damp = 6 }) {
  return canvasTex(Math.round(w * PX), Math.round(h * PX), (c, W, H) => {
    const r = rng(seed), Y = (m) => H - m * PX, X = (m) => m * PX;
    c.fillStyle = top; c.fillRect(0, 0, W, H);
    if (dado) { c.fillStyle = dado; c.fillRect(0, Y(dadoH), W, H); }
    // grandes taches de peinture (variation douce)
    for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * H, rr = 30 + r() * 120; const g = c.createRadialGradient(x, y, 0, x, y, rr);
      const k = r() < 0.5 ? 'rgba(0,0,20,' : 'rgba(255,250,230,'; g.addColorStop(0, k + (0.05 + r() * 0.06) + ')'); g.addColorStop(1, k + '0)'); c.fillStyle = g; c.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    // coups de pinceau horizontaux
    for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${0.025 + r() * 0.03})`; c.fillRect(r() * W, r() * H, 20 + r() * 90, 2 + r() * 3); }
    // cimaise : joint sombre + liseré clair
    if (dado) { c.fillStyle = '#2a2026'; c.fillRect(0, Y(dadoH) - 4, W, 7); c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, Y(dadoH) - 9, W, 4); }
    // éraflures et traces de chaussures sur le soubassement
    for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(30,22,30,${0.15 + r() * 0.25})`; c.lineWidth = 1 + r() * 2; const x = r() * W, y = Y(0.05 + r() * 0.5); c.beginPath(); c.moveTo(x, y); c.lineTo(x + 10 + r() * 40, y + (r() - 0.5) * 8); c.stroke(); }
    // taches d'humidité brunes en haut
    for (let i = 0; i < damp; i++) { const x = r() * W, y = r() * H * 0.35, rr = 40 + r() * 90; const g = c.createRadialGradient(x, y, rr * 0.2, x, y, rr);
      g.addColorStop(0, 'rgba(110,80,40,0.28)'); g.addColorStop(0.8, 'rgba(110,80,40,0.16)'); g.addColorStop(0.86, 'rgba(70,50,25,0.12)'); g.addColorStop(1, 'rgba(110,80,40,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); }
    // fissures à l'encre
    for (let i = 0; i < cracks; i++) { c.strokeStyle = '#2a2026'; c.lineWidth = 2.5; c.beginPath(); let x = r() * W, y = r() * H * 0.3; c.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 30; y += 12 + r() * 20; c.lineTo(x, y); } c.stroke(); }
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
export function floorTex(w, d, { c1, c2, tile = 0.45, seed = 3, pools = [] }) {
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

export const wood = (col, seed = 5, w = 128, h = 256) => canvasTex(w, h, (c, W, H) => {
  const r = rng(seed); c.fillStyle = col; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(30,15,10,${0.1 + r() * 0.2})`; c.lineWidth = 1 + r() * 2; const x = r() * W; c.beginPath(); c.moveTo(x, 0); c.bezierCurveTo(x + (r() - 0.5) * 20, H / 3, x + (r() - 0.5) * 20, 2 * H / 3, x + (r() - 0.5) * 10, H); c.stroke(); }
  c.strokeStyle = '#1e1214'; c.lineWidth = 5; c.strokeRect(10, 14, W - 20, H * 0.42); c.strokeRect(10, H * 0.52, W - 20, H * 0.44);   // panneaux moulurés
});


/** Parquet peint : lames décalées, veinage, joints sombres, nœuds, flaques de lumière (pools [{x,z,r,col,a,sy}] en m). */
export function plankTex(w, d, { c1, c2, plank = 0.18, seed = 7, pools = [] }) {
  return canvasTex(Math.round(w * PX), Math.round(d * PX), (c, W, H) => {
    const r = rng(seed), P = plank * PX;
    for (let i = 0; i * P < W; i++) { let y = -r() * 300;
      while (y < H) { const L = 180 + r() * 260; c.fillStyle = sh(r() < 0.5 ? c1 : c2, 0.88 + r() * 0.2); c.fillRect(i * P, y, P, L);
        for (let k = 0; k < 5; k++) { c.strokeStyle = `rgba(40,20,10,${0.08 + r() * 0.12})`; c.lineWidth = 1 + r() * 1.5; const x = i * P + 4 + r() * (P - 8); c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + (r() - 0.5) * 10, y + L / 3, x + (r() - 0.5) * 10, y + 2 * L / 3, x, y + L); c.stroke(); }
        if (r() < 0.3) { c.fillStyle = 'rgba(50,25,10,0.35)'; c.beginPath(); c.ellipse(i * P + P / 2, y + L * r(), 4, 7, 0, 0, 7); c.fill(); }
        c.fillStyle = '#231710'; c.fillRect(i * P, y, P, 3); y += L; }
      c.fillStyle = '#231710'; c.fillRect(i * P - 1.5, 0, 3, H); }
    let g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, 'rgba(30,20,40,0.3)'); g.addColorStop(0.18, 'rgba(30,20,40,0)'); g.addColorStop(0.82, 'rgba(30,20,40,0)'); g.addColorStop(1, 'rgba(30,20,40,0.3)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    pool(c, pools);
  });
}
/** Flaques de lumière additives (sol). */
export function pool(c, pools) {
  c.globalCompositeOperation = 'lighter';
  for (const P of pools) { const x = P.x * PX, y = P.z * PX; c.save(); c.translate(x, y); c.scale(P.sx || 1, P.sy || 1); const rr = P.r * PX; const gg = c.createRadialGradient(0, 0, 0, 0, 0, rr); gg.addColorStop(0, P.col.replace('A', String(P.a ?? 0.5))); gg.addColorStop(0.6, P.col.replace('A', String((P.a ?? 0.5) * 0.45))); gg.addColorStop(1, P.col.replace('A', '0')); c.fillStyle = gg; c.fillRect(-rr, -rr, 2 * rr, 2 * rr); c.restore(); }
  c.globalCompositeOperation = 'source-over';
}
const darker = (hex, k) => sh(hex, k);
export { darker };
