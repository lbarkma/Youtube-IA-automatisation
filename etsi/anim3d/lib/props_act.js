// 13/12 Objets qui JOUENT dans le vrai décor (relevé TOI « toutes les langues » : le jus coule, le verre se remplit puis
// déborde, le pantalon est trempé). Chaque objet est un groupe posé sur une table (origine = pied du verre / de la tasse)
// avec userData.act(ts) appelé à chaque image, ts = temps depuis le début du plan.
// Spec d'un plan : "props3d": [{"kind": "act_pour" | "act_spill" | "act_fall" | "act_ring" | "act_flip" (crêpe qui saute dans la poêle) | "act_burn" (casserole qui brûle, fumée) | "act_chop" (oignon coupé au couteau) | "act_piano" (clavier + mains) | "act_juggle" (massues en l'air), "pos": [x, y, z], "rotY",
//   "color" (liquide), "overflow" (déborde), "sleeve" (couleur de la manche qui tient la bouteille), "at" (début de l'action, s),
//   "speed" (×), "name" (objet qui tombe, act_fall)}]
import { THREE, clamp, lerp, ease, easeOut } from './core.js';

const INK = '#2a2160';
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, ...o });
const STD = std;
// contour encré comme les persos : copie de la forme, faces arrière, un peu plus grosse
function inked(geo, mat, scale = 1.06) {
  const g = new THREE.Group(), m = new THREE.Mesh(geo, mat), o = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }));
  o.scale.setScalar(scale); m.castShadow = true; g.add(o, m); g.userData.mesh = m; return g;
}
// main-moufle blanche + manche (comme les persos TOI) qui tient un objet par le côté
function gloveArm(sleeve = '#2f6fe0', _arm) {
  const g = new THREE.Group();
  const hand = inked(new THREE.SphereGeometry(0.05, 20, 14), std('#ffffff', { roughness: 0.8, emissive: '#ffffff', emissiveIntensity: 0.18 }), 1.12);
  hand.scale.set(1, 1.25, 0.85);
  const thumb = inked(new THREE.CapsuleGeometry(0.016, 0.03, 6, 10), std('#ffffff', { emissive: '#ffffff', emissiveIntensity: 0.18 }), 1.25);
  thumb.position.set(0.0, 0.01, 0.075); thumb.rotation.x = 1.2;
  const cuff = inked(new THREE.TorusGeometry(0.045, 0.012, 8, 20), std('#ffffff'), 1.1); cuff.position.set(0, 0, -0.05);
  g.add(hand, thumb, cuff); return g;
}
function glassCup(r = 0.04, h = 0.12) {
  const g = new THREE.Group();
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.86, h, 28, 1, true), std('#d8f0ff', { transparent: true, opacity: 0.18, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }));
  wall.position.y = h / 2; const rim = new THREE.Mesh(new THREE.TorusGeometry(r, 0.0025, 6, 28), std('#ffffff', { transparent: true, opacity: 0.7 })); rim.rotation.x = Math.PI / 2; rim.position.y = h;
  const base = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.86, r * 0.86, 0.008, 28), std('#cfe8f6', { transparent: true, opacity: 0.6 })); base.position.y = 0.004;
  g.add(wall, rim, base); return g;
}
function liquid(color) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.86, 1, 28), std(color, { roughness: 0.25, emissive: color, emissiveIntensity: 0.35 })); m.visible = false; return m; }
function puddle(color) { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 40), std(color, { roughness: 0.15, emissive: color, emissiveIntensity: 0.1, transparent: true, opacity: 0.92 })); m.rotation.x = -Math.PI / 2; m.position.y = 0.002; m.scale.setScalar(0.001); return m; }

function actPour(pr) {
  const g = new THREE.Group(), col = pr.color || '#f5b21f', sp = pr.speed || 1, at = pr.at ?? 0.15;
  const R = 0.04, H = 0.12, cup = glassCup(R, H), liq = liquid(col), pud = puddle(col);
  // bouteille (corps, épaule, goulot, étiquette) dans un pivot placé au-dessus du verre
  const piv = new THREE.Group(), bot = new THREE.Group();
  const body = inked(new THREE.CylinderGeometry(0.038, 0.038, 0.17, 24), std(col, { transparent: true, opacity: 0.88, roughness: 0.2 }), 1.05);
  body.position.y = -0.085;
  const shoulder = inked(new THREE.CylinderGeometry(0.014, 0.038, 0.05, 24), std(col, { transparent: true, opacity: 0.88, roughness: 0.2 }), 1.07); shoulder.position.y = 0.025;
  const neck = inked(new THREE.CylinderGeometry(0.014, 0.014, 0.035, 16), std('#e8e8ea'), 1.12); neck.position.y = 0.066;
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.0395, 0.0395, 0.07, 24, 1, true), std('#ffffff', { roughness: 0.7 })); label.position.y = -0.09;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0398, 0.0398, 0.018, 24, 1, true), std('#d8262a')); band.position.y = -0.075;
  bot.add(body, shoulder, neck, label, band);
  // 13/12 (Bryan : « bouteille qui se verse toute seule ») : vraie main qui SERRE la bouteille, doigts enroulés côté caméra
  const hand = new THREE.Group(); hand.position.set(0, -0.09, 0); bot.add(hand);
  const gl = () => std('#ffffff', { roughness: 0.8, emissive: '#ffffff', emissiveIntensity: 0.18 });
  const palm = inked(new THREE.SphereGeometry(0.05, 20, 14), gl(), 1.1); palm.scale.set(0.9, 1.35, 0.7); palm.position.set(-0.02, 0, -0.045); hand.add(palm);
  for (let f = 0; f < 3; f++) { const fi = inked(new THREE.TorusGeometry(0.047, 0.016, 8, 20, Math.PI * 0.95), gl(), 1.12);
    fi.rotation.x = Math.PI / 2; fi.rotation.z = -Math.PI * 0.05; fi.position.y = 0.03 - f * 0.032; hand.add(fi); }   // demi-anneaux devant la bouteille = doigts repliés
  const thumbP = inked(new THREE.CapsuleGeometry(0.014, 0.045, 6, 10), gl(), 1.2); thumbP.position.set(-0.045, 0.05, 0.01); thumbP.rotation.z = -0.5; hand.add(thumbP);
  const cuff = inked(new THREE.TorusGeometry(0.04, 0.012, 8, 20), std('#ffffff'), 1.1); cuff.position.set(-0.03, 0, -0.085); hand.add(cuff);
  const arm = inked(new THREE.CylinderGeometry(0.055, 0.065, 1, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05);
  bot.position.set(0, 0.0, 0); piv.add(bot); piv.position.set(-0.1, H + 0.2, 0);
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0075, 1, 10), std(col, { roughness: 0.2, emissive: col, emissiveIntensity: 0.15 })); stream.visible = false;
  const drips = [0, 1, 2].map(k => { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.009, 1, 8), std(col, { roughness: 0.2 })); d.visible = false; d.userData.a = k * 2.1 + 0.6; return d; });
  g.add(cup, liq, pud, piv, stream, ...drips, arm);
  const mouth = new THREE.Vector3(), hw = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), AD = new THREE.Vector3(pr.mirror ? 0.42 : -0.42, 0.5, -0.32);
  g.userData.act = (ts) => {
    const t = Math.max(0, (ts - at) * sp);
    const tilt = lerp(0.35, 2.05, ease(clamp(t / 0.45)));   // la bouteille se penche (20° → 118°)
    piv.rotation.z = tilt; piv.position.set(lerp(-0.16, -0.075, ease(clamp(t / 0.45))), H + lerp(0.26, 0.17, ease(clamp(t / 0.45))), 0);
    const flowing = t > 0.38;
    const level = flowing ? clamp((t - 0.38) / (pr.overflow ? 0.65 : 1.2)) * (pr.overflow ? 1 : 0.82) : 0;
    liq.visible = level > 0.01; liq.scale.set(R * 0.93, Math.max(0.001, level * H * 0.97), R * 0.93); liq.position.y = 0.008 + level * H * 0.97 / 2;
    g.updateMatrixWorld(true); neck.getWorldPosition(mouth); g.worldToLocal(mouth);
    if (t > 0.3) { piv.position.x -= mouth.x * clamp((t - 0.3) / 0.1); piv.position.z -= mouth.z; g.updateMatrixWorld(true); neck.getWorldPosition(mouth); g.worldToLocal(mouth); }   // le goulot arrive pile au-dessus du verre : le liquide tombe DROIT
    cuff.getWorldPosition(hw); g.worldToLocal(hw); { const d = AD.clone(), L = d.length(); arm.scale.set(1, L, 1); arm.position.copy(hw).add(d.clone().multiplyScalar(0.5)).add(new THREE.Vector3(-0.01, 0.03, 0)); arm.quaternion.setFromUnitVectors(up, d.normalize()); }
    stream.visible = flowing; if (flowing) { const end = new THREE.Vector3(mouth.x, 0.008 + level * H * 0.97, mouth.z), d = end.clone().sub(mouth), L = Math.max(0.01, d.length()); stream.scale.set(1, L, 1); stream.position.copy(mouth).add(d.clone().multiplyScalar(0.5)); stream.quaternion.setFromUnitVectors(up, d.normalize().negate()); }   // filet droit du goulot au fond du verre
    const ov = pr.overflow ? clamp((t - 1.0) / 1.3) : 0;   // ça déborde : coulures sur le verre + flaque qui s'étale
    pud.scale.setScalar(Math.max(0.001, easeOut(ov) * (pr.puddle ?? 0.12))); pud.position.x = 0.03 * ov;
    drips.forEach((d, k) => { const on = ov > 0.02 + k * 0.08; d.visible = on; if (on) { const L = H * clamp((ov - k * 0.08) * 3); d.scale.set(1, Math.max(0.001, L), 1); d.position.set(Math.cos(d.userData.a) * R * 0.98, H - L / 2, Math.sin(d.userData.a) * R * 0.98); } });
  };
  if (pr.done) { const f0 = g.userData.act; g.userData.act = (ts) => { f0(ts); piv.visible = false; arm.visible = false; stream.visible = false; drips.forEach(d => { d.visible = false; }); }; }   // 14/12 après coup : verre plein + flaque, plus de bouteille
  return g;
}

function actSpill(pr) {   // la tasse se renverse, le liquide s'étale sur la table
  const g = new THREE.Group(), col = pr.color || '#6b3a1e', at = pr.at ?? 0.3, sp = pr.speed || 1;
  const cupG = new THREE.Group(), c = inked(new THREE.CylinderGeometry(0.045, 0.038, 0.1, 24), std(pr.cup || '#f4f4f4', { roughness: 0.4 }), 1.06); c.position.y = 0.05;
  const handle = inked(new THREE.TorusGeometry(0.026, 0.008, 8, 16, Math.PI), std(pr.cup || '#f4f4f4'), 1.15); handle.position.set(0.048, 0.055, 0); handle.rotation.z = -Math.PI / 2;
  const top = new THREE.Mesh(new THREE.CircleGeometry(0.041, 24), std(col)); top.rotation.x = -Math.PI / 2; top.position.y = 0.09;
  cupG.add(c, handle, top); const piv = new THREE.Group(); piv.position.set(-0.04, 0, 0); cupG.position.x = 0.04; piv.add(cupG);
  const pud = puddle(col); g.add(piv, pud);
  g.userData.act = (ts) => { const t = Math.max(0, (ts - at) * sp); const k = easeOut(clamp(t / 0.35));
    piv.rotation.z = k * Math.PI / 2 * 0.98 + (t < 0.35 ? 0 : Math.sin((t - 0.35) * 20) * 0.04 * Math.exp(-(t - 0.35) * 6));
    top.visible = k < 0.5; const s = clamp((t - 0.25) / 1.2); pud.scale.set(Math.max(0.001, easeOut(s) * 0.24), Math.max(0.001, easeOut(s) * 0.15), 1); pud.position.set(-0.04 - easeOut(s) * 0.16, 0.002, 0); };
  return g;
}

function actFall(pr, makeProp) {   // un objet tombe sur la table et rebondit
  const g = new THREE.Group(), at = pr.at ?? 0.2, o = makeProp ? makeProp(pr.name || 'phone', pr.label || '') : new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.1), std('#c8402e'));
  g.add(o);
  g.userData.act = (ts) => { const t = Math.max(0, ts - at), h0 = pr.h ?? 0.7;
    let y; const T1 = Math.sqrt(2 * h0 / 9.8); if (t < T1) y = h0 - 4.9 * t * t; else { const tb = t - T1, v = 9.8 * T1 * 0.35, T2 = 2 * v / 9.8; y = tb < T2 ? v * tb - 4.9 * tb * tb : 0; }
    o.position.y = Math.max(0, ts < at ? h0 : y); o.rotation.z = t < T1 ? t * 3 : (pr.spin ?? 0.4); };
  return g;
}

function actRing(pr) {   // téléphone posé qui vibre, écran allumé
  const g = new THREE.Group(), at = pr.at ?? 0.1;
  const ph = inked(new THREE.BoxGeometry(0.075, 0.009, 0.15), std('#1d1d24', { roughness: 0.3 }), 1.04); ph.position.y = 0.005;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.135), new THREE.MeshBasicMaterial({ color: pr.screen || '#5fb8ff' })); scr.rotation.x = -Math.PI / 2; scr.position.y = 0.0105;
  g.add(ph, scr);
  g.userData.act = (ts) => { const on = ts > at, b = on && Math.floor((ts - at) * 2.2) % 2 === 0; g.rotation.y = (pr.rotY || 0) + (b ? Math.sin(ts * 90) * 0.05 : 0); g.position.x = g.userData.x0 + (b ? Math.sin(ts * 70) * 0.004 : 0); scr.material.color.set(on ? (pr.screen || '#5fb8ff') : '#0c0c10'); };
  return g;
}

// 13/12 bouteille de jus en plastique tenue par une main blanche, étiquette lisible (TOI : « りんごジュース », on lit les petits caractères)
function labelTex(pr) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = pr.label_bg || '#fbf6e8'; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = '#d8262a'; g.fillRect(0, 0, 1024, 46); g.fillRect(0, 466, 1024, 46);
  g.fillStyle = '#2a7a3a'; g.fillRect(0, 46, 1024, 10);
  g.fillStyle = '#c81e24'; g.font = '900 128px "Noto Sans JP", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.save(); g.translate(256, 0); g.scale(0.62, 1); g.font = '900 150px "Noto Sans JP", sans-serif'; const T = pr.title || 'りんごジュース'; if (T.length > 3) { g.fillText(T.slice(0, 3), 0, 130); g.fillText(T.slice(3), 0, 280); } else g.fillText(T, 0, 190); g.restore();
  g.fillStyle = '#d8262a'; g.fillRect(156, 360, 200, 56); g.fillStyle = '#ffffff'; g.font = '700 40px "Noto Sans JP", sans-serif'; g.fillText(pr.sub || '果汁100%', 256, 390);
  
  g.fillStyle = '#3a3a3a'; g.font = '500 26px "Noto Sans JP", sans-serif'; g.textAlign = 'left';
  (pr.small || ['原材料名：りんご（国産）', '内容量：500ml', 'キャップはプラスチック', 'ごみとして分別してください', '開栓後は冷蔵庫に保管']).forEach((l, i) => g.fillText(l, 560, 120 + i * 52));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function actBottle(pr) {
  const g = new THREE.Group(), col = pr.color || '#f2c230', at = pr.at ?? 0;
  const bot = juiceBottleMesh(pr); g.add(bot);
  const hand = gloveArm(pr.sleeve); hand.scale.setScalar(1.0); hand.position.set(0.02, 0.0, -0.045); hand.rotation.y = Math.PI; bot.add(hand);
  const sleeve = inked(new THREE.CylinderGeometry(0.06, 0.07, 0.5, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05); sleeve.position.set(0.05, -0.2, -0.12); sleeve.rotation.set(-0.5, 0, 0.35); bot.add(sleeve);
  g.userData.act = (ts) => { const t = Math.max(0, ts - at); bot.rotation.y = (pr.turn0 ?? -0.6) + (pr.turn ?? 0.5) * ease(clamp(t / (pr.dur || 2.5))); bot.position.y = 0.01 * Math.sin(ts * 1.4); bot.rotation.z = 0.03 * Math.sin(ts * 0.9); };
  return g;
}
// 14/12 la même bouteille de jus (étiquette りんごジュース), seule : objet qu'un perso tient ("holding": "juice_bottle")
export function juiceBottleMesh(pr = {}) {
  const col = pr.color || '#f2c230', bot = new THREE.Group();
  const std = pr.flat ? (color, o = {}) => new THREE.MeshBasicMaterial({ color, ...(o.transparent ? { transparent: true, opacity: o.opacity, depthWrite: false } : {}) }) : STD;   // tenue par un perso dessiné : couleurs franches comme le dessin
  const pet = std('#eef6fa', { transparent: true, opacity: 0.14, roughness: 0.05, depthWrite: false });
  const body = inked(new THREE.CylinderGeometry(0.036, 0.036, 0.2, 32), pet, 1.04); body.position.y = 0.1;
  const juice = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.17, 32), std(col, { roughness: 0.2, emissive: col, emissiveIntensity: 0.25 })); juice.position.y = 0.088;
  const sh = inked(new THREE.CylinderGeometry(0.015, 0.036, 0.05, 32), pet, 1.05); sh.position.y = 0.225;
  const cap = inked(new THREE.CylinderGeometry(0.016, 0.016, 0.022, 20), std(pr.cap || '#2a8a3a', { roughness: 0.4 }), 1.1); cap.position.y = 0.262;
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(pr.flat ? 0.0372 : 0.0368, pr.flat ? 0.0372 : 0.0368, 0.1, 48, 1, true), (pr.flat ? new THREE.MeshBasicMaterial({ map: labelTex(pr) }) : new THREE.MeshStandardMaterial({ map: labelTex(pr), roughness: 0.6 }))); lab.position.y = 0.1;
  if (pr.flat) {   // dessin : pas de plastique transparent (il cachait le jus), bouteille pleine bien lisible
    const ink = new THREE.MeshBasicMaterial({ color: '#1a1840', side: THREE.BackSide });
    const o = new THREE.Mesh(new THREE.CylinderGeometry(0.039, 0.039, 0.205, 24), ink); o.position.y = 0.1;
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.035, 0.05, 24), new THREE.MeshBasicMaterial({ color: '#eaf4fa' })); top.position.y = 0.225;
    const jf = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.2, 24), new THREE.MeshBasicMaterial({ color: col })); jf.position.y = 0.1;
    bot.add(o, jf, top, cap, lab); return bot;
  }
  bot.add(juice, body, sh, cap, lab);
  return bot;
}

// 14/12 Bryan : « sauf les crêpes, le saut de l'ange » → on VOIT la crêpe sauter : poêle tenue par une main, la crêpe monte,
// fait 1 ou 2 tours ("turns") et retombe dans la poêle (qui accompagne d'un petit coup de poignet).
function actFlip(pr, makeProp) {
  const g = new THREE.Group(), at = pr.at ?? 0.25, turns = pr.turns ?? 2;
  const pan = new THREE.Group(); g.add(pan);
  const body = inked(new THREE.CylinderGeometry(0.15, 0.12, 0.035, 30), std('#2a2a30', { roughness: 0.4 }), 1.04); body.position.y = 0.018; pan.add(body);
  const handle = inked(new THREE.CapsuleGeometry(0.016, 0.24, 4, 8), std('#1a1a1e'), 1.1); handle.position.set(0.28, 0.035, 0); handle.rotation.z = Math.PI / 2 - 0.12; pan.add(handle);
  const hand = gloveArm(pr.sleeve); hand.position.set(0.4, 0.05, 0); pan.add(hand);
  const sl = inked(new THREE.CylinderGeometry(0.066, 0.072, 0.7, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05); sl.position.set(0.74, 0.01, 0.02); sl.rotation.z = Math.PI / 2 + 0.25; pan.add(sl);   // 15/12 bras plus long (le bout coupé ressemblait à une carotte)
  const crepe = new THREE.Group();
  const disc = inked(new THREE.CylinderGeometry(0.115, 0.115, 0.008, 32), std('#e9b860', { roughness: 0.7, emissive: '#c88a30', emissiveIntensity: 0.12 }), 1.03); crepe.add(disc);
  for (let k = 0; k < 7; k++) { const sp = new THREE.Mesh(new THREE.CircleGeometry(0.012 + (k % 3) * 0.005, 10), std('#b9782e')); sp.rotation.x = -Math.PI / 2; sp.position.set(Math.cos(k * 2.3) * 0.07 * ((k % 2) + 0.6) / 1.6, 0.0045, Math.sin(k * 2.3) * 0.06); crepe.add(sp); }
  crepe.position.y = 0.045; g.add(crepe);
  const T = pr.air ?? 0.85, H = pr.h ?? 0.4;   // temps en l'air, hauteur
  g.userData.act = (ts) => {
    const t = ts - at;
    const kick = t > -0.15 && t < 0.15 ? Math.sin((t + 0.15) / 0.3 * Math.PI) : 0;   // coup de poignet
    pan.rotation.z = -0.25 * kick; pan.position.y = 0.04 * kick;
    if (t <= 0 || t >= T) { crepe.position.set(0, 0.045 + (t >= T && t < T + 0.12 ? 0.02 * Math.sin((t - T) / 0.12 * Math.PI) : 0), 0); crepe.rotation.z = 0; return; }
    const u = t / T; crepe.position.y = 0.045 + 4 * H * u * (1 - u); crepe.position.x = -0.03 * Math.sin(u * Math.PI);
    crepe.rotation.z = -turns * 2 * Math.PI * ease(u);
  };
  return g;
}

// 14/12 « En cuisine, tu as brûlé de l'eau » : casserole sur le feu, flammes, fumée noire qui monte (gag visible, pas juste dit).
function actBurnLetter(pr) {   // 16/12 « elle la jette dans la poêle » : la LETTRE ROUGE tombe dans la poêle, noircit et part en fumée (v1 : une casserole qui brûle cachait la lettre)
  const g = new THREE.Group(), at = pr.at ?? 0.1;
  const pan = inked(new THREE.CylinderGeometry(0.15, 0.13, 0.03, 30), std('#2b2b31', { roughness: 0.4 }), 1.04); pan.position.y = 0.015; g.add(pan);
  const h1 = inked(new THREE.CylinderGeometry(0.016, 0.018, 0.24, 10), std('#5a3a22'), 1.1); h1.position.set(0.27, 0.035, 0); h1.rotation.z = Math.PI / 2 - 0.06; g.add(h1);
  const letter = new THREE.Group(); g.add(letter);
  const env = inked(new THREE.BoxGeometry(0.17, 0.004, 0.11), std('#d8342e', { roughness: 0.7 }), 1.03); letter.add(env);
  const flap = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.002, 0.004), std('#8a1a16')); flap.position.set(0, 0.003, -0.02); flap.rotation.y = 0.5; letter.add(flap);
  const flap2 = flap.clone(); flap2.rotation.y = -0.5; letter.add(flap2);
  const black = new THREE.Mesh(new THREE.CircleGeometry(0.06, 20), new THREE.MeshBasicMaterial({ color: '#141010', transparent: true })); black.rotation.x = -Math.PI / 2; black.position.y = 0.0035; letter.add(black);
  const flames = [];
  for (let k = 0; k < 8; k++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.08, 10), new THREE.MeshBasicMaterial({ color: k % 2 ? '#ffb020' : '#ff5a1f', transparent: true, opacity: 0.95 })); f.userData.k = k; letter.add(f); flames.push(f); }
  const puffs = [];
  for (let k = 0; k < 8; k++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 10), new THREE.MeshBasicMaterial({ color: '#3a3434', transparent: true, opacity: 0.8, depthWrite: false })); p.userData.k = k; g.add(p); puffs.push(p); }
  g.userData.act = (ts) => {
    const t = ts - at, fall = clamp(t / 0.35), burn = clamp((t - 0.45) / 1.6);
    letter.position.set(0.0, 0.04 + 0.3 * (1 - easeOut(fall)), 0.0); letter.rotation.set(0.5 * (1 - fall), 0.3 * (1 - fall), 0.2 * (1 - fall));
    black.scale.setScalar(0.05 + burn * 1.6); black.material.opacity = Math.min(1, burn * 2);
    env.scale.set(1 - burn * 0.6, 1, 1 - burn * 0.6);
    flames.forEach((f, i) => { const a = i / flames.length * Math.PI * 2, r = 0.035 + burn * 0.04; f.position.set(Math.cos(a) * r, 0.03, Math.sin(a) * r * 0.7); f.visible = t > 0.4 && burn < 0.98; f.scale.set(1, 0.7 + 0.5 * Math.sin(ts * 19 + i * 1.9) + burn, 1); });
    puffs.forEach((p, i) => { const ph = ((Math.max(0, t - 0.5) * 0.5 + i / puffs.length) % 1); p.visible = t > 0.5 + i * 0.1;
      p.position.set(Math.sin(i * 2.1 + ph * 3) * 0.04 * (1 + ph), 0.1 + ph * 0.6, Math.cos(i * 1.3) * 0.03); p.scale.setScalar(0.6 + ph * 2.2); p.material.opacity = 0.8 * (1 - ph); });
  };
  return g;
}

function actBurn(pr) {
  if (/letter|envelope|lettre/.test(pr.name || '')) return actBurnLetter(pr);
  const g = new THREE.Group(), at = pr.at ?? 0.1;
  const pot = inked(new THREE.CylinderGeometry(0.12, 0.1, 0.12, 28, 1, true), std('#8a8f99', { metalness: 0.3, roughness: 0.35, side: THREE.DoubleSide }), 1.04); pot.position.y = 0.07; g.add(pot);
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(0.1, 24), std('#222')); bottom.rotation.x = -Math.PI / 2; bottom.position.y = 0.02; g.add(bottom);
  const char = new THREE.Mesh(new THREE.CircleGeometry(0.1, 24), std('#1a1410', { roughness: 1 })); char.rotation.x = -Math.PI / 2; char.position.y = 0.03; g.add(char);
  const h1 = inked(new THREE.CapsuleGeometry(0.012, 0.16, 4, 8), std('#1a1a1e'), 1.1); h1.position.set(0.2, 0.12, 0); h1.rotation.z = Math.PI / 2; g.add(h1);
  const flames = [];
  for (let k = 0; k < 7; k++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.028, 0.09, 10), new THREE.MeshBasicMaterial({ color: k % 2 ? '#ffb020' : '#ff5a1f', transparent: true, opacity: 0.95 })); const a = k / 7 * Math.PI * 2; f.position.set(Math.cos(a) * 0.1, 0.03, Math.sin(a) * 0.1); f.userData.a = a; g.add(f); flames.push(f); }
  const puffs = [];
  for (let k = 0; k < 10; k++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), new THREE.MeshBasicMaterial({ color: '#2b2626', transparent: true, opacity: 0.85, depthWrite: false })); p.userData.k = k; g.add(p); puffs.push(p); }
  g.userData.act = (ts) => {
    const t = Math.max(0, ts - at);
    flames.forEach((f, i) => { const s = 0.8 + 0.35 * Math.sin(ts * 17 + i * 1.7); f.scale.set(1, s, 1); f.visible = ts > at; });
    puffs.forEach((p, i) => { const ph = ((t * 0.55 + i / puffs.length) % 1); p.visible = t > i * 0.08;
      p.position.set(Math.sin(i * 2.1 + ph * 3) * 0.05 * (1 + ph), 0.14 + ph * 0.75, Math.cos(i * 1.3) * 0.04); p.scale.setScalar(0.7 + ph * 2.6); p.material.opacity = 0.9 * (1 - ph * 0.85); });
  };
  return g;
}


// 15/12 « Un oignon en quatre secondes » : planche, oignon, couteau tenu par la main du perso qui coupe en rafale ;
// chaque tranche bascule quand la lame l'a passée (l'action se lit sans le son).
function actChop(pr) {
  const g = new THREE.Group(), at = pr.at ?? 0.15, T = pr.dur ?? 1.5;
  const board = inked(new THREE.BoxGeometry(0.42, 0.022, 0.28), std('#c9965a', { roughness: 0.8 }), 1.02); board.position.y = 0.011; g.add(board);
  const R = 0.058, N = 8, w = 2 * R / N, slices = [];
  for (let i = 0; i < N; i++) {
    const x = R - w * (i + 0.5), r = Math.sqrt(Math.max(0.0004, R * R - x * x));
    const sl = new THREE.Group(); const m = inked(new THREE.CylinderGeometry(r, r, w * 0.92, 24), std(i % 2 ? '#e7c873' : '#dcb45c', { roughness: 0.6 }), 1.05);
    m.rotation.z = Math.PI / 2; sl.add(m);
    const core = new THREE.Mesh(new THREE.CircleGeometry(r * 0.62, 20), std('#f7efd2')); core.rotation.y = Math.PI / 2; core.position.x = w * 0.47; sl.add(core);
    sl.position.set(x, 0.022 + R * 0.92, 0); sl.userData.x = x; sl.userData.r = r; g.add(sl); slices.push(sl);
  }
  const tip = inked(new THREE.ConeGeometry(0.014, 0.03, 10), std('#b98a3a'), 1.1); tip.position.set(R + 0.012, 0.022 + R * 0.92, 0); tip.rotation.z = -Math.PI / 2; g.add(tip);
  const knife = new THREE.Group(); g.add(knife);
  const blade = inked(new THREE.BoxGeometry(0.006, 0.06, 0.2), std('#d9dde3', { metalness: 0.6, roughness: 0.2 }), 1.03); blade.position.set(0, 0.03, 0.02); knife.add(blade);
  const handle = inked(new THREE.CapsuleGeometry(0.014, 0.1, 4, 8), std('#2a2a30'), 1.1); handle.rotation.x = Math.PI / 2; handle.position.set(0, 0.05, 0.19); knife.add(handle);
  const hand = gloveArm(pr.sleeve); hand.position.set(0, 0.07, 0.21); knife.add(hand);
  const sleeve = inked(new THREE.CylinderGeometry(0.05, 0.06, 1.3, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05);   // assez longue pour sortir du cadre
  sleeve.rotation.x = Math.PI / 2 - 0.3; sleeve.position.set(0.01, 0.07 + 0.296 * 0.68, 0.21 + 0.955 * 0.68); knife.add(sleeve);
  g.userData.act = (ts) => {
    const t = ts - at, u = clamp(t / T), kx = R + 0.01 - u * (2 * R + 0.02);
    const up = t > 0 && u < 1 ? Math.abs(Math.sin(t * Math.PI * 5.5)) : 0.6;
    knife.position.set(kx, 0.022 + Math.min(R * 1.9, 0.004 + up * R * 1.9), 0);
    slices.forEach(sl => { const cut = kx < sl.userData.x - w * 0.5, k = cut ? clamp((sl.userData.x - w * 0.5 - kx) / 0.03) : 0;
      sl.rotation.z = 0.55 * k; sl.position.x = sl.userData.x + 0.012 * k; sl.position.y = 0.022 + R * 0.92 - (R * 0.92 - sl.userData.r * 0.55) * k; });
  };
  return g;
}

// 16/12 « Tes doigts partent tout seuls » : gros plan du CLAVIER, deux mains (manches du perso) qui jouent, notes qui montent.
// Jamais un perso qui joue « dans le vide » devant un piano dans son dos. "stand": true = clavier sur pieds (lieu sans piano).
function actPiano(pr) {
  const g = new THREE.Group(), at = pr.at ?? 0.1;
  const W = 1.0, bed = inked(new THREE.BoxGeometry(W + 0.08, 0.05, 0.2), std('#17151a', { roughness: 0.3 }), 1.01); bed.position.set(0, -0.03, -0.02); g.add(bed);
  const keys = [];
  const nW = 18, kw = W / nW;
  for (let i = 0; i < nW; i++) { const k = new THREE.Mesh(new THREE.BoxGeometry(kw * 0.92, 0.022, 0.14), std('#f7f4ec', { roughness: 0.5 })); k.position.set(-W / 2 + kw * (i + 0.5), 0.0, 0.0); g.add(k); keys.push(k); }
  for (let i = 0; i < nW - 1; i++) if (i % 7 !== 2 && i % 7 !== 6) { const k = new THREE.Mesh(new THREE.BoxGeometry(kw * 0.55, 0.03, 0.085), std('#111014', { roughness: 0.35 })); k.position.set(-W / 2 + kw * (i + 1), 0.018, -0.03); g.add(k); }
  if (pr.stand) {   // clavier sur pieds + pupitre (lieu sans vrai piano)
    for (const x of [-0.45, 0.45]) { const l = inked(new THREE.BoxGeometry(0.04, 0.8, 0.04), std('#222'), 1.05); l.position.set(x, -0.43, -0.02); g.add(l); }
    const back = inked(new THREE.BoxGeometry(W + 0.08, 0.3, 0.04), std('#17151a', { roughness: 0.3 }), 1.01); back.position.set(0, 0.1, -0.14); g.add(back);
  }
  const hands = [-1, 1].map(sd => {
    const h = new THREE.Group(); g.add(h);
    const glove = gloveArm(pr.sleeve); glove.rotation.x = -Math.PI / 2 + 0.25; h.add(glove);
    const sl = inked(new THREE.CylinderGeometry(0.045, 0.055, 0.7, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05);
    sl.rotation.x = Math.PI / 2 - 0.42; sl.position.set(0, 0.14, 0.32); h.add(sl);   // la manche part vers le pianiste (sort par le bas de l'image, vue de ses yeux)
    h.userData.sd = sd; return h;
  });
  const notes = [];
  for (let k = 0; k < 6; k++) {
    const n = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: '#2a2160', transparent: true });
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.022, 12, 10), mat); head.scale.set(1.25, 0.9, 0.6); n.add(head);
    const stem = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.08, 0.006), mat); stem.position.set(0.024, 0.04, 0); n.add(stem);
    if (k % 2) { const fl = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.008, 0.006), mat); fl.position.set(0.04, 0.078, 0); fl.rotation.z = -0.5; n.add(fl); }
    n.userData.k = k; n.userData.mat = mat; g.add(n); notes.push(n);
  }
  g.userData.act = (ts) => {
    const t = Math.max(0, ts - at);
    keys.forEach(k => { k.position.y = 0; });
    hands.forEach((h, i) => {
      const step = Math.floor(t * 7 + i * 0.5), ph = (t * 7 + i * 0.5) % 1;
      const base = h.userData.sd * 0.2 + Math.sin(t * 1.3 + i) * 0.08;
      const kx = base + (((step * 7 + i * 3) % 5) - 2) * kw;
      h.position.set(kx, 0.045 + 0.03 * Math.max(0, Math.cos(ph * Math.PI * 2)), 0.03);
      const ki = Math.round((kx + W / 2) / kw - 0.5); if (ph < 0.45 && keys[ki]) keys[ki].position.y = -0.008;
    });
    notes.forEach(n => { const u = ((t * 0.45 + n.userData.k / notes.length) % 1); n.visible = ts > at + n.userData.k * 0.12;
      n.position.set(-0.35 + n.userData.k * 0.14 + Math.sin(u * 6 + n.userData.k) * 0.04, 0.12 + u * 0.55, -0.05); n.userData.mat.opacity = u < 0.15 ? u / 0.15 : 1 - (u - 0.15) / 0.85; });
  };
  return g;
}

// 16/12 « Lucas jongle avec sept massues » : on VOIT les massues tourner en l'air au-dessus de deux mains (jamais une crêpe).
function actJuggle(pr, makeProp) {
  const g = new THREE.Group(), at = pr.at ?? 0, n = pr.n ?? 3, H = pr.h ?? (0.45 + 0.07 * n), Wh = pr.w ?? (0.2 + 0.035 * n), P = pr.period ?? (0.55 + n * 0.09);   // 16/12 plus de massues = arcs plus hauts et plus larges (7 massues collées en tas sinon)
  const hands = [-1, 1].map(sd => {
    const h = new THREE.Group(); g.add(h);
    const glove = gloveArm(pr.sleeve); glove.rotation.x = Math.PI / 2; h.add(glove);
    const sl = inked(new THREE.CylinderGeometry(0.05, 0.06, 1.2, 18), std(pr.sleeve || '#2f6fe0', { roughness: 0.85 }), 1.05);
    sl.rotation.x = 0.35; sl.position.set(sd * 0.04, -0.58, -0.2); h.add(sl);   // bras qui descend hors du cadre
    h.userData.sd = sd; return h;
  });
  const clubs = [];
  for (let i = 0; i < n; i++) { const c = new THREE.Group(); const m = makeProp ? makeProp('club') : null;
    if (m && !m.userData.missing) { m.position.y = -0.24; c.add(m); if (n > 4) c.scale.setScalar(0.8); } else { const b = inked(new THREE.CylinderGeometry(0.035, 0.012, 0.45, 14), std('#f6f4ee'), 1.06); c.add(b); }
    c.userData.i = i; g.add(c); clubs.push(c); }
  g.userData.act = (ts) => {
    const t = ts - at + 5;
    hands.forEach(h => { const b = Math.sin(t / P * Math.PI * 2 * (n / 2) + (h.userData.sd > 0 ? Math.PI : 0)); h.position.set(h.userData.sd * (Wh * 0.9 + 0.03 * b), -0.03 * Math.abs(b), 0); });
    clubs.forEach(c => { const u = ((t / P) + c.userData.i / n) % 1, half = u < 0.5, v = half ? u * 2 : (u - 0.5) * 2, sd = half ? -1 : 1;
      c.position.set(sd * Wh * Math.cos(v * Math.PI), 4 * H * v * (1 - v) * (half ? 1 : 0.8), half ? 0.0 : 0.07);
      c.rotation.z = -sd * (v * Math.PI * 2 + 0.3); });
  };
  return g;
}

export function buildAct(pr, makeProp) {
  const f = { act_pour: actPour, act_spill: actSpill, act_fall: actFall, act_ring: actRing, act_bottle: actBottle, act_flip: actFlip, act_burn: actBurn, act_chop: actChop, act_piano: actPiano, act_juggle: actJuggle }[pr.kind];
  if (!f) return null;
  const g = f(pr, makeProp); g.position.set(...pr.pos); g.userData.x0 = pr.pos[0]; if (pr.rotY && pr.kind !== 'act_ring') g.rotation.y = pr.rotY; if (pr.scale) g.scale.setScalar(pr.scale);
  if (pr.mirror) g.scale.x *= -1;   // 14/12 versé depuis la gauche (le bras vient de l'épaule du perso de gauche)
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.userData.real = true; } });
  g.userData.faceCam = pr.kind === 'act_juggle' || (pr.kind === 'act_piano' && pr.stand) || pr.kind === 'act_chop';   // 16/12 vu de face : si la caméra de l'insert tourne autour, l'objet tourne avec elle (massues vues par la tranche sinon)
  g.userData.act(0); return g;
}
