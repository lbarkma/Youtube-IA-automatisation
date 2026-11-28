// Régénère etsi/anim3d/library.json (ce que le moteur 3D sait dessiner) à partir des fichiers de la bibliothèque.
//   node etsi/anim3d/catalog.mjs        → à lancer après chaque ajout de décor / perso / objet
import { writeFileSync } from 'fs';
globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };   // les modules n'en ont besoin qu'à l'appel
const { SETS, SET_ALIASES } = await import('./lib/sets.js');
const { PROPS, PROP_ALIASES } = await import('./lib/props.js');
const { ROLES } = await import('./lib/chars.js');
const lib = {
  sets: Object.keys(SETS).filter(k => k !== 'studio'), set_aliases: Object.keys(SET_ALIASES),
  roles: Object.keys(ROLES).filter(k => !ROLES[k].alias), role_aliases: Object.keys(ROLES).filter(k => ROLES[k].alias),
  props: Object.keys(PROPS), prop_aliases: Object.keys(PROP_ALIASES),
};
writeFileSync(new URL('./library.json', import.meta.url), JSON.stringify(lib, null, 1) + '\n');
console.log(`library.json : ${lib.sets.length} décors, ${lib.roles.length} persos, ${lib.props.length} objets`);
