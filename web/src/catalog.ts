import type { Stuff } from './surface.ts';

// everything on the rack, with the numbers their makers publish and the page each one came from

// how a named part of a model gets painted: color, how rough, how much like metal, and a clear coat on top or not
export type Paint = readonly [color: string, rough: number, metal: number, coat?: number];
export type Finish = { id: string; name: string; swatch: string; paint: Record<string, Paint> };
export type Spec = readonly [name: string, value: string];
// one version of an item, like a bow's length or a rifle's caliber group
export type Size = { id: string; name: string; specs: readonly Spec[] };
// something you can put on. at is where it sits, in metres
// where a sling hooks on, in metres. a slot has no button, the wire goes right through it
export type Hook = { at: readonly [number, number, number]; slot?: true };
export type Placed = { file: string; at?: readonly [number, number, number] };
// not lists the parts that need the same room, so they come off. with is how it looks next to certain other parts, like a taller mount
export type Extra = { hook?: Hook; hangs?: true; id: string; name: string; about: string; files: readonly Placed[]; specs: readonly Spec[]; from: string; not?: readonly string[]; with?: { ids: readonly string[]; files: readonly Placed[]; specs: readonly Spec[] } };
// a spot on it that takes one of these parts. needs means it can't be left empty, look is the view that shows it best
// spot is where its line points to on the piece, in metres. top ones get their label above it, the rest below
export type Slot = { id: string; name: string; spot: readonly [number, number, number]; top?: true; parts: readonly Extra[]; needs?: true; look?: string };
// a spot the camera can go to: where, how wide the view is in metres, and from which side. tall ones have to fit top to bottom
export type View = { id: string; name: string; at: readonly [number, number, number]; span: number; yaw: number; pitch: number; tall?: true };
// letters stamped in the metal, in metres: where the lower left corner is, how big, and which side (1 is the right). on says which parts can carry it
export type Mark = { text: string; x: number; y: number; w: number; h: number; side: 1 | -1; ink?: string; font?: string; on?: readonly string[]; art?: 'laser' };
// what's written on the things you can add, by the file they're in
export const WRITTEN: Record<string, readonly Mark[]> = {
  exps3: [{ text: '', art: 'laser', x: 0.36175, y: 0.0637, w: 0.021, h: 0.009, side: -1, on: ['label'], ink: '#0c0b06' }, { text: 'NV', x: 0.3504, y: 0.066, w: 0.0042, h: 0.0029, side: -1, on: ['button'], ink: '#b4b6b9' }],
  g45: [{ text: 'R', x: 0.2781, y: 0.0793, w: 0.0015, h: 0.002, side: -1, on: ['button'], ink: '#e8e8e4' }, { text: 'G45  5x', x: 0.243, y: 0.0851, w: 0.021, h: 0.0034, side: -1, on: ['armor'], ink: '#8d8f93' }],
};
// the four doors into the rack. each one opens into its own kinds, in this order
export const SIDES = [
  { id: 'rifles', name: 'Rifles', one: 'rifle', kinds: ['Bolt action', 'Semi-auto', 'Lever action', 'Rimfire'] },
  { id: 'shotguns', name: 'Shotguns', one: 'shotgun', kinds: ['Pump', 'Semi-auto'] },
  { id: 'pistols', name: 'Pistols', one: 'pistol', kinds: ['Compact', 'Full size', '1911', '2011'] },
  { id: 'bows', name: 'Bows', one: '', kinds: [] },
] as const;
export type Side = (typeof SIDES)[number]['id'];
export type Item = {
  id: string; side: Side; kind: string; brand: string; name: string; about: string;
  files: readonly string[]; marks?: readonly Mark[];
  // where a sling hooks onto its own front end, when that's not one of the parts
  hook?: Hook;
  // what the size buttons are called, and which one the model shows
  sizeName: string; shows: string; sizes: readonly Size[];
  specs: readonly Spec[];
  finishName: string; finishes: readonly Finish[];
  // the spots you can change. it starts bare, with only what it ships with: what start names, and the first one of every spot that can't be empty.
  // kit is everything that goes on with one tap
  slots: readonly Slot[]; start?: string; kit?: string;
  views: readonly View[];
  // the page the numbers come from, and whose it is when it isn't the maker's
  from: string; page?: string;
};

const black: Paint = ['#434548', 0.46, 0.75];
const title = (color: string, rough = 0.42, metal = 0.75): Record<string, Paint> => ({ riser: [color, rough, metal] });

// what each part is finished like, which decides its grain
const kinds = (stuff: Stuff, names: string): Record<string, Stuff> => Object.fromEntries(names.split(' ').map((n) => [n, stuff]));
export const STUFF: Record<string, Stuff> = {
  ...kinds('brushed', 'stainless polished steel bolt swivel'), ...kinds('blued', 'barrel action handle guard trigger shroud studs'), ...kinds('matte', 'tube knobs rings rail sights band receiver screws magazine'),
  ...kinds('sprayed', 'coated'), ...kinds('forged', 'forged'), ...kinds('flecked', 'flecked'), ...kinds('weave', 'weave'), ...kinds('anodized', 'riser cams cups rods'), ...kinds('limb', 'limbs face'), ...kinds('string', 'strings servings cord flax'), ...kinds('rubber', 'rubber grip pad armor button cable'), ...kinds('leather', 'leather fur'),
  ...kinds('wood', 'riserwood core'), ...kinds('anodized', 'hard'), ...kinds('sprayed', 'can poly'), ...kinds('webbing', 'web padding'), ...kinds('plain', 'window glass marks gold brass bore fiber orange pale tips'),
};
// paint for parts that look the same on everything
export const PAINT: Record<string, Paint> = {
  riser: black, limbs: ['#1a1a1c', 0.42, 0, 0.7], cups: ['#3f4145', 0.5, 0.6], cams: ['#4d4f53', 0.42, 0.8], brass: ['#c08a3a', 0.24, 1], grip: ['#1b1b1b', 0.7, 0], rubber: ['#222222', 0.75, 0],
  steel: ['#b9babc', 0.2, 1], swivel: ['#b9babc', 0.2, 1], rods: ['#1f2022', 0.3, 0.2], strings: ['#e9e9e6', 0.75, 0], servings: ['#0f0f10', 0.7, 0],
  barrel: ['#5b5e65', 0.16, 1], bore: ['#000000', 1, 0], action: ['#5b5e65', 0.18, 1], bolt: ['#d6d6d4', 0.2, 1], shroud: ['#505359', 0.2, 1], handle: ['#5b5e65', 0.13, 1], guard: ['#505359', 0.18, 1], trigger: ['#5b5e65', 0.2, 1], studs: ['#4a4c51', 0.3, 0.9],
  // what clamps on: hard black metal, molded plastic, rubber, coated lenses and nylon
  hard: ['#4a4b4e', 0.5, 0.6], poly: ['#434447', 0.68, 0], armor: ['#3e3f42', 0.74, 0], button: ['#343538', 0.66, 0], lens: ['#241a3c', 0.03, 0.35], ruby: ['#5e140a', 0.04, 0.4], window: ['#7a4632', 0.03, 0.1], label: ['#e3c21a', 0.5, 0], bright: ['#f2f2ee', 0.08, 1], tab: ['#5a5b5e', 0.6, 0], cable: ['#242527', 0.5, 0], can: ['#4a4b4d', 0.62, 0.15], web: ['#2f3032', 0.9, 0], padding: ['#292a2c', 0.95, 0],
  // carbon fiber, in flakes and woven
  forged: ['#5b5d61', 0.34, 0.1, 0.6], flecked: ['#cdc4bf', 0.6, 0], weave: ['#4a4a4c', 0.32, 0.1, 0.8],
  tube: ['#4b4c4f', 0.5, 0.8], knobs: ['#434447', 0.5, 0.7], marks: ['#e8e8e4', 0.5, 0], gold: ['#d9a441', 0.25, 1], glass: ['#1b1236', 0.03, 0.2], rings: ['#494a4d', 0.44, 0.8], screws: ['#101113', 0.3, 0.8],
  face: ['#121213', 0.24, 0, 1], core: ['#d9bb8c', 0.35, 0], riserwood: ['#2a2422', 0.35, 0, 1], leather: ['#171514', 0.62, 0], fur: ['#8a7450', 0.95, 0], pale: ['#e6e0d2', 0.25, 0], tips: ['#101010', 0.2, 0], pad: ['#222222', 0.8, 0], stainless: ['#c6c6c4', 0.25, 1], polished: ['#cfcfcd', 0.13, 1], rail: ['#48494b', 0.48, 0.7], fiber: ['#a8ff1e', 0.2, 0], bead: ['#f4f4ee', 0.25, 0], receiver: ['#515257', 0.36, 0.85], sights: ['#434447', 0.44, 0.8], band: ['#1c1d1f', 0.5, 0.3], magazine: ['#141415', 0.5, 0], coated: ['#a8957f', 0.5, 0.2], orange: ['#ff5a14', 0.4, 0], cord: ['#1d1a17', 0.7, 0], flax: ['#c4ae84', 0.75, 0],
};

// parts that keep their own colors on every gun, by the file they're in
export const OWN: Record<string, Record<string, Paint>> = {
  x300: { hard: ['#4b4c4f', 0.44, 0.65], poly: ['#3f4042', 0.66, 0], screws: ['#77787b', 0.3, 0.9], steel: ['#6d6e71', 0.32, 0.9], polished: ['#d9dadc', 0.08, 1] },
  acog: { hard: ['#4c4d50', 0.56, 0.5], screws: ['#3c3d3f', 0.4, 0.7], orange: ['#e0262f', 0.3, 0], window: ['#e9e4e4', 0.05, 0], lens: ['#17322a', 0.03, 0.35] },
  hs510c: { hard: ['#4e4f52', 0.5, 0.6], screws: ['#5b5c5f', 0.36, 0.8], button: ['#48494b', 0.66, 0], steel: ['#8b8c8f', 0.3, 0.9], glass: ['#39405c', 0.05, 0.2], window: ['#b8762a', 0.03, 0.1] },
  'ps90-mag': { window: ['#d9cbb2', 0.08, 0], brass: ['#c79a52', 0.26, 1], poly: ['#3a3632', 0.5, 0] },
  'rail-mk16-13': { riser: ['#a98a6e', 0.48, 0.4], studs: ['#4a4b4e', 0.34, 0.85] },
  dot507k: { hard: ['#4a4b4e', 0.5, 0.6], button: ['#3b3c3f', 0.6, 0.1], window: ['#a8652f', 0.03, 0.1], screws: ['#5b5c5f', 0.34, 0.85] },
  plate507k: { hard: ['#4a4b4e', 0.5, 0.6] },
  tlr7x: { hard: ['#4b4c4f', 0.48, 0.6], poly: ['#434447', 0.64, 0], steel: ['#5f6064', 0.34, 0.9], screws: ['#5a5b5f', 0.32, 0.9], polished: ['#d9dadc', 0.08, 1] },
  dot507: { hard: ['#4a4b4e', 0.5, 0.6], button: ['#343538', 0.66, 0], glass: ['#1b1236', 0.03, 0.2], window: ['#7a4632', 0.03, 0.1], screws: ['#101113', 0.3, 0.8] },
  t2: { hard: ['#48494c', 0.56, 0.5], button: ['#3d3e40', 0.6, 0.2], screws: ['#6a6b6e', 0.34, 0.85], ruby: ['#8a4a14', 0.04, 0.4] },
  mvg: { poly: ['#4a4b4d', 0.68, 0], screws: ['#55565a', 0.34, 0.85] },
  ctr: { poly: ['#47484a', 0.66, 0], rubber: ['#3b3c3d', 0.8, 0], studs: ['#5c5d60', 0.34, 0.85], screws: ['#55565a', 0.34, 0.85] },
  d60: { poly: ['#4b4c4e', 0.68, 0], window: ['#d8dad8', 0.08, 0], brass: ['#c9a04e', 0.26, 1], gold: ['#b87446', 0.28, 1] },
};

const bow = (id: string, inches: number, brace: string, draw: string, weights: string, speed: number, pounds: string): Size => ({
  id, name: `${inches}`, specs: [['Axle to axle', `${inches} in`], ['Brace height', `${brace} in`], ['Draw length', `${draw} in`], ['Draw weight', `${weights} lb`], ['Speed', `${speed} fps`], ['Weight', `${pounds} lb`]],
});
const KNIGHTS = 'https://www.knightarmco.com/38634/shop/commercial-firearms/sr-15/sr-15-ks-4';
const EAGLE = 'https://vortexoptics.com/vortex-strike-eagle-1-8x24-ar-bdc3.html';
// a bipod for anything with m-lok slots underneath. at is the spot on the handguard
const bipod = (at: readonly [number, number, number]): Extra => ({
  id: 'bipod', name: 'Magpul Bipod', about: 'Two folding legs that get longer, clamped into the M-LOK slots', files: [{ file: 'bipod', at }], from: 'https://magpul.com/magpul-bipod-m-lok.html', specs: [['Bipod', 'Magpul, M-LOK, 11 oz, up to 10.3 in tall']],
});
// what goes on an ar style rifle. they all share one receiver, so every part fits every one of them
const AR_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', spot: [0.1, -0.02, 0], top: true, needs: true, look: 'stock', parts: [
    { id: 'sopmod', name: 'B5 Systems SOPMOD', about: 'Wide cheek piece with a storage tube on each side', files: [{ file: 'stock-sopmod' }], hook: { at: [0.0486, -0.0624, -0.009] }, from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Stock', 'B5 Systems SOPMOD']] },
    { id: 'moe', name: 'Magpul MOE Carbine Stock', about: 'Light open frame with a rubber pad and a shielded lever', files: [{ file: 'stock-moe' }], hook: { at: [0.044, -0.106, 0.004], slot: true }, from: 'https://magpul.com/moe-carbine-stock-mil-spec.html', specs: [['Stock', 'Magpul MOE Carbine, Mil-Spec, 8.4 oz']] },
    { id: 'slk', name: 'Magpul MOE SL-K', about: 'Short toe and a lever tucked into the side', files: [{ file: 'sr15-stock' }], hook: { at: [0.0205, -0.05, 0], slot: true }, from: 'https://magpul.com/moe-sl-k-stock-mil-spec.html', specs: [['Stock', 'Magpul MOE SL-K, Mil-Spec, 7.8 oz']] },
    { id: 'ctr', name: 'Magpul CTR', about: 'Open triangle frame with a lock that takes out the wobble', files: [{ file: 'ctr' }], hook: { at: [0.037, -0.1055, 0], slot: true }, from: 'https://magpul.com/firearm-accessories/ctr-carbine-stock-mil-spec.html', specs: [['Stock', 'Magpul CTR, Mil-Spec, 8.9 oz']] },
    { id: 'ddstock', name: 'Daniel Defense Buttstock', about: 'Open frame with rubber tread molded on', files: [{ file: 'stock-dd' }], hook: { at: [0.0516, -0.0394, -0.0094] }, from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Stock', 'Daniel Defense, rubber overmolding']] },
  ] },
  { id: 'grip', name: 'Grip', spot: [0.25, -0.1, 0], needs: true, look: 'action', parts: [
    { id: 'gsg', name: 'Geissele pistol grip', about: 'Rough panels, fine ribs front and back', files: [{ file: 'grip-geissele' }], from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Grip', 'Geissele']] },
    { id: 'k2', name: 'Magpul MOE-K2', about: 'Stands up straighter, 17 degrees', files: [{ file: 'grip-k2' }], from: 'https://magpul.com/moe-k2grip-ar15-m4.html', specs: [['Grip', 'Magpul MOE-K2, 17°, 2.9 oz']] },
    { id: 'a2', name: 'A2 grip', about: 'The classic one with a finger ledge, off the SR-15', files: [{ file: 'sr15-grip' }], from: KNIGHTS, specs: [['Grip', 'A2 style']] },
    { id: 'ddgrip', name: 'Daniel Defense Pistol Grip', about: 'Hard top, rubber tread below', files: [{ file: 'grip-dd' }], from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Grip', 'Daniel Defense, rubber overmolding']] },
  ] },
  { id: 'rail', name: 'Handguard', spot: [0.53, 0.002, 0.018], needs: true, look: 'front', parts: [
    { id: 'mk16', name: 'Geissele MK16', about: '15 in, flat faces, locks onto the receiver', files: [{ file: 'rail-mk16' }], hook: { at: [0.4924, 0.017, -0.016] }, from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Handguard', 'Geissele, 15 in, M-LOK slots']] },
    { id: 'mfr', name: 'Daniel Defense MFR XS 15.0', about: '15 in, slim with a slanted nose', files: [{ file: 'rail-mfr' }], hook: { at: [0.478, 0.0146, -0.0167] }, from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Handguard', 'Daniel Defense MFR XS 15.0, M-LOK slots']] },
  ] },
  { id: 'muzzle', name: 'Muzzle', spot: [0.835, 0, 0], needs: true, look: 'muzzle', parts: [
    { id: 'fluted', name: 'Geissele flash hider', about: 'Four slots that twist around it', files: [{ file: 'muzzle-geissele' }], from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Muzzle', 'Flash hider, 1/2 x 28']] },
    { id: 'ddfh', name: 'Daniel Defense flash suppressor', about: 'Six long slots, closed at the bottom', files: [{ file: 'muzzle-dd' }], from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Muzzle', 'Flash suppressor, 1/2 x 28']] },
    { id: 'flow', name: 'HUXWRX FLOW 556k', about: 'Flow through suppressor over a HUXWRX Muzzle Brake-QD 556', files: [{ file: 'flow556k' }], from: 'https://www.silencercentral.com/products/huxwrx-flow-556k', specs: [['Suppressor', 'HUXWRX FLOW 556k, 5.5 x 1.6 in, 12.9 oz'], ['Under it', 'HUXWRX Muzzle Brake-QD 556']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.39, -0.05, 0], look: 'action', parts: [
    { id: 'pmag', name: 'Magpul PMAG 30 GEN M2 MOE', about: '30 round polymer magazine, 5.56', files: [{ file: 'pmag30' }], from: 'https://magpul.com/pmag30ar-m4genm2moe.html', specs: [['Magazine', 'Magpul PMAG 30 GEN M2 MOE, 5 oz']] },
    { id: 'd60', name: 'Magpul PMAG D-60', about: '60 round drum with a window in the back', files: [{ file: 'd60' }], from: 'https://magpul.com/pmag-d-60-ar-m4-gen-m3.html', specs: [['Magazine', 'Magpul PMAG D-60, 60 rounds, 20.5 oz empty']] },
  ] },
  { id: 'sight', name: 'Optic', spot: [0.385, 0.04, 0], top: true, look: 'sight', parts: [
    { id: 'exps3', name: 'EOTech EXPS3', about: 'Holographic sight on a Unity FAST riser, black', files: [{ file: 'exps3' }], from: 'https://www.eotechinc.com/products/eotech-hws-exps3hd', specs: [['Sight', 'EOTech EXPS3, 1x, on a Unity FAST riser'], ['Sight height', '2.26 in over the rail']] },
    { id: 'mro', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on the full co-witness mount', files: [{ file: 'mro' }], from: 'https://www.trijicon.com/products/details/mro-c-2200050', specs: [['Sight', 'Trijicon MRO HD, 1x25, 2 MOA dot in a 68 MOA circle, 4.6 oz'], ['Sight height', '1.538 in over the rail']] },
    { id: 'eagle', name: 'Vortex Strike Eagle 1-8x24', about: 'Scope that zooms from 1x to 8x, in a Warne 8551M mount', files: [{ file: 'eagle' }], not: ['g45', 'g33'], from: EAGLE, specs: [['Scope', 'Vortex Strike Eagle 1-8x24 AR-BDC3, 10 in, 17.4 oz'], ['Scope mount', 'Warne 8551M HyperLite, 30 mm, 4.2 oz']] },
    { id: 't2', name: 'Aimpoint Micro T-2', about: 'Tiny red dot on a tall Scalarworks 1.93 mount', files: [{ file: 't2' }], not: ['g45', 'g33'], from: 'https://scalarworks.com/shop/quick-detach-mounts/leap-01/', specs: [['Sight', 'Aimpoint Micro T-2, 1x, 2 MOA dot, 3.3 oz'], ['Sight height', '1.93 in over the rail']] },
    { id: 'hs510c', name: 'Holosun HS510C', about: 'Wide open red dot with a solar cell, on a quick release mount', files: [{ file: 'hs510c' }], from: 'https://www.holosun.com/products/hs510c', specs: [['Sight', 'Holosun HS510C, 1x, 4.94 oz'], ['Sight height', '1.41 in over the rail']] },
    { id: 'acog', name: 'Trijicon ACOG 4x32', about: 'The 4x with a glowing red fiber along the top', files: [{ file: 'acog' }], not: ['g45', 'g33'], from: 'https://www.trijicon.com/products/details/ta31', specs: [['Scope', 'Trijicon ACOG TA31 4x32, 5.93 in, 10.9 oz']] },
  ] },
  { id: 'magnifier', name: 'Magnifier', spot: [0.285, 0.035, 0], top: true, look: 'sight', parts: [
    { id: 'g45', name: 'EOTech G45 5x', about: '5x, on the mount that lines up with your sight', files: [{ file: 'g45' }], not: ['eagle', 'mbus'], from: 'https://www.eotechinc.com/eotech-magnifier-g45', specs: [['Magnifier', 'EOTech G45, 5x, on a Unity FAST OMNI mount']],
      with: { ids: ['mro', 'hs510c'], files: [{ file: 'g45-sts' }], specs: [['Magnifier', 'EOTech G45, 5x, on EOTech\'s STS mount, 12.8 oz']] } },
    { id: 'g33', name: 'EOTech G33 3x', about: '3x and lighter, on the mount that lines up with your sight', files: [{ file: 'g33' }], not: ['eagle', 'mbus'], from: 'https://www.eotechinc.com/eotech-magnifier-g33', specs: [['Magnifier', 'EOTech G33, 3x, on a Unity FAST OMNI mount']],
      with: { ids: ['mro', 'hs510c'], files: [{ file: 'g33-sts' }], specs: [['Magnifier', 'EOTech G33, 3x, on EOTech\'s STS mount, 10.6 oz']] } },
  ] },
  { id: 'backup', name: 'Backup sights', spot: [0.32, 0.03, 0], top: true, look: 'sight', parts: [
    { id: 'mbus', name: 'Magpul MBUS Pro', about: 'Steel front and rear sights. They fold down under a sight or scope', files: [{ file: 'mbus' }], not: ['g45', 'g33', 'ngal'], from: 'https://magpul.com/mbus-pro-sight-rear.html', specs: [['Backup sights', 'Magpul MBUS Pro, rear 1.8 oz, front 1.5 oz']],
      with: { ids: ['exps3', 'mro', 'eagle', 't2', 'hs510c', 'acog'], files: [{ file: 'mbus-down' }], specs: [['Backup sights', 'Magpul MBUS Pro, folded, rear 1.8 oz, front 1.5 oz']] } },
  ] },
  { id: 'laser', name: 'Laser', spot: [0.76, 0.03, 0], top: true, look: 'front', parts: [
    { id: 'ngal', name: 'L3Harris NGAL', about: 'Aiming laser at the end of the rail, black', files: [{ file: 'ngal' }], not: ['mbus'], from: 'https://www.l3harris.com/sites/default/files/2021-01/cs-ivs-next-generation-aiming-laser-ngal-sell-sheet.pdf', specs: [['Laser', 'L3Harris NGAL, 3.6 in long']] },
  ] },
  { id: 'light', name: 'Light', spot: [0.71, 0.02, 0.025], top: true, look: 'front', parts: [
    { id: 'scout', name: 'SureFire M640DF', about: 'Scout Light Pro, 45 degrees off the top on the right', files: [{ file: 'scout' }], from: 'https://www.adorama.com/sfm640dfbkp.html', specs: [['Light', 'SureFire M640DF Scout Light Pro, right side at 45°']] },
  ] },
  { id: 'switch', name: 'Switch', spot: [0.665, 0.03, 0], top: true, look: 'front', parts: [
    { id: 'axon', name: 'Unity AXON SYNC', about: 'One switch for the light and the laser', files: [{ file: 'axon' }], from: 'https://www.brownells.com/gear/tactical-gear/flashlights-accessories/unity-tactical-axon-switch-sync-wsurefirengal-laser-leads', specs: [['Switch', 'Unity Tactical AXON SYNC, light and laser']] },
  ] },
  { id: 'foregrip', name: 'Foregrip', spot: [0.64, -0.025, 0], look: 'front', parts: [
    { id: 'claw', name: 'DFCO Tiger Claw', about: 'Angled M-LOK grip from Die Free Co, black', files: [{ file: 'tigerclaw' }], from: 'https://www.primaryarms.com/TC-MLOK-BLK', specs: [['Grip', 'Die Free Co Tiger Claw, M-LOK']] },
    { id: 'mvg', name: 'Magpul MVG', about: 'Straight vertical grip for the M-LOK slots', files: [{ file: 'mvg' }], from: 'https://magpul.com/firearm-accessories/m-lok-mvg-moe-vertical-grip.html', specs: [['Grip', 'Magpul MVG, 3.0 in, 1.4 oz']] },
  ] },
  { id: 'bipod', name: 'Bipod', spot: [0.735, -0.025, 0], look: 'whole', parts: [bipod([0.735, -0.02, 0])] },
  { id: 'sling', name: 'Sling', spot: [0.05, -0.06, 0], look: 'whole', parts: [
    { id: 'vickers', name: 'BFG Vickers sling', about: 'Blue Force Gear padded two point sling, black', files: [{ file: 'vickers' }], hangs: true, from: 'https://www.blueforcegear.com/vickers-sling', specs: [['Sling', 'Blue Force Gear Vickers, padded, 57 to 67 in']] },
  ] },
];

// the same spots on a rifle whose rail sits somewhere else. by is how far everything moves
const moved = (slot: Slot, [x, y, z]: readonly [number, number, number]): Slot => {
  const add = (p: Placed): Placed => ({ ...p, at: [(p.at?.[0] ?? 0) + x, (p.at?.[1] ?? 0) + y, (p.at?.[2] ?? 0) + z] });
  return { ...slot, spot: [slot.spot[0] + x, slot.spot[1] + y, slot.spot[2] + z], parts: slot.parts.map((e) => ({ ...e, files: e.files.map(add), ...(e.with && { with: { ...e.with, files: e.with.files.map(add) } }) })) };
};
// a gun that skips some ar parts shouldn't still list them as things that get in the way
const tidy = (slots: readonly Slot[]): readonly Slot[] => {
  const here = new Set(slots.flatMap((k) => k.parts.map((p) => p.id)));
  return slots.map((k) => ({ ...k, parts: k.parts.map((p) => p.not ? { ...p, not: p.not.filter((id) => here.has(id)) } : p) }));
};
const arSlot = (id: string) => AR_SLOTS.find((s) => s.id === id)!;
// the sr-15 keeps its own handguard, and brings its own muzzle and flip up sights
const SR15_SLOTS: readonly Slot[] = [
  ...['stock', 'grip', 'magazine', 'sight', 'magnifier', 'laser', 'switch', 'light', 'foregrip', 'sling'].map(arSlot),
  { ...arSlot('muzzle'), parts: [
    { id: 'kacfh', name: "Knight's flash hider", about: 'Three prongs, with a collar for a suppressor behind them', files: [{ file: 'sr15-muzzle' }], from: KNIGHTS, specs: [['Muzzle', 'Three prong flash hider']] },
    arSlot('muzzle').parts.find((p) => p.id === 'flow')!,
  ] },
  { ...arSlot('backup'), parts: [
    { id: 'micro', name: "Knight's flip up sights", about: 'Small folding sights, front and rear', files: [{ file: 'sr15-sight-rear' }, { file: 'sr15-sight-front' }], not: ['eagle', 'acog', 'g45', 'g33', 'ngal'], from: KNIGHTS, specs: [['Backup sights', "Knight's Armament, folding"]] },
    ...arSlot('backup').parts,
  ] },
  { ...arSlot('bipod'), spot: [0.695, -0.025, 0], parts: [bipod([0.695, -0.0208, 0])] },
];
// the urg-i's rail is one slot shorter, so what goes on the front moves back 40 mm. its hider is pinned on, so nothing else goes there
const URGI = 'https://botach.com/geissele-08-159-urg-i-complete-upper-near-clone-14-5-5-56mm/';
const URGI_SLOTS: readonly Slot[] = tidy([
  ...['stock', 'grip', 'magazine', 'sight', 'magnifier', 'foregrip', 'sling'].map(arSlot),
  ...['laser', 'switch', 'light'].map((id) => moved(arSlot(id), [-0.04, 0, 0])),
  { ...arSlot('bipod'), spot: [0.695, -0.025, 0], parts: [bipod([0.695, -0.02, 0])] },
  { ...arSlot('muzzle'), spot: [0.8, 0, 0], parts: [
    { id: 'sf4p', name: 'SureFire SF4P', about: 'Four long prongs, pinned and welded on', files: [{ file: 'muzzle-sf4p' }], from: URGI, specs: [['Muzzle', 'SureFire SF4P 4 prong flash hider, pinned and welded']] },
  ] },
]);
// the spear's rail runs 18 mm higher and ends a bit sooner
const SPEAR = 'https://www.primaryarms.com/sig-sauer-mcx-spear-68x51mm-16-coyote-rifle-1x-20rd-mag';
const SPEAR_SLOTS: readonly Slot[] = [
  ...['sight', 'magnifier'].map((id) => moved(arSlot(id), [0, 0.0183, 0])), moved(arSlot('backup'), [-0.02, 0.0183, 0]),
  moved(arSlot('laser'), [-0.025, 0.0183, 0]), moved(arSlot('switch'), [-0.025, 0.0183, 0]), moved(arSlot('light'), [-0.03, 0.0183, 0]), moved(arSlot('foregrip'), [0, -0.0018, 0]),
  { ...arSlot('bipod'), spot: [0.735, -0.025, 0], parts: [bipod([0.735, -0.0216, 0])] },
  { id: 'magazine', name: 'Magazine', spot: [0.4, -0.05, 0], look: 'action', parts: [
    { id: 'mag20', name: 'SIG 20 round', about: 'The straight steel one it comes with, 6.8x51', files: [{ file: 'spear-mag' }], from: SPEAR, specs: [['Magazine', '20 rounds']] },
  ] },
];

// the big frame daniel defense. its rail sits 2.3 mm higher, and the slots underneath aren't m-lok so nothing hangs there
const DD5 = 'https://www.sportsmans.com/shooting-gear-gun-supplies/modern-sporting-rifles/daniel-defense-dd5-v4-65-creedmoor-18in-black-anodized-semi-automatic-modern-sporting-rifle-201-rounds/p/1625062';
const DD5_SLOTS: readonly Slot[] = tidy([
  ...['sight', 'magnifier', 'backup', 'laser', 'switch', 'light'].map((id) => moved(arSlot(id), [0, 0.0023, 0])),
  { id: 'muzzle', name: 'Muzzle', spot: [0.92, 0, 0], look: 'muzzle', parts: [
    { id: 'dd5fh', name: 'Daniel Defense muzzle device', about: 'Long slots around a steel tube', files: [{ file: 'dd5v4-muzzle' }], from: DD5, specs: [['Muzzle', 'Slotted muzzle device']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.386, -0.1, 0], look: 'action', parts: [
    { id: 'pmag20', name: 'Magpul PMAG 20', about: 'The 20 round one it comes with, SR-25 pattern', files: [{ file: 'dd5v4-mag' }], from: DD5, specs: [['Magazine', '20 rounds, SR-25 pattern']] },
  ] },
]);

// what goes on the pistol
const pistolLight = (x: number, y: number): Slot => ({ id: 'light', name: 'Light', spot: [x, y, 0], look: 'muzzle', parts: [
  { id: 'x300', name: 'SureFire X300U-B', about: '1,000 lumens, clamped under the barrel with a thumb screw', files: [{ file: 'x300', at: [x, y, 0] }], from: 'https://www.primaryarms.com/surefire-x300-ultra-weapon-light-1000-lumens-x300u-b', specs: [['Light', 'SureFire X300U-B, 1,000 lumens, 4 oz']] },
] });
const GLOCK_SLOTS: readonly Slot[] = [
  pistolLight(0.171, -0.0265),
  { id: 'dot', name: 'Optic', spot: [0.045, 0.014, 0], top: true, look: 'sights', parts: [
    { id: 'h507c', name: 'Holosun 507C X2', about: 'Open red dot with a solar cell, on a C&H plate made for the Gen6', files: [{ file: 'dot507' }], from: 'https://www.holosun.com/products/hs507c-x2', specs: [['Red dot', 'Holosun HS507C-X2, 1.78 x 1.15 x 1.15 in, 1.5 oz'], ['Plate', 'C&H Precision G6-RSH']] },
  ] },
];
// pistols that ship with a plate over the slide cut. the rear sight sits on that plate, so a dot swaps out both. dot is how far the 507c moves from where it sits on the glock
const pistolSlots = (gun: string, x: number, dot: readonly [number, number], mag: readonly [number, number], rounds: string, light: readonly [number, number], from: string): readonly Slot[] => [
  pistolLight(light[0], light[1]),
  { id: 'optic', name: 'Optic', spot: [x, 0.012, 0], top: true, needs: true, look: 'sights', parts: [
    { id: 'irons', name: 'Iron sights', about: 'How it ships: a cover plate with the rear sight on it', files: [{ file: `${gun}-plate` }], from, specs: [] },
    { id: 'h507c', name: 'Holosun 507C X2', about: 'Open red dot with a solar cell, set down into the slide', files: [{ file: `${gun}-deck` }, { file: 'dot507', at: [dot[0], dot[1], 0] }], from: 'https://www.holosun.com/products/hs507c-x2', specs: [['Red dot', 'Holosun HS507C-X2, 1.78 x 1.15 x 1.15 in, 1.5 oz']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [mag[0], mag[1], 0], look: 'grip', parts: [
    { id: 'mag', name: `${rounds} round magazine`, about: 'The one it ships with', files: [{ file: `${gun}-mag` }], from, specs: [['Magazine', `${rounds} rounds`]] },
  ] },
];
const STACCATO_P = 'https://staccato2011.com/products/staccato-p', STACCATO_CS = 'https://staccato2011.com/products/staccato-cs';
const OPERATOR = 'https://www.springfield-armory.com/1911-series-handguns/1911-operator-handguns/1911-operator-aos-45-acp-handgun-all-black/';
// pistols whose rear sight sits behind the plate and stays on next to a dot. dot is how far the 507c moves from where it sits on the g19
const coverSlots = (gun: string, x: number, dot: readonly [number, number] | null, mag: readonly [number, number], rounds: string, from: string, light?: readonly [number, number]): readonly Slot[] => [
  ...(light ? [pistolLight(light[0], light[1])] : []),
  ...(dot ? [{ id: 'optic', name: 'Optic', spot: [x, 0.012, 0] as const, top: true as const, needs: true as const, look: 'sights', parts: [
    { id: 'cover', name: 'Cover plate', about: 'How it ships, with nothing on top of the slide', files: [{ file: `${gun}-plate` }], from, specs: [] },
    { id: 'h507c', name: 'Holosun 507C X2', about: 'Open red dot with a solar cell, set down into the slide', files: [{ file: 'dot507', at: [dot[0], dot[1], 0] as const }], from: 'https://www.holosun.com/products/hs507c-x2', specs: [['Red dot', 'Holosun HS507C-X2, 1.78 x 1.15 x 1.15 in, 1.5 oz'] as const] },
  ] }] : []),
  { id: 'magazine', name: 'Magazine', spot: [mag[0], mag[1], 0], look: 'grip', parts: [
    { id: 'mag', name: `${rounds} round magazine`, about: 'The one it ships with', files: [{ file: `${gun}-mag` }], from, specs: [['Magazine', `${rounds} rounds`]] },
  ] },
];
// the short dot and light for small guns. the plate only goes under it on slides cut for another pattern
const HELLCAT = 'https://www.springfield-armory.com/hellcat-series-handguns/hellcat-pro-handguns/hellcat-pro-osp-9mm-handgun-15-round/', PRODIGY = 'https://www.springfield-armory.com/1911-ds-series-handguns/1911-ds-prodigy-handguns/1911-ds-prodigy-4-25-aos-9mm-handgun/';
const ECHELON = 'https://www.springfield-armory.com/echelon-series-handguns/echelon-handguns/echelon-4-0-f-c-9mm-handgun/', SHADOW = 'https://www.czfirearms.com/en-us/products/pistols/cz-shadow-2-series/cz-shadow-2';
const EMISSARY = 'https://www.springfield-armory.com/1911-series-handguns/1911-emissary-handguns/1911-emissary-4-25-aos-9mm-handgun/';
const MACRO = 'https://www.sportsmans.com/shooting-gear-gun-supplies/handguns/sig-sauer-p365-x-macro-9mm-luger-31in-nitron-pistol-171-rounds/p/1763257', P320 = 'https://www.sportsmans.com/shooting-gear-gun-supplies/handguns/sig-sauer-p320-9mm-luger-47in-nitron-pistol-171-rounds/p/1904549';
const KIMBER = 'https://www.sportsmans.com/shooting-gear-gun-supplies/handguns/kimber-2k11-comp-stainless-9mm-luger-5in-stainlessmatte-black-pistol-201-rounds/p/1982811';
const PDP = 'https://waltherarms.com/defense/pdp/pdp-standard-full-size-4-5-in';
const MP9 = 'https://smith-wesson.com/product/m-p-9-m2-0-metal-4-25-inch-tungsten-gray';
// some slides need a plate under the 507c, so the dot sits on top of it instead of down in the cut
const onPlate = (slots: readonly Slot[], gun: string, name: string): readonly Slot[] => slots.map((k) => k.id === 'optic' ? { ...k, parts: k.parts.map((p) => p.id === 'h507c' ? { ...p, about: 'Open red dot with a solar cell, on an adapter plate', files: [...p.files, { file: `${gun}-plate` }], specs: [...p.specs, ['Plate', name] as const] } : p) } : k);
const tlr7x = (x: number, y: number): Extra => ({ id: 'tlr7x', name: 'Streamlight TLR-7 X sub', about: '725 lumens in a light made short for small guns, with a paddle on each side', files: [{ file: 'tlr7x', at: [x, y, 0] }], from: 'https://www.streamlight.com/products/detail/tlr-7-sub', specs: [['Light', 'Streamlight TLR-7 X sub, 725 lumens, 2.51 in']] });
const smallSlots = (gun: string, dot: readonly [number, number], light: readonly [number, number], mag: readonly [number, number], rounds: string, from: string, plate = false): readonly Slot[] => [
  { id: 'light', name: 'Light', spot: [light[0], light[1], 0], look: 'muzzle', parts: [tlr7x(light[0], light[1])] },
  { id: 'optic', name: 'Optic', spot: [dot[0] + 0.021, 0.012, 0], top: true, needs: true, look: 'sights', parts: [
    { id: 'cover', name: 'Cover plate', about: 'How it ships, with nothing on top of the slide', files: [{ file: `${gun}-plate` }], from, specs: [] },
    { id: 'h507k', name: 'Holosun 507K X2', about: plate ? 'The slim red dot for carry guns, on a thin adapter plate' : 'The slim red dot for carry guns, set down into the slide', files: [{ file: 'dot507k', at: [dot[0], dot[1] + (plate ? 0.0012 : 0), 0] }, ...(plate ? [{ file: 'plate507k', at: [dot[0], dot[1], 0] as const }] : [])], from: 'https://www.holosun.com/products/hs507k-x2', specs: [['Red dot', 'Holosun HS507K-X2, 1.6 x 0.98 x 0.95 in, 1 oz'], ...(plate ? [['Plate', 'Night Fision 507K/407K plate'] as const] : [])] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [mag[0], mag[1], 0], look: 'grip', parts: [
    { id: 'mag', name: `${rounds} round magazine`, about: 'The one it ships with', files: [{ file: `${gun}-mag` }], from, specs: [['Magazine', `${rounds} rounds`]] },
  ] },
];
const SFX = 'https://www.canik.com/products/mete-sfx', MC9 = 'https://www.canik.com/products/mete-mc9', G17 = 'https://us.glock.com/en/products/commercial-firearms/pistols/g17-gen6';
const M4 = 'https://www.sportsmans.com/shooting-gear-gun-supplies/shotguns/benelli-m4-tactical-black-cerakote-12-gauge-3in-semi-automatic-shotgun-185in/p/1643423', M590 = 'https://www.sportsmans.com/shooting-gear-gun-supplies/shotguns/mossberg-590a1-tactical-pump-shotgun/p/p49046';
const B1301 = 'https://www.sportsmans.com/shooting-gear-gun-supplies/shotguns/beretta-1301-tactical-mod-2-black-12-gauge-3in-semi-automatic-shotgun-185in/p/1864047';
const B1301_SLOTS: readonly Slot[] = [
  { id: 'optic', name: 'Optic', spot: [0.457, 0.03, 0], top: true, look: 'action', parts: [
    { id: 'mrolow', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on Trijicon\'s low mount', files: [{ file: 'mro-low', at: [0.081, 0.0242 - 0.0307, 0] }], from: 'https://www.trijicon.com/products/details/ac32067', specs: [['Sight', 'Trijicon MRO HD, 1x25, 4.6 oz']] },
    { id: 'hs510c', name: 'Holosun HS510C', about: 'Wide open red dot with a solar cell, on a quick release mount', files: [{ file: 'hs510c', at: [0.09, 0.0242 - 0.0307, 0] }], from: 'https://www.holosun.com/products/hs510c', specs: [['Sight', 'Holosun HS510C, 1x, 4.94 oz']] },
  ] },
  { id: 'irons', name: 'Iron sights', spot: [0.388, 0.03, 0], top: true, look: 'action', parts: [
    { id: 'ghost', name: 'Ghost ring sights', about: 'A big ring at the back and a post between two wings in front', files: [{ file: 'b1301-rear' }, { file: 'b1301-front' }], from: B1301, specs: [['Sights', 'Ghost ring rear, winged front post']] },
  ] },
  { id: 'clamp', name: 'Barrel clamp', spot: [0.89, -0.02, 0.018], look: 'muzzle', parts: [
    { id: 'tubeclamp', name: 'Beretta barrel clamp', about: 'Ties the barrel to the tube, with a sling socket on each side', files: [{ file: 'b1301-clamp' }], from: B1301, specs: [['Clamp', 'Barrel clamp with sling sockets']] },
  ] },
];
const M590_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', spot: [0.2, -0.05, 0], top: true, needs: true, look: 'stock', parts: [
    { id: 'six', name: '6 position stock', about: 'Slides on a tube to fit you, with a pistol grip', files: [{ file: 'mossberg590-stock' }], from: M590, specs: [['Stock', '6 position, adjustable']] },
    { id: 'fixed', name: 'Fixed stock', about: 'One solid piece of black polymer', files: [{ file: 'mossberg590-stock-fixed' }], from: M590, specs: [['Stock', 'Fixed, black synthetic']] },
  ] },
  { id: 'shield', name: 'Heat shield', spot: [0.7, 0.012, 0], top: true, look: 'fore', parts: [
    { id: 'vented', name: 'Vented heat shield', about: 'A sleeve full of holes, so you can hold it by the barrel', files: [{ file: 'mossberg590-shield' }], from: M590, specs: [['Heat shield', 'Vented steel']] },
  ] },
];
// a red dot and a scope for rifles with a rail. dial is where the scope's top dial sits, dot moves the red dot along, top is how high the rail is
const onRail = (dial: number, dot: number, top: number, rail: readonly Placed[] = [], under: readonly Spec[] = []): Slot => ({
  id: 'sight', name: 'Optic', spot: [0.376 + dot, top + 0.012, 0], top: true, look: 'action', parts: [
    { id: 'mrolow', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on Trijicon\'s low mount', files: [...rail, { file: 'mro-low', at: [dot, top - 0.0307, 0] }], from: 'https://www.trijicon.com/products/details/ac32067', specs: [['Sight', 'Trijicon MRO HD, 1x25, 4.6 oz'], ['Sight height', '0.985 in over the rail'], ...under] },
    { id: 'eaglerings', name: 'Vortex Strike Eagle 1-8x24', about: 'Scope that zooms from 1x to 8x, in two 30 mm rings', files: [...rail, { file: 'eagle-scope', at: [dial - 0.375, top + 0.029, 0] }, { file: 'rings-low', at: [dial, top, 0] }], from: EAGLE, specs: [['Scope', 'Vortex Strike Eagle 1-8x24, 10 in, 17.4 oz'], ['Tube', '30 mm'], ...under] },
  ],
});
const RUGER22 = 'https://ruger.com/products/1022/specSheets/1103.html';
const RIMFIRE_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', spot: [0.13, -0.07, 0], needs: true, look: 'whole', parts: [
    { id: 'carbine', name: 'Ruger hardwood', about: 'What it comes with, held at the front by a barrel band', files: [{ file: 'ruger1022-stock' }, { file: 'ruger1022-band' }], from: RUGER22, specs: [['Stock', 'Hardwood'], ['Length of pull', '13 1/2 in']] },
    { id: 'x22', name: 'Magpul Hunter X-22', about: 'Black polymer, with spacers to make it longer or shorter', files: [{ file: 'x22' }], from: 'https://magpul.com/hunterx-22stock-ruger10-22.html', specs: [['Stock', 'Magpul Hunter X-22, 2.45 lb'], ['Length of pull', '12.5 to 14.5 in']] },
  ] },
  onRail(0.425, 0.045, 0.0195, [{ file: 'rail1022' }], [['Scope base', 'The one Ruger includes']]),
];

// what goes on the bows
const APEX_SLOTS: readonly Slot[] = [
  { id: 'sight', name: 'Sight', spot: [-0.13, 0.1, 0], top: true, look: 'sight', parts: [
    { id: 'fivepin', name: 'Mathews Bridge-Lock 5-Pin', about: 'Five pins you can move one at a time, on a bar that slides through the riser', files: [{ file: 'apex-sight' }], from: 'https://mathewsinc.com/products/bridge-lock%e2%84%a2fixed-5-pin-sight', specs: [['Sight', 'Mathews Bridge-Lock Fixed 5-Pin']] },
  ] },
  { id: 'rest', name: 'Arrow rest', spot: [-0.045, 0.0, 0], look: 'grip', parts: [
    { id: 'mx2', name: 'Mathews UltraRest Integrate MX2', about: 'A drop away rest made with QAD. A cord pulls it out of the way', files: [{ file: 'apex-rest' }], from: 'https://mathewsinc.com/products/ultrarest-integrate-mx2%e2%84%a2', specs: [['Rest', 'UltraRest Integrate MX2']] },
  ] },
  { id: 'stabilizer', name: 'Stabilizer', spot: [-0.15, -0.163, 0], top: true, look: 'whole', parts: [
    { id: 'blbar', name: 'Mathews Bridge-Lock Stabilizer', about: '10 in, slides into the riser, with a damper in its nose', files: [{ file: 'apex-bar' }], from: 'https://mathewsinc.com/products/bridge-lock-stabilizer', specs: [['Stabilizer', 'Mathews Bridge-Lock, 10 in']] },
  ] },
  { id: 'quiver', name: 'Quiver', spot: [-0.08, 0.2, -0.03], look: 'whole', parts: [
    { id: 'lowpro', name: 'Mathews LowPro Slim', about: 'Sits close to the riser on carbon rods and comes off by hand', files: [{ file: 'apex-quiver' }], from: 'https://mathewsinc.com/products/lowpro%e2%84%a2-slim-detachable-quiver', specs: [['Quiver', 'Mathews LowPro Slim Detachable, 5 arrows']] },
  ] },
];
const TITLE_SLOTS: readonly Slot[] = [
  { id: 'stabilizer', name: 'Stabilizer', spot: [-0.16, -0.164, 0], top: true, look: 'whole', parts: [
    { id: 'target', name: 'Mathews Bridge-Lock Carbon Target Bar', about: '30 in of machined carbon with brass weights, slides into the riser', files: [{ file: 'title-bar' }], from: 'https://mathewsinc.com/products/bridge-lock%e2%84%a2-carbon-target-bar', specs: [['Stabilizer', 'Mathews Bridge-Lock Carbon Target Bar, 30 in']] },
  ] },
];
const ATF_SLOTS: readonly Slot[] = [
  { id: 'sight', name: 'Sight', spot: [-0.23, 0.05, 0], top: true, look: 'sight', parts: [
    { id: 'ultima', name: 'Shibuya Ultima RC Pro G2 520', about: 'A target sight on a carbon bar, moved by dials that click', files: [{ file: 'atfex-sight' }], from: 'https://lancasterarchery.com/products/shibuya-ultima-rc-pro-g2-520-recurve-target-sight', specs: [['Sight', 'Shibuya Ultima RC Pro G2 520']] },
  ] },
  { id: 'stabilizer', name: 'Stabilizer', spot: [-0.26, -0.108, 0], top: true, look: 'whole', parts: [
    { id: 'acslx', name: 'WIAWIS ACS-LX', about: '30 in long rod in tapered carbon, with weights on the end', files: [{ file: 'atfex-rod' }], from: 'https://lancasterarchery.com/products/win-win-wiawis-acs-lx-graphene-carbon-long-rod-stabilizer', specs: [['Stabilizer', 'WIAWIS ACS-LX, 30 in, 171 g']] },
  ] },
];
// bear's quiver clips onto the limbs of any recurve or longbow. x is where the limbs are, 280 mm from the middle
const kodiak = (x: number, end = ''): readonly Slot[] => [{ id: 'quiver', name: 'Quiver', spot: [x, 0.27, -0.03], look: 'whole', parts: [
  { id: 'kodiak', name: 'Bear Kodiak', about: 'A nylon hood and a row of grippers for five arrows, clipped onto the limbs', files: [{ file: `kodiak-hood${end}`, at: [x, 0.28, 0] }, { file: `kodiak-grip${end}`, at: [x, -0.28, 0] }], from: 'https://www.beararchery.com/products/bear-archery-kodiak-quick-disconnect-quiver', specs: [['Quiver', 'Bear Kodiak Quick Disconnect, 5 arrows']] },
] }];

// wooden bows come in one length, in every draw weight five pounds apart
const wooden = (inches: number, string: number, price: string): Size => ({
  id: `${inches}`, name: `${inches}`, specs: [['Length', `${inches} in`], ['Brace height', '8 in'], ['Draw weight', '30 to 60 lb, every 5'], ['String', `${string} in`], ['Price', price]],
});
const asMade: readonly Finish[] = [{ id: 'made', name: 'As made', swatch: '#8a5a2a', paint: {} }];
const rifle = (id: string, name: string, barrel: string, long: string, weight: string, holds: string): Size => ({
  id, name, specs: [['Barrel', barrel], ['Overall', long], ['Weight', weight], ['Magazine', holds]],
});

// a sprayed chassis with everything bolted to it in black
const chassis = (color: string): Record<string, Paint> => ({
  coated: [color, 0.5, 0.05], receiver: ['#55565a', 0.4, 0.65], barrel: ['#626367', 0.44, 0.65], steel: ['#77787b', 0.28, 0.95], polished: ['#3c3d40', 0.1, 0.9], knobs: ['#515256', 0.42, 0.6], studs: ['#7a7b7f', 0.32, 0.85],
  trigger: ['#66676b', 0.34, 0.8], grip: ['#4b4c4e', 0.74, 0], pad: ['#505154', 0.6, 0], rubber: ['#48494b', 0.8, 0], magazine: ['#47484c', 0.5, 0.3],
});
// a match scope with its own rings, for anything with a rail. at is how far along and how high it sits
const ep5 = (at: readonly [number, number, number]): Extra => ({
  id: 'ep5', name: 'Arken EP5 5-25x56 Gen 2', about: 'A big match scope with a zero stop, in two 34 mm rings', from: 'https://coretacsolutions.com/arken-optics-ep-5-gen-ii-5-25x56-ffp-illuminated-mrad-zero-stop-34mm-tube-riflescope/', files: [{ file: 'ep5', at }],
  specs: [['Scope', 'Arken EP5 5-25x56 Gen 2'], ['Scope length', '15.6 in'], ['Tube', '34 mm']],
});
// the big one from austria. its middle sits a little higher than the arken's
const zco = ([x, y, z]: readonly [number, number, number]): Extra => ({
  id: 'zco', name: 'Zero Compromise ZC527 5-27x56', about: 'A top shelf match scope on a 36 mm tube, with wide slanted dials', from: 'https://www.optics-trade.eu/uk/zero-compromise-optic-5-27x56-ffp.html', files: [{ file: 'zco527', at: [x, y + 0.0016, z] }],
  specs: [['Scope', 'Zero Compromise ZC527 5-27x56'], ['Scope length', '15.2 in'], ['Tube', '36 mm']],
});
const matchScopes = (at: readonly [number, number, number]): Slot => ({ id: 'scope', name: 'Optic', spot: [at[0], at[1] - 0.03, 0], top: true, look: 'action', parts: [ep5(at), zco(at)] });
const HENRY = 'https://www.henryusa.com/firearm/h9-big-boy-rifle/', SIC = 'https://seekinsprecision.com/rifles/sic';
const HENRY_SLOTS: readonly Slot[] = [
  onRail(0.45, 0.05, 0.0236, [{ file: 'rail-henry' }], [['Scope base', 'EGW rail made for Henry, 5 in']]),
  { id: 'irons', name: 'Iron sights', spot: [0.53, 0.018, 0], top: true, look: 'sights', parts: [
    { id: 'buckhorn', name: 'Buckhorn sights', about: 'A folding rear with a white diamond, and a brass bead in front', files: [{ file: 'henry-sights' }], from: HENRY, specs: [['Sights', 'Semi-buckhorn rear, brass bead front']] },
  ] },
];
const SIC_SLOTS: readonly Slot[] = [
  matchScopes([0.47, 0.0561, 0]),
  { id: 'muzzle', name: 'Muzzle', spot: [1.2, 0, 0], needs: true, look: 'muzzle', parts: [
    { id: 'cap', name: 'Thread protector', about: 'A knurled cap over the bare threads', files: [{ file: 'sic-protector' }], from: SIC, specs: [['Muzzle', 'Thread protector, 3/4x24']] },
    { id: 'quiet', name: 'Suppressor', about: "The tan one in the maker's photos. The rifle ships without it", files: [{ file: 'sic-suppressor' }], from: SIC, specs: [] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.462, -0.06, 0], look: 'action', parts: [
    { id: 'box', name: 'Box magazine', about: 'The big square one it comes with', files: [{ file: 'sic-mag' }], from: SIC, specs: [['Magazine', 'Detachable box']] },
  ] },
  { id: 'bipod', name: 'Bipod', spot: [0.9, -0.0334, 0], look: 'whole', parts: [bipod([0.9, -0.0334, 0])] },
];
const SCAR = 'https://fnamerica.com/products/rifles/fn-scar-16s/', TRG = 'https://www.sako.global/rifle/sako-trg-2242-a1';
// the scar's rail sits 17 mm higher than an ar's and stops at its front sight
const SCAR_SLOTS: readonly Slot[] = tidy([
  ...['sight', 'magnifier'].map((id) => moved(arSlot(id), [0, 0.0174, 0])),
  { ...arSlot('backup'), spot: [0.755, 0.075, 0], parts: [
    { id: 'fnsights', name: 'FN flip up sights', about: 'The folding front and rear it comes with', files: [{ file: 'scar16-sight-rear' }, { file: 'scar16-sight-front' }], not: ['eagle', 'acog', 'g45', 'g33'], from: SCAR, specs: [['Backup sights', 'FN, folding']] },
  ] },
  moved(arSlot('laser'), [-0.078, 0.0174, 0]), moved(arSlot('switch'), [-0.09, 0.0174, 0]), moved(arSlot('light'), [-0.075, 0.0174, 0]), moved(arSlot('foregrip'), [-0.004, -0.0054, 0]),
  { ...arSlot('bipod'), spot: [0.716, -0.03, 0], parts: [bipod([0.716, -0.0252, 0])] },
  { id: 'muzzle', name: 'Muzzle', spot: [0.9, 0, 0], needs: true, look: 'muzzle', parts: [
    { id: 'fnbrake', name: 'FN muzzle brake', about: 'Two ports on each side', files: [{ file: 'scar16-muzzle' }], from: SCAR, specs: [['Muzzle', 'Two port brake']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.417, -0.08, 0], look: 'action', parts: [
    { id: 'fnmag', name: '30 round magazine', about: 'The curved steel one it comes with, 5.56', files: [{ file: 'scar16-mag' }], from: SCAR, specs: [['Magazine', '30 rounds']] },
  ] },
]);
const TACT = 'https://www.sako.global/rifle/t3x-tact-a1', SXP = 'https://www.winchesterguns.com/products/shotguns/sxp/sxp-defender.html';
const TACT_SLOTS: readonly Slot[] = [
  matchScopes([0.457, 0.062, 0]),
  { id: 'muzzle', name: 'Muzzle', spot: [1.017, 0, 0], look: 'muzzle', parts: [
    { id: 'cap', name: 'Thread protector', about: 'A knurled cap over the bare threads', files: [{ file: 'taca1-protector' }], from: TACT, specs: [['Muzzle', 'Thread protector, 5/8-24']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.45, -0.075, 0], look: 'action', parts: [
    { id: 'box', name: '10 round magazine', about: 'The black polymer one it comes with', files: [{ file: 'taca1-mag' }], from: TACT, specs: [['Magazine', '10 rounds']] },
  ] },
  { id: 'bipod', name: 'Bipod', spot: [0.839, -0.0255, 0], look: 'whole', parts: [bipod([0.839, -0.0255, 0])] },
];
const T1X = 'https://www.sako.global/rifle/t1x-upr';
const T1X_SLOTS: readonly Slot[] = [
  onRail(0.432, 0.055, 0.0204, [{ file: 'rail-t1x' }], [['Scope base', 'EGW HD rail for the T1x, 6.276 in']]),
  { id: 'muzzle', name: 'Muzzle', spot: [0.953, 0, 0], look: 'muzzle', parts: [
    { id: 'cap', name: 'Thread protector', about: 'A smooth cap over the bare threads', files: [{ file: 't1x-protector' }], from: T1X, specs: [['Muzzle', 'Thread protector, 1/2 in']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.43, -0.06, 0], look: 'action', parts: [
    { id: 'rim10', name: '10 round magazine', about: 'The small one it comes with, .22 LR', files: [{ file: 't1x-mag' }], from: T1X, specs: [['Magazine', '10 rounds']] },
  ] },
];
const SXP_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', spot: [0.16, -0.045, 0], top: true, look: 'stock', parts: [
    { id: 'fixed', name: 'Winchester stock', about: 'Black composite with textured panels and a thick pad', files: [{ file: 'sxp-stock' }], from: SXP, specs: [['Length of pull', '13.75 in']] },
  ] },
  { id: 'fore', name: 'Fore end', spot: [0.71, -0.05, 0], look: 'front', parts: [
    { id: 'ribbed', name: 'Winchester fore end', about: 'Deep ribs all the way around', files: [{ file: 'sxp-forend' }], from: SXP, specs: [] },
  ] },
];
// the ps90's rail stands 63 mm over an ar's
const PS90 = 'https://fnamerica.com/products/rifles/fn-ps90-standard/';
const PS90_SLOTS: readonly Slot[] = tidy([
  moved(arSlot('sight'), [0.012, 0.0629, 0]),
  { id: 'magazine', name: 'Magazine', spot: [0.24, 0.038, 0], top: true, look: 'action', parts: [
    { id: 'fn57mag', name: '30 round magazine', about: 'Clear, and it lies flat along the top with the rounds sideways', files: [{ file: 'ps90-mag' }], from: PS90, specs: [['Magazine', '30 rounds']] },
  ] },
  { id: 'muzzle', name: 'Muzzle', spot: [0.64, 0, 0], needs: true, look: 'muzzle', parts: [
    { id: 'fnhider', name: 'FN flash hider', about: 'Long slots all the way around', files: [{ file: 'ps90-muzzle' }], from: PS90, specs: [['Muzzle', 'Flash hider']] },
  ] },
]);
const TRG_SLOTS: readonly Slot[] = [
  matchScopes([0.45, 0.0649, 0]),
  { id: 'muzzle', name: 'Muzzle', spot: [1.015, 0, 0], look: 'muzzle', parts: [
    { id: 'cap', name: 'Thread protector', about: 'A cap over the bare threads', files: [{ file: 'trg22-protector' }], from: TRG, specs: [['Muzzle', 'Thread protector, M18x1']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.447, -0.075, 0], look: 'action', parts: [
    { id: 'box', name: 'Box magazine', about: 'The flush steel one it comes with', files: [{ file: 'trg22-mag' }], from: TRG, specs: [['Magazine', 'Detachable box']] },
  ] },
  { id: 'bipod', name: 'Bipod', spot: [0.846, -0.0268, 0], look: 'whole', parts: [bipod([0.846, -0.0268, 0])] },
];
const MRAD = 'https://www.sportsmans.com/shooting-gear-gun-supplies/rifles/barrett-firearms-mrad-flat-dark-earth-cerakote-bolt-action-rifle-300-prc-26in/p/1774595', BARRETT = 'https://barrett.net/products/firearms/mrad-standard/';
// the short rails and the bipod want the same spot under the front, so it's one or the other
const MRAD_SLOTS: readonly Slot[] = [
  matchScopes([0.46, 0.0672, 0]),
  { id: 'muzzle', name: 'Muzzle', spot: [1.225, 0, 0], look: 'muzzle', parts: [
    { id: 'brake', name: 'Barrett muzzle brake', about: 'Two big windows a side, held on with a lock ring', files: [{ file: 'mrad-brake' }], from: BARRETT, specs: [['Muzzle', 'Two chamber brake']] },
  ] },
  { id: 'rails', name: 'Side rails', spot: [0.904, 0, 0.0316], look: 'front', parts: [
    { id: 'shortrails', name: 'Short Picatinny rails', about: 'One on each side and one underneath, for clamp on gear', files: [{ file: 'mrad-rails' }], from: BARRETT, not: ['bipod'], specs: [['Rails', 'Three short Picatinny rails']] },
  ] },
  { id: 'magazine', name: 'Magazine', spot: [0.482, -0.098, 0], look: 'action', parts: [
    { id: 'box', name: '10 round magazine', about: 'The box it comes with, .300 PRC', files: [{ file: 'mrad-mag' }], from: MRAD, specs: [['Magazine', '10 rounds']] },
  ] },
  { id: 'bipod', name: 'Bipod', spot: [0.8725, -0.0232, 0], look: 'whole', parts: [{ ...bipod([0.8725, -0.0232, 0]), not: ['shortrails'] }] },
];
// a rifle built from parts: bare stainless action and barrel, everything else black
const build = (color: string): Record<string, Paint> => ({
  coated: [color, 0.5, 0.08], stainless: ['#c3c3c1', 0.3, 0.95], steel: ['#b4b5b6', 0.24, 1], guard: ['#4d4e52', 0.36, 0.7], shroud: ['#4a4b4f', 0.42, 0.6], rail: ['#505155', 0.46, 0.55], knobs: ['#515256', 0.42, 0.6], studs: ['#7a7b7f', 0.32, 0.85],
  trigger: ['#5a5b5f', 0.34, 0.8], grip: ['#47484a', 0.74, 0], pad: ['#4b4c4f', 0.6, 0], rubber: ['#434446', 0.8, 0], magazine: ['#47484c', 0.46, 0.35],
});
// the anodized parts change color, the rest of the rifle stays black
const arPaint = (color: string, metal = 0.55): Record<string, Paint> => ({
  riser: [color, 0.48, metal], barrel: ['#626367', 0.42, 0.65], action: ['#5b5c60', 0.44, 0.6], knobs: ['#57585c', 0.42, 0.6], studs: ['#6a6b6f', 0.32, 0.85], trigger: ['#66676b', 0.34, 0.8],
  grip: ['#47484a', 0.76, 0], pad: ['#4f5053', 0.6, 0], rubber: ['#3c3d3f', 0.8, 0],
  // hard plastic off another rifle comes in black
  coated: ['#505154', 0.6, 0.03],
});
// this one has copper rings in its sling sockets
const superDuty = (color: string, metal?: number): Record<string, Paint> => ({ ...arPaint(color, metal), brass: ['#8a6656', 0.4, 0.75] });

// daniel defense sprays the hard plastic to match the metal, only the rubber stays black
const ddm4 = (color: string, metal: number, plastic = color): Record<string, Paint> => ({ ...arPaint(color, metal), coated: [plastic, 0.6, 0.03] });

// black slide and frame, black grip, and a barrel that's either bare or coated
const race = (barrel: string, flutes: string, screws: string): Record<string, Paint> => ({
  receiver: ['#55575b', 0.4, 0.7], hard: ['#505256', 0.42, 0.65], poly: ['#4e5054', 0.62, 0], grip: ['#46484c', 0.78, 0], trigger: ['#4c4e52', 0.4, 0.7], sights: ['#4a4c50', 0.46, 0.6], screws: [screws, 0.32, 0.85], magazine: ['#4a4b4e', 0.44, 0.5], stainless: [barrel, 0.24, 1], fiber: ['#35c98f', 0.2, 0],
  ...(flutes && { polished: [flutes, 0.16, 1] as Paint }),
});
// a sprayed 1911. the grips and the barrel stay the same
const operator = (color: string, metal = 0.3): Record<string, Paint> => ({
  receiver: [color, 0.5, metal], hard: ['#4e5053', 0.44, 0.6], grip: ['#a09579', 0.8, 0], screws: ['#4a4b4e', 0.36, 0.8], sights: ['#505154', 0.46, 0.6], magazine: ['#4e4f52', 0.4, 0.7], stainless: ['#cfd0d0', 0.26, 1], fiber: ['#b8e08a', 0.25, 0],
});

// a metal slide on a polymer frame, each with its own color
const striker = (slide: string, frame: string, grip: string, blade = '#4a4b4e'): Record<string, Paint> => ({
  receiver: [slide, 0.42, slide === '#505358' ? 0.7 : 0.25], coated: [frame, 0.66, 0], grip: [grip, 0.8, 0], action: ['#4e5054', 0.4, 0.75], steel: ['#5b5d61', 0.3, 0.9], magazine: ['#47484b', 0.6, 0.05], trigger: ['#4a4b4e', 0.5, 0.2], button: [blade, 0.4, 0], studs: ['#77797d', 0.34, 0.85], screws: ['#6a6c70', 0.34, 0.85], sights: ['#46474a', 0.5, 0.4],
});

export const ITEMS: readonly Item[] = [
  {
    id: 'super-duty', side: 'rifles', kind: 'Semi-auto', brand: 'Geissele', name: 'Super Duty MOD1', about: 'A top shelf AR in 5.56, with a long rail that locks onto the receiver and a fluted muzzle.',
    files: ['ar-body'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '16 in'], ['Twist', '1:7']] }],
    specs: [['Barrel lining', 'Chrome']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#232427', paint: superDuty('#434448') },
      { id: 'ddc', name: 'Desert Dirt (DDC)', swatch: '#8c7355', paint: superDuty('#958570', 0.3) },
      { id: 'green', name: 'Green', swatch: '#4c5140', paint: superDuty('#60645a', 0.35) },
      { id: 'gray', name: 'Gray', swatch: '#5d6064', paint: superDuty('#74787c') },
    ],
    slots: AR_SLOTS, start: 'sopmod.gsg.mk16.fluted', kit: 'sopmod.gsg.mk16.fluted.pmag.exps3.g45.ngal.scout.axon.claw.vickers',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.478, -0.055, 0], span: 1.08, yaw: -0.3, pitch: 0.16 },
      { id: 'sight', name: 'Sight', at: [0.32, 0.075, 0], span: 0.3, yaw: 2.75, pitch: 0.2 },
      { id: 'front', name: 'Light and laser', at: [0.735, 0.03, 0], span: 0.34, yaw: 0.55, pitch: 0.42 },
      { id: 'action', name: 'Receiver', at: [0.33, -0.025, 0], span: 0.3, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.1, -0.045, 0], span: 0.3, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.478, -0.055, 0], span: 1.08, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.87, 0, 0], span: 0.26, yaw: 0.6, pitch: 0.2 },
    ],
    from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', page: 'Primary Arms',
  },
  {
    id: 'big-boy', side: 'rifles', kind: 'Lever action', brand: 'Henry', name: 'Big Boy Side Gate', about: 'Polished brass, blued steel and walnut, with a gate on the side to load it.',
    files: ['henry-body', 'henry-stock', 'henry-forend'],
    sizeName: 'Barrel', shows: '20', sizes: [{ id: '20', name: '20 in', specs: [['Caliber', '.30-30 Winchester'], ['Barrel', '20 in octagon'], ['Twist', '1:12'], ['Overall', '39 in'], ['Weight', '8.30 lb'], ['Capacity', '6']] }],
    specs: [['Receiver', 'Polished hardened brass'], ['Stock', 'American walnut, straight grip'], ['Length of pull', '14 in']],
    finishName: 'Finish', finishes: [
      { id: 'brass', name: 'Brass and walnut', swatch: '#c9ab5a', paint: { brass: ['#f0c56a', 0.4, 1], barrel: ['#4b4c55', 0.17, 1], bolt: ['#46484a', 0.24, 1], knobs: ['#47494b', 0.3, 0.9], handle: ['#4a494d', 0.28, 0.95], trigger: ['#4a494d', 0.26, 0.95], steel: ['#4a494d', 0.28, 0.95], screws: ['#5a5c58', 0.28, 0.95], sights: ['#46474a', 0.32, 0.9], studs: ['#46474a', 0.32, 0.9] } },
    ],
    slots: HENRY_SLOTS, start: 'buckhorn', kit: 'mrolow.buckhorn',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.495, -0.07, 0], span: 1.1, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.42, -0.03, 0], span: 0.32, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.17, -0.075, 0], span: 0.4, yaw: -0.45, pitch: 0.12 },
      { id: 'sights', name: 'Sights', at: [0.55, 0.01, 0], span: 0.22, yaw: -0.9, pitch: 0.4 },
      { id: 'other', name: 'Left side', at: [0.495, -0.07, 0], span: 1.1, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.95, -0.01, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: HENRY, page: 'Henry',
  },
  {
    id: 't1x-upr', side: 'rifles', kind: 'Rimfire', brand: 'Tikka', name: 'T1x UPR', about: 'A .22 bolt gun built like a full size match rifle, with a speckled stock and an adjustable cheek pad.',
    files: ['t1x-body', 't1x-stock'],
    sizeName: 'Barrel', shows: '20', sizes: [{ id: '20', name: '20 in', specs: [['Caliber', '.22 LR'], ['Barrel', '20 in (508 mm)'], ['Twist', '1:16.5'], ['Overall', '37.8 in (960 mm)'], ['Weight', '6.0 lb (2.7 kg)']] }],
    specs: [['Muzzle thread', '1/2 in']],
    finishName: 'Finish', finishes: [
      { id: 'sand', name: 'Desert sand', swatch: '#cdc4bf', paint: { flecked: ['#cbbfb6', 0.62, 0], action: ['#4a4b4f', 0.38, 0.75], barrel: ['#46474b', 0.34, 0.8], shroud: ['#45464a', 0.44, 0.6], knobs: ['#45464a', 0.46, 0.5], guard: ['#45464a', 0.5, 0.4], steel: ['#5a5c60', 0.36, 0.8], stainless: ['#c4c2be', 0.24, 1], handle: ['#c4c2be', 0.26, 1], trigger: ['#c4c2be', 0.28, 1], studs: ['#c4c2be', 0.28, 1], pad: ['#46484e', 0.72, 0], rubber: ['#3d3e41', 0.84, 0], poly: ['#2f3032', 0.3, 0], magazine: ['#45464a', 0.56, 0.1] } },
    ],
    slots: T1X_SLOTS, start: 'cap', kit: 'eaglerings.cap.rim10',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.48, -0.055, 0], span: 1.07, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.42, -0.01, 0], span: 0.32, yaw: -0.45, pitch: 0.25 },
      { id: 'stock', name: 'Stock', at: [0.16, -0.07, 0], span: 0.4, yaw: -0.35, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.48, -0.055, 0], span: 1.07, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.92, 0, 0], span: 0.18, yaw: 0.7, pitch: 0.2 },
    ],
    from: T1X, page: 'Sako',
  },
  {
    id: '10-22', side: 'rifles', kind: 'Rimfire', brand: 'Ruger', name: '10/22 Carbine', about: 'The little semi-auto .22 a lot of people learn on, in a hardwood carbine stock.',
    files: ['ruger1022-metal'],
    marks: [{ text: '10/22 CARBINE  22 LR', x: 0.385, y: -0.004, w: 0.05, h: 0.0034, side: -1, on: ['receiver'], ink: '#b9b9b6' }, { text: '0022-51022', x: 0.45, y: -0.014, w: 0.02, h: 0.0026, side: -1, on: ['receiver'], ink: '#b9b9b6' }],
    sizeName: 'Caliber', shows: '22', sizes: [rifle('22', '22 LR', '18 1/2 in', '37 in', '4.9 lb', '10')],
    specs: [['Caliber', '22 LR']],
    finishName: 'Finish', finishes: [{ id: 'satin', name: 'Satin black', swatch: '#232427', paint: { barrel: ['#1f2022', 0.3, 0.75], handle: ['#26272a', 0.35, 0.8], guard: ['#191a1b', 0.5, 0.1], trigger: ['#191a1b', 0.45, 0.3] } }],
    slots: RIMFIRE_SLOTS, start: 'carbine',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.47, -0.05, 0], span: 1.06, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.41, -0.02, 0], span: 0.34, yaw: -0.45, pitch: 0.3 },
      { id: 'stock', name: 'Stock', at: [0.14, -0.07, 0], span: 0.4, yaw: 0.25, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.33, -0.05, 0], span: 0.75, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Sights', at: [0.91, 0, 0], span: 0.14, yaw: -0.85, pitch: 0.24 },
    ],
    from: RUGER22,
  },
  {
    id: 'canik-sfx', side: 'pistols', kind: 'Full size', brand: 'Canik', name: 'METE SFx', about: 'A long slide 9 mm with vents cut through the top, a flared magwell and a red trigger.',
    files: ['caniksfx-body', 'caniksfx-backstrap', 'caniksfx-magwell', 'caniksfx-front', 'caniksfx-rear'], marks: [{ text: 'METE SFx', x: 0.1215, y: -0.001, w: 0.0225, h: 0.0034, side: 1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '52', sizes: [{ id: '52', name: '5.2 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '5.2 in'], ['Overall', '8.29 in'], ['Height', '5.78 in'], ['Width', '1.41 in'], ['Weight', '1.88 lb']] }],
    specs: [['Frame', 'Polymer'], ['Rail', 'Picatinny']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2c2f', paint: striker('#505358', '#4c4d4f', '#434447', '#b8373b') },
      { id: 'fde', name: 'FDE', swatch: '#8d7a60', paint: striker('#93805f', '#93805f', '#857456', '#b8373b') },
      { id: 'two', name: 'Two-Tone', swatch: 'linear-gradient(#2b2c2f 50%, #8d7a60 50%)', paint: striker('#505358', '#93805f', '#857456', '#b8373b') },
    ],
    slots: coverSlots('caniksfx', 0.0396, [-0.0044, -0.0037], [0.0305, -0.125], '18', SFX, [0.1742, -0.0286]), start: 'cover', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.106, -0.056, 0], span: 0.27, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.106, -0.056, 0], span: 0.27, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.04, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.185, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: SFX, page: 'Canik',
  },
  {
    id: 'glock-17', side: 'pistols', kind: 'Full size', brand: 'Glock', name: 'G17 Gen6', about: 'The full size one, with a longer slide and grip than the 19 and the same flat trigger.',
    files: ['glock17-body', 'glock17-front', 'glock17-rear'], marks: [{ text: '17 Gen6', x: 0.121, y: -0.003, w: 0.015, h: 0.0034, side: -1, on: ['receiver'], ink: '#85868a' }, { text: 'AUSTRIA', x: 0.102, y: -0.003, w: 0.015, h: 0.0028, side: -1, on: ['receiver'], ink: '#85868a' }, { text: '9x19', x: 0.08, y: -0.003, w: 0.008, h: 0.003, side: -1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '449', sizes: [{ id: '449', name: '4.49 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '4.49 in'], ['Overall', '7.95 in'], ['Slide', '7.32 in long, 1.00 in wide'], ['Height', '5.47 in with the magazine'], ['Width', '1.34 in'], ['Weight', '21.16 oz without the magazine']] }],
    specs: [['Trigger', 'Flat faced'], ['Line of sight', '6.65 in']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#26272a', paint: striker('#505358', '#48494b', '#434446') },
    ],
    slots: coverSlots('glock17', 0.0424, [0, 0], [0.024, -0.121], '17', G17, [0.1718, -0.0266]), start: 'cover', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.098, -0.056, 0], span: 0.26, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.098, -0.056, 0], span: 0.26, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.045, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.175, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: G17, page: 'Glock',
  },
  {
    id: 'echelon', side: 'pistols', kind: 'Full size', brand: 'Springfield Armory', name: 'Echelon 4.0F', about: 'A striker fired 9 mm with a full size grip, a short dust cover and texture that wraps all the way around.',
    files: ['echelon-body', 'echelon-front', 'echelon-rear'],
    sizeName: 'Barrel', shows: '4', sizes: [{ id: '4', name: '4 in', specs: [['Caliber', '9 mm'], ['Barrel', '4 in hammer forged, Melonite, 1:10'], ['Overall', '7.25 in'], ['Height', '5.5 in'], ['Width', '1.2 in'], ['Weight', '24 oz']] }],
    specs: [['Slide', 'Billet, Melonite, optics ready'], ['Frame', 'Black polymer']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#26272a', paint: { receiver: ['#505256', 0.44, 0.65], coated: ['#4c4d50', 0.66, 0], grip: ['#434447', 0.8, 0], trigger: ['#4a4b4e', 0.5, 0.2], screws: ['#6a6c70', 0.34, 0.85], sights: ['#46474a', 0.5, 0.4], magazine: ['#47484b', 0.6, 0.05], hard: ['#4e4f52', 0.44, 0.65], steel: ['#5f6063', 0.3, 0.9], studs: ['#8a8b8e', 0.28, 0.95], bead: ['#e9efd8', 0.3, 0], fiber: ['#b8e08a', 0.25, 0] } },
    ],
    slots: coverSlots('echelon', 0.048, [0.0034, -0.0035], [0.0184, -0.119], '17', ECHELON, [0.1625, -0.0303]).map((k) => k.id === 'light' ? { ...k, parts: [...k.parts, tlr7x(0.153, -0.0303)] } : k), start: 'cover', kit: 'tlr7x.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.084, -0.052, 0], span: 0.245, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.084, -0.052, 0], span: 0.245, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.04, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.165, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: ECHELON, page: 'Springfield',
  },
  {
    id: 'mp9-metal', side: 'pistols', kind: 'Full size', brand: 'Smith & Wesson', name: 'M&P9 M2.0 Metal', about: 'The striker fired M&P with an aluminum frame, wavy slide cuts and rough grip inserts.',
    files: ['mp9metal-body', 'mp9metal-backstrap', 'mp9metal-front', 'mp9metal-rear'], marks: [{ text: 'M&P9', x: 0.1265, y: 0.002, w: 0.0155, h: 0.0046, side: -1, on: ['receiver'], ink: '#4f4d4a' }, { text: 'M2.0', x: 0.078, y: 0, w: 0.008, h: 0.0022, side: -1, on: ['receiver'], ink: '#4f4d4a' }],
    sizeName: 'Barrel', shows: '425', sizes: [{ id: '425', name: '4.25 in', specs: [['Caliber', '9 mm'], ['Barrel', '4.25 in stainless'], ['Height', '5.5 in'], ['Width', '1.4 in'], ['Weight', '28.1 oz']] }],
    specs: [['Frame', 'Aluminum with polymer grip inserts'], ['Sights', 'White dot, optics ready']],
    finishName: 'Finish', finishes: [
      { id: 'tungsten', name: 'Tungsten Gray', swatch: '#86827f', paint: { receiver: ['#8f8d87', 0.5, 0.45], grip: ['#46474a', 0.82, 0], poly: ['#4a4b4e', 0.66, 0], hard: ['#505155', 0.44, 0.6], trigger: ['#55565a', 0.42, 0.6], steel: ['#66676b', 0.3, 0.9], studs: ['#77777a', 0.32, 0.85], screws: ['#5a5b5f', 0.36, 0.8], sights: ['#5a5a5d', 0.5, 0.4], magazine: ['#4b4c4f', 0.6, 0.05], bead: ['#f2f2ee', 0.3, 0] } },
    ],
    slots: onPlate(coverSlots('mp9metal', 0.0455, [0.0013, 0.0034], [0.0228, -0.121], '15', MP9, [0.1637, -0.029]), 'mp9metal', 'C.O.R.E. plate for the RMR footprint'), start: 'cover', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.089, -0.054, 0], span: 0.255, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.089, -0.054, 0], span: 0.255, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.04, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.17, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: MP9, page: 'Smith & Wesson',
  },
  {
    id: 'pdp', side: 'pistols', kind: 'Full size', brand: 'Walther', name: 'PDP Full Size 4.5', about: 'A striker fired 9 mm with deep slanted cuts in the slide and a grip covered in small raised points.',
    files: ['pdp-body', 'pdp-backstrap', 'pdp-front', 'pdp-rear'],
    sizeName: 'Barrel', shows: '45', sizes: [{ id: '45', name: '4.5 in', specs: [['Caliber', '9 mm'], ['Barrel', '4.5 in, polygonal rifling'], ['Overall', '8 in'], ['Height', '5.4 in'], ['Width', '1.4 in'], ['Weight', '24 oz']] }],
    specs: [['Frame', 'Black polymer'], ['Trigger', 'Performance Duty Trigger, 5 lb']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2a2b2e', paint: { receiver: ['#505154', 0.44, 0.6], coated: ['#4e4f53', 0.7, 0], hard: ['#4c4d50', 0.46, 0.55], trigger: ['#505154', 0.5, 0.2], steel: ['#5c5d60', 0.3, 0.9], studs: ['#66676b', 0.34, 0.85], screws: ['#5a5b5f', 0.36, 0.8], sights: ['#4c4d50', 0.5, 0.4], magazine: ['#4b4c4f', 0.6, 0.05], bead: ['#f2f2ee', 0.3, 0] } },
    ],
    slots: onPlate(coverSlots('pdp', 0.0476, [0.0034, 0.0035], [0.0322, -0.13], '18', PDP, [0.1778, -0.0308]), 'pdp', 'Adapter plate for the RMR footprint'), start: 'cover', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.1, -0.058, 0], span: 0.275, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.1, -0.058, 0], span: 0.275, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.045, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.19, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: PDP, page: 'Walther',
  },
  {
    id: 'p320', side: 'pistols', kind: 'Full size', brand: 'SIG Sauer', name: 'P320 Full Size', about: 'The full size striker fired SIG, with angled slide cuts, night sights and a long rail.',
    files: ['p320full-body', 'p320full-front', 'p320full-rear'], marks: [{ text: 'P320', x: 0.1625, y: 0.0015, w: 0.0125, h: 0.004, side: -1, on: ['receiver'], ink: '#3c3d40' }],
    sizeName: 'Barrel', shows: '47', sizes: [{ id: '47', name: '4.7 in', specs: [['Caliber', '9 mm'], ['Barrel', '4.7 in'], ['Overall', '8 in'], ['Weight', '28.3 oz']] }],
    specs: [['Slide', 'Nitron, optics ready'], ['Sights', 'SIGLITE night sights']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black Nitron', swatch: '#2c2d30', paint: { receiver: ['#54555a', 0.46, 0.6], coated: ['#505155', 0.7, 0], grip: ['#48494c', 0.82, 0], hard: ['#4a4b4e', 0.44, 0.6], steel: ['#77787b', 0.3, 0.9], stainless: ['#cbc7be', 0.3, 1], screws: ['#a9a6a2', 0.32, 0.9], fiber: ['#b8e08a', 0.25, 0], trigger: ['#4c4d50', 0.44, 0.5], sights: ['#4a4b4e', 0.5, 0.4], magazine: ['#4b4c4f', 0.6, 0.05], bead: ['#e9efd8', 0.3, 0] } },
    ],
    slots: coverSlots('p320full', 0.0545, [0.0103, -0.0007], [0.029, -0.123], '17', P320, [0.1696, -0.0334]).map((k) => k.id === 'optic' ? { ...k, parts: k.parts.map((p) => p.id === 'h507c' ? { ...p, about: 'Open red dot with a solar cell, on a thin adapter plate down in the slide', specs: [...p.specs, ['Plate', 'Night Fision RMR and 507C plate'] as const] } : p) } : k), start: 'cover', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.1, -0.056, 0], span: 0.275, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.1, -0.056, 0], span: 0.275, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.055, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.19, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: P320, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'p365-macro', side: 'pistols', kind: 'Compact', brand: 'SIG Sauer', name: 'P365 X-Macro', about: 'A slim 9 mm that still holds 17, with two slots cut through the nose of the slide.',
    files: ['macro365-body', 'macro365-front', 'macro365-rear'], marks: [{ text: 'P365', x: 0.059, y: -0.003, w: 0.016, h: 0.0052, side: -1, on: ['receiver'], ink: '#3c3d40' }],
    sizeName: 'Barrel', shows: '31', sizes: [{ id: '31', name: '3.1 in', specs: [['Caliber', '9 mm'], ['Barrel', '3.1 in'], ['Overall', '6.6 in'], ['Weight', '21.5 oz']] }],
    specs: [['Slide', 'Nitron, optics ready'], ['Sights', 'XRay3 day and night'], ['Trigger', 'Flat']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black Nitron', swatch: '#2c2d30', paint: { receiver: ['#54555a', 0.46, 0.6], coated: ['#505155', 0.7, 0], grip: ['#48494c', 0.82, 0], hard: ['#4a4b4e', 0.44, 0.6], steel: ['#66676a', 0.3, 0.9], screws: ['#6b6c6f', 0.34, 0.85], fiber: ['#5fe07a', 0.25, 0], trigger: ['#4c4d50', 0.44, 0.5], studs: ['#6b6c6f', 0.34, 0.85], sights: ['#4a4b4e', 0.5, 0.4], magazine: ['#4b4c4f', 0.6, 0.05], bead: ['#e9efd8', 0.3, 0] } },
    ],
    slots: smallSlots('macro365', [0.0267, 0.0058], [0.1584, -0.0269], [0.0305, -0.112], '17', MACRO), start: 'cover', kit: 'tlr7x.h507k.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.084, -0.05, 0], span: 0.235, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.084, -0.05, 0], span: 0.235, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.045, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.155, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: MACRO, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'canik-mc9', side: 'pistols', kind: 'Compact', brand: 'Canik', name: 'METE MC9', about: 'The little one for carrying, with a rail, a slide cut for a dot and three backstraps.',
    files: ['canikmc9-body', 'canikmc9-backstrap', 'canikmc9-front', 'canikmc9-rear'], marks: [{ text: 'METE MC9', x: 0.084, y: -0.0005, w: 0.019, h: 0.0032, side: -1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '319', sizes: [{ id: '319', name: '3.19 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '3.19 in'], ['Overall', '6.1 in'], ['Height', '4.52 in'], ['Width', '1.16 in'], ['Weight', '21.27 oz']] }],
    specs: [['Frame', 'Polymer'], ['Optics', 'Slide cut under a cover plate']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2c2f', paint: striker('#505358', '#4c4d4f', '#434447', '#b8373b') },
      { id: 'fde', name: 'FDE', swatch: '#8d7a60', paint: striker('#93805f', '#93805f', '#857456', '#b8373b') },
      { id: 'two', name: 'Two-Tone', swatch: 'linear-gradient(#2b2c2f 50%, #8d7a60 50%)', paint: striker('#505358', '#93805f', '#857456', '#b8373b') },
    ],
    slots: smallSlots('canikmc9', [0.0156, 0.0054], [0.1415, -0.0287], [0.03, -0.098], '12', MC9), start: 'cover', kit: 'tlr7x.h507k.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.0775, -0.044, 0], span: 0.21, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.0775, -0.044, 0], span: 0.21, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.036, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.135, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: MC9, page: 'Canik',
  },
  {
    id: 'shadow-2', side: 'pistols', kind: 'Full size', brand: 'CZ', name: 'Shadow 2', about: 'An all steel competition gun with checkered straps and blue aluminum grips.',
    files: ['czshadow2-body', 'czshadow2-grips', 'czshadow2-front', 'czshadow2-rear'], marks: [{ text: 'CZ SHADOW 2   9x19', x: 0.112, y: 0.002, w: 0.062, h: 0.0042, side: -1, on: ['receiver'], ink: '#9a9b9f' }],
    sizeName: 'Barrel', shows: '47', sizes: [{ id: '47', name: '4.7 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '4.7 in'], ['Overall', '8.5 in'], ['Height', '6.2 in'], ['Width', '1.3 in'], ['Weight', '46.5 oz']] }],
    specs: [['Frame', 'Steel'], ['Grips', 'Duralumin'], ['Trigger', 'SA/DA, 3.4 lb single, 10.3 lb double']],
    finishName: 'Finish', finishes: [
      { id: 'blue', name: 'Black and blue', swatch: 'linear-gradient(#2b2c2f 50%, #2f93b4 50%)', paint: { receiver: ['#5a5c60', 0.44, 0.65], barrel: ['#55565a', 0.26, 0.9], hard: ['#4e4f52', 0.42, 0.65], grip: ['#1f86ab', 0.42, 0.6], polished: ['#e2e3e4', 0.36, 1], steel: ['#a9abad', 0.26, 1], screws: ['#6a6b6e', 0.32, 0.85], sights: ['#4a4b4e', 0.46, 0.6], magazine: ['#47484b', 0.46, 0.5], button: ['#e0201c', 0.4, 0], orange: ['#e8261c', 0.22, 0] } },
    ],
    slots: [
      { id: 'magazine', name: 'Magazine', spot: [0.03, -0.122, 0], look: 'grip', parts: [
        { id: 'mag', name: 'Magazine with a +2 pad', about: "The long one in the maker's photos", files: [{ file: 'czshadow2-mag' }], from: SHADOW, specs: [] },
      ] },
    ], start: '', kit: 'mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.108, -0.058, 0], span: 0.28, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.108, -0.058, 0], span: 0.28, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.043, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.2, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: SHADOW, page: 'CZ',
  },
  {
    id: 'hellcat-pro', side: 'pistols', kind: 'Compact', brand: 'Springfield Armory', name: 'Hellcat Pro OSP', about: 'A slim 9 mm for carrying that still holds 15, with rough texture all over the grip.',
    files: ['hellcatpro-body', 'hellcatpro-front', 'hellcatpro-rear'], marks: [{ text: 'HELLCAT PRO', x: 0.094, y: 0, w: 0.026, h: 0.0034, side: -1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '37', sizes: [{ id: '37', name: '3.7 in', specs: [['Caliber', '9 mm'], ['Barrel', '3.7 in hammer forged, Melonite'], ['Overall', '6.6 in'], ['Height', '4.8 in'], ['Width', '1.0 in'], ['Weight', '21 oz']] }],
    specs: [['Slide', 'Billet, Melonite, optic ready'], ['Frame', 'Black polymer, Adaptive Grip Texture']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#26272a', paint: { receiver: ['#55565a', 0.44, 0.65], coated: ['#4c4d50', 0.66, 0], grip: ['#434447', 0.8, 0], trigger: ['#4a4b4e', 0.5, 0.2], screws: ['#6a6c70', 0.34, 0.85], sights: ['#46474a', 0.5, 0.4], magazine: ['#47484b', 0.6, 0.05], hard: ['#4e4f52', 0.44, 0.65], steel: ['#6d6e71', 0.3, 0.9], studs: ['#b9babc', 0.26, 1], bead: ['#e9efd8', 0.3, 0], fiber: ['#b8e08a', 0.25, 0] } },
    ],
    slots: smallSlots('hellcatpro', [0.0193, 0.0034], [0.1465, -0.0287], [0.0264, -0.107], '15', HELLCAT, true), start: 'cover', kit: 'tlr7x.h507k.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.084, -0.048, 0], span: 0.225, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.084, -0.048, 0], span: 0.225, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.036, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.155, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: HELLCAT, page: 'Springfield',
  },
  {
    id: 'staccato-p', side: 'pistols', kind: '2011', brand: 'Staccato', name: 'P', about: 'The duty size 2011, with a steel frame, a heavy bull barrel and a flared magwell.',
    files: ['staccatop-body', 'staccatop-grip', 'staccatop-magwell', 'staccatop-sight'],
    sizeName: 'Barrel length', shows: '44', sizes: [{ id: '44', name: '4.4 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '4.4 in bull'], ['Overall', '8.1 in'], ['Height', '5.9 in'], ['Width', '1.5 in'], ['Weight', '33 oz']] }],
    specs: [['Frame', '4140 steel'], ['Trigger', '4 to 4.5 lb single action'], ['Recoil system', 'Dawson Precision, tool-less']],
    finishName: 'Barrel', finishes: [
      { id: 'stainless', name: 'Stainless', swatch: '#c9ccd0', paint: race('#d3d6d9', '', '#505256') },
      { id: 'dlc', name: 'Black DLC', swatch: '#2b2c2f', paint: race('#55565a', '', '#505256') },
    ],
    slots: pistolSlots('staccatop', 0.066, [0.0219, -0.0022], [0.037, -0.123], '17', [0.1702, -0.0282], STACCATO_P), start: 'irons', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.103, -0.055, 0], span: 0.27, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.103, -0.055, 0], span: 0.27, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.066, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.18, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: STACCATO_P, page: 'Staccato',
  },
  {
    id: 'staccato-cs', side: 'pistols', kind: 'Compact', brand: 'Staccato', name: 'CS', about: 'The 2011 shrunk down to carry, with a 3.5 inch barrel and an aluminum frame.',
    files: ['staccatocs-body', 'staccatocs-grip', 'staccatocs-sight'],
    sizeName: 'Barrel length', shows: '35', sizes: [{ id: '35', name: '3.5 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '3.5 in bull'], ['Overall', '7.1 in'], ['Height', '5.4 in'], ['Width', '1.45 in'], ['Weight', '23 oz']] }],
    specs: [['Frame', '7075 aluminum'], ['Recoil system', 'Dawson Precision, captured']],
    finishName: 'Barrel', finishes: [
      { id: 'stainless', name: 'Stainless', swatch: '#c9ccd0', paint: race('#c4c8ca', '#e4e8e9', '#7a7c7c') },
      { id: 'dlc', name: 'Black DLC', swatch: '#2b2c2f', paint: race('#55565a', '#5d5e62', '#7a7c7c') },
    ],
    slots: pistolSlots('staccatocs', 0.0625, [0.0182, -0.0022], [0.039, -0.122], '15', [0.164, -0.0285], STACCATO_CS).map((k) => k.id === 'light' ? { ...k, parts: [...k.parts, tlr7x(0.1495, -0.0286)] } : k), start: 'irons', kit: 'tlr7x.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.09, -0.055, 0], span: 0.25, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.09, -0.055, 0], span: 0.25, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.062, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.155, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: STACCATO_CS, page: 'Staccato',
  },
  {
    id: 'k2k11', side: 'pistols', kind: '2011', brand: 'Kimber', name: '2K11 Comp', about: 'A double stack race style 9 mm with slots cut through the slide up front, honeycomb cuts and a flared magwell.',
    files: ['k2k11-body', 'k2k11-grip', 'k2k11-magwell', 'k2k11-front'], marks: [{ text: '2K11', x: 0.0985, y: -0.0165, w: 0.0075, h: 0.0019, side: 1, on: ['receiver'], ink: '#7a7b7e' }],
    sizeName: 'Barrel', shows: '5', sizes: [{ id: '5', name: '5 in', specs: [['Caliber', '9 mm'], ['Barrel', '5 in'], ['Overall', '8.56 in'], ['Weight', '35.6 oz']] }],
    specs: [['Grip', 'Carbon fiber and glass'], ['Front sight', 'TAG FiberLok']],
    finishName: 'Finish', finishes: [
      { id: 'stainless', name: 'Stainless', swatch: '#c3c4c6', paint: { receiver: ['#c9cacc', 0.44, 0.62], stainless: ['#d3d4d5', 0.24, 1], trigger: ['#cfd0d2', 0.28, 1], hard: ['#4b4c4f', 0.44, 0.6], poly: ['#4a4b4e', 0.66, 0], grip: ['#46474a', 0.8, 0], screws: ['#58595c', 0.34, 0.85], sights: ['#4a4b4e', 0.5, 0.4], magazine: ['#4a4b4e', 0.6, 0.05], steel: ['#a9aaad', 0.28, 1], fiber: ['#6fd08a', 0.22, 0] } },
    ],
    slots: pistolSlots('k2k11', 0.06, [0.0141, 0.001], [0.0402, -0.13], '20', [0.1728, -0.0287], KIMBER).map((k) => k.id === 'optic' ? { ...k, parts: k.parts.map((p) => p.id === 'irons' ? { ...p, files: [...p.files, { file: 'k2k11-rear' }] } : { ...p, about: 'Open red dot with a solar cell, on a C&H plate made for the 2K11', specs: [...p.specs, ['Plate', 'C&H Precision, RMR footprint'] as const] }) } : k), start: 'irons', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.107, -0.056, 0], span: 0.285, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.107, -0.056, 0], span: 0.285, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.055, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.2, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: KIMBER, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'prodigy', side: 'pistols', kind: '2011', brand: 'Springfield Armory', name: '1911 DS Prodigy', about: 'A double stack 1911 with a bull barrel, a flared magwell and a slide cut for a dot.',
    files: ['prodigy-body', 'prodigy-grip', 'prodigy-magwell', 'prodigy-front'], marks: [{ text: 'PRODIGY', x: 0.1215, y: -0.005, w: 0.019, h: 0.0026, side: -1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '425', sizes: [{ id: '425', name: '4.25 in', specs: [['Caliber', '9 mm'], ['Barrel', '4.25 in stainless bull'], ['Overall', '7.8 in'], ['Height', '5.5 in'], ['Weight', '32.5 oz']] }],
    specs: [['Slide and frame', 'Forged carbon steel, black Cerakote'], ['Grip', 'Polymer'], ['Guide rod', 'Two piece, full length']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black Cerakote', swatch: '#2b2c2f', paint: { ...race('#d3d4d5', '', '#6b6c6f'), receiver: ['#58595c', 0.5, 0.45], steel: ['#8f9194', 0.28, 1], fiber: ['#6fd08a', 0.22, 0] } },
    ],
    slots: pistolSlots('prodigy', 0.062, [0.0132, -0.0026], [0.033, -0.118], '17', [0.1662, -0.0284], PRODIGY).map((k) => k.id === 'optic' ? { ...k, parts: k.parts.map((p) => p.id === 'irons' ? { ...p, files: [...p.files, { file: 'prodigy-rear' }] } : p) } : k), start: 'irons', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.1, -0.054, 0], span: 0.26, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.1, -0.054, 0], span: 0.26, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.055, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.18, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: PRODIGY, page: 'Springfield',
  },
  {
    id: 'operator', side: 'pistols', kind: '1911', brand: 'Springfield Armory', name: '1911 Operator AOS', about: 'A full size .45 with a light rail, a slide cut for a red dot and rough G10 grips.',
    files: ['operator1911-body', 'operator1911-grips', 'operator1911-sight'], marks: [{ text: 'OPERATOR', x: 0.116, y: -0.007, w: 0.024, h: 0.0026, side: -1, on: ['receiver'], ink: '#85868a' }],
    sizeName: 'Barrel', shows: '5', sizes: [{ id: '5', name: '5 in', specs: [['Caliber', '.45 ACP'], ['Barrel', '5 in, forged stainless'], ['Overall', '8.6 in'], ['Height', '5.25 in'], ['Weight', '42 oz']] }],
    specs: [['Grips', 'VZ G10'], ['Rail', 'Picatinny'], ['Optic plates', 'RMR, Shield, Delta Point Pro, Docter'], ['Sights', 'Tritium front, black serrated rear']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2c2d30', paint: operator('#5c5d60', 0.5) },
      { id: 'coyote', name: 'Coyote Brown', swatch: '#7c664b', paint: operator('#8a7355') },
      { id: 'tungsten', name: 'Tungsten Gray', swatch: '#6b6c6e', paint: operator('#7f8082') },
      { id: 'od', name: 'OD Green', swatch: '#565b43', paint: operator('#686d53') },
    ],
    slots: pistolSlots('operator1911', 0.059, [0.0119, -0.0029], [0.036, -0.115], '8', [0.1664, -0.028], OPERATOR), start: 'irons', kit: 'x300.h507c.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.109, -0.05, 0], span: 0.28, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.109, -0.05, 0], span: 0.28, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.06, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.195, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: OPERATOR, page: 'Springfield Armory',
  },
  {
    id: 'emissary', side: 'pistols', kind: '1911', brand: 'Springfield Armory', name: '1911 Emissary 4.25', about: 'A 9 mm 1911 with a square trigger guard, slanted cuts across the top of the slide and blocky G10 grips.',
    files: ['emissary-body', 'emissary-grips', 'emissary-front', 'emissary-rear'], marks: [{ text: 'EMISSARY', x: 0.1195, y: -0.0055, w: 0.019, h: 0.0024, side: -1, on: ['receiver'], ink: '#2e2f32' }],
    sizeName: 'Barrel', shows: '425', sizes: [{ id: '425', name: '4.25 in', specs: [['Caliber', '9 mm'], ['Barrel', '4.25 in match bull, forged stainless'], ['Overall', '7.75 in'], ['Height', '5.25 in'], ['Weight', '42 oz']] }],
    specs: [['Slide', 'Forged carbon steel'], ['Frame', 'Forged stainless steel'], ['Grips', 'VZ Thin-Line G10']],
    finishName: 'Cerakote', finishes: [
      { id: 'black', name: 'Black', swatch: '#3a3b3e', paint: { receiver: ['#66686c', 0.5, 0.5], grip: ['#46474a', 0.76, 0], hard: ['#4e4f52', 0.44, 0.6], trigger: ['#57585b', 0.42, 0.6], steel: ['#4c4d50', 0.28, 0.9], stainless: ['#b9bbbd', 0.28, 1], screws: ['#4a4b4e', 0.34, 0.85], sights: ['#4e4f52', 0.5, 0.4], magazine: ['#4b4c4f', 0.5, 0.4], bead: ['#dfe6b0', 0.3, 0], fiber: ['#b8e08a', 0.25, 0] } },
    ],
    slots: coverSlots('emissary', 0, null, [0.0364, -0.114], '9', EMISSARY, [0.1675, -0.028]), start: '', kit: 'x300.mag',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.098, -0.05, 0], span: 0.262, yaw: -0.3, pitch: 0.16 },
      { id: 'left', name: 'Left side', at: [0.098, -0.05, 0], span: 0.262, yaw: 2.85, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.075, 0], span: 0.13, yaw: -0.45, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.05, 0.006, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.183, -0.008, 0], span: 0.09, yaw: 0.95, pitch: 0.2 },
    ],
    from: EMISSARY, page: 'Springfield Armory',
  },
  {
    id: 'glock-19', side: 'pistols', kind: 'Compact', brand: 'Glock', name: 'G19 Gen6', about: 'The plain black compact, with a rough grip, wide cuts in the slide and a flat trigger.',
    files: ['glock19-frame', 'glock19-metal'],
    marks: [{ text: '19 Gen6', x: 0.1035, y: -0.003, w: 0.0125, h: 0.0034, side: -1, on: ['receiver'], ink: '#77797d' }, { text: 'AUSTRIA', x: 0.085, y: -0.003, w: 0.0145, h: 0.0028, side: -1, on: ['receiver'], ink: '#77797d' }, { text: '9x19', x: 0.0668, y: -0.003, w: 0.0075, h: 0.003, side: -1, on: ['receiver'], ink: '#77797d' }],
    sizeName: 'Barrel', shows: '402',
    sizes: [{ id: '402', name: '4.02 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '4.02 in'], ['Overall', '7.28 in'], ['Slide', '6.85 in long, 1.00 in wide'], ['Height', '5.04 in with the magazine'], ['Width', '1.35 in']] }],
    specs: [['Trigger', 'Flat faced'], ['Optics', 'Slide cut for a red dot']],
    finishName: 'Finish', finishes: [{ id: 'black', name: 'Black', swatch: '#26272a', paint: { receiver: ['#5a5c60', 0.4, 0.75], shroud: ['#4c4e52', 0.36, 0.8], magazine: ['#262627', 0.52, 0], steel: ['#6a6c70', 0.3, 0.9], sights: ['#232324', 0.55, 0] } }],
    slots: GLOCK_SLOTS, start: '', kit: 'x300.h507c',
    views: [
      { id: 'whole', name: 'Whole pistol', at: [0.0925, -0.05, 0], span: 0.25, yaw: 2.8, pitch: 0.12 },
      { id: 'right', name: 'Right side', at: [0.0925, -0.05, 0], span: 0.25, yaw: -0.35, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [0.035, -0.066, 0], span: 0.13, yaw: 2.6, pitch: 0.08 },
      { id: 'sights', name: 'Sights', at: [0.06, 0.004, 0], span: 0.13, yaw: -1.1, pitch: 0.5 },
      { id: 'muzzle', name: 'Muzzle', at: [0.165, -0.008, 0], span: 0.09, yaw: -0.95, pitch: 0.2 },
    ],
    from: 'https://us.glock.com/products/commercial-firearms/pistols/g19-gen6', page: 'Glock',
  },
  {
    id: 'ddm4-v7', side: 'rifles', kind: 'Semi-auto', brand: 'Daniel Defense', name: 'DDM4 V7', about: 'A light 5.56 AR with a slim rail, a hammer forged barrel and rubber tread on the grip and stock.',
    files: ['ar-body-dd'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '16 in'], ['Weight', '6.2 lb as sold'], ['Twist', '1:7']] }],
    specs: [['Overall', '32 1/4 to 35 7/8 in as sold']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#232427', paint: ddm4('#5c5d61', 0.55, '#505154') },
      { id: 'milspec', name: 'Mil Spec+', swatch: '#5b4d3c', paint: ddm4('#655c51', 0.15) },
      { id: 'tornado', name: 'Tornado', swatch: '#63636f', paint: ddm4('#74777f', 0.15) },
    ],
    slots: AR_SLOTS, start: 'ddstock.ddgrip.mfr.ddfh',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.435, -0.055, 0], span: 0.96, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.33, -0.025, 0], span: 0.3, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.1, -0.045, 0], span: 0.3, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.34, -0.05, 0], span: 0.5, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.8, 0, 0], span: 0.2, yaw: -0.85, pitch: 0.2 },
    ],
    from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', page: 'Primary Arms',
  },
  {
    id: 'dd5-v4', side: 'rifles', kind: 'Semi-auto', brand: 'Daniel Defense', name: 'DD5 V4', about: 'The big brother of the DDM4 in 6.5 Creedmoor, with a longer receiver and four bolts holding the front on.',
    files: ['dd5v4-body', 'dd5v4-forend', 'dd5v4-stock', 'dd5v4-grip'], marks: [{ text: 'DD5 V4', x: 0.2555, y: 0.001, w: 0.03, h: 0.0048, side: -1, on: ['riser'], ink: '#a9aaac' }],
    sizeName: 'Barrel', shows: '18', sizes: [{ id: '18', name: '18 in', specs: [['Caliber', '6.5 Creedmoor'], ['Barrel', '18 in'], ['Twist', '1:8'], ['Overall', '35.38 to 39 in'], ['Weight', '8.6 lb']] }],
    specs: [['Magazines', 'SR-25 pattern']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#232427', paint: { ...ddm4('#5a5b5f', 0.55, '#505154'), hard: ['#55575a', 0.42, 0.65], steel: ['#5e5e5c', 0.42, 0.6], barrel: ['#5e5e5c', 0.42, 0.6], stainless: ['#b9b9b6', 0.28, 1], poly: ['#47494b', 0.66, 0] } },
    ],
    slots: DD5_SLOTS, start: 'dd5fh', kit: 'eagle.scout.axon.ngal.dd5fh.pmag20',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.47, -0.055, 0], span: 1.04, yaw: -0.3, pitch: 0.16 },
      { id: 'sight', name: 'Sight', at: [0.33, 0.07, 0], span: 0.32, yaw: 2.75, pitch: 0.2 },
      { id: 'action', name: 'Receiver', at: [0.35, -0.025, 0], span: 0.34, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.1, -0.045, 0], span: 0.3, yaw: 0.3, pitch: 0.12 },
      { id: 'front', name: 'Front', at: [0.71, 0.015, 0], span: 0.36, yaw: -0.6, pitch: 0.3 },
      { id: 'other', name: 'Left side', at: [0.47, -0.055, 0], span: 1.04, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.9, 0, 0], span: 0.18, yaw: 0.7, pitch: 0.2 },
    ],
    from: DD5, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'sr-15', side: 'rifles', kind: 'Semi-auto', brand: "Knight's Armament", name: 'SR-15 KS-4', about: 'A light 5.56 with controls on both sides and a slim M-LOK handguard.',
    files: ['sr15-body', 'sr15-guard', 'sr15-underrail', 'sr15-sling-socket'], hook: { at: [0.4987, -0.0005, -0.0205] },
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '16 in, cold hammer forged'], ['Twist', '1:7'], ['Weight', '6.62 lb'], ['Overall', '32.5 to 35.75 in']] }],
    specs: [['Barrel lining', 'Chrome'], ['Price', '$2,999.52']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#232427', paint: { riser: ['#525356', 0.48, 0.55], action: ['#6a696e', 0.44, 0.6], barrel: ['#55555a', 0.42, 0.65], knobs: ['#4c4c4f', 0.42, 0.6], studs: ['#5a5b5f', 0.32, 0.85], trigger: ['#55565a', 0.34, 0.8], steel: ['#6e6a66', 0.34, 0.85], poly: ['#4b4c4e', 0.62, 0], rubber: ['#434446', 0.8, 0], grip: ['#4e4e50', 0.76, 0], sights: ['#535154', 0.44, 0.7], coated: ['#505154', 0.6, 0.03] } },
    ],
    slots: SR15_SLOTS, start: 'slk.a2.kacfh', kit: 'slk.a2.pmag.mro.scout.claw.kacfh.micro',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.45, -0.055, 0], span: 1.05, yaw: -0.3, pitch: 0.16 },
      { id: 'sight', name: 'Sight', at: [0.32, 0.075, 0], span: 0.3, yaw: 2.75, pitch: 0.2 },
      { id: 'front', name: 'Front', at: [0.72, 0.02, 0], span: 0.34, yaw: -0.6, pitch: 0.3 },
      { id: 'action', name: 'Receiver', at: [0.33, -0.025, 0], span: 0.3, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.09, -0.035, 0], span: 0.3, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.45, -0.055, 0], span: 1.05, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.85, 0, 0], span: 0.24, yaw: 0.6, pitch: 0.2 },
    ],
    from: KNIGHTS, page: "Knight's Armament",
  },
  {
    id: 'urg-i', side: 'rifles', kind: 'Semi-auto', brand: 'Geissele', name: 'URGI Near Clone', about: 'Geissele\'s near clone of its military upper in Desert Dirt, on a plain black lower.',
    files: ['ar-body-urgi', 'rail-mk16-13'], hook: { at: [0.4924, 0.017, -0.016] },
    sizeName: 'Barrel', shows: '145', sizes: [{ id: '145', name: '14.5 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '14.5 in government profile, chrome lined'], ['Twist', '1:7'], ['Upper weight', '4 lb 3 oz']] }],
    specs: [['Handguard', 'Geissele MK16, 13.5 in, M-LOK'], ['Charging handle', 'Geissele Airborne'], ['Gas block', 'Super Compact']],
    finishName: 'Finish', finishes: [
      { id: 'ddc', name: 'Desert Dirt', swatch: '#a98a6e', paint: { ...arPaint('#505257'), coated: ['#b08d62', 0.4, 0.55] } },
    ],
    slots: URGI_SLOTS, start: 'sopmod.a2.sf4p', kit: 'sopmod.a2.pmag.exps3.g33.ngal.scout.axon.mvg.sf4p.vickers',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.42, -0.05, 0], span: 0.98, yaw: -0.3, pitch: 0.16 },
      { id: 'sight', name: 'Sight', at: [0.34, 0.075, 0], span: 0.32, yaw: 2.75, pitch: 0.2 },
      { id: 'front', name: 'Front', at: [0.67, 0.01, 0], span: 0.38, yaw: -0.6, pitch: 0.3 },
      { id: 'action', name: 'Receiver', at: [0.33, -0.02, 0], span: 0.34, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.11, -0.015, 0], span: 0.34, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.42, -0.05, 0], span: 0.98, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.8, 0, 0], span: 0.2, yaw: 0.6, pitch: 0.2 },
    ],
    from: URGI, page: 'Botach',
  },
  {
    id: 'spear', side: 'rifles', kind: 'Semi-auto', brand: 'SIG Sauer', name: 'MCX-SPEAR', about: 'The big 6.8 with a folding stock, a side handle and a rail that runs the whole top.',
    files: ['spear-body', 'spear-guard', 'spear-stock', 'spear-grip', 'spear-muzzle'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '6.8x51 mm'], ['Barrel', '16 in'], ['Twist', '1:7'], ['Weight', '9.2 lb']] }],
    specs: [['System', 'Short stroke piston'], ['Muzzle', 'Flash hider, 5/8x24']],
    finishName: 'Finish', finishes: [
      { id: 'coyote', name: 'Coyote', swatch: '#b08d5f', paint: { riser: ['#ad8f68', 0.48, 0.3], coated: ['#ae9270', 0.6, 0.03], grip: ['#866a4c', 0.76, 0], magazine: ['#9d8059', 0.5, 0.25], action: ['#68676a', 0.44, 0.6], knobs: ['#515357', 0.42, 0.6], hard: ['#6c6d74', 0.42, 0.7], barrel: ['#595a60', 0.42, 0.65], trigger: ['#4e4f54', 0.34, 0.8], poly: ['#5c5c62', 0.62, 0], rubber: ['#45484c', 0.8, 0], studs: ['#77767a', 0.32, 0.85], steel: ['#a59a86', 0.34, 0.85] } },
    ],
    slots: SPEAR_SLOTS, start: '', kit: 'eagle.scout.axon.ngal.claw.mag20',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.45, -0.05, 0], span: 1.05, yaw: -0.3, pitch: 0.16 },
      { id: 'sight', name: 'Sight', at: [0.33, 0.09, 0], span: 0.32, yaw: 2.75, pitch: 0.2 },
      { id: 'front', name: 'Front', at: [0.71, 0.03, 0], span: 0.36, yaw: -0.6, pitch: 0.3 },
      { id: 'action', name: 'Receiver', at: [0.35, -0.01, 0], span: 0.34, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.11, -0.015, 0], span: 0.34, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.45, -0.05, 0], span: 1.05, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.87, 0, 0], span: 0.24, yaw: 0.6, pitch: 0.2 },
    ],
    from: SPEAR, page: 'Primary Arms',
  },
  {
    id: 'scar-16s', side: 'rifles', kind: 'Semi-auto', brand: 'FN', name: 'SCAR 16S', about: 'A piston 5.56 with a one piece rail, a folding stock and M-LOK all the way around.',
    files: ['scar16-body', 'scar16-stock', 'scar16-grip', 'scar16-sling-socket'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16.25 in', specs: [['Caliber', '5.56x45 mm'], ['Barrel', '16.25 in'], ['Overall', '34.75 to 37.25 in'], ['Weight', '8.7 lb']] }],
    specs: [['System', 'Short stroke piston'], ['Stock', 'Folding, 6 positions']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2c2f', paint: { riser: ['#525356', 0.48, 0.55], poly: ['#4c4d50', 0.64, 0], grip: ['#4a4b4d', 0.76, 0], hard: ['#4a4b4e', 0.46, 0.6], rubber: ['#434447', 0.82, 0], magazine: ['#47484b', 0.44, 0.5], barrel: ['#55565a', 0.4, 0.7], bolt: ['#5f5850', 0.36, 0.8], action: ['#3c3d40', 0.44, 0.6], steel: ['#b4b0a8', 0.3, 0.95], knobs: ['#55565a', 0.42, 0.6], studs: ['#5a5b5f', 0.32, 0.85], screws: ['#66676b', 0.34, 0.85], trigger: ['#505154', 0.36, 0.8], sights: ['#4a4b4e', 0.46, 0.6] } },
      { id: 'fde', name: 'FDE', swatch: '#9a8261', paint: { riser: ['#9a8261', 0.48, 0.25], poly: ['#95815f', 0.64, 0], grip: ['#8b7757', 0.76, 0], hard: ['#4a4b4e', 0.46, 0.6], rubber: ['#434447', 0.82, 0], magazine: ['#47484b', 0.44, 0.5], barrel: ['#55565a', 0.4, 0.7], bolt: ['#5f5850', 0.36, 0.8], action: ['#3c3d40', 0.44, 0.6], steel: ['#b4b0a8', 0.3, 0.95], knobs: ['#55565a', 0.42, 0.6], studs: ['#5a5b5f', 0.32, 0.85], screws: ['#66676b', 0.34, 0.85], trigger: ['#505154', 0.36, 0.8], sights: ['#4a4b4e', 0.46, 0.6] } },
    ],
    slots: SCAR_SLOTS, start: 'fnsights.fnbrake', kit: 'exps3.fnsights.ngal.scout.axon.claw.fnbrake.fnmag',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.464, -0.05, 0], span: 1.05, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.37, -0.02, 0], span: 0.36, yaw: -0.4, pitch: 0.2 },
      { id: 'front', name: 'Front', at: [0.68, 0.01, 0], span: 0.38, yaw: -0.6, pitch: 0.3 },
      { id: 'stock', name: 'Stock', at: [0.12, -0.03, 0], span: 0.34, yaw: 0.3, pitch: 0.12 },
      { id: 'sight', name: 'Sight', at: [0.36, 0.085, 0], span: 0.32, yaw: 2.75, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.464, -0.05, 0], span: 1.05, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.88, 0, 0], span: 0.22, yaw: 0.6, pitch: 0.2 },
    ],
    from: SCAR, page: 'FN',
  },
  {
    id: 'ps90', side: 'rifles', kind: 'Semi-auto', brand: 'FN', name: 'PS90', about: 'A short 5.7 bullpup with the magazine lying along the top and the action behind your hand.',
    files: ['ps90-body', 'ps90-stock', 'ps90-rail'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '5.7x28 mm'], ['Barrel', '16 in'], ['Overall', '26.23 in'], ['Weight', '6.28 lb']] }],
    specs: [['Layout', 'Bullpup'], ['Rail', 'Picatinny']],
    finishName: 'Finish', finishes: [
      { id: 'fde', name: 'FDE', swatch: '#b8925f', paint: { coated: ['#b29a7a', 0.62, 0], hard: ['#434447', 0.6, 0.1], rail: ['#5d5f63', 0.46, 0.6], barrel: ['#6b6d71', 0.36, 0.8], action: ['#66686b', 0.42, 0.6], knobs: ['#3f4043', 0.5, 0.3], button: ['#3a3b3e', 0.6, 0], trigger: ['#38393b', 0.6, 0], screws: ['#3a3b3d', 0.36, 0.8], rubber: ['#3d3e40', 0.84, 0] } },
      { id: 'black', name: 'Matte black', swatch: '#2b2c2f', paint: { coated: ['#4b4c4f', 0.62, 0], hard: ['#434447', 0.6, 0.1], rail: ['#5d5f63', 0.46, 0.6], barrel: ['#6b6d71', 0.36, 0.8], action: ['#66686b', 0.42, 0.6], knobs: ['#3f4043', 0.5, 0.3], button: ['#3a3b3e', 0.6, 0], trigger: ['#38393b', 0.6, 0], screws: ['#3a3b3d', 0.36, 0.8], rubber: ['#3d3e40', 0.84, 0] } },
    ],
    slots: PS90_SLOTS, start: 'fnhider', kit: 'hs510c.fn57mag.fnhider',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.334, -0.01, 0], span: 0.78, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Top and magazine', at: [0.32, 0.045, 0], span: 0.36, yaw: -0.45, pitch: 0.4 },
      { id: 'stock', name: 'Stock', at: [0.14, -0.03, 0], span: 0.32, yaw: -0.4, pitch: 0.12 },
      { id: 'sight', name: 'Sight', at: [0.39, 0.1, 0], span: 0.3, yaw: 2.75, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.334, -0.01, 0], span: 0.78, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.63, 0, 0], span: 0.18, yaw: 0.6, pitch: 0.2 },
    ],
    from: PS90, page: 'FN',
  },
  {
    id: 'trg-42', side: 'rifles', kind: 'Bolt action', brand: 'Sako', name: 'TRG 42 A1', about: 'A Finnish precision rifle in .338, with a chassis, a folding stock and a long M-LOK front.',
    files: ['trg22-body', 'trg22-forend', 'trg22-stock'],
    sizeName: 'Barrel', shows: '20', sizes: [{ id: '20', name: '20 in', specs: [['Caliber', '.338 Lapua Magnum'], ['Barrel', '20 in (508 mm), cold hammer forged'], ['Overall', '40.2 in (1020 mm)'], ['Weight', '12.1 lb (5.5 kg)']] }],
    specs: [['Trigger', 'Two stage'], ['Muzzle thread', 'M18x1'], ['Metal', 'Phosphated']],
    finishName: 'Stock', finishes: [
      { id: 'black', name: 'Black', swatch: '#33353a', paint: { coated: ['#54575c', 0.5, 0.12], receiver: ['#4f5257', 0.42, 0.65], barrel: ['#45474b', 0.42, 0.65], steel: ['#45474b', 0.42, 0.65], stainless: ['#c9cbce', 0.28, 1], shroud: ['#5a5d61', 0.4, 0.7], handle: ['#5a5d61', 0.38, 0.75], knobs: ['#46484c', 0.42, 0.6], hard: ['#46484c', 0.46, 0.6], screws: ['#5a5c60', 0.34, 0.85], guard: ['#46484c', 0.46, 0.3], trigger: ['#46484c', 0.36, 0.8], grip: ['#484b50', 0.76, 0], poly: ['#484b50', 0.68, 0], pad: ['#4d5055', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], magazine: ['#4c4f53', 0.44, 0.5] } },
      { id: 'olive', name: 'Olive Drab Green', swatch: '#5b5a4b', paint: { coated: ['#625f4c', 0.5, 0.12], receiver: ['#4f5257', 0.42, 0.65], barrel: ['#45474b', 0.42, 0.65], steel: ['#45474b', 0.42, 0.65], stainless: ['#55565a', 0.28, 1], shroud: ['#5a5d61', 0.4, 0.7], handle: ['#5a5d61', 0.38, 0.75], knobs: ['#46484c', 0.42, 0.6], hard: ['#46484c', 0.46, 0.6], screws: ['#5a5c60', 0.34, 0.85], guard: ['#46484c', 0.46, 0.3], trigger: ['#46484c', 0.36, 0.8], grip: ['#484b50', 0.76, 0], poly: ['#484b50', 0.68, 0], pad: ['#4d5055', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], magazine: ['#4c4f53', 0.44, 0.5] } },
      { id: 'field', name: 'Field Drab', swatch: '#8f7350', paint: { coated: ['#8f7350', 0.5, 0.12], receiver: ['#4f5257', 0.42, 0.65], barrel: ['#45474b', 0.42, 0.65], steel: ['#45474b', 0.42, 0.65], stainless: ['#55565a', 0.28, 1], shroud: ['#5a5d61', 0.4, 0.7], handle: ['#5a5d61', 0.38, 0.75], knobs: ['#46484c', 0.42, 0.6], hard: ['#46484c', 0.46, 0.6], screws: ['#5a5c60', 0.34, 0.85], guard: ['#8f7350', 0.46, 0.3], trigger: ['#46484c', 0.36, 0.8], grip: ['#94795a', 0.76, 0], poly: ['#94795a', 0.68, 0], pad: ['#8a6d4e', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], magazine: ['#4c4f53', 0.44, 0.5] } },
    ],
    slots: TRG_SLOTS, start: 'cap', kit: 'zco.cap.box.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.51, -0.05, 0], span: 1.14, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.44, -0.02, 0], span: 0.36, yaw: -0.45, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.13, -0.06, 0], span: 0.38, yaw: -0.35, pitch: 0.12 },
      { id: 'front', name: 'Front', at: [0.76, 0, 0], span: 0.4, yaw: -0.5, pitch: 0.25 },
      { id: 'other', name: 'Left side', at: [0.51, -0.05, 0], span: 1.14, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.97, 0, 0], span: 0.22, yaw: 0.7, pitch: 0.2 },
    ],
    from: TRG, page: 'Sako',
  },
  {
    id: 'mrad', side: 'rifles', kind: 'Bolt action', brand: 'Barrett', name: 'MRAD', about: 'A long range rifle in .300 PRC, with a one piece upper, a folding stock and a rail from end to end.',
    files: ['mrad-body', 'mrad-stock', 'mrad-grip'],
    sizeName: 'Barrel', shows: '26', sizes: [{ id: '26', name: '26 in', specs: [['Caliber', '.300 PRC'], ['Barrel', '26 in fluted'], ['Twist', '1:8'], ['Overall', '49.4 in'], ['Weight', '13.4 lb']] }],
    specs: [['Top rail', '21.75 in, 10 MIL of tilt']],
    finishName: 'Cerakote', finishes: [
      { id: 'fde', name: 'Flat Dark Earth', swatch: '#a5967b', paint: { coated: ['#9d8f7a', 0.52, 0.12], barrel: ['#46484b', 0.4, 0.7], steel: ['#46484b', 0.42, 0.65], bolt: ['#4a4c4f', 0.3, 0.85], handle: ['#4a4c50', 0.42, 0.6], knobs: ['#4a4c50', 0.44, 0.55], hard: ['#4a4c50', 0.46, 0.55], screws: ['#5a5c60', 0.34, 0.85], grip: ['#484b4e', 0.76, 0], magazine: ['#484b4e', 0.62, 0.05], poly: ['#484b4e', 0.68, 0], pad: ['#505457', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], trigger: ['#c6c6c4', 0.28, 1] } },
      { id: 'tungsten', name: 'Tungsten Grey', swatch: '#77787b', paint: { coated: ['#77787b', 0.52, 0.12], barrel: ['#46484b', 0.4, 0.7], steel: ['#46484b', 0.42, 0.65], bolt: ['#4a4c4f', 0.3, 0.85], handle: ['#4a4c50', 0.42, 0.6], knobs: ['#4a4c50', 0.44, 0.55], hard: ['#4a4c50', 0.46, 0.55], screws: ['#5a5c60', 0.34, 0.85], grip: ['#484b4e', 0.76, 0], magazine: ['#484b4e', 0.62, 0.05], poly: ['#484b4e', 0.68, 0], pad: ['#505457', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], trigger: ['#c6c6c4', 0.28, 1] } },
      { id: 'black', name: 'Black', swatch: '#33353a', paint: { coated: ['#4f5155', 0.52, 0.12], barrel: ['#46484b', 0.4, 0.7], steel: ['#46484b', 0.42, 0.65], bolt: ['#4a4c4f', 0.3, 0.85], handle: ['#4a4c50', 0.42, 0.6], knobs: ['#4a4c50', 0.44, 0.55], hard: ['#4a4c50', 0.46, 0.55], screws: ['#5a5c60', 0.34, 0.85], grip: ['#484b4e', 0.76, 0], magazine: ['#484b4e', 0.62, 0.05], poly: ['#484b4e', 0.68, 0], pad: ['#505457', 0.66, 0], rubber: ['#3b3c3f', 0.82, 0], trigger: ['#c6c6c4', 0.28, 1] } },
    ],
    slots: MRAD_SLOTS, start: 'brake.shortrails', kit: 'zco.brake.box.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.628, -0.05, 0], span: 1.38, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.42, -0.02, 0], span: 0.4, yaw: -0.45, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.13, -0.045, 0], span: 0.34, yaw: -0.35, pitch: 0.12 },
      { id: 'front', name: 'Front', at: [0.8, 0, 0], span: 0.42, yaw: -0.5, pitch: 0.25 },
      { id: 'other', name: 'Left side', at: [0.628, -0.05, 0], span: 1.38, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.2, 0, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: MRAD, page: "Sportsman's Warehouse",
  },
  {
    id: 't3x-tact', side: 'rifles', kind: 'Bolt action', brand: 'Tikka', name: 'T3x TACT A1', about: 'A Finnish match rifle in a chassis, with a folding stock and a rail that runs the whole top.',
    files: ['taca1-body', 'taca1-forend', 'taca1-stock', 'taca1-grip'],
    sizeName: 'Barrel', shows: '20', sizes: [{ id: '20', name: '20 in', specs: [['Caliber', '.223, .260, .308 or 6.5 Creedmoor'], ['Barrel', '20 in (508 mm)'], ['Overall', '40.2 in (1022 mm)'], ['Weight', '9.3 to 10.1 lb (4.2 to 4.6 kg)']] }],
    specs: [['Muzzle thread', '5/8-24'], ['Handguard', 'M-LOK']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2c2f', paint: { coated: ['#4d5054', 0.52, 0.15], action: ['#4a4c50', 0.42, 0.65], bolt: ['#4a4c50', 0.34, 0.8], rail: ['#46484c', 0.46, 0.55], shroud: ['#45474b', 0.46, 0.5], knobs: ['#45474b', 0.44, 0.6], hard: ['#45474b', 0.46, 0.6], screws: ['#5a5c60', 0.34, 0.85], handle: ['#4e5054', 0.36, 0.75], barrel: ['#46494d', 0.42, 0.65], steel: ['#46494d', 0.4, 0.7], trigger: ['#c4c6c9', 0.24, 1], grip: ['#45484c', 0.78, 0], poly: ['#45484c', 0.64, 0], magazine: ['#45484c', 0.6, 0], pad: ['#434549', 0.74, 0], rubber: ['#404246', 0.84, 0] } },
    ],
    slots: TACT_SLOTS, start: 'cap', kit: 'ep5.cap.box.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.511, -0.05, 0], span: 1.14, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.44, -0.02, 0], span: 0.36, yaw: -0.45, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.13, -0.05, 0], span: 0.38, yaw: -0.35, pitch: 0.12 },
      { id: 'front', name: 'Front', at: [0.74, 0, 0], span: 0.4, yaw: -0.5, pitch: 0.25 },
      { id: 'other', name: 'Left side', at: [0.511, -0.05, 0], span: 1.14, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.97, 0, 0], span: 0.22, yaw: 0.7, pitch: 0.2 },
    ],
    from: TACT, page: 'Sako',
  },
  {
    id: 'sic', side: 'rifles', kind: 'Bolt action', brand: 'Seekins Precision', name: 'SIC', about: 'A magnum bolt gun that swaps calibers, with a carbon wrapped barrel and a folding stock.',
    files: ['sic-body', 'sic-stock', 'sic-grip'],
    sizeName: 'Barrel', shows: '26', sizes: [{ id: '26', name: '26 in', specs: [['Caliber', '.300 Norma, .338 Norma or .338 Lapua'], ['Barrel', '26 in, carbon wrapped'], ['Overall', '47 in, 37.5 in folded'], ['Weight', '15.5 lb']] }],
    specs: [['Action', '3 lug, 60 degree throw'], ['Trigger', 'TriggerTech Diamond, 2 stage'], ['Rail', '20 MOA'], ['Handguard', 'M-LOK on three sides, full length ARCA'], ['Price', '$8,900']],
    finishName: 'Finish', finishes: [
      { id: 'fde', name: 'FDE', swatch: '#a08a6c', paint: { coated: ['#a18a69', 0.5, 0.12], stainless: ['#c4c4c6', 0.24, 1], knobs: ['#3c3d40', 0.44, 0.6], steel: ['#77787c', 0.3, 0.9], handle: ['#505155', 0.36, 0.8], hard: ['#5a5b5e', 0.42, 0.7], screws: ['#63666b', 0.34, 0.85], trigger: ['#46474a', 0.36, 0.8], magazine: ['#48494c', 0.46, 0.5], poly: ['#4c4d50', 0.62, 0], grip: ['#4a4a4b', 0.8, 0], rubber: ['#4e4d4c', 0.82, 0] } },
    ],
    slots: SIC_SLOTS, start: 'cap', kit: 'zco.quiet.box.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.65, -0.045, 0], span: 1.7, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.42, -0.025, 0], span: 0.4, yaw: -0.45, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.13, -0.05, 0], span: 0.38, yaw: 0.3, pitch: 0.12 },
      { id: 'front', name: 'Carbon barrel', at: [1.05, -0.005, 0], span: 0.34, yaw: -0.4, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.42, -0.04, 0], span: 0.8, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.21, 0, 0], span: 0.24, yaw: -0.75, pitch: 0.2 },
    ],
    from: SIC, page: 'Seekins',
  },
  {
    id: 'at-x', side: 'rifles', kind: 'Bolt action', brand: 'Accuracy International', name: 'AT-X', about: 'A competition bolt action from England, built for PRS style matches on a one piece aluminum chassis.',
    files: ['atx'],
    sizeName: 'Barrel', shows: '24', sizes: [{ id: '24', name: '24 in', specs: [['Caliber', '6.5 Creedmoor'], ['Barrel', '24 in'], ['Overall', '42 3/4 in'], ['Weight', '13.1 lb'], ['Magazine', '10']] }],
    specs: [['Length of pull', '12.6 in and up, 2.15 in of travel'], ['Forend', '17 1/2 in'], ['Rail', '20 MOA'], ['Trigger', '1 1/2 to 2 3/4 lb']],
    finishName: 'Chassis', finishes: [
      { id: 'red', name: 'Red', swatch: '#b84542', paint: chassis('#b23c36') },
      { id: 'black', name: 'Black', swatch: '#1d1e20', paint: chassis('#47484b') },
      { id: 'pale', name: 'Pale brown', swatch: '#b09a80', paint: chassis('#a08c74') },
      { id: 'earth', name: 'Dark earth', swatch: '#664d35', paint: chassis('#6a553f') },
      { id: 'blue', name: 'Blue', swatch: '#3e6d97', paint: chassis('#2f5f8a') },
    ],
    slots: [matchScopes([0.432, 0.0561, 0])],
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.543, -0.05, 0], span: 1.2, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.4, -0.025, 0], span: 0.34, yaw: -0.4, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.12, -0.045, 0], span: 0.34, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.4, -0.05, 0], span: 0.7, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.03, 0, 0], span: 0.2, yaw: -0.85, pitch: 0.2 },
    ],
    from: 'https://cdn.shopify.com/s/files/1/0358/7913/files/AI_AT-X_datasheet_v3.pdf', page: 'Accuracy International',
  },
  {
    id: 'prs', side: 'rifles', kind: 'Bolt action', brand: 'Bergara', name: 'Premier in an MDT chassis', about: 'A match rifle put together part by part: a heavy stainless barrel, a metal chassis and a big brake.',
    files: ['prs'],
    sizeName: 'Caliber', shows: '65', sizes: [{ id: '65', name: '6.5 Creedmoor', specs: [['Caliber', '6.5 Creedmoor']] }],
    specs: [['Barreled action', 'Bergara Premier, No. 7'], ['Barrel', '26 in, 416 stainless, 1:8'], ['Trigger', 'TriggerTech Diamond'], ['Rail', 'Bergara, 20 MOA'], ['Chassis', 'MDT ACC Premier Gen2'], ['Muzzle', 'APA Fat Bastard, 5/8-24']],
    finishName: 'Chassis', finishes: [
      { id: 'black', name: 'Black', swatch: '#75767a', paint: build('#8b8c90') },
      { id: 'fde', name: 'Flat dark earth', swatch: '#8d7760', paint: build('#8d7760') },
      { id: 'green', name: 'Charcoal green', swatch: '#4c5148', paint: build('#565c51') },
    ],
    slots: [matchScopes([0.46, 0.0582, 0]), { id: 'bipod', name: 'Bipod', spot: [0.86, -0.0369, 0], look: 'whole', parts: [bipod([0.86, -0.0369, 0])] }], start: '', kit: 'ep5.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.64, -0.045, 0], span: 1.4, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.44, -0.02, 0], span: 0.38, yaw: -0.45, pitch: 0.24 },
      { id: 'stock', name: 'Stock', at: [0.12, -0.065, 0], span: 0.36, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.42, -0.05, 0], span: 0.8, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.23, 0, 0], span: 0.2, yaw: -0.85, pitch: 0.22 },
    ],
    from: 'https://bpioutdoors.com/premier-barreled-action-7-contour/', page: 'Bergara',
  },
  {
    id: 'rpr', side: 'rifles', kind: 'Bolt action', brand: 'Ruger', name: 'Precision Rifle', about: 'A long range bolt action built like a machine, with a folding stock and an eight sided handguard.',
    files: ['rpr'],
    sizeName: 'Barrel', shows: '24', sizes: [{ id: '24', name: '24 in', specs: [['Caliber', '6.5 Creedmoor'], ['Barrel', '24 in'], ['Overall', '47 1/4 in'], ['Weight', '12 1/2 lb'], ['Magazine', '10']] }],
    specs: [['Length of pull', '12 to 15 1/2 in'], ['Folded', '35.6 in'], ['Handguard', '15 in, M-LOK slots'], ['Rail', '20 MOA']],
    finishName: 'Finish', finishes: [
      { id: 'bronze', name: 'Smoked bronze', swatch: '#a08b74', paint: { receiver: ['#5e5f62', 0.46, 0.5], riser: ['#54565b', 0.46, 0.5], barrel: ['#5a5b5e', 0.42, 0.6], knobs: ['#515255', 0.42, 0.55], studs: ['#5a5b5f', 0.34, 0.85], steel: ['#7c7d7f', 0.3, 1], polished: ['#a3a3a0', 0.3, 0.9], magazine: ['#444547', 0.6, 0.05], grip: ['#414244', 0.74, 0], pad: ['#444548', 0.62, 0], rubber: ['#3e3f41', 0.78, 0] } },
    ],
    slots: [matchScopes([0.433, 0.0582, 0]), { id: 'bipod', name: 'Bipod', spot: [0.8, -0.0278, 0], look: 'whole', parts: [bipod([0.8, -0.0278, 0])] }], start: '', kit: 'ep5.bipod',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.6, -0.055, 0], span: 1.3, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.42, -0.03, 0], span: 0.36, yaw: -0.45, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.14, -0.06, 0], span: 0.36, yaw: 0.3, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.42, -0.05, 0], span: 0.7, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.14, 0, 0], span: 0.2, yaw: -0.85, pitch: 0.2 },
    ],
    from: 'https://ruger.com/products/precisionRifle/specSheets/18095.html', page: 'Ruger',
  },
  {
    id: 'm4', side: 'shotguns', kind: 'Semi-auto', brand: 'Benelli', name: 'M4 Tactical', about: 'The semi-auto 12 gauge with a pistol grip stock, ghost ring sights and a rail on top.',
    files: ['benellim4-body', 'benellim4-stock', 'benellim4-forend', 'benellim4-rail'],
    sizeName: 'Barrel', shows: '185', sizes: [{ id: '185', name: '18.5 in', specs: [['Gauge', '12, 3 in'], ['Barrel', '18.5 in'], ['Overall', '40 in'], ['Weight', '7.8 lb'], ['Capacity', '5+1']] }],
    specs: [['Length of pull', '14 3/8 in']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2a2b2d', paint: { receiver: ['#4c4d50', 0.46, 0.55], barrel: ['#55565a', 0.42, 0.65], bolt: ['#5a5b5e', 0.32, 0.9], handle: ['#5c5d60', 0.32, 0.9], steel: ['#5a5b5e', 0.36, 0.85], guard: ['#4a4b4e', 0.5, 0.4], trigger: ['#4e4f52', 0.4, 0.7], shroud: ['#4a4b4e', 0.44, 0.6], knobs: ['#5e5f62', 0.4, 0.7], studs: ['#5e5f62', 0.34, 0.85], screws: ['#5e5f62', 0.34, 0.85], sights: ['#4c4d50', 0.46, 0.6], rail: ['#4c4d50', 0.48, 0.6], poly: ['#4a4b4d', 0.66, 0], grip: ['#434446', 0.78, 0], pad: ['#3e3f41', 0.8, 0] } },
    ],
    slots: [
      { id: 'optic', name: 'Optic', spot: [0.48, 0.03, 0], top: true, look: 'action', parts: [
        { id: 'mrolow', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on Trijicon\'s low mount', files: [{ file: 'mro-low', at: [0.1, 0.0256 - 0.0307, 0] }], from: 'https://www.trijicon.com/products/details/mro-c-2200050', specs: [['Sight', 'Trijicon MRO HD, 1x25, 2 MOA dot in a 68 MOA circle, 4.6 oz']] },
        { id: 'hs510c', name: 'Holosun HS510C', about: 'Wide open red dot with a solar cell, on a quick release mount', files: [{ file: 'hs510c', at: [0.115, 0.0256 - 0.0307, 0] }], from: 'https://www.holosun.com/products/hs510c', specs: [['Sight', 'Holosun HS510C, 1x, 4.94 oz']] },
      ] },
      { id: 'irons', name: 'Iron sights', spot: [0.38, 0.018, 0], top: true, look: 'action', parts: [
        { id: 'ghost', name: 'Ghost ring sights', about: 'A big ring at the back and a blade with a dot in front', files: [{ file: 'benellim4-rear' }, { file: 'benellim4-front' }], from: M4, specs: [['Sights', 'Ghost ring rear, blade front']] },
      ] },
    ], start: 'ghost', kit: 'mrolow.ghost',
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.51, -0.07, 0], span: 1.15, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.44, -0.015, 0], span: 0.32, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.19, -0.08, 0], span: 0.4, yaw: -0.5, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.66, -0.02, 0], span: 0.34, yaw: -0.4, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.51, -0.07, 0], span: 1.15, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.97, -0.01, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: M4, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'sxp', side: 'shotguns', kind: 'Pump', brand: 'Winchester', name: 'SXP Defender', about: 'A light 12 gauge pump with an 18 inch barrel, a ribbed fore end and a red line down the receiver.',
    files: ['sxp-body'],
    sizeName: 'Barrel', shows: '18', sizes: [{ id: '18', name: '18 in', specs: [['Gauge', '12, 3 in chamber'], ['Barrel', '18 in, Invector-Plus'], ['Overall', '38.5 in'], ['Weight', '6 lb 8 oz'], ['Capacity', '5, 2 3/4 in shells']] }],
    specs: [['Receiver', 'Aluminum'], ['Sight', 'Brass bead']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Matte black', swatch: '#2b2c2f', paint: { receiver: ['#4f5054', 0.5, 0.5], barrel: ['#525357', 0.44, 0.65], bolt: ['#4a4b4f', 0.32, 0.85], steel: ['#55555a', 0.4, 0.7], guard: ['#47484b', 0.6, 0.05], trigger: ['#47484b', 0.5, 0.2], shroud: ['#505154', 0.46, 0.6], knobs: ['#47484b', 0.46, 0.5], studs: ['#66666b', 0.34, 0.85], poly: ['#4a4b4e', 0.68, 0], pad: ['#3f4043', 0.84, 0], orange: ['#d3222b', 0.42, 0], bead: ['#d8d6d2', 0.34, 0], brass: ['#c79a45', 0.24, 1] } },
    ],
    slots: SXP_SLOTS, start: 'fixed.ribbed', kit: 'fixed.ribbed',
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.489, -0.05, 0], span: 1.09, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.42, -0.02, 0], span: 0.34, yaw: -0.4, pitch: 0.22 },
      { id: 'stock', name: 'Stock', at: [0.16, -0.06, 0], span: 0.38, yaw: -0.4, pitch: 0.12 },
      { id: 'front', name: 'Fore end', at: [0.73, -0.02, 0], span: 0.34, yaw: -0.5, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.489, -0.05, 0], span: 1.09, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.92, -0.01, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: SXP, page: 'Winchester',
  },
  {
    id: 'b1301', side: 'shotguns', kind: 'Semi-auto', brand: 'Beretta', name: '1301 Tactical Mod 2', about: 'A light and quick semi-auto 12 gauge with a pistol grip stock, a short rail and a full length tube.',
    files: ['b1301-body', 'b1301-stock', 'b1301-forend', 'b1301-rail'],
    sizeName: 'Barrel', shows: '185', sizes: [{ id: '185', name: '18.5 in', specs: [['Gauge', '12, 3 in'], ['Barrel', '18.5 in'], ['Overall', '37.8 in'], ['Weight', '6.7 lb'], ['Capacity', '7+1']] }],
    specs: [['Length of pull', '13 in']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#2a2b2d', paint: { receiver: ['#505155', 0.48, 0.5], barrel: ['#55565a', 0.42, 0.65], bolt: ['#5a5b5e', 0.32, 0.9], handle: ['#5c5d60', 0.32, 0.9], rail: ['#4c4d50', 0.46, 0.6], sights: ['#4c4d50', 0.46, 0.6], hard: ['#4c4d50', 0.46, 0.55], knobs: ['#5a5b5e', 0.42, 0.6], screws: ['#5a5b5e', 0.34, 0.85], studs: ['#5a5b5e', 0.34, 0.85], guard: ['#4a4b4e', 0.6, 0.05], poly: ['#4a4b4e', 0.68, 0], grip: ['#434447', 0.78, 0], rubber: ['#3c3d3f', 0.82, 0], trigger: ['#85868a', 0.36, 0.8], stainless: ['#b9b9b6', 0.28, 1], steel: ['#6a6b6e', 0.32, 0.9], bead: ['#f2f2ee', 0.3, 0] } },
    ],
    slots: B1301_SLOTS, start: 'ghost.tubeclamp', kit: 'mrolow.ghost.tubeclamp',
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.48, -0.06, 0], span: 1.07, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.43, -0.015, 0], span: 0.32, yaw: -0.4, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.16, -0.07, 0], span: 0.4, yaw: -0.35, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.68, -0.02, 0], span: 0.38, yaw: -0.5, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.48, -0.06, 0], span: 1.07, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.92, -0.005, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: B1301, page: 'Sportsman\'s Warehouse',
  },
  {
    id: '590a1', side: 'shotguns', kind: 'Pump', brand: 'Mossberg', name: '590A1 Tactical', about: 'A heavy walled 12 gauge pump that holds nine, Parkerized all over.',
    files: ['mossberg590-body', 'mossberg590-forend'],
    sizeName: 'Barrel', shows: '20', sizes: [{ id: '20', name: '20 in', specs: [['Gauge', '12, 3 in'], ['Barrel', '20 in, heavy wall'], ['Weight', '7.25 lb'], ['Capacity', '8+1']] }],
    specs: [['Choke', 'Cylinder bore'], ['Sights', 'Bead']],
    finishName: 'Finish', finishes: [
      { id: 'park', name: 'Parkerized', swatch: '#3a3b3e', paint: { receiver: ['#55565b', 0.6, 0.5], barrel: ['#5b5a59', 0.58, 0.55], shroud: ['#505155', 0.56, 0.55], bolt: ['#4e4f52', 0.4, 0.8], action: ['#4e4f52', 0.44, 0.7], steel: ['#58585a', 0.4, 0.8], guard: ['#4c4d51', 0.56, 0.3], trigger: ['#505155', 0.4, 0.7], studs: ['#5e5f62', 0.34, 0.85], screws: ['#5e5f62', 0.34, 0.85], hard: ['#505256', 0.5, 0.55], poly: ['#4a4c4f', 0.68, 0], grip: ['#46484a', 0.78, 0], pad: ['#404143', 0.8, 0], brass: ['#b08d4a', 0.26, 1] } },
    ],
    slots: M590_SLOTS, start: 'six', kit: 'six.vented',
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.56, -0.07, 0], span: 1.1, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Receiver', at: [0.42, -0.02, 0], span: 0.32, yaw: 2.75, pitch: 0.2 },
      { id: 'stock', name: 'Stock', at: [0.2, -0.07, 0], span: 0.36, yaw: 2.7, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.71, -0.02, 0], span: 0.36, yaw: 2.75, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.56, -0.07, 0], span: 1.1, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.98, -0.01, 0], span: 0.2, yaw: 0.7, pitch: 0.2 },
    ],
    from: M590, page: 'Sportsman\'s Warehouse',
  },
  {
    id: 'apex', side: 'bows', kind: 'Hunting compound', brand: 'Mathews', name: 'ARC Apex', about: 'A light hunting bow with a riser that looks grown instead of cut.',
    files: ['apex32'],
    sizeName: 'Length', shows: '32',
    sizes: ([[28, '6', 347, '3.94'], [32, '6', 346, '4.2'], [35, '6.75', 337, '4.63']] as const).map(([inches, brace, speed, pounds]) => ({
      id: `${inches}`, name: `${inches}`, specs: [['Axle to axle', `${inches} in`], ['Brace height', `${brace} in`], ['Speed', `${speed} fps`], ['Weight', `${pounds} lb`]] as const,
    })),
    specs: [],
    finishName: 'Riser color',
    finishes: ([['sage', 'Sage', '#9a9c84'], ['black', 'Black', '#26282a'], ['brown', 'Brown', '#6a5038'], ['green', 'Green', '#4b5238'], ['shale', 'Shale', '#77787a']] as const).map(([id, name, color]) => ({
      id, name, swatch: color, paint: { riser: [color, 0.5, 0.15], limbs: [color, 0.45, 0] } as Record<string, Paint>,
    })),
    slots: APEX_SLOTS, start: '',
    views: [
      { id: 'whole', name: 'Whole bow', at: [-0.08, 0, 0], span: 1.06, yaw: -0.55, pitch: 0.1, tall: true },
      { id: 'cam', name: 'Cam', at: [-0.02, 0.4, 0], span: 0.27, yaw: -0.4, pitch: 0.12 },
      { id: 'riser', name: 'Riser', at: [-0.13, 0.24, 0], span: 0.4, yaw: 0.55, pitch: 0.12 },
      { id: 'sight', name: 'Sight', at: [-0.17, 0.09, 0], span: 0.3, yaw: 0.75, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [-0.06, -0.04, 0], span: 0.34, yaw: -0.5, pitch: 0.14 },
      { id: 'front', name: 'Damper', at: [-0.15, -0.3, 0], span: 0.32, yaw: 0.55, pitch: 0.05 },
    ],
    from: 'https://lancasterarchery.com/blogs/product-reviews/review-primes-2027-lineup', page: 'Lancaster Archery',
  },
  {
    id: 'title', side: 'bows', kind: 'Target compound', brand: 'Mathews', name: 'Title', about: 'A long, steady target bow with an open truss riser.',
    files: ['title36'],
    sizeName: 'Length', shows: '36',
    sizes: [bow('34', 34, '6.5', '24.5 to 30', '50, 55, 60 or 65', 332, '4.38'), bow('36', 36, '6.5', '25 to 30.5', '50 to 70', 333, '4.49'), bow('38', 38, '7', '26 to 31.5', '50 to 70', 330, '4.56'), bow('40', 40, '7.5', '27 to 32.5', '50 to 70', 322, '4.69')],
    specs: [['Let-off', '70, 75 or 80%'], ['Price', '$2,129']],
    finishName: 'Riser color',
    finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2d30', paint: {} },
      { id: 'white', name: 'White', swatch: '#e9e9e6', paint: title('#deded9', 0.4, 0) },
      { id: 'red', name: 'Metallic Red', swatch: '#a3121f', paint: title('#a30f1d', 0.34) },
      { id: 'teal', name: 'Deep Teal', swatch: '#0f5a63', paint: title('#0c5560', 0.36) },
      { id: 'green', name: 'Electric Green', swatch: '#6fc21e', paint: title('#5fb815', 0.36, 0.6) },
      { id: 'purple', name: 'Purple', swatch: '#54258f', paint: title('#4c1f88', 0.34) },
      { id: 'mint', name: 'Mint', swatch: '#9fdcc4', paint: title('#8fd4b9', 0.42, 0.2) },
      { id: 'bronze', name: 'Bronze', swatch: '#a8671f', paint: title('#a8671f', 0.36, 0.85) },
    ],
    slots: TITLE_SLOTS, start: '',
    views: [
      { id: 'whole', name: 'Whole bow', at: [-0.07, 0, 0], span: 1.16, yaw: -0.55, pitch: 0.1, tall: true },
      { id: 'cam', name: 'Cam', at: [-0.05, 0.43, 0], span: 0.32, yaw: -0.4, pitch: 0.12 },
      { id: 'riser', name: 'Riser', at: [-0.13, 0.2, 0], span: 0.36, yaw: 0.6, pitch: 0.12 },
      { id: 'grip', name: 'Grip', at: [-0.08, -0.06, 0], span: 0.36, yaw: -0.5, pitch: 0.14 },
      { id: 'front', name: 'Weight', at: [-0.15, -0.31, 0], span: 0.3, yaw: 0.55, pitch: 0.05 },
    ],
    from: 'https://mathewsinc.com/pages/title',
  },
  {
    id: 'grizzly', side: 'bows', kind: 'Recurve', brand: 'Bear', name: 'Grizzly', about: 'A one piece hunting recurve with a shedua riser and black fiberglass limbs.',
    files: ['grizzly', 'grizzly-riser'],
    sizeName: 'Length', shows: '58', sizes: [wooden(58, 55, '$499.99')],
    specs: [['Riser', 'Shedua'], ['Limbs', 'Maple core']],
    finishName: 'Finish', finishes: asMade, slots: kodiak(-0.168), start: '',
    views: [
      { id: 'whole', name: 'Whole bow', at: [-0.13, 0, 0], span: 1.5, yaw: -0.6, pitch: 0.06, tall: true },
      { id: 'riser', name: 'Riser', at: [-0.21, 0, 0], span: 0.42, yaw: -0.45, pitch: 0.12 },
      { id: 'grip', name: 'Grip', at: [-0.22, -0.03, 0], span: 0.24, yaw: 0.5, pitch: 0.2 },
      { id: 'tip', name: 'Tip', at: [-0.02, 0.61, 0], span: 0.22, yaw: 0.85, pitch: 0.05 },
    ],
    from: 'https://www.3riversarchery.com/bear-grizzly-recurve-bow.html', page: '3Rivers Archery',
  },
  {
    id: 'montana', side: 'bows', kind: 'Longbow', brand: 'Bear', name: 'Montana', about: 'A slim traditional longbow with a black riser and a leather wrapped grip.',
    files: ['montana'],
    sizeName: 'Length', shows: '64', sizes: [wooden(64, 61, '$529.99')],
    specs: [['Riser', 'Black maple or phenolic'], ['Limbs', 'White maple core'], ['Grip', 'Leather']],
    finishName: 'Finish', finishes: asMade, slots: kodiak(-0.213, '-long'), start: '',
    views: [
      { id: 'whole', name: 'Whole bow', at: [-0.13, 0, 0], span: 1.66, yaw: -0.7, pitch: 0.06, tall: true },
      { id: 'grip', name: 'Grip', at: [-0.21, -0.02, 0], span: 0.36, yaw: -0.5, pitch: 0.14 },
      { id: 'tip', name: 'Tip', at: [-0.03, 0.7, 0], span: 0.2, yaw: 0.8, pitch: 0.05 },
    ],
    from: 'https://www.3riversarchery.com/bear-montana-longbow.html', page: '3Rivers Archery',
  },
  {
    id: 'atf-ex', side: 'bows', kind: 'Olympic recurve', brand: 'WIAWIS', name: 'ATF-EX', about: 'The kind of bow they shoot at the Olympics: a machined aluminum riser with limbs that come off.',
    files: ['atfex'],
    sizeName: 'Length', shows: '68', sizes: [{ id: '68', name: '68', specs: [['Length', '68 in with medium limbs'], ['Riser', '25 in'], ['Riser weight', '1,360 g']] }],
    specs: [['Made of', 'Machined aluminum'], ['Limb fitting', 'ILF'], ['Dampers', 'Two, in the riser']],
    finishName: 'Riser color', finishes: ([
      ['graphite', 'Graphite black', '#3c3d40', 0.42, 0.75], ['silver', 'Metallic silver', '#8b8279', 0.46, 0.85], ['sonic', 'Sonic red', '#b41e28', 0.48, 0.7], ['heat', 'Heat blue', '#1a4fb0', 0.48, 0.75], ['turkey', 'Turkey green', '#12594f', 0.48, 0.75],
      ['violet', 'Mystic violet', '#5b2a86', 0.48, 0.75], ['tuscan', 'Tuscan red', '#86191f', 0.5, 0.75], ['hunter', 'Hunter green', '#3a4540', 0.42, 0.7], ['midnight', 'Midnight blue', '#28365f', 0.48, 0.75],
      ['burgundy', 'Burgundy red', '#a80f18', 0.2, 0.2], ['steel', 'Satin steel blue', '#4f6180', 0.36, 0.3], ['pink', 'Mute pink', '#cf8783', 0.34, 0.15], ['white', 'White', '#ececea', 0.3, 0],
    ] as const).map(([id, name, color, rough, metal]) => ({ id, name, swatch: color, paint: { riser: [color, rough, metal], limbs: ['#17181a', 0.22, 0, 1], core: ['#2a2b2d', 0.5, 0], tips: ['#101112', 0.3, 0], grip: ['#4a4b4d', 0.72, 0], pad: ['#1c1d1f', 0.5, 0], magazine: ['#1d1e20', 0.45, 0.1], rods: ['#1b1c1e', 0.6, 0], steel: ['#a5a6a8', 0.24, 1], knobs: ['#3a3b3e', 0.4, 0.8] } as Record<string, Paint> })),
    slots: ATF_SLOTS, start: '',
    views: [
      { id: 'whole', name: 'Whole bow', at: [-0.11, 0, 0], span: 1.8, yaw: -0.7, pitch: 0.06, tall: true },
      { id: 'riser', name: 'Riser', at: [-0.2, -0.015, 0], span: 0.74, yaw: -0.7, pitch: 0.04, tall: true },
      { id: 'pocket', name: 'Limb bolt', at: [-0.2, 0.225, 0], span: 0.24, yaw: -0.8, pitch: 0.1 },
      { id: 'sight', name: 'Sight', at: [-0.35, 0.05, 0], span: 0.42, yaw: 2.6, pitch: 0.14 },
      { id: 'grip', name: 'Grip', at: [-0.21, -0.03, 0], span: 0.24, yaw: -0.5, pitch: 0.12 },
      { id: 'tip', name: 'Limb tip', at: [-0.03, 0.75, 0], span: 0.22, yaw: 0.8, pitch: 0.05 },
    ],
    from: 'https://bogensportshop.eu/en/recurve/handles/wiawis-win-win-handle-atf-ex-25.html', page: 'Bogensportshop',
  },
  {
    id: 'revx', side: 'bows', kind: 'Crossbow', brand: 'Excalibur', name: 'RevX', about: 'A recurve crossbow with no cams or cables, in camo, shown cocked with a bolt on the rail.',
    files: ['revx-stock', 'revx-metal'],
    marks: [{ text: 'REVX', x: 0.4, y: -0.0185, w: 0.05, h: 0.0095, side: 1, on: ['receiver'], ink: '#b9bbc0' }, { text: 'REVX', x: 0.4, y: -0.0185, w: 0.05, h: 0.0095, side: -1, on: ['receiver'], ink: '#b9bbc0' }],
    sizeName: 'Speed', shows: '400', sizes: [{ id: '400', name: '400 fps', specs: [['Speed', '400 fps'], ['Overall', '33 in'], ['Weight', '7 lb bare, 9 lb dressed'], ['Effort to cock', '16 lb with the crank']] }],
    specs: [['Limbs', 'Recurve, no cams'], ['Cocking', 'Built in crank, handle in the butt']],
    finishName: 'Finish', finishes: [
      { id: 'camo', name: 'Woodland camo', swatch: '#7d654e', paint: { riser: ['#454546', 0.38, 0.6], receiver: ['#424243', 0.42, 0.55], knobs: ['#3a3b3e', 0.46, 0.4], rubber: ['#333438', 0.7, 0], strings: ['#77777a', 0.7, 0], orange: ['#e6d400', 0.42, 0], pale: ['#eeeeec', 0.3, 0], rods: ['#3a3b3d', 0.42, 0.1], studs: ['#5a5b60', 0.32, 0.9] } },
    ],
    slots: [{ id: 'scope', name: 'Optic', spot: [0.345, 0.03, 0], top: true, parts: [{ id: 'overwatch', name: 'Overwatch', about: 'The black 30 mm scope from the maker\'s package', from: 'https://excaliburcrossbow.com/product/bows/revx/', files: [{ file: 'overwatch' }], specs: [['Tube', '30 mm']] }] }],
    views: [
      { id: 'whole', name: 'Whole crossbow', at: [0.43, -0.02, 0], span: 1.04, yaw: -0.55, pitch: 0.42 },
      { id: 'side', name: 'Right side', at: [0.42, -0.04, 0], span: 0.94, yaw: 0, pitch: 0.06 },
      { id: 'top', name: 'From above', at: [0.42, 0, 0], span: 0.96, yaw: 0, pitch: 1.45 },
      { id: 'limbs', name: 'Limbs', at: [0.67, 0, 0.03], span: 0.56, yaw: -0.8, pitch: 0.4 },
      { id: 'grip', name: 'Stock', at: [0.35, -0.06, 0], span: 0.4, yaw: -0.4, pitch: 0.16 },
    ],
    from: 'https://excaliburcrossbow.com/product/bows/revx/', page: 'Excalibur',
  },
];

// one door of the rack, sorted into its kinds. kinds come in the order set above, and one with nothing in it stays out
export function kindsOf(side: Side): [kind: string, items: Item[]][] {
  const kinds = new Map<string, Item[]>(SIDES.find((x) => x.id === side)!.kinds.map((k) => [k, []]));
  for (const i of ITEMS) if (i.side === side) kinds.set(i.kind, [...(kinds.get(i.kind) ?? []), i]);
  return [...kinds].filter(([, items]) => items.length > 0);
}
// what kind of thing it is in words, like semi-auto rifle
export const kindName = (i: Item) => [i.kind, SIDES.find((x) => x.id === i.side)!.one].filter(Boolean).join(' ');

// parts that need the same room on the rifle
export const clash = (a: Extra, b: Extra) => !!a.not?.includes(b.id) || !!b.not?.includes(a.id);
// how a part looks and what it says next to everything else that's on
export const beside = (e: Extra, extras: readonly Extra[]) => (e.with && extras.some((x) => e.with!.ids.includes(x.id)) ? e.with : e);

// what someone has put together
export type Build = { item: string; size: string; finish: string; extra: string };
// one part for every spot: the one that's named, or what came on it when the spot can't be empty
const chosen = (item: Item, extra: string): Extra[] => {
  const ids = extra.split('.'), first = (item.start ?? '').split('.');
  const on: Extra[] = item.slots.flatMap((s) => { const p = s.parts.find((x) => ids.includes(x.id)) ?? (s.needs && (s.parts.find((x) => first.includes(x.id)) ?? s.parts[0])); return p ? [p] : []; });
  // two parts that need the same room can't both stay, the first one wins
  return on.reduce<Extra[]>((kept, p) => (kept.some((k) => clash(k, p)) ? kept : [...kept, p]), []);
};
export const startBuild = (item: Item): Build => ({ item: item.id, size: item.shows, finish: item.finishes[0].id, extra: extraIds(chosen(item, item.start ?? '')) });
export const extraIds = (list: readonly Extra[]) => list.map((e) => e.id).join('.');

// a link that names nothing we know starts from scratch
function readExtra(item: Item, text: string | null): string {
  if (text === 'none') return extraIds(chosen(item, ''));
  const known = (text ?? '').split('.').some((id) => item.slots.some((s) => s.parts.some((p) => p.id === id)));
  return known ? extraIds(chosen(item, text!)) : startBuild(item).extra;
}

// reads a build out of a link. anything that isn't on the rack falls back to something that is
export function readBuild(text: string): Build {
  const q = new URLSearchParams(text.replace(/^#/, ''));
  const item = ITEMS.find((i) => i.id === q.get('item')) ?? ITEMS[0], start = startBuild(item);
  const pick = (list: readonly { id: string }[], id: string | null, other: string) => (list.some((x) => x.id === id) ? id! : other);
  return { item: item.id, size: pick(item.sizes, q.get('size'), start.size), finish: pick(item.finishes, q.get('finish'), start.finish), extra: readExtra(item, q.get('extra')) };
}
export const writeBuild = (b: Build) => `#${new URLSearchParams({ item: b.item, size: b.size, finish: b.finish, extra: b.extra || 'none' })}`;

// everything the page needs to show a build
export function partsOf(b: Build) {
  const item = ITEMS.find((i) => i.id === b.item) ?? ITEMS[0];
  const size = item.sizes.find((s) => s.id === b.size) ?? item.sizes[0], finish = item.finishes.find((f) => f.id === b.finish) ?? item.finishes[0];
  const extras = chosen(item, b.extra);
  return { item, size, finish, extras, specs: [...size.specs, ...item.specs, ...extras.flatMap((e) => beside(e, extras).specs)] };
}
