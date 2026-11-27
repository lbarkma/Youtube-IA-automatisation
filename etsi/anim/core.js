"use strict";
/* Moteur d'animation 2D « marionnettes vectorielles » (style TikTok Nexor).
   Entrée : window.SPEC = {W, H, title, duration, shots:[…], words:[{w,s,e,k}]}
   Sortie : window.render(t) dessine l'image à l'instant t (secondes). */
const NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
function el(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) if (attrs[k] !== undefined) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function txt(parent, x, y, s, size, fill, extra = {}) { const e = el('text', Object.assign({ x, y, 'font-size': size, fill, 'text-anchor': 'middle', 'font-family': 'Montserrat, DejaVu Sans, sans-serif', 'font-weight': 900 }, extra), parent); e.textContent = s; return e; }
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, p) => a + (b - a) * p;
const easeOut = p => 1 - Math.pow(1 - p, 3);
const easeInOut = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const easeBack = p => { const c = 1.70158, c3 = c + 1; return 1 + c3 * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
function rnd(seed) { let s = Math.abs(Math.floor(seed * 9973)) % 233280 + 1; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }
function hash(str) { let h = 7; for (const c of String(str)) h = (h * 31 + c.charCodeAt(0)) % 100003; return h; }
const DEG = Math.PI / 180;

const SPEC = window.SPEC || { W: 1080, H: 1920, title: "", shots: [], words: [] };
const W = SPEC.W, H = SPEC.H, PORTRAIT = H > W;
const GY = Math.round(H * (PORTRAIT ? 0.80 : 0.86));        // ligne du sol (monde)
const U = PORTRAIT ? H / 1920 : H / 1080 * 0.62;            // échelle de base des personnages
const svg = $('svg');
svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
svg.setAttribute('width', W / 2); svg.setAttribute('height', H / 2);
const INK = '#16161f';
