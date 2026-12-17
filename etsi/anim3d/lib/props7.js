// 14/12 objets de la longue « copier n'importe quel talent » : bague (qui brille), massue de jongleur, lettre (= enveloppe).
import { THREE, toon, glow, mesh, cyl, sph, box } from './core.js';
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
  // 14/12 manques relevés par le réalisateur (scènes 3-8 de la longue talent)
  calculator: (g) => {   // calculatrice grise, écran vert, touches
    mesh(box(0.085, 0.012, 0.15, 0.006), T('#5b6270'), g, [0, 0.006, 0]);
    mesh(box(0.066, 0.004, 0.032), T('#b8e0a0'), g, [0, 0.013, -0.045]);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) mesh(box(0.013, 0.005, 0.013, 0.002), T(j === 3 ? '#f08a3c' : '#e8e8ee'), g, [-0.024 + j * 0.016, 0.013, 0.0 + i * 0.017]);
  },
  student_card: (g) => {   // carte étudiante : bleue, photo, lignes
    mesh(box(0.086, 0.002, 0.054, 0.003), T('#3f7fd6'), g, [0, 0.001, 0]);
    mesh(box(0.024, 0.003, 0.03), T('#f3d8b8'), g, [-0.026, 0.002, 0.004]);
    for (const z of [-0.008, 0.004, 0.016]) mesh(box(0.036, 0.003, 0.004), T('#ffffff'), g, [0.016, 0.002, z]);
  },
  crepe: (g) => {   // crêpe pliée en quatre sur assiette
    mesh(cyl(0.12, 0.11, 0.012, 28), T('#ffffff'), g, [0, 0.006, 0]);
    const c = mesh(new THREE.CircleGeometry(0.1, 24, 0, Math.PI / 2), T('#e8b25a', { side: THREE.DoubleSide }), g, [-0.04, 0.016, 0.04], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.CircleGeometry(0.085, 20, 0, Math.PI / 2), T('#d89a40', { side: THREE.DoubleSide }), g, [-0.035, 0.02, 0.035], [-Math.PI / 2, 0, 0]);
  },
  onion: (g) => {   // oignon doré
    mesh(sph(0.04, 16, 12), T('#d8a24a'), g, [0, 0.038, 0], [0, 0, 0], [1, 0.9, 1]);
    mesh(cyl(0.004, 0.012, 0.03, 8), T('#b8823a'), g, [0, 0.085, 0]);
  },
  glove: (g) => {   // 16/12 gant en laine rouge qui SE LIT comme un gant : paume, quatre doigts, pouce écarté, poignet blanc à côtes (v2 : on aurait dit un livre rouge)
    const red = T('#d8433b'), white = T('#f2efe8');
    mesh(box(0.078, 0.022, 0.08, 0.012), red, g, [0, 0.011, 0]);
    [-0.028, -0.0095, 0.0095, 0.028].forEach((x, i) => { const L = [0.05, 0.062, 0.058, 0.046][i], a = (x / 0.028) * 0.12;
      mesh(cyl(0.0095, 0.0095, L, 12), red, g, [x + Math.sin(a) * L / 2, 0.011, -0.04 - Math.cos(a) * L / 2], [Math.PI / 2, 0, -a]);
      mesh(sph(0.0095, 12, 8), red, g, [x + Math.sin(a) * L, 0.011, -0.04 - Math.cos(a) * L]); });
    mesh(cyl(0.011, 0.011, 0.045, 12), red, g, [0.052, 0.011, -0.004], [Math.PI / 2, 0, 0.75]);
    mesh(sph(0.011, 12, 8), red, g, [0.067, 0.011, -0.02]);
    mesh(box(0.084, 0.026, 0.034, 0.008), white, g, [0, 0.012, 0.055]);
    for (const z of [0.046, 0.056, 0.066]) mesh(box(0.086, 0.004, 0.003), T('#d8d2c4'), g, [0, 0.026, z]);
  },
  tray: (g) => {   // plateau de cafétéria avec assiette et verre
    mesh(box(0.44, 0.015, 0.32, 0.01), T('#c77a3a'), g, [0, 0.008, 0]);
    mesh(cyl(0.09, 0.08, 0.015, 24), T('#ffffff'), g, [-0.08, 0.022, 0]);
    mesh(cyl(0.03, 0.026, 0.09, 16), T('#cfe8f5', { transparent: true, opacity: 0.8 }), g, [0.13, 0.06, -0.06]);
  },
  pan_empty: (g) => {   // 16/12 vieille poêle VIDE (la poêle à crêpes de Mamie : frying_pan a des œufs dedans)
    mesh(cyl(0.15, 0.13, 0.03, 30), T('#2b2b31'), g, [0, 0.015, 0]);
    mesh(cyl(0.138, 0.138, 0.004, 30), T('#45454f', { ov: false }), g, [0, 0.031, 0]);
    mesh(cyl(0.07, 0.07, 0.002, 24), T('#5a5560', { ov: false }), g, [0.02, 0.034, -0.01]);   // usure au centre
    mesh(cyl(0.016, 0.018, 0.24, 10), T('#5a3a22'), g, [0.27, 0.035, 0], [0, 0, Math.PI / 2 - 0.06]);   // manche en bois
  },
  wand: (g) => {   // 16/12 baguette de magicien noire, bouts blancs
    mesh(cyl(0.008, 0.008, 0.3, 12), T('#141418'), g, [0, 0.008, 0], [0, 0, Math.PI / 2]);
    for (const x of [-0.14, 0.14]) mesh(cyl(0.0085, 0.0085, 0.03, 12), T('#ffffff'), g, [x, 0.008, 0], [0, 0, Math.PI / 2]);
  },
  piano: (g) => {   // piano droit noir, clavier
    mesh(box(1.4, 1.15, 0.55, 0.02), T('#1d1d22'), g, [0, 0.575, 0]);
    mesh(box(1.3, 0.05, 0.22), T('#f6f4ee'), g, [0, 0.74, 0.36]);
    for (let i = 0; i < 26; i++) if (i % 7 !== 2 && i % 7 !== 6) mesh(box(0.025, 0.03, 0.12), T('#111'), g, [-0.62 + i * 0.05 + 0.025, 0.775, 0.31]);
    mesh(box(1.4, 0.06, 0.3), T('#1d1d22'), g, [0, 0.7, 0.36]);
  },
};
export const PROP_ALIASES7 = { calculatrice: 'calculator', carte_etudiante: 'student_card', student_id: 'student_card', oignon: 'onion', gant: 'glove', gants: 'glove', plateau: 'tray', cafeteria_tray: 'tray', letter: 'envelope', bague: 'ring', massue: 'club', juggling_club: 'club', crepe_pan: 'pan_empty', poele_vide: 'pan_empty', baguette_magique: 'wand', magic_wand: 'wand' };
