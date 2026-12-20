// Persos 2D façon TOI pour les scènes Blender (20/12) : dessine chaque perso image par image avec etsi/anim3d/lib/toi2d.js
// (tête blanche, contour indigo, gants à 4 doigts, objets dessinés DANS le gant) et écrit une suite de PNG transparents
// que scripts/blender/cartes_toi.py plaque sur une carte posée dans le décor 3D (comme TOI : des dessins plats dans la 3D).
//
// Animation POSE À POSE (relevé TOI « revenir 60 secondes ») : chaque geste atteint sa pose en 4 images avec un léger
// dépassement, puis la pose TIENT avec de petits mouvements (doigts, respiration, tête) ; tout le monde bouge tout le temps
// (tête qui se balance, clignement toutes les ~2,3 s, bouche qui bat quand il parle).
//
// Usage : node scripts/blender/cartes_toi.js persos.json dossier_sortie
// persos.json :
// { "fps": 24, "duree": 2.5, "echelle": 2,
//   "persos": [ { "nom": "hero", "o": {"jacket": "#2f9a4a", "pants": "#2a2f45"}, "x": {"strings": "#e8f4e8"},
//                 "opts": {"white": true}, "mode": "stand|sit", "dos": false,
//                 "bras_g": [[0, "repos"], [0.25, "salut"], [0.8, "repos"], [1.8, "montre"]],    // bras gauche de l'IMAGE
//                 "bras_d": [[0, [0.20, 0.50, 0.08, 0.30]]],                                     // ou [coude x, y, main x, y] en têtes
//                 "tient": [null, "phone"], "regard": [[0, -0.45], [1.1, -0.15]], "corps": -0.2,
//                 "expr": [[0, "smile"], [1.1, "talk"]], "parle": [[0.3, 0.75], [1.05, 1.7]], "sourcils": [[1.15, 1.4]] } ] }
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const POSES = {   // [coude x, coude y, main x, main y] en hauteurs de tête depuis l'épaule (x vers l'extérieur)
  repos: [0.14, 0.46, 0.17, 0.88], salut: [0.42, 0.30, 0.40, -0.22], montre: [0.58, 0.06, 1.08, -0.02],
  telephone: [0.20, 0.50, 0.08, 0.30], filme: [0.30, 0.22, 0.42, -0.18], hanche: [0.45, 0.40, 0.18, 0.62],
  poing: [0.40, 0.25, 0.20, -0.30], paume: [0.30, 0.40, 0.42, 0.30], joue: [0.30, 0.30, 0.08, -0.55],
};

const LIB = path.join(__dirname, '..', '..', 'etsi', 'anim3d', 'lib', 'toi2d.js');

async function main() {
  const [cfgPath, out] = process.argv.slice(2);
  const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const fps = cfg.fps || 24, n = Math.round((cfg.duree || 2) * fps), K = cfg.echelle || 2;
  // marge de chaque côté du perso (600 px de dessin) : un bras tendu ou un objet tenu loin ne doit jamais être coupé par le bord de la carte
  const M = cfg.marge ?? 250;
  const src = fs.readFileSync(LIB, 'utf8').replace(/^export /gm, '');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(`<canvas id=c width=${(600 + 2 * M) * K} height=${1000 * K}></canvas>`);
  await p.addScriptTag({ content: src + `
  const POSES = ${JSON.stringify(POSES)};
  const L = (a, c, k) => a.map((v, i) => v + (c[i] - v) * k);
  const pose = (v) => typeof v === 'string' ? POSES[v] : v;
  // pose à pose : 4 images pour arriver (sortie rapide + petit dépassement), puis la pose tient
  const snap = (t, t0, fps) => { const k = Math.max(0, Math.min(1, (t - t0) / (4 / fps))); return k >= 1 ? 1 : 1 - Math.pow(1 - k, 3) + Math.sin(k * Math.PI) * 0.12; };
  const suite = (keys, t, fps) => { let a = pose(keys[0][1]); for (let i = 1; i < keys.length; i++) a = L(a, pose(keys[i][1]), snap(t, keys[i][0], fps)); return a; };
  const at = (keys, t, def) => { let v = def; for (const [k, x] of keys || []) if (t >= k) v = x; return v; };
  const dans = (rs, t) => (rs || []).some(([a, c]) => t >= a && t < c);
  window.render = (P, f, fps) => {
    const cv = document.getElementById('c'), g = cv.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(${K}, 0, 0, ${K}, ${M * K}, 0);
    const t = f / fps, sd = P.graine || 1;
    const micro = (k) => Math.sin(t * 3.1 + k + sd) * 0.012;   // la pose tient mais vit
    const bras = (keys, k) => { const a = suite(keys || [[0, 'repos']], t, fps); return [a[0], a[1] + micro(k), a[2] + micro(k + 1), a[3] + micro(k + 2), 1, 0]; };
    const g_ = bras(P.bras_g, 1), d_ = bras(P.bras_d, 4);
    const talk = dans(P.parle, t) ? Math.max(0, Math.sin(t * 17 + sd) * 0.6 + Math.sin(t * 7.3) * 0.4) : 0;
    const pose2 = { mode: P.mode === 'sit' ? 'sit' : undefined, expr: at(P.expr, t, 'neutral'), talkOpen: talk,
      browLift: dans(P.sourcils, t) ? -6 : 0, headTilt: 3 * Math.sin(t * 1.7 + sd), tilt: 1.5 * Math.sin(t * 1.3 + sd * 2) };
    const cligne = ((t + sd * 0.37) % 2.3) < 0.12;
    drawTOI(g, P.o || {}, P.x || {}, pose2, Object.assign({ t, seed: sd, white: true, back: !!P.dos, turn: at(P.regard, t, 0),
      bodyTurn: P.corps || 0, blink: cligne ? 1 : 0, held: P.tient || [null, null], armPose: s => s < 0 ? g_ : d_ }, P.opts || {}));
    return cv.toDataURL('image/png');
  };` });
  for (const P of cfg.persos) {
    const dir = path.join(out, P.nom); fs.mkdirSync(dir, { recursive: true });
    for (let f = 0; f < n; f++) {
      const d = await p.evaluate(([P, f, fps]) => window.render(P, f, fps), [P, f, fps]);
      fs.writeFileSync(path.join(dir, String(f + 1).padStart(4, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64'));
      const bord = await p.evaluate(() => { const c = document.getElementById('c'), g = c.getContext('2d'), w = c.width, h = c.height;
        const a = (x, y, W, H) => g.getImageData(x, y, W, H).data.some((v, i) => i % 4 === 3 && v > 8);
        return a(0, 0, 2, h) || a(w - 2, 0, 2, h) || a(0, 0, w, 2); });
      if (bord) console.warn(`ATTENTION ${P.nom} image ${f + 1} : le dessin touche le bord de la carte (augmenter "marge")`);
    }
    console.log(P.nom, n, 'images');
  }
  await b.close();
}
main().catch((e) => { console.error(e); process.exit(1); });
