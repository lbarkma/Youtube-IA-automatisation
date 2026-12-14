// 13/12 Lieux pour refaire la 1re minute de TOI « Et si tu pouvais comprendre TOUTES les langues ? » :
// cabine d'avion (rangées 3+3 pleines de passagers, hublots ovales sur ciel et nuages, coffres à bagages, chariot de l'hôtesse)
// et restaurant japonais (souvenir « Hier à Tokyo… » : comptoir en bois, shoji, lanternes, menus verticaux, chef).
// Même recette que sets_real3.js : sol y = 0, caméra côté +z, persos 2D posés dedans.
import { THREE, canvasTex } from './core.js';
import { model, pbr, plain, plane, boxR, firstTex, firstHdri } from './real.js';
import { rng } from './paint.js';
import { NEEDS_REAL } from './sets_real.js';

const std = (map, rough = 0.85) => { const m = new THREE.MeshStandardMaterial({ map, roughness: rough }); m.userData.outlineParameters = { visible: false }; return m; };
const glow = (color) => { const m = new THREE.MeshBasicMaterial({ color }); m.userData.outlineParameters = { visible: false }; return m; };
const point = (g, color, I, dist, pos, decay = 1.5) => { const l = new THREE.PointLight(color, I, dist, decay); l.position.set(...pos); g.add(l); return l; };

// paroi avec hublots ovales (trous elliptiques dans une forme) : panneau crème légèrement bombé
function ovalWall(parent, L, H, mat, holes) {
  const s = new THREE.Shape(); s.moveTo(-L / 2, 0); s.lineTo(L / 2, 0); s.lineTo(L / 2, H); s.lineTo(-L / 2, H); s.closePath();
  for (const o of holes) { const p = new THREE.Path(); p.absellipse(o.x, o.y, o.rx, o.ry, 0, Math.PI * 2, true); s.holes.push(p); }
  const geo = new THREE.ShapeGeometry(s, 24); const uv = geo.attributes.uv, P = geo.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, (P.getX(i) + L / 2) / L, P.getY(i) / H);
  const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; m.userData.real = true; parent.add(m); return m;
}
// ciel au-dessus des nuages (vu par les hublots)
function cloudSky(seed = 3) {
  return canvasTex(2048, 512, (c, W, H) => { const r = rng(seed);
    const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#5aa2e8'); gr.addColorStop(0.45, '#9ccaf2'); gr.addColorStop(0.62, '#dceefa'); gr.addColorStop(1, '#ffffff'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 160; i++) { const x = r() * W, y = H * (0.6 + r() * 0.42), rr = 30 + r() * 70; const g2 = c.createRadialGradient(x, y, 0, x, y, rr); g2.addColorStop(0, 'rgba(255,255,255,0.95)'); g2.addColorStop(0.6, 'rgba(250,252,255,0.75)'); g2.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g2; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); }
    for (let i = 0; i < 14; i++) { const x = r() * W, y = H * (0.25 + r() * 0.25); c.fillStyle = 'rgba(255,255,255,0.5)'; c.beginPath(); c.ellipse(x, y, 60 + r() * 90, 10 + r() * 8, 0, 0, 7); c.fill(); } }, [1, 1]);
}

export const SETS_REAL4 = {
  // ------------------------------------------------------------------ cabine d'avion (allée en x = 0, rangées face caméra +z)
  airplane_real(g) { const spec = (typeof window !== 'undefined' && window.SPEC) || {};   // options lues dans SPEC (trays, empty_seats, trolley_x/z)
    const W = 3.9, D = 17, H = 2.35, z0 = -10.2, pitch = 0.86;
    const cream = '#f0d0a8', creamD = '#e0b98e';
    // moquette bleu-gris à motif + bande d'allée
    const carpet = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#4a5468'; c.fillRect(0, 0, w, h); const r = rng(7); for (let i = 0; i < 900; i++) { c.fillStyle = r() < 0.5 ? '#56607a' : '#3e4658'; c.fillRect(r() * w, r() * h, 2, 2); }
      c.strokeStyle = 'rgba(210,170,90,0.35)'; c.lineWidth = 3; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(64 + (i % 2) * 128, 64 + Math.floor(i / 2) * 128, 26, 0, 7); c.stroke(); } }, [6, 30]);
    plane(g, W, D + 2, std(carpet, 0.95), [0, 0, -1], [-Math.PI / 2, 0, 0]);
    // parois : panneau crème lisse avec hublots ovales (1 par rangée), creux du hublot, rebord bas
    const wallMat = plain(cream, 0.55), sideParts = { '-1': [], '1': [] };
    const rows = []; for (let z = 4.3; z >= z0 + 0.6; z -= pitch) rows.push(+z.toFixed(3));
    const WH = 1.82;   // 13/12 coffres au-dessus des têtes debout (TOI), plus dans le champ des plans assis
    for (const s of [-1, 1]) {
      const side = new THREE.Group(); side.position.set(s * W / 2, 0, -1); side.rotation.y = -s * Math.PI / 2; g.add(side); sideParts[s].push(side);
      const holes = rows.map(z => ({ x: s * (z + 1 + 0.12), y: 1.06, rx: 0.21, ry: 0.29 }));
      ovalWall(side, D + 2, WH, wallMat, holes);
      for (const o of holes) { const tun = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.82, 0.22, 32, 1, true), plain(creamD, 0.6)); tun.scale.set(o.rx, 1, o.ry); tun.rotation.x = Math.PI / 2; tun.position.set(o.x, o.y, -0.11); tun.material.side = THREE.DoubleSide; side.add(tun);
        const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.16, 10, 36), plain('#f2dcbc', 0.45)); rim.scale.set(o.rx + 0.03, o.ry + 0.03, 0.45); rim.position.set(o.x, o.y, 0.012); side.add(rim);
        if (Math.abs(o.x * 7) % 3 < 0.6) boxR(side, o.rx * 2, o.ry * 0.9, 0.01, plain('#f0e8d8', 0.6), [o.x, o.y + o.ry * 0.55, -0.1]); }   // volet à moitié baissé
      boxR(side, D + 2, 0.42, 0.1, plain(creamD, 0.7), [0, 0.21, 0.05]);
      for (const o of holes) boxR(side, 0.16, 0.03, 0.02, plain('#bfb090', 0.6), [o.x, 0.34, 0.11]);
    }
    // ciel + nuages derrière les hublots (glisse lentement)
    const skyT = cloudSky(5), skyPlanes = []; for (const s of [-1, 1]) { const m = new THREE.MeshBasicMaterial({ map: skyT }); m.userData.outlineParameters = { visible: false }; const p = new THREE.Mesh(new THREE.PlaneGeometry(D * 2.2, 5), m); p.position.set(s * (W / 2 + 1.6), 1.1, -1); p.rotation.y = -s * Math.PI / 2; g.add(p); skyPlanes.push(p); sideParts[s].push(p); }
    const bins = [], roof = [];
    // vue « en coupe » d'au-dessus (toit retiré) : mer de nuages sous l'avion + ciel tout autour, haut des parois épais
    const outside = [];
    { const sea = cloudSky(9); sea.wrapS = sea.wrapT = THREE.RepeatWrapping; sea.repeat.set(3, 3);
      const m = new THREE.MeshBasicMaterial({ color: '#ffffff', map: canvasTex(1024, 1024, (c, w, h) => { const r = rng(11); c.fillStyle = '#d8e8f6'; c.fillRect(0, 0, w, h);
        for (let i = 0; i < 260; i++) { const x = r() * w, y = r() * h, rr = 40 + r() * 110; const g2 = c.createRadialGradient(x, y, 0, x, y, rr); g2.addColorStop(0, 'rgba(255,255,255,1)'); g2.addColorStop(0.7, 'rgba(250,252,255,0.8)'); g2.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g2; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); }
        for (let i = 0; i < 40; i++) { c.fillStyle = 'rgba(140,170,210,0.25)'; c.beginPath(); c.ellipse(r() * w, r() * h, 50 + r() * 80, 18 + r() * 20, 0, 0, 7); c.fill(); } }) });
      m.userData.outlineParameters = { visible: false }; const p = new THREE.Mesh(new THREE.PlaneGeometry(260, 260), m); p.rotation.x = -Math.PI / 2; p.position.set(0, -18, -20); g.add(p); outside.push(p);
      const dm = new THREE.MeshBasicMaterial({ side: THREE.BackSide, map: canvasTex(64, 512, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3a86e0'); gr.addColorStop(0.45, '#8cc4f2'); gr.addColorStop(0.55, '#e4f0fa'); gr.addColorStop(1, '#e4f0fa'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }) });
      dm.userData.outlineParameters = { visible: false }; const dome = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), dm); g.add(dome); outside.push(dome);
      for (const s of [-1, 1]) outside.push(boxR(g, 0.16, 0.06, D + 2, plain(cream, 0.6), [s * (W / 2 + 0.06), WH + 0.03, -1])); }
    // coffres à bagages : caisson crème au-dessus des hublots, face avant légèrement inclinée, bord bas arrondi, loquets
    for (const s of [-1, 1]) {
      const bin = new THREE.Group(); bin.position.set(s * (W / 2), 0, -1); g.add(bin); bins.push(bin); sideParts[s].push(bin);
      boxR(bin, 0.7, H - WH, D + 2, plain('#f3d9b6', 0.5), [-s * 0.35, (H + WH) / 2, 0]);
      const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, D + 2, 12), plain('#ecd2ae', 0.5)); lip.rotation.x = Math.PI / 2; lip.position.set(-s * 0.68, WH + 0.02, 0); bin.add(lip);
      for (const z of rows) { boxR(bin, 0.012, 0.5, 0.012, plain('#d8cab0', 0.6), [-s * 0.705, WH + 0.33, z + 1 + 0.48]); boxR(bin, 0.02, 0.05, 0.14, plain('#a89878', 0.4, 0.5), [-s * 0.71, WH + 0.14, z + 1 + 0.1]); }
      for (const z of rows) { roof.push(boxR(g, 0.3, 0.025, 0.26, plain('#e6dac2', 0.5), [s * (W / 2 - 0.55), WH - 0.012, z - 0.05]));
        const lt = new THREE.Mesh(new THREE.CircleGeometry(0.022, 12), glow('#fff6d8')); lt.rotation.x = Math.PI / 2; lt.position.set(s * (W / 2 - 0.5), WH - 0.026, z - 0.05); g.add(lt); roof.push(lt); }
    }
    roof.push(plane(g, W, D + 2, plain('#f4dfc2', 0.6), [0, H, -1], [Math.PI / 2, 0, 0]));
    for (const s of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.02, D + 2), glow('#fff3d6')); st.position.set(s * 0.5, H - 0.01, -1); g.add(st); roof.push(st); }
    for (let z = 5; z > z0; z -= 1.4) { roof.push(boxR(g, 1.2, 0.015, 0.03, plain('#e0d4bc', 0.6), [0, H - 0.008, z])); }
    // fond : cloison avec rideau, écran et panneau « attachez vos ceintures » ; devant (+z) : office
    const bulk = (z, ry) => { const b = new THREE.Group(); b.position.set(0, 0, z); b.rotation.y = ry; g.add(b); boxR(b, W, H, 0.08, plain('#e8dcc2', 0.6), [0, H / 2, 0]);
      boxR(b, 0.9, 1.9, 0.04, plain('#2a3a6a', 0.9), [0, 0.95, 0.06]);
      plane(b, 0.9, 0.5, std(canvasTex(360, 200, (c, w, h) => { c.fillStyle = '#0e1a2e'; c.fillRect(0, 0, w, h); c.strokeStyle = '#5ab4ff'; c.lineWidth = 3; c.beginPath(); c.moveTo(30, 150); c.bezierCurveTo(120, 40, 240, 40, 330, 120); c.stroke(); c.fillStyle = '#ffd23a'; c.beginPath(); c.arc(190, 62, 9, 0, 7); c.fill(); c.fillStyle = '#cfe0ff'; c.font = 'bold 26px sans-serif'; c.fillText('PARIS  →  TOKYO', 70, 186); }), 0.4), [-1.2, 1.75, 0.06]);
      plane(b, 0.5, 0.16, std(canvasTex(200, 64, (c, w, h) => { c.fillStyle = '#222'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffd23a'; c.font = 'bold 34px sans-serif'; c.fillText('🚭  ⛓', 40, 45); }), 0.4), [1.2, 1.9, 0.06]); };
    bulk(z0 - 0.3, 0); bulk(6.2, Math.PI);
    // sièges : assise grise, dossier gris à liseré orange, appui-tête crème, accoudoirs ; dos = écran + tablette
    const R = rng(21), SEAT_X = [-1.42, -0.94, -0.46, 0.46, 0.94, 1.42];
    const fab = std(canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#7a808a'; c.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 500; i++) { c.fillStyle = r() < 0.5 ? '#868c96' : '#6c727c'; c.fillRect(r() * w, r() * h, 2, 2); } }, [2, 2]), 0.95);
    const orange = plain('#e8762e', 0.8), headM = plain('#f4ecdc', 0.85), shell = plain('#c8ccd2', 0.45), arm = plain('#9aa0a8', 0.5);
    const cullables = [];
    const trays = new Set((spec.trays || ['hero', 'mom']));
    const seatAt = (x, z, trayDown) => { const s = new THREE.Group(); s.position.set(x, 0, z); g.add(s);
      boxR(s, 0.46, 0.12, 0.48, fab, [0, 0.42, 0.02]); boxR(s, 0.46, 0.06, 0.46, shell, [0, 0.33, 0.02]);
      const back = new THREE.Group(); back.position.set(0, 0.46, -0.22); back.rotation.x = -0.14; s.add(back);
      boxR(back, 0.46, 0.64, 0.12, fab, [0, 0.32, 0]); boxR(back, 0.47, 0.66, 0.05, shell, [0, 0.32, -0.075]);   // 13/12 dossier plus bas (TOI : on voit les têtes au-dessus des sièges)
      boxR(back, 0.47, 0.08, 0.125, orange, [0, 0.5, 0.005]); boxR(back, 0.47, 0.016, 0.127, plain('#a8282a', 0.7), [0, 0.455, 0.005]);
      boxR(back, 0.38, 0.11, 0.03, headM, [0, 0.58, 0.07]);
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.13), glow(['#1c3a6a', '#2a5a8a', '#163050'][Math.floor(R() * 3)])); scr.position.set(0, 0.45, -0.103); scr.rotation.y = Math.PI; back.add(scr);
      if (trayDown) { const t = new THREE.Group(); t.position.set(0, 0.29, -0.1); back.add(t); t.rotation.x = 0.14; boxR(t, 0.4, 0.022, 0.3, plain('#d8d4cc', 0.5), [0, 0, -0.15]); }
      else boxR(back, 0.38, 0.2, 0.02, plain('#b8bcc2', 0.5), [0, 0.24, -0.105]);
      for (const ax of [-0.25, 0.25]) boxR(s, 0.05, 0.05, 0.42, arm, [ax, 0.62, 0.02]);
      boxR(s, 0.04, 0.33, 0.04, arm, [0, 0.165, 0.1]); s.userData.center = new THREE.Vector3(x, 0.75, z - 0.22); cullables.push(s); return s; };
    const heroZ = 0;   // rangée du héros (sièges +0.94 milieu = mère, +1.42 hublot = héros)
    const slotsUsed = [[1.42, heroZ], [0.94, heroZ]];
    const extras = []; const skip = (spec.empty_seats || []).map(([x, z]) => `${x}:${z}`);
    for (const z of [...rows, +(rows[0] + pitch).toFixed(3)]) for (const x of SEAT_X) {
      const front = Math.abs(z - heroZ - pitch) < 0.01 && x > 0.6;   // dossier de la rangée devant le héros : tablette baissée
      seatAt(x, z, front && trays.size > 0);
      const used = slotsUsed.some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1);
      const aheadHero = Math.abs(z - heroZ - pitch) < 0.01 && x > 0.3;   // rangée juste devant le héros : vide (caméra des gros plans, tablette baissée)
      if (!used && !aheadHero && z < 4.0 && z > z0 + 0.5 && !skip.includes(`${x}:${z}`) && R() < 0.9) extras.push([x, z + 0.05]);
    }
    // chariot de boissons (dans l'allée, à côté de la rangée du héros) : bouteilles de jus d'orange, eau, gobelets
    if (spec.trolley !== false) { const tr = new THREE.Group(); tr.position.set(spec.trolley_x ?? -0.05, 0, spec.trolley_z ?? -0.55); g.add(tr);
      boxR(tr, 0.3, 1.0, 0.62, plain('#c9ced6', 0.3, 0.7), [0, 0.52, 0]); boxR(tr, 0.31, 0.05, 0.63, plain('#b02a2a', 0.5), [0, 0.86, 0]);
      for (let k = 0; k < 5; k++) boxR(tr, 0.006, 0.12, 0.5, plain('#9aa0a8', 0.3, 0.7), [0.152, 0.3 + k * 0.12, 0]);
      const bot = (x, z, col, hh = 0.22) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.038, hh, 14), new THREE.MeshStandardMaterial({ color: col, roughness: 0.25, transparent: true, opacity: 0.92 })); b.position.set(x, 1.02 + hh / 2, z); tr.add(b);
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.03, 10), plain(col === '#f29a1e' ? '#2a8a3a' : '#e8e8e8', 0.5)); cap.position.set(x, 1.02 + hh + 0.015, z); tr.add(cap); };
      [[-0.07, -0.2], [0.05, -0.12], [-0.07, -0.04], [0.06, 0.04]].forEach(([x, z]) => bot(x, z, '#f29a1e'));
      [[-0.06, 0.14], [0.06, 0.2]].forEach(([x, z]) => bot(x, z, '#cfe6f6', 0.26));
      for (let k = 0; k < 3; k++) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.024, 0.08, 12), plain('#f8f8f4', 0.4)); cup.position.set(-0.08 + k * 0.06, 1.06, 0.26); tr.add(cup); } }
    // lumière : jour très clair par les hublots + plafond chaud
    const sunL = new THREE.DirectionalLight('#fff4e0', 2.0); sunL.position.set(6, 4.5, 2); sunL.target.position.set(0, 0.6, -1); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -9, right: 9, top: 6, bottom: -6, near: 1, far: 30 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.03;
    for (let z = 3; z >= z0; z -= 3) point(g, '#fff0d8', 1.2, 5, [0, H - 0.3, z]);
    g.add(new THREE.AmbientLight('#fff4e4', 0.75)); g.add(new THREE.HemisphereLight('#fff8ec', '#8a8070', 0.5));
    return { real: true, hdri: firstHdri(['hotel_room', 'kloofendal_48d_partly_cloudy_puresky', 'reading_room']), env: 0.7, room: { w: W, d: 12, h: H }, sky: [],
      slots: SLOTS4.airplane_real, seated: { hero_seat: true, mom_seat: true, window: true, middle: true, aisle_l: true, row_back: true }, faceOpp: {}, seatY: 0.48, surfaceY: 0.74, cullables, roofParts: () => [...roof, ...bins], outsideParts: () => outside, skyPlanes, sideParts,
      extras, interior: true, mood: 'real', exposure: 0.74, grade: { tintH: [-0.1, -0.02, 0.1], sat: [1.15, 1.15, 1.15] },
      tick: (t) => { skyT.offset.x = (t * 0.012) % 1; } };
  },

  // ------------------------------------------------------------------ restaurant japonais (souvenir « Hier à Tokyo ») : clients au comptoir face caméra, chef derrière (+z)
  izakaya_real(g) {
    const W = 7, D = 5, H = 2.7, CZ = 0.5, CH = 0.92;   // comptoir le long de x, en z = CZ
    const wood = (tint, rough = 0.55) => pbr(firstTex(['fine_grained_wood', 'wood_table_001', 'oak_wood_planks']), 2, 1, { tile: 1, tint, rough });
    plane(g, W, D, pbr(firstTex(['wood_floor', 'oak_wood_planks', 'herringbone_parquet']), W, D, { tile: 1.4, tint: '#9a7a5a', rough: 0.6 }), [0, 0, 0.3], [-Math.PI / 2, 0, 0]);
    const plaster = pbr(firstTex(['plastered_wall', 'painted_plaster_wall', 'beige_wall_002']), W, H, { tile: 2, tint: '#f0dcb8', nor: 0.4 });
    // mur derrière les clients (-z) : shoji (cadre bois + papier lumineux) entre poteaux
    const back = new THREE.Group(); back.position.set(0, 0, -2.0); g.add(back); plane(back, W, H, plaster, [0, H / 2, 0]);
    const shojiT = canvasTex(256, 512, (c, w, h) => { c.fillStyle = '#fbf3df'; c.fillRect(0, 0, w, h); c.strokeStyle = '#6a4424'; c.lineWidth = 7; for (let x = 0; x <= w; x += w / 4) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y <= h; y += h / 7) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } c.lineWidth = 16; c.strokeRect(0, 0, w, h); });
    for (const x of [-2.4, -1.2, 1.2, 2.4]) { const m = std(shojiT, 0.9); m.emissive = new THREE.Color('#fff0d0'); m.emissiveMap = shojiT; m.emissiveIntensity = 0.55; plane(back, 1.0, 1.9, m, [x, 1.15, 0.03]); }
    for (const x of [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]) boxR(back, 0.14, H, 0.12, wood('#5a3a1e'), [x, H / 2, 0.06]);
    boxR(back, W, 0.16, 0.14, wood('#5a3a1e'), [0, 2.17, 0.07]);
    // mur du chef (+z) : étagères de bouteilles, théières, menus verticaux suspendus, noren bleu « 食事処 »
    const front = new THREE.Group(); front.position.set(0, 0, 2.6); front.rotation.y = Math.PI; g.add(front); plane(front, W, H, plaster, [0, H / 2, 0]);
    for (const y of [1.25, 1.62]) { boxR(front, 4.4, 0.04, 0.3, wood('#6a4a2a'), [0.6, y, 0.15]);
      const R = rng(Math.round(y * 10)); for (let i = 0; i < 18; i++) { const x = -1.5 + i * 0.24, k = R(); if (k < 0.6) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.26, 12), new THREE.MeshStandardMaterial({ color: ['#2a6a3a', '#5a2a1a', '#e8e0c8', '#3a4a7a', '#c89a2a'][Math.floor(R() * 5)], roughness: 0.25 })); b.position.set(x, y + 0.15, 0.15); front.add(b); }
        else { const t = new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 10), plain(['#2a4a6a', '#8a3a2a', '#e8e0cc'][Math.floor(R() * 3)], 0.4)); t.scale.y = 0.8; t.position.set(x, y + 0.075, 0.15); front.add(t); } } }
    const menu = ['焼き鳥', '天ぷら', '唐揚げ', '親子丼', 'カツ丼', '刺身', 'ラーメン', '玉子焼き'];
    menu.forEach((t, i) => plane(front, 0.2, 0.62, std(canvasTex(80, 256, (c, w, h) => { c.fillStyle = '#fbf6e8'; c.fillRect(0, 0, w, h); c.fillStyle = '#1a1a1a'; c.font = '700 44px "Noto Sans JP", sans-serif'; c.textAlign = 'center'; [...t].forEach((ch, k) => c.fillText(ch, w / 2, 56 + k * 50)); c.fillStyle = '#c81e24'; c.font = '700 22px sans-serif'; c.fillText(String(400 + i * 150) + '円', w / 2, h - 14); }), 0.8), [-0.6 + i * 0.27, 2.12, 0.04]));
    plane(front, 0.9, 0.75, std(canvasTex(256, 220, (c, w, h) => { c.fillStyle = '#1e3a6a'; c.fillRect(0, 0, w, h); c.fillStyle = '#f4f0e6'; c.font = '700 64px "Noto Sans JP", sans-serif'; c.textAlign = 'center'; c.fillText('食事処', w / 2, 128); c.strokeStyle = '#f4f0e6'; c.lineWidth = 3; c.beginPath(); c.moveTo(w / 3, 160); c.lineTo(w / 3, h); c.moveTo(2 * w / 3, 160); c.lineTo(2 * w / 3, h); c.stroke(); }), 0.9), [-2.4, 1.55, 0.04]);
    // plafond à poutres sombres
    plane(g, W, D, plain('#3a2616', 0.8), [0, H, 0.3], [Math.PI / 2, 0, 0]);
    for (let x = -3; x <= 3; x += 1.0) boxR(g, 0.14, 0.18, D, wood('#2a1a0e'), [x, H - 0.09, 0.3]);
    // comptoir en bois clair (plateau épais), façade, tabourets ; sur le comptoir : verres, baguettes, pot de baguettes, sauce
    boxR(g, 5.6, 0.07, 0.62, wood('#e0b878', 0.35), [0, CH, CZ]); boxR(g, 5.6, CH - 0.04, 0.08, wood('#a8784a'), [0, (CH - 0.04) / 2, CZ - 0.26]);
    boxR(g, 5.6, 0.12, 0.3, wood('#c89a62'), [0, CH + 0.1, CZ + 0.42]);
    const R2 = rng(5);
    for (let x = -2.4; x <= 2.4; x += 0.6) {
      const st = new THREE.Group(); st.position.set(x, 0, CZ - 0.62); g.add(st);
      const seat = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.06, 20), plain('#a8282a', 0.6)); seat.position.y = 0.66; st.add(seat);
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.64, 10), plain('#3a2a1a', 0.5, 0.4)); leg.position.y = 0.32; st.add(leg);
      if (R2() < 0.7) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.08, 14), plain('#3a3a3a', 0.4)); cup.position.set(x + 0.12, CH + 0.075, CZ - 0.05); g.add(cup); }
      boxR(g, 0.012, 0.012, 0.22, plain('#d8b880', 0.5), [x - 0.1, CH + 0.04, CZ]); boxR(g, 0.012, 0.012, 0.22, plain('#d8b880', 0.5), [x - 0.08, CH + 0.04, CZ]);
    }
    for (const x of [-1.5, 0.3, 1.8]) { const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.14, 14), plain('#2a2a2a', 0.5)); pot.position.set(x, CH + 0.105, CZ + 0.12); g.add(pot);
      for (let k = 0; k < 7; k++) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.26, 4), plain('#c89a5a', 0.6)); ch.position.set(x + (k % 3 - 1) * 0.015, CH + 0.2, CZ + 0.12 + (k % 2) * 0.01); ch.rotation.z = (k - 3) * 0.04; g.add(ch); } }
    // lanternes en papier (blanches + rouges) qui éclairent chaud
    for (const [x, z, col] of [[-2.2, 0.0, '#fff4dc'], [-0.8, -0.4, '#fff4dc'], [0.9, 0.0, '#ffd0b0'], [2.3, -0.4, '#fff4dc']]) {
      const l = new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 14), glow(col)); l.scale.y = 1.25; l.position.set(x, 2.15, z); g.add(l);
      for (const dy of [-0.2, 0.2]) { const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.03, 14), plain('#2a1a0e', 0.6)); rim.position.set(x, 2.15 + dy, z); g.add(rim); }
      const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.35, 4), plain('#222', 0.6)); cord.position.set(x, 2.52, z); g.add(cord); point(g, '#ffc890', 1.4, 4.5, [x, 2.0, z]); }
    const red = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.42, 16), glow('#e8382a')); red.position.set(1.5, 2.2, 1.9); g.add(red); point(g, '#ff7a50', 0.8, 3, [1.5, 2.1, 1.7]);
    const clock = new THREE.Mesh(new THREE.CircleGeometry(0.13, 24), plain('#f4f0e6', 0.5)); clock.position.set(-0.4, 2.0, -1.96); g.add(clock);
    const sunL = new THREE.DirectionalLight('#ffe8c8', 1.6); sunL.position.set(-2, 4, -6); sunL.target.position.set(0, 0.8, 0.5); g.add(sunL, sunL.target); sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20 }); sunL.shadow.bias = -0.0004;
    g.add(new THREE.AmbientLight('#ffe8d0', 0.65));
    return { real: true, hdri: firstHdri(['warm_restaurant_night', 'hotel_room', 'reading_room']), env: 0.6, room: { w: W, d: D, h: H }, sky: [],
      slots: SLOTS4.izakaya_real, seated: { stool_a: true, stool_b: true, stool_c: true }, faceOpp: { chef: true }, seatY: 0.69, surfaceY: CH + 0.035,
      extras: [[-2.4, CZ - 0.62], [2.4, CZ - 0.62]], interior: true, mood: 'real', exposure: 0.78, grade: { tintH: [-0.12, -0.02, 0.12], sat: [1.15, 1.15, 1.15] } };
  },
};

export const SLOTS4 = {
  airplane_real: { hero_seat: [1.42, 0.05], mom_seat: [0.94, 0.05], window: [1.42, 0.05], middle: [0.94, 0.05], aisle_l: [0.46, 0.05], row_back: [0.94, -0.81],
    hostess: [0.2, -0.05], aisle_front: [0.0, 2.6], aisle_far: [0.0, -4.5], a: [-0.6, 0.6], b: [0.6, 0.3], far: [0, -3] },
  izakaya_real: { stool_a: [0.0, -0.12], stool_b: [0.6, -0.12], stool_c: [-0.6, -0.12], chef: [0.2, 1.25], a: [-0.6, 0.6], b: [0.6, 0.3], far: [0, -1.5] },
};
NEEDS_REAL.izakaya_real = { models: [], textures: 'ALL', hdris: ['warm_restaurant_night', 'hotel_room'] };
NEEDS_REAL.airplane_real = { models: [], textures: 'ALL', hdris: ['hotel_room', 'kloofendal_48d_partly_cloudy_puresky'] };
export const SET_ALIASES_REAL4 = { avion_real: 'airplane_real', cabine_real: 'airplane_real', restaurant_japonais_real: 'izakaya_real' };
