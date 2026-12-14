// 14/12 objets de la longue « copier n'importe quel talent » : bague (qui brille), massue de jongleur, lettre (= enveloppe).
import { THREE, toon, glow, mesh, cyl, sph } from './core.js';
const T = (c, o) => toon(c, o);
export const PROPS7 = {
  ring: (g) => {   // bague dorée avec une pierre bleue, posée debout
    mesh(new THREE.TorusGeometry(0.011, 0.0028, 10, 28), T('#f2c13a'), g, [0, 0.014, 0]);
    mesh(new THREE.OctahedronGeometry(0.0065), T('#4fb4ff'), g, [0, 0.03, 0]);
    mesh(sph(0.012, 12, 8), glow('#bfe6ff', { transparent: true, opacity: 0.35, depthWrite: false }), g, [0, 0.03, 0]);
  },
  club: (g) => {   // massue de jongleur blanche à bandes rouges
    const pts = [[0.0, 0], [0.012, 0], [0.013, 0.12], [0.03, 0.26], [0.042, 0.36], [0.035, 0.44], [0.0, 0.47]].map(([r, y]) => new THREE.Vector2(r, y));
    mesh(new THREE.LatheGeometry(pts, 20), T('#f6f4ee'), g, [0, 0, 0]);
    mesh(cyl(0.0435, 0.0435, 0.03), T('#e33b3b'), g, [0, 0.33, 0]);
    mesh(cyl(0.016, 0.016, 0.02), T('#e33b3b'), g, [0, 0.01, 0]);
  },
};
export const PROP_ALIASES7 = { letter: 'envelope', bague: 'ring', massue: 'club', juggling_club: 'club', crepe_pan: 'pan' };
