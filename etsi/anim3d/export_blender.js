// 18/12 Blender automatique : rejoue un SPEC de longue dans le moteur 3D et écrit tout ce que Blender doit refaire,
// sans jamais rendre l'image finale ici. Le moteur garde TOUTES ses règles (mise en scène, caméra, persos écartés, décor caché) ;
// Blender ne fait que le rendu (scripts/blender/rejouer.py).
//   node export_blender.js spec.json dossier_sortie [début_s fin_s] [fps]
// Sorties : dossier/scene.json (images : caméra, persos, objets ; plans ; distribution) + dossier/sets/<décor>.glb
// + dossier/props/<plan>.glb (objets du plan, en local, déplacés image par image dans Blender).
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

(async () => {
  const [specFile, outDir, fromArg, toArg, fpsArg] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const fps = parseInt(fpsArg || '30', 10);
  const t0 = fromArg ? parseFloat(fromArg) : 0, t1 = toArg ? Math.min(spec.duration, parseFloat(toArg)) : spec.duration;
  fs.mkdirSync(path.join(outDir, 'sets'), { recursive: true }); fs.mkdirSync(path.join(outDir, 'props'), { recursive: true });
  // petite fenêtre au même format que la vidéo : le moteur mesure en proportions de l'image, le rendu ici ne sert à rien
  // la petite fenêtre suffit pour la 3D ; le calque 2D du moteur (étiquettes, compteurs, effets dessinés) est gardé à la taille
  // EXPORT_W (1280 par défaut) et recollé sur l'image de Blender au montage (même caméra = mêmes positions à l'écran)
  const W = parseInt(process.env.EXPORT_W || '1280', 10), H = Math.round(W * spec.H / spec.W / 2) * 2;
  fs.mkdirSync(path.join(outDir, 'calque'), { recursive: true });
  const srv = await serve();
  const browser = await chromium.launch({ ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}),
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  page.on('pageerror', e => console.error('ERREUR moteur 3D :', e.message));
  page.on('console', m => { if (/DEFAUT/.test(m.text())) console.log(m.text()); });
  page.setDefaultTimeout(600000);
  await page.addInitScript(([s, w, h]) => { window.SPEC = s; window.RENDER_W = w; window.RENDER_H = h; }, [spec, W, H]);
  await page.goto(`http://127.0.0.1:${srv.address().port}/etsi/anim3d/engine3d.html`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 600000 });
  await page.evaluate(async () => {
    const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
    const THREE = await import('three');
    window.__glb = async (root) => {   // objet → .glb en base64 (textures comprises)
      const buf = await new GLTFExporter().parseAsync(root, { binary: true, onlyVisible: false, maxTextureSize: 2048 });
      let s = ''; const u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
      return btoa(s); };
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3();
    const r = (x, n = 4) => +x.toFixed(n);
    const shown = (o) => { for (let p = o; p; p = p.parent) if (p.visible === false) return false; return true; };
    window.__ids = new WeakMap(); let nid = 0;
    const tag = (root, pre) => root.traverse(o => { if (!o.userData.bid) o.userData.bid = pre + (nid++); });
    // maillages qui ne se « voient » pas comme des objets : ombre seule, transparent, lueur additive, sprite → Blender les enlève
    window.__ghosts = (root) => { const g = []; root.traverse(o => { if (!o.isMesh && !o.isSprite) return; const ms = Array.isArray(o.material) ? o.material : [o.material];
      if (o.isSprite || ms.some(m => !m || m.isShadowMaterial || m.visible === false || m.colorWrite === false || (m.transparent && m.opacity < 0.35) || m.blending === THREE.AdditiveBlending || m.depthWrite === false && m.transparent))
        g.push([o.userData.bid, o.isSprite ? 'sprite' : (ms[0] && ms[0].type) || '?', ms[0] && ms[0].opacity, ms[0] && ms[0].blending]);
      else if (ms.every(m => m && m.side === THREE.BackSide)) g.push([o.userData.bid, 'ink']); }); return g; };   // coque « faces arrière » = contour encre
    // une image : caméra, persos (rôle, tenue, place, état), objets du plan, éléments du décor cachés
    const small = document.createElement('canvas'); small.width = 64; small.height = 36; const sg = small.getContext('2d');
    window.__calque = () => {   // calque 2D non vide → PNG (transparent), sinon null
      const c = window.__state().overlay;
      if (!c) return null; sg.clearRect(0, 0, 64, 36); sg.drawImage(c, 0, 0, 64, 36); const d = sg.getImageData(0, 0, 64, 36).data;
      let a = 0; for (let i = 3; i < d.length; i += 4) a += d[i]; return a > 0 ? c.toDataURL('image/png').split(',')[1] : null; };
    window.__frame = async (t) => {
      window.render(t);
      const { built, camera } = window.__state();
      const out = { t: r(t, 3) };
      camera.updateMatrixWorld(); camera.matrixWorld.decompose(v, q, sc);
      out.cam = { p: v.toArray().map(x => r(x)), q: q.toArray().map(x => r(x, 5)), fov: r(camera.fov, 3), aspect: r(camera.aspect) };
      const sh = built.shot, si = window.SPEC.shots.indexOf(sh); out.shot = si;
      if (!built.__exp) {   // une fois par plan : décor (une fois par décor), objets du plan, rôles
        built.__exp = { si, setTag: null, props: null };
        if (built.setGroup && !built.setGroup.userData.__bset) { built.setGroup.userData.__bset = sh.bg || ('set' + si); tag(built.setGroup, 's'); built.__exp.setGlb = await window.__glb(built.setGroup); built.__exp.ghosts = window.__ghosts(built.setGroup); }
        built.__exp.set = built.setGroup ? built.setGroup.userData.__bset : null;
        const croot = new Set([...built.chars, ...(built.extras || [])].map(c => c.root)); const objs = (built.objects || []).filter(o => o && o.parent && !croot.has(o));
        if (objs.length) { const g = new THREE.Group(); const keep = objs.map(o => [o, o.parent, o.position.clone(), o.quaternion.clone(), o.scale.clone()]);
          objs.forEach((o, k) => { o.userData.bid = 'p' + si + '_' + k; tag(o, 'q' + si + '_'); g.add(o); o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1); });
          built.__exp.propsGlb = await window.__glb(g); built.__exp.pghosts = window.__ghosts(g);
          for (const [o, p, a, b, c] of keep) { p.add(o); o.position.copy(a); o.quaternion.copy(b); o.scale.copy(c); } }
        built.__exp.objs = objs; }
      const E = built.__exp;
      if (E.setGlb) { out.setGlb = E.setGlb; delete E.setGlb; out.ghosts = E.ghosts; }
      if (E.pghosts) { out.ghosts = [...(out.ghosts || []), ...E.pghosts]; delete E.pghosts; }
      if (E.propsGlb) { out.propsGlb = E.propsGlb; delete E.propsGlb; }
      out.set = E.set;
      // décor : éléments cachés à cette image (règles caméra : meuble devant l'objectif, toit, mur en coupe…)
      if (built.setGroup) { const hid = []; built.setGroup.traverse(o => { if (o.isMesh && !shown(o)) hid.push(o.userData.bid); }); out.hide = hid; }
      // objets du plan : chaque élément (racine et morceaux qui bougent : touches, mains d'un insert, liquide…) en coordonnées monde
      out.props = []; for (const o of E.objs) { o.updateMatrixWorld(true); o.traverse(x => { if (x !== o && !x.isMesh) return; x.matrixWorld.decompose(v, q, sc);
        out.props.push({ id: x.userData.bid, vis: shown(x), p: v.toArray().map(y => r(y)), q: q.toArray().map(y => r(y, 5)), s: sc.toArray().map(y => r(y)) }); }); }
      out.chars = [];
      const all = [...built.chars.map(c => [c, false]), ...(built.extras || []).map(c => [c, true])];
      for (const [c, ex] of all) {
        if (!c.root || c.pov) continue;
        const vis = shown(c.root); if (!vis && ex) continue;
        c.root.updateMatrixWorld(); c.root.matrixWorld.decompose(v, q, sc);
        const st = c._st || { act: c.spec.action || 'idle', expr: c.spec.expr || null, talk: 0, seated: !!c.seated };
        const hands = (c.arms || []).map(a => { if (!a || !a.hand) return null; const w = new THREE.Vector3(); a.hand.getWorldPosition(w); return w.toArray().map(x => r(x, 3)); });
        // main dans le repère du dessin (x = côté, y = hauteur, en unités du perso) : Blender en tire l'angle des bras
        const handsL = (c.arms || []).map(a => a && a.hand ? [r(a.hand.position.x, 3), r(a.hand.position.y, 3), a.hand.visible !== false ? 1 : 0, ...(a.hand.userData.sh || [0, 0]).map(x => r(x, 3)), a.hand.userData.mir ? 1 : 0] : null);
        let hp = window.__state().headPos(c); if (c.head2d && c.card) { c.card.updateWorldMatrix(true, false); hp = c.card.localToWorld(new THREE.Vector3(c.head2d.x, c.head2d.y, 0)); }   // centre de la tête DESSINÉE
        const head = [r(hp.x, 3), r(hp.y, 3), r(hp.z, 3)];
        const card = c.card ? [r(c.card.scale.x, 3), r(c.card.scale.y, 3), r(c.card.rotation.y, 3), r(c.card.position.y, 3)] : null;
        const rs = r(sc.y, 4), hr = c.head2d ? r(c.head2d.r * rs * (c.card ? c.card.scale.y : 1), 4) : null;
        out.chars.push({ rs, hr, role: c.spec.role, extra: ex, key: ex ? 'x:' + JSON.stringify(c.o) + JSON.stringify(c.x || {}) : c.spec.role, o: c.o, x: c.x || null, vis, p: v.toArray().map(x => r(x)), yaw: r(c.root.rotation.y), s: r(c.scale || 1),
          act: st.act, expr: st.expr, head, handsL, card, talk: st.talk == null ? 0 : r(st.talk, 2), seated: !!st.seated, hands, holding: c.spec.holding || null, label: c.spec.label && !c.spec.label.off ? c.spec.label : null });
      }
      out.calque = window.__calque();
      return out; };
  });
  const scene = { fps, W: spec.W, H: spec.H, t0, t1, roles: spec.roles || {}, shots: [], frames: [] };
  const seenShot = new Set();
  const n = Math.round((t1 - t0) * fps);
  const started = Date.now();
  for (let i = 0; i < n; i++) {
    const t = t0 + (i + 0.5) / fps;   // milieu de l'image, comme render3d.js
    const tf = Date.now(); const f = await page.evaluate(t => window.__frame(t), t); if (i < 3) console.log(`image ${i} : ${Date.now() - tf} ms`);
    if (f.setGlb) { fs.writeFileSync(path.join(outDir, 'sets', f.set + '.glb'), Buffer.from(f.setGlb, 'base64')); delete f.setGlb; }
    if (f.propsGlb) { fs.writeFileSync(path.join(outDir, 'props', 'p' + f.shot + '.glb'), Buffer.from(f.propsGlb, 'base64')); delete f.propsGlb; f.propsFile = 'p' + f.shot + '.glb'; }
    if (f.calque) { fs.writeFileSync(path.join(outDir, 'calque', String(i + 1).padStart(5, '0') + '.png'), Buffer.from(f.calque, 'base64')); f.calque = 1; } else delete f.calque;
    if (f.ghosts) { scene.ghosts = [...(scene.ghosts || []), ...f.ghosts]; delete f.ghosts; }
    if (!seenShot.has(f.shot)) { seenShot.add(f.shot); const s = spec.shots[f.shot];
      scene.shots.push({ i: f.shot, start: s.start, end: s.end, bg: s.bg, framing: s.framing, set: f.set, props: f.propsFile || null, focus: s.focus || 0 }); }
    delete f.propsFile;
    scene.frames.push(f);
    if (i % 60 === 0) console.log(`export ${i}/${n} t=${t.toFixed(2)} (${((Date.now() - started) / 1000).toFixed(0)} s)`);
  }
  fs.writeFileSync(path.join(outDir, 'scene.json'), JSON.stringify(scene));
  console.log(`OK ${n} images, ${scene.shots.length} plans → ${outDir}`);
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
