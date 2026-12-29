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
export type Slot = { id: string; name: string; parts: readonly Extra[]; needs?: true; look?: string };
// a spot the camera can go to: where, how wide the view is in metres, and from which side. tall ones have to fit top to bottom
export type View = { id: string; name: string; at: readonly [number, number, number]; span: number; yaw: number; pitch: number; tall?: true };
// letters stamped in the metal, in metres: where the lower left corner is, how big, and which side (1 is the right). on says which parts can carry it
export type Mark = { text: string; x: number; y: number; w: number; h: number; side: 1 | -1; ink?: string; font?: string; on?: readonly string[]; art?: 'laser' };
// what's written on the things you can add, by the file they're in
export const WRITTEN: Record<string, readonly Mark[]> = {
  exps3: [{ text: '', art: 'laser', x: 0.36175, y: 0.0637, w: 0.021, h: 0.009, side: -1, on: ['label'], ink: '#0c0b06' }, { text: 'NV', x: 0.3504, y: 0.066, w: 0.0042, h: 0.0029, side: -1, on: ['button'], ink: '#b4b6b9' }],
  g45: [{ text: 'R', x: 0.2781, y: 0.0793, w: 0.0015, h: 0.002, side: -1, on: ['button'], ink: '#e8e8e4' }, { text: 'G45  5x', x: 0.243, y: 0.0851, w: 0.021, h: 0.0034, side: -1, on: ['armor'], ink: '#8d8f93' }],
};
export type Item = {
  id: string; side: 'guns' | 'bows'; kind: string; brand: string; name: string; about: string;
  files: readonly string[]; marks?: readonly Mark[];
  // what the size buttons are called, and which one the model shows
  sizeName: string; shows: string; sizes: readonly Size[];
  specs: readonly Spec[];
  finishName: string; finishes: readonly Finish[];
  // the spots you can change, and what's on them to begin with, by id. left out, it's the first part of every spot
  slots: readonly Slot[]; start?: string;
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
  ...kinds('sprayed', 'coated'), ...kinds('anodized', 'riser cams cups rods'), ...kinds('limb', 'limbs face'), ...kinds('string', 'strings servings cord flax'), ...kinds('rubber', 'rubber grip pad armor button cable'), ...kinds('leather', 'leather fur'),
  ...kinds('wood', 'riserwood core'), ...kinds('anodized', 'hard'), ...kinds('sprayed', 'can poly'), ...kinds('webbing', 'web padding'), ...kinds('plain', 'window glass marks gold brass bore fiber orange pale tips'),
};
// paint for parts that look the same on everything
export const PAINT: Record<string, Paint> = {
  riser: black, limbs: ['#1a1a1c', 0.42, 0, 0.7], cups: ['#3f4145', 0.5, 0.6], cams: ['#4d4f53', 0.42, 0.8], brass: ['#c08a3a', 0.24, 1], grip: ['#1b1b1b', 0.7, 0], rubber: ['#222222', 0.75, 0],
  steel: ['#b9babc', 0.2, 1], swivel: ['#b9babc', 0.2, 1], rods: ['#1f2022', 0.3, 0.2], strings: ['#e9e9e6', 0.75, 0], servings: ['#0f0f10', 0.7, 0],
  barrel: ['#5b5e65', 0.16, 1], bore: ['#000000', 1, 0], action: ['#5b5e65', 0.18, 1], bolt: ['#d6d6d4', 0.2, 1], shroud: ['#505359', 0.2, 1], handle: ['#5b5e65', 0.13, 1], guard: ['#505359', 0.18, 1], trigger: ['#5b5e65', 0.2, 1], studs: ['#4a4c51', 0.3, 0.9],
  // what clamps on: hard black metal, molded plastic, rubber, coated lenses and nylon
  hard: ['#4a4b4e', 0.5, 0.6], poly: ['#434447', 0.68, 0], armor: ['#3e3f42', 0.74, 0], button: ['#343538', 0.66, 0], lens: ['#241a3c', 0.03, 0.35], ruby: ['#5e140a', 0.04, 0.4], window: ['#7a4632', 0.03, 0.1], label: ['#e3c21a', 0.5, 0], bright: ['#f2f2ee', 0.08, 1], tab: ['#5a5b5e', 0.6, 0], cable: ['#242527', 0.5, 0], can: ['#4a4b4d', 0.62, 0.15], web: ['#2f3032', 0.9, 0], padding: ['#292a2c', 0.95, 0],
  tube: ['#4b4c4f', 0.5, 0.8], knobs: ['#434447', 0.5, 0.7], marks: ['#e8e8e4', 0.5, 0], gold: ['#d9a441', 0.25, 1], glass: ['#1b1236', 0.03, 0.2], rings: ['#494a4d', 0.44, 0.8], screws: ['#101113', 0.3, 0.8],
  face: ['#121213', 0.24, 0, 1], core: ['#d9bb8c', 0.35, 0], riserwood: ['#2a2422', 0.35, 0, 1], leather: ['#171514', 0.62, 0], fur: ['#8a7450', 0.95, 0], pale: ['#e6e0d2', 0.25, 0], tips: ['#101010', 0.2, 0], pad: ['#222222', 0.8, 0], stainless: ['#c6c6c4', 0.25, 1], polished: ['#cfcfcd', 0.13, 1], rail: ['#48494b', 0.48, 0.7], fiber: ['#a8ff1e', 0.2, 0], bead: ['#f4f4ee', 0.25, 0], receiver: ['#515257', 0.36, 0.85], sights: ['#434447', 0.44, 0.8], band: ['#1c1d1f', 0.5, 0.3], magazine: ['#141415', 0.5, 0], coated: ['#a8957f', 0.5, 0.2], orange: ['#ff5a14', 0.4, 0], cord: ['#1d1a17', 0.7, 0], flax: ['#c4ae84', 0.75, 0],
};

const bow = (id: string, inches: number, brace: string, draw: string, weights: string, speed: number, pounds: string): Size => ({
  id, name: `${inches}`, specs: [['Axle to axle', `${inches} in`], ['Brace height', `${brace} in`], ['Draw length', `${draw} in`], ['Draw weight', `${weights} lb`], ['Speed', `${speed} fps`], ['Weight', `${pounds} lb`]],
});
const EAGLE = 'https://vortexoptics.com/vortex-strike-eagle-1-8x24-ar-bdc3.html';
// a bipod for anything with m-lok slots underneath. at is the spot on the handguard
const bipod = (at: readonly [number, number, number]): Extra => ({
  id: 'bipod', name: 'Magpul Bipod', about: 'Two folding legs that get longer, clamped into the M-LOK slots', files: [{ file: 'bipod', at }], from: 'https://magpul.com/magpul-bipod-m-lok.html', specs: [['Bipod', 'Magpul, M-LOK, 11 oz, up to 10.3 in tall']],
});
// what goes on an ar style rifle. they all share one receiver, so every part fits every one of them
const AR_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', needs: true, look: 'stock', parts: [
    { id: 'sopmod', name: 'B5 Systems SOPMOD', about: 'Wide cheek piece with a storage tube on each side', files: [{ file: 'stock-sopmod' }], hook: { at: [0.0486, -0.0624, -0.009] }, from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Stock', 'B5 Systems SOPMOD']] },
    { id: 'moe', name: 'Magpul MOE Carbine Stock', about: 'Light open frame with a rubber pad and a shielded lever', files: [{ file: 'stock-moe' }], hook: { at: [0.044, -0.106, 0.004], slot: true }, from: 'https://magpul.com/moe-carbine-stock-mil-spec.html', specs: [['Stock', 'Magpul MOE Carbine, Mil-Spec, 8.4 oz']] },
    { id: 'ddstock', name: 'Daniel Defense Buttstock', about: 'Open frame with rubber tread molded on', files: [{ file: 'stock-dd' }], hook: { at: [0.0516, -0.0394, -0.0094] }, from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Stock', 'Daniel Defense, rubber overmolding']] },
  ] },
  { id: 'grip', name: 'Grip', needs: true, look: 'action', parts: [
    { id: 'gsg', name: 'Geissele pistol grip', about: 'Rough panels, fine ribs front and back', files: [{ file: 'grip-geissele' }], from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Grip', 'Geissele']] },
    { id: 'k2', name: 'Magpul MOE-K2', about: 'Stands up straighter, 17 degrees', files: [{ file: 'grip-k2' }], from: 'https://magpul.com/moe-k2grip-ar15-m4.html', specs: [['Grip', 'Magpul MOE-K2, 17°, 2.9 oz']] },
    { id: 'ddgrip', name: 'Daniel Defense Pistol Grip', about: 'Hard top, rubber tread below', files: [{ file: 'grip-dd' }], from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Grip', 'Daniel Defense, rubber overmolding']] },
  ] },
  { id: 'rail', name: 'Handguard', needs: true, look: 'front', parts: [
    { id: 'mk16', name: 'Geissele MK16', about: '15 in, flat faces, locks onto the receiver', files: [{ file: 'rail-mk16' }], hook: { at: [0.4924, 0.017, -0.016] }, from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Handguard', 'Geissele, 15 in, M-LOK slots']] },
    { id: 'mfr', name: 'Daniel Defense MFR XS 15.0', about: '15 in, slim with a slanted nose', files: [{ file: 'rail-mfr' }], hook: { at: [0.478, 0.0146, -0.0167] }, from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Handguard', 'Daniel Defense MFR XS 15.0, M-LOK slots']] },
  ] },
  { id: 'muzzle', name: 'Muzzle', needs: true, look: 'muzzle', parts: [
    { id: 'fluted', name: 'Geissele flash hider', about: 'Four slots that twist around it', files: [{ file: 'muzzle-geissele' }], from: 'https://www.primaryarms.com/geissele-automatics-super-duty-mod1-556-nato-ar-15-rifle-16in-black', specs: [['Muzzle', 'Flash hider, 1/2 x 28']] },
    { id: 'ddfh', name: 'Daniel Defense flash suppressor', about: 'Six long slots, closed at the bottom', files: [{ file: 'muzzle-dd' }], from: 'https://www.primaryarms.com/daniel-defense-ddm4v7-5-56-nato-16-mid-length-17-mfr-xs-15-0-02-128-02081-047', specs: [['Muzzle', 'Flash suppressor, 1/2 x 28']] },
    { id: 'flow', name: 'HUXWRX FLOW 556k', about: 'Flow through suppressor over a HUXWRX Muzzle Brake-QD 556', files: [{ file: 'flow556k' }], from: 'https://www.silencercentral.com/products/huxwrx-flow-556k', specs: [['Suppressor', 'HUXWRX FLOW 556k, 5.5 x 1.6 in, 12.9 oz'], ['Under it', 'HUXWRX Muzzle Brake-QD 556']] },
  ] },
  { id: 'magazine', name: 'Magazine', look: 'action', parts: [
    { id: 'pmag', name: 'Magpul PMAG 30 GEN M2 MOE', about: '30 round polymer magazine, 5.56', files: [{ file: 'pmag30' }], from: 'https://magpul.com/pmag30ar-m4genm2moe.html', specs: [['Magazine', 'Magpul PMAG 30 GEN M2 MOE, 5 oz']] },
  ] },
  { id: 'sight', name: 'Sight', look: 'sight', parts: [
    { id: 'exps3', name: 'EOTech EXPS3', about: 'Holographic sight on a Unity FAST riser, black', files: [{ file: 'exps3' }], from: 'https://www.eotechinc.com/products/eotech-hws-exps3hd', specs: [['Sight', 'EOTech EXPS3, 1x, on a Unity FAST riser'], ['Sight height', '2.26 in over the rail']] },
    { id: 'mro', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on the full co-witness mount', files: [{ file: 'mro' }], from: 'https://www.trijicon.com/products/details/mro-c-2200050', specs: [['Sight', 'Trijicon MRO HD, 1x25, 2 MOA dot in a 68 MOA circle, 4.6 oz'], ['Sight height', '1.538 in over the rail']] },
    { id: 'eagle', name: 'Vortex Strike Eagle 1-8x24', about: 'Scope that zooms from 1x to 8x, in a Warne 8551M mount', files: [{ file: 'eagle' }], not: ['g45', 'g33'], from: EAGLE, specs: [['Scope', 'Vortex Strike Eagle 1-8x24 AR-BDC3, 10 in, 17.4 oz'], ['Scope mount', 'Warne 8551M HyperLite, 30 mm, 4.2 oz']] },
  ] },
  { id: 'magnifier', name: 'Magnifier', look: 'sight', parts: [
    { id: 'g45', name: 'EOTech G45 5x', about: '5x, on the mount that lines up with your sight', files: [{ file: 'g45' }], not: ['eagle', 'mbus'], from: 'https://www.eotechinc.com/eotech-magnifier-g45', specs: [['Magnifier', 'EOTech G45, 5x, on a Unity FAST OMNI mount']],
      with: { ids: ['mro'], files: [{ file: 'g45-sts' }], specs: [['Magnifier', 'EOTech G45, 5x, on EOTech\'s STS mount, 12.8 oz']] } },
    { id: 'g33', name: 'EOTech G33 3x', about: '3x and lighter, on the mount that lines up with your sight', files: [{ file: 'g33' }], not: ['eagle', 'mbus'], from: 'https://www.eotechinc.com/eotech-magnifier-g33', specs: [['Magnifier', 'EOTech G33, 3x, on a Unity FAST OMNI mount']],
      with: { ids: ['mro'], files: [{ file: 'g33-sts' }], specs: [['Magnifier', 'EOTech G33, 3x, on EOTech\'s STS mount, 10.6 oz']] } },
  ] },
  { id: 'backup', name: 'Backup sights', look: 'sight', parts: [
    { id: 'mbus', name: 'Magpul MBUS Pro', about: 'Steel front and rear sights. They fold down under a sight or scope', files: [{ file: 'mbus' }], not: ['g45', 'g33', 'ngal'], from: 'https://magpul.com/mbus-pro-sight-rear.html', specs: [['Backup sights', 'Magpul MBUS Pro, rear 1.8 oz, front 1.5 oz']],
      with: { ids: ['exps3', 'mro', 'eagle'], files: [{ file: 'mbus-down' }], specs: [['Backup sights', 'Magpul MBUS Pro, folded, rear 1.8 oz, front 1.5 oz']] } },
  ] },
  { id: 'laser', name: 'Laser', look: 'front', parts: [
    { id: 'ngal', name: 'L3Harris NGAL', about: 'Aiming laser at the end of the rail, black', files: [{ file: 'ngal' }], not: ['mbus'], from: 'https://www.l3harris.com/sites/default/files/2021-01/cs-ivs-next-generation-aiming-laser-ngal-sell-sheet.pdf', specs: [['Laser', 'L3Harris NGAL, 3.6 in long']] },
  ] },
  { id: 'light', name: 'Light', look: 'front', parts: [
    { id: 'scout', name: 'SureFire M640DF', about: 'Scout Light Pro, 45 degrees off the top on the right', files: [{ file: 'scout' }], from: 'https://www.adorama.com/sfm640dfbkp.html', specs: [['Light', 'SureFire M640DF Scout Light Pro, right side at 45°']] },
  ] },
  { id: 'switch', name: 'Switch', look: 'front', parts: [
    { id: 'axon', name: 'Unity AXON SYNC', about: 'One switch for the light and the laser', files: [{ file: 'axon' }], from: 'https://www.brownells.com/gear/tactical-gear/flashlights-accessories/unity-tactical-axon-switch-sync-wsurefirengal-laser-leads', specs: [['Switch', 'Unity Tactical AXON SYNC, light and laser']] },
  ] },
  { id: 'foregrip', name: 'Foregrip', look: 'front', parts: [
    { id: 'claw', name: 'DFCO Tiger Claw', about: 'Angled M-LOK grip from Die Free Co, black', files: [{ file: 'tigerclaw' }], from: 'https://www.primaryarms.com/TC-MLOK-BLK', specs: [['Grip', 'Die Free Co Tiger Claw, M-LOK']] },
  ] },
  { id: 'bipod', name: 'Bipod', look: 'whole', parts: [bipod([0.735, -0.02, 0])] },
  { id: 'sling', name: 'Sling', look: 'whole', parts: [
    { id: 'vickers', name: 'BFG Vickers sling', about: 'Blue Force Gear padded two point sling, black', files: [{ file: 'vickers' }], hangs: true, from: 'https://www.blueforcegear.com/vickers-sling', specs: [['Sling', 'Blue Force Gear Vickers, padded, 57 to 67 in']] },
  ] },
];

const COLT = 'https://www.sportsmansguide.com/product/index/colt-python-revolver-357-magnum-425-barrel-6-rounds?a=2270159';
const REMINGTON = 'https://www.sportsmans.com/shooting-gear-gun-supplies/shotguns/remington-870-fieldmaster-12-gauge-3in-pump-shotgun-28in/p/1728923';
// what goes on the revolver, the shotgun and the pistol
const PYTHON_SLOTS: readonly Slot[] = [
  { id: 'grip', name: 'Grip', needs: true, look: 'grip', parts: [
    { id: 'colt', name: 'Colt walnut', about: 'What it comes with, checkered with a medallion', files: [{ file: 'python-grip' }, { file: 'python-medals' }], from: COLT, specs: [['Grips', 'Checkered walnut']] },
    { id: 'pau', name: 'Hogue Pau Ferro', about: 'Checkered hardwood with finger grooves', files: [{ file: 'python-pau' }], from: 'https://www.hogueinc.com/colt-python-checkered-hardwood-grip-with-finger-grooves-pau-ferro', specs: [['Grips', 'Hogue Pau Ferro, checkered, finger grooves']] },
    { id: 'rubber', name: 'Hogue Monogrip', about: 'One piece of black rubber with finger grooves', files: [{ file: 'python-rubber' }], from: 'https://www.hogueinc.com/colt-python-overmolded-rubber-monogrip-black', specs: [['Grips', 'Hogue OverMolded rubber Monogrip']] },
  ] },
];
const PUMP_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', needs: true, look: 'stock', parts: [
    { id: 'walnut', name: 'Remington walnut', about: 'What it comes with, checkered with a rubber pad', files: [{ file: 'remington870-butt' }, { file: 'remington870-stud' }], from: REMINGTON, specs: [['Stock', 'American walnut']] },
    { id: 'sga', name: 'Magpul SGA', about: 'Black polymer, with spacers to make it longer or shorter', files: [{ file: 'sga870' }], from: 'https://magpul.com/sga-stock-remington-870.html', specs: [['Stock', 'Magpul SGA, 1.5 lb'], ['Length of pull', '12.3 to 14.3 in']] },
  ] },
  { id: 'fore', name: 'Fore end', needs: true, look: 'fore', parts: [
    { id: 'walnutfore', name: 'Remington walnut', about: 'What it comes with, checkered with a finger groove', files: [{ file: 'remington870-fore' }], from: REMINGTON, specs: [['Fore end', 'American walnut']] },
    { id: 'moefore', name: 'Magpul MOE M-LOK', about: 'Black polymer with three M-LOK slots on each side', files: [{ file: 'moe870' }], from: 'https://magpul.com/moe-m-lok-forend-remington-870.html', specs: [['Fore end', 'Magpul MOE M-LOK']] },
  ] },
];
const GLOCK_SLOTS: readonly Slot[] = [
  { id: 'dot', name: 'Red dot', look: 'sights', parts: [
    { id: 'h507c', name: 'Holosun 507C X2', about: 'Open red dot with a solar cell, on a C&H plate made for the Gen6', files: [{ file: 'dot507' }], from: 'https://www.holosun.com/products/hs507c-x2', specs: [['Red dot', 'Holosun HS507C-X2, 1.78 x 1.15 x 1.15 in, 1.5 oz'], ['Plate', 'C&H Precision G6-RSH']] },
  ] },
];
// a red dot and a scope for rifles with a rail. dial is where the scope's top dial sits, dot moves the red dot along, top is how high the rail is
const onRail = (dial: number, dot: number, top: number, rail: readonly Placed[] = [], under: readonly Spec[] = []): Slot => ({
  id: 'sight', name: 'Sight', look: 'action', parts: [
    { id: 'mrolow', name: 'Trijicon MRO HD', about: '1x red dot with a big front lens, on Trijicon\'s low mount', files: [...rail, { file: 'mro-low', at: [dot, top - 0.0307, 0] }], from: 'https://www.trijicon.com/products/details/ac32067', specs: [['Sight', 'Trijicon MRO HD, 1x25, 4.6 oz'], ['Sight height', '0.985 in over the rail'], ...under] },
    { id: 'eaglerings', name: 'Vortex Strike Eagle 1-8x24', about: 'Scope that zooms from 1x to 8x, in two 30 mm rings', files: [...rail, { file: 'eagle-scope', at: [dial - 0.375, top + 0.029, 0] }, { file: 'rings-low', at: [dial, top, 0] }], from: EAGLE, specs: [['Scope', 'Vortex Strike Eagle 1-8x24, 10 in, 17.4 oz'], ['Tube', '30 mm'], ...under] },
  ],
});
const MARLIN = 'https://www.marlinfirearms.com/s/model_70478/', RUGER22 = 'https://ruger.com/products/1022/specSheets/1103.html';
const LEVER_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', needs: true, look: 'stock', parts: [
    { id: 'laminate', name: 'Marlin gray laminate', about: 'What it comes with, checkered with a rubber pad', files: [{ file: 'marlin1895-butt' }, { file: 'marlin1895-stud' }], from: MARLIN, specs: [['Stock', 'Gray laminate'], ['Length of pull', '13.38 in']] },
    { id: 'elg', name: 'Magpul ELG M-LOK', about: 'Black polymer with a cheek rest you can raise and storage inside', files: [{ file: 'elg1895' }], from: 'https://magpul.com/elg-m-lok-stock-marlin-1895-1894-336.html', specs: [['Stock', 'Magpul ELG M-LOK'], ['Length of pull', '12.5 to 14 in']] },
  ] },
  { id: 'fore', name: 'Fore end', needs: true, look: 'fore', parts: [
    { id: 'laminatefore', name: 'Marlin gray laminate', about: 'What it comes with, checkered with a stainless cap', files: [{ file: 'marlin1895-fore' }, { file: 'marlin1895-cap' }], from: MARLIN, specs: [['Fore end', 'Gray laminate']] },
    { id: 'elgfore', name: 'Magpul ELG M-LOK', about: 'Black polymer with 18 M-LOK slots, six on each side and six below', files: [{ file: 'elghand1895' }], from: 'https://magpul.com/elg-m-lok-hand-guard-marlin.html', specs: [['Fore end', 'Magpul ELG M-LOK']] },
  ] },
  onRail(0.53, 0.07, 0.016),
];
const RIMFIRE_SLOTS: readonly Slot[] = [
  { id: 'stock', name: 'Stock', needs: true, look: 'whole', parts: [
    { id: 'carbine', name: 'Ruger hardwood', about: 'What it comes with, held at the front by a barrel band', files: [{ file: 'ruger1022-stock' }, { file: 'ruger1022-band' }], from: RUGER22, specs: [['Stock', 'Hardwood'], ['Length of pull', '13 1/2 in']] },
    { id: 'x22', name: 'Magpul Hunter X-22', about: 'Black polymer, with spacers to make it longer or shorter', files: [{ file: 'x22' }], from: 'https://magpul.com/hunterx-22stock-ruger10-22.html', specs: [['Stock', 'Magpul Hunter X-22, 2.45 lb'], ['Length of pull', '12.5 to 14.5 in']] },
  ] },
  onRail(0.425, 0.045, 0.0195, [{ file: 'rail1022' }], [['Scope base', 'The one Ruger includes']]),
];

// what goes on the bows
const APEX_SLOTS: readonly Slot[] = [
  { id: 'sight', name: 'Sight', look: 'sight', parts: [
    { id: 'fivepin', name: 'Mathews Bridge-Lock 5-Pin', about: 'Five pins you can move one at a time, on a bar that slides through the riser', files: [{ file: 'apex-sight' }], from: 'https://mathewsinc.com/products/bridge-lock%e2%84%a2fixed-5-pin-sight', specs: [['Sight', 'Mathews Bridge-Lock Fixed 5-Pin']] },
  ] },
  { id: 'rest', name: 'Arrow rest', look: 'grip', parts: [
    { id: 'mx2', name: 'Mathews UltraRest Integrate MX2', about: 'A drop away rest made with QAD. A cord pulls it out of the way', files: [{ file: 'apex-rest' }], from: 'https://mathewsinc.com/products/ultrarest-integrate-mx2%e2%84%a2', specs: [['Rest', 'UltraRest Integrate MX2']] },
  ] },
  { id: 'stabilizer', name: 'Stabilizer', look: 'whole', parts: [
    { id: 'blbar', name: 'Mathews Bridge-Lock Stabilizer', about: '10 in, slides into the riser, with a damper in its nose', files: [{ file: 'apex-bar' }], from: 'https://mathewsinc.com/products/bridge-lock-stabilizer', specs: [['Stabilizer', 'Mathews Bridge-Lock, 10 in']] },
  ] },
  { id: 'quiver', name: 'Quiver', look: 'whole', parts: [
    { id: 'lowpro', name: 'Mathews LowPro Slim', about: 'Sits close to the riser on carbon rods and comes off by hand', files: [{ file: 'apex-quiver' }], from: 'https://mathewsinc.com/products/lowpro%e2%84%a2-slim-detachable-quiver', specs: [['Quiver', 'Mathews LowPro Slim Detachable, 5 arrows']] },
  ] },
];
const TITLE_SLOTS: readonly Slot[] = [
  { id: 'stabilizer', name: 'Stabilizer', look: 'whole', parts: [
    { id: 'target', name: 'Mathews Bridge-Lock Carbon Target Bar', about: '30 in of machined carbon with brass weights, slides into the riser', files: [{ file: 'title-bar' }], from: 'https://mathewsinc.com/products/bridge-lock%e2%84%a2-carbon-target-bar', specs: [['Stabilizer', 'Mathews Bridge-Lock Carbon Target Bar, 30 in']] },
  ] },
];
const ATF_SLOTS: readonly Slot[] = [
  { id: 'sight', name: 'Sight', look: 'sight', parts: [
    { id: 'ultima', name: 'Shibuya Ultima RC Pro G2 520', about: 'A target sight on a carbon bar, moved by dials that click', files: [{ file: 'atfex-sight' }], from: 'https://lancasterarchery.com/products/shibuya-ultima-rc-pro-g2-520-recurve-target-sight', specs: [['Sight', 'Shibuya Ultima RC Pro G2 520']] },
  ] },
  { id: 'stabilizer', name: 'Stabilizer', look: 'whole', parts: [
    { id: 'acslx', name: 'WIAWIS ACS-LX', about: '30 in long rod in tapered carbon, with weights on the end', files: [{ file: 'atfex-rod' }], from: 'https://lancasterarchery.com/products/win-win-wiawis-acs-lx-graphene-carbon-long-rod-stabilizer', specs: [['Stabilizer', 'WIAWIS ACS-LX, 30 in, 171 g']] },
  ] },
];
// bear's quiver clips onto the limbs of any recurve or longbow. x is where the limbs are, 280 mm from the middle
const kodiak = (x: number, end = ''): readonly Slot[] => [{ id: 'quiver', name: 'Quiver', look: 'whole', parts: [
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
const matchScopes = (at: readonly [number, number, number]): Slot => ({ id: 'scope', name: 'Scope', look: 'action', parts: [ep5(at), zco(at)] });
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

export const ITEMS: readonly Item[] = [
  {
    id: 'super-duty', side: 'guns', kind: 'Semi-auto rifle', brand: 'Geissele', name: 'Super Duty MOD1', about: 'A top shelf AR in 5.56, with a long rail that locks onto the receiver and a fluted muzzle.',
    files: ['ar-body'],
    sizeName: 'Barrel', shows: '16', sizes: [{ id: '16', name: '16 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '16 in'], ['Twist', '1:7']] }],
    specs: [['Barrel lining', 'Chrome']],
    finishName: 'Finish', finishes: [
      { id: 'black', name: 'Black', swatch: '#232427', paint: superDuty('#434448') },
      { id: 'ddc', name: 'Desert Dirt (DDC)', swatch: '#8c7355', paint: superDuty('#958570', 0.3) },
      { id: 'green', name: 'Green', swatch: '#4c5140', paint: superDuty('#60645a', 0.35) },
      { id: 'gray', name: 'Gray', swatch: '#5d6064', paint: superDuty('#74787c') },
    ],
    slots: AR_SLOTS, start: 'sopmod.gsg.mk16.fluted.pmag.exps3.g45.ngal.scout.axon.claw.vickers',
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
    id: 'model-70', side: 'guns', kind: 'Bolt action rifle', brand: 'Winchester', name: 'Model 70 Super Grade', about: 'A classic hunting rifle in high grade walnut and polished blued steel.',
    files: ['model70-stock', 'model70-metal'],
    marks: [{ text: 'MODEL 70  SUPER GRADE', x: 0.56, y: 0.0005, w: 0.052, h: 0.0032, side: -1, on: ['barrel'], ink: '#c9c9c6' }, { text: '300 WSM', x: 0.62, y: 0.0005, w: 0.018, h: 0.003, side: 1, on: ['barrel'], ink: '#c9c9c6' }],
    sizeName: 'Caliber', shows: 'wsm',
    sizes: [
      rifle('308', '243, 7mm-08, 308 Win', '22 in', '42 1/4 in', '7 lb 12 oz', '5'),
      rifle('65', '6.5 Creedmoor', '22 in', '42 1/4 in', '7 lb 12 oz', '4'),
      rifle('wsm', '6.8 Western, 270 and 300 WSM', '24 in', '44 1/4 in', '8 lb', '3'),
      rifle('3006', '270 Win, 280 Rem, 30-06', '24 in', '44 3/4 in', '8 lb 4 oz', '5'),
      rifle('mag', '264, 7mm Rem, 300 and 338 Win Mag', '26 in', '46 3/4 in', '8 lb 8 oz', '3'),
    ],
    specs: [['Length of pull', '13 3/4 in'], ['Stock', 'Grade V/VI walnut'], ['Checkering', '20 lines an inch']],
    finishName: 'Finish', finishes: [{ id: 'blued', name: 'Polished blue', swatch: '#23262d', paint: {} }],
    slots: [{ id: 'scope', name: 'Scope', parts: [{
      id: 'vx3hd', name: 'Leupold VX-3HD 3.5-10x40', about: 'Matte black, 30 mm tube, one numbered dial', from: 'https://www.leupold.com/vx-3hd-3-5-10x40-cds-zl-illum-firedot-twilight-hunter',
      files: [{ file: 'vx3hd', at: [0.46, 0.038, 0] }, { file: 'rings-model70' }],
      specs: [['Scope', 'Leupold VX-3HD 3.5-10x40'], ['Scope length', '12.7 in'], ['Scope weight', '15.8 oz'], ['Tube', '30 mm']],
    }, {
      id: 'eagle70', name: 'Vortex Strike Eagle 1-8x24', about: 'Zooms from 1x to 8x, 30 mm tube, capped dials', from: EAGLE,
      files: [{ file: 'eagle-scope', at: [0.077, 0.038, 0] }, { file: 'rings-model70' }],
      specs: [['Scope', 'Vortex Strike Eagle 1-8x24'], ['Scope length', '10 in'], ['Scope weight', '17.4 oz'], ['Tube', '30 mm']],
    }] }],
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.562, -0.045, 0], span: 1.24, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.43, -0.02, 0], span: 0.42, yaw: -0.5, pitch: 0.3 },
      { id: 'stock', name: 'Stock', at: [0.15, -0.07, 0], span: 0.42, yaw: 0.25, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.35, -0.05, 0], span: 0.8, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [1.08, 0, 0], span: 0.16, yaw: -1.0, pitch: 0.18 },
    ],
    from: 'https://www.winchesterguns.com/products/rifles/model-70/model-70-super-grade.html',
  },
  {
    id: '1895-sbl', side: 'guns', kind: 'Lever action rifle', brand: 'Marlin', name: '1895 SBL', about: 'A stainless lever gun with gray laminate, a big finger loop and a long rail.',
    files: ['marlin1895-metal'],
    marks: [{ text: '45-70 GOVT', x: 0.5, y: -0.001, w: 0.024, h: 0.0036, side: -1, on: ['stainless'] }, { text: '1895 SBL  45-70 GOVT  19.1 IN', x: 0.56, y: 0.0012, w: 0.062, h: 0.003, side: 1, on: ['stainless'] }, { text: 'RM 1895457', x: 0.4, y: -0.0365, w: 0.022, h: 0.003, side: -1, on: ['stainless'] }],
    sizeName: 'Caliber', shows: '45-70', sizes: [rifle('45-70', '45-70 Govt', '19.1 in', '37 1/4 in', '7.3 lb', '6')],
    specs: [['Caliber', '45-70 Govt'], ['Sights', 'Ghost ring, fiber optic front']],
    finishName: 'Finish', finishes: [{ id: 'stainless', name: 'Polished stainless', swatch: '#cfcdc7', paint: {} }],
    slots: LEVER_SLOTS, start: 'laminate.laminatefore',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.473, -0.06, 0], span: 1.06, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.385, -0.035, 0], span: 0.32, yaw: -0.4, pitch: 0.26 },
      { id: 'stock', name: 'Stock', at: [0.15, -0.08, 0], span: 0.42, yaw: 0.25, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.63, -0.02, 0], span: 0.4, yaw: -0.5, pitch: 0.2 },
      { id: 'other', name: 'Left side', at: [0.36, -0.05, 0], span: 0.72, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Muzzle', at: [0.9, -0.005, 0], span: 0.16, yaw: -0.85, pitch: 0.22 },
    ],
    from: MARLIN,
  },
  {
    id: '10-22', side: 'guns', kind: 'Rimfire rifle', brand: 'Ruger', name: '10/22 Carbine', about: 'The little semi-auto .22 a lot of people learn on, in a hardwood carbine stock.',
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
    id: 'citori', side: 'guns', kind: 'Over-under shotgun', brand: 'Browning', name: 'Citori Hunter', about: 'Two stacked barrels, a raised rib, satin walnut and a gold trigger.',
    files: ['citori-stock', 'citori-metal'],
    marks: [{ text: 'Hunter', x: 0.434, y: -0.034, w: 0.024, h: 0.009, side: 1, on: ['receiver'], ink: '#d9a441', font: 'italic 400 104px Georgia, serif' }, { text: 'Hunter', x: 0.434, y: -0.034, w: 0.024, h: 0.009, side: -1, on: ['receiver'], ink: '#d9a441', font: 'italic 400 104px Georgia, serif' }, { text: '12 GA  28 IN', x: 0.52, y: 0.0005, w: 0.034, h: 0.0028, side: -1, on: ['barrel'] }],
    sizeName: 'Gauge and barrels', shows: '12-28',
    sizes: ([['12', '7 lb 8 oz', '7 lb 10 oz'], ['20', '7 lb', '7 lb 2 oz'], ['28', '6 lb 11 oz', '6 lb 15 oz'], ['410', '6 lb 10 oz', '6 lb 12 oz']] as const).flatMap(([g, short, long]) => {
      const name = g === '410' ? '.410' : `${g} ga`;
      const one = (inches: number, whole: string, weight: string): Size => ({ id: `${g}-${inches}`, name: `${name}, ${inches} in`, specs: [['Gauge', name], ['Barrels', `${inches} in`], ['Overall', whole], ['Weight', weight]] });
      return [one(26, '43 in', short), one(28, '45 in', long)];
    }),
    specs: [['Chambers', '3 in'], ['Length of pull', '14 1/4 in'], ['Stock', 'Grade I walnut, satin']],
    finishName: 'Finish', finishes: [{ id: 'blued', name: 'Gloss blue', swatch: '#23262d', paint: { receiver: ['#202226', 0.34, 0.8] } }],
    slots: [],
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.572, -0.05, 0], span: 1.26, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.41, -0.025, 0], span: 0.32, yaw: -0.45, pitch: 0.34 },
      { id: 'stock', name: 'Stock', at: [0.17, -0.08, 0], span: 0.44, yaw: 0.25, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.63, -0.01, 0], span: 0.4, yaw: -0.5, pitch: 0.2 },
      { id: 'muzzle', name: 'Muzzles', at: [1.1, -0.006, 0], span: 0.16, yaw: -0.95, pitch: 0.2 },
    ],
    from: 'https://www.browning.com/products/firearms/shotguns/citori/citori-hunter-grade-1.html',
  },
  {
    id: 'remington-870', side: 'guns', kind: 'Pump shotgun', brand: 'Remington', name: '870 Fieldmaster', about: 'The everyday pump: matte blued steel, a vented rib with a white bead, and American walnut.',
    files: ['remington870-metal'],
    marks: [{ text: '870 FIELDMASTER', x: 0.47, y: -0.0305, w: 0.044, h: 0.0042, side: -1, on: ['receiver'], ink: '#b9b9b6' }, { text: '12 GA  2 3/4 OR 3 IN', x: 0.7, y: 0.0035, w: 0.044, h: 0.0028, side: -1, on: ['barrel'] }, { text: 'RS870123', x: 0.381, y: -0.0315, w: 0.02, h: 0.0028, side: -1, on: ['receiver'], ink: '#b9b9b6' }],
    sizeName: 'Gauge and barrel', shows: '12-28', sizes: [{ id: '12-28', name: '12 ga, 28 in', specs: [['Gauge', '12 ga'], ['Barrel', '28 in'], ['Overall', '48 1/2 in'], ['Weight', '7.5 lb'], ['Holds', '4+1']] }],
    specs: [['Chamber', '3 in'], ['Sight', 'Single bead']],
    finishName: 'Finish', finishes: [
      { id: 'matte', name: 'Matte blued', swatch: '#33353a', paint: { barrel: ['#5f5f61', 0.4, 0.85], receiver: ['#626264', 0.5, 0.8], guard: ['#2a2a2c', 0.5, 0.2], shroud: ['#4a4a4c', 0.4, 0.8], trigger: ['#232427', 0.4, 0.4], poly: ['#2b2c2e', 0.66, 0], rubber: ['#1a1a1b', 0.8, 0] } },
    ],
    slots: PUMP_SLOTS,
    views: [
      { id: 'whole', name: 'Whole shotgun', at: [0.616, -0.05, 0], span: 1.34, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.44, -0.025, 0], span: 0.34, yaw: -0.45, pitch: 0.24 },
      { id: 'stock', name: 'Stock', at: [0.17, -0.08, 0], span: 0.44, yaw: 0.25, pitch: 0.12 },
      { id: 'fore', name: 'Fore end', at: [0.7, -0.02, 0], span: 0.38, yaw: -0.5, pitch: 0.2 },
      { id: 'muzzle', name: 'Muzzle', at: [1.19, 0.003, 0], span: 0.16, yaw: -0.95, pitch: 0.2 },
    ],
    from: REMINGTON, page: "Sportsman's Warehouse",
  },
  {
    id: 'glock-19', side: 'guns', kind: 'Compact pistol', brand: 'Glock', name: 'G19 Gen6', about: 'The plain black compact, with a rough grip, wide cuts in the slide and a flat trigger.',
    files: ['glock19-frame', 'glock19-metal'],
    marks: [{ text: '19 Gen6', x: 0.1035, y: -0.003, w: 0.0125, h: 0.0034, side: -1, on: ['receiver'], ink: '#77797d' }, { text: 'AUSTRIA', x: 0.085, y: -0.003, w: 0.0145, h: 0.0028, side: -1, on: ['receiver'], ink: '#77797d' }, { text: '9x19', x: 0.0668, y: -0.003, w: 0.0075, h: 0.003, side: -1, on: ['receiver'], ink: '#77797d' }],
    sizeName: 'Barrel', shows: '402',
    sizes: [{ id: '402', name: '4.02 in', specs: [['Caliber', '9x19 mm'], ['Barrel', '4.02 in'], ['Overall', '7.28 in'], ['Slide', '6.85 in long, 1.00 in wide'], ['Height', '5.04 in with the magazine'], ['Width', '1.35 in']] }],
    specs: [['Trigger', 'Flat faced'], ['Optics', 'Slide cut for a red dot']],
    finishName: 'Finish', finishes: [{ id: 'black', name: 'Black', swatch: '#26272a', paint: { receiver: ['#5a5c60', 0.4, 0.75], shroud: ['#4c4e52', 0.36, 0.8], magazine: ['#262627', 0.52, 0], steel: ['#6a6c70', 0.3, 0.9], sights: ['#232324', 0.55, 0] } }],
    slots: GLOCK_SLOTS, start: '',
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
    id: 'mini-14', side: 'guns', kind: 'Semi-auto rifle', brand: 'Ruger', name: 'Mini-14 Ranch', about: 'A small ranch rifle in plain hardwood and blued steel, with a ring rear sight.',
    files: ['mini14-stock', 'mini14-metal'],
    marks: [{ text: 'RANCH RIFLE', x: 0.374, y: -0.0125, w: 0.026, h: 0.003, side: -1, on: ['receiver'], ink: '#b9b9b6' }, { text: '582-51422', x: 0.41, y: -0.0125, w: 0.019, h: 0.0028, side: -1, on: ['receiver'], ink: '#b9b9b6' }],
    sizeName: 'Barrel', shows: '185', sizes: [{ id: '185', name: '18 1/2 in', specs: [['Caliber', '5.56 NATO'], ['Barrel', '18 1/2 in'], ['Overall', '38 in'], ['Weight', '7 lb'], ['Magazine', '20']] }],
    specs: [['Length of pull', '13 1/2 in'], ['Stock', 'Hardwood'], ['Sights', 'Blade front, ring rear']],
    finishName: 'Finish', finishes: [
      { id: 'blued', name: 'Blued', swatch: '#2c2e33', paint: { barrel: ['#5a5c61', 0.32, 0.9], receiver: ['#55575c', 0.34, 0.88], band: ['#4f5156', 0.36, 0.85], tube: ['#333437', 0.56, 0.15], screws: ['#3a3b3f', 0.35, 0.85], handle: ['#6b6d72', 0.26, 0.95], guard: ['#4a4c51', 0.34, 0.85], sights: ['#46484c', 0.4, 0.8], magazine: ['#4d4f54', 0.36, 0.85], steel: ['#6f7176', 0.28, 0.95] } },
    ],
    slots: [onRail(0.463, 0.087, 0.023, [{ file: 'rail-mini14' }], [['Rail', 'The Picatinny rail Ruger includes']])], start: '',
    views: [
      { id: 'whole', name: 'Whole rifle', at: [0.483, -0.05, 0], span: 1.06, yaw: -0.3, pitch: 0.16 },
      { id: 'action', name: 'Action', at: [0.44, -0.03, 0], span: 0.3, yaw: -0.45, pitch: 0.24 },
      { id: 'stock', name: 'Stock', at: [0.15, -0.085, 0], span: 0.42, yaw: 0.25, pitch: 0.12 },
      { id: 'other', name: 'Left side', at: [0.44, -0.04, 0], span: 0.6, yaw: 2.85, pitch: 0.16 },
      { id: 'muzzle', name: 'Front sight', at: [0.94, 0.005, 0], span: 0.14, yaw: -0.95, pitch: 0.2 },
    ],
    from: 'https://ruger.com/products/mini14RanchRifle/specSheets/5816.html', page: 'Ruger',
  },
  {
    id: 'ddm4-v7', side: 'guns', kind: 'Semi-auto rifle', brand: 'Daniel Defense', name: 'DDM4 V7', about: 'A light 5.56 AR with a slim rail, a hammer forged barrel and rubber tread on the grip and stock.',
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
    id: 'at-x', side: 'guns', kind: 'Target rifle', brand: 'Accuracy International', name: 'AT-X', about: 'A competition bolt action from England, built for PRS style matches on a one piece aluminum chassis.',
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
    id: 'prs', side: 'guns', kind: 'Target rifle', brand: 'Bergara', name: 'Premier in an MDT chassis', about: 'A match rifle put together part by part: a heavy stainless barrel, a metal chassis and a big brake.',
    files: ['prs'],
    sizeName: 'Caliber', shows: '65', sizes: [{ id: '65', name: '6.5 Creedmoor', specs: [['Caliber', '6.5 Creedmoor']] }],
    specs: [['Barreled action', 'Bergara Premier, No. 7'], ['Barrel', '26 in, 416 stainless, 1:8'], ['Trigger', 'TriggerTech Diamond'], ['Rail', 'Bergara, 20 MOA'], ['Chassis', 'MDT ACC Premier Gen2'], ['Muzzle', 'APA Fat Bastard, 5/8-24']],
    finishName: 'Chassis', finishes: [
      { id: 'black', name: 'Black', swatch: '#2b2c2f', paint: build('#5c5d61') },
      { id: 'fde', name: 'Flat dark earth', swatch: '#8d7760', paint: build('#8d7760') },
      { id: 'green', name: 'Charcoal green', swatch: '#4c5148', paint: build('#565c51') },
    ],
    slots: [matchScopes([0.46, 0.0582, 0]), { id: 'bipod', name: 'Bipod', look: 'whole', parts: [bipod([0.86, -0.0369, 0])] }], start: 'ep5',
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
    id: 'rpr', side: 'guns', kind: 'Target rifle', brand: 'Ruger', name: 'Precision Rifle', about: 'A long range bolt action built like a machine, with a folding stock and an eight sided handguard.',
    files: ['rpr'],
    sizeName: 'Barrel', shows: '24', sizes: [{ id: '24', name: '24 in', specs: [['Caliber', '6.5 Creedmoor'], ['Barrel', '24 in'], ['Overall', '47 1/4 in'], ['Weight', '12 1/2 lb'], ['Magazine', '10']] }],
    specs: [['Length of pull', '12 to 15 1/2 in'], ['Folded', '35.6 in'], ['Handguard', '15 in, M-LOK slots'], ['Rail', '20 MOA']],
    finishName: 'Finish', finishes: [
      { id: 'bronze', name: 'Smoked bronze', swatch: '#a08b74', paint: { receiver: ['#5e5f62', 0.46, 0.5], riser: ['#54565b', 0.46, 0.5], barrel: ['#5a5b5e', 0.42, 0.6], knobs: ['#515255', 0.42, 0.55], studs: ['#5a5b5f', 0.34, 0.85], steel: ['#7c7d7f', 0.3, 1], polished: ['#a3a3a0', 0.3, 0.9], magazine: ['#444547', 0.6, 0.05], grip: ['#414244', 0.74, 0], pad: ['#444548', 0.62, 0], rubber: ['#3e3f41', 0.78, 0] } },
    ],
    slots: [matchScopes([0.433, 0.0582, 0]), { id: 'bipod', name: 'Bipod', look: 'whole', parts: [bipod([0.8, -0.0278, 0])] }], start: 'ep5',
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
    id: 'python', side: 'guns', kind: 'Revolver', brand: 'Colt', name: 'Python', about: 'The stainless six shot with the slotted rib and the full lug under its barrel.',
    files: ['python-metal'],
    marks: [{ text: 'PYTHON 357 MAGNUM', x: 0.166, y: -0.0005, w: 0.034, h: 0.0024, side: -1, on: ['stainless'] }, { text: 'SIX SHOT  4.25 IN', x: 0.17, y: -0.0005, w: 0.03, h: 0.0022, side: 1, on: ['stainless'] }, { text: 'PY 357425', x: 0.108, y: -0.0385, w: 0.0125, h: 0.0022, side: 1, on: ['stainless'] }],
    sizeName: 'Barrel', shows: '425',
    sizes: [{ id: '425', name: '4 1/4 in', specs: [['Caliber', '.357 Magnum, .38 Special'], ['Barrel', '4 1/4 in'], ['Overall', '9 3/4 in'], ['Weight', '42 oz'], ['Holds', '6']] }],
    specs: [['Sights', 'Ramp front, adjustable rear']],
    finishName: 'Finish', finishes: [
      { id: 'stainless', name: 'Stainless', swatch: '#cfcdc7', paint: {} },
      { id: 'blued', name: 'Blued', swatch: '#23262d', paint: { stainless: ['#565961', 0.14, 1], polished: ['#62656d', 0.1, 1] } },
    ],
    slots: PYTHON_SLOTS,
    views: [
      { id: 'whole', name: 'Whole revolver', at: [0.124, -0.05, 0], span: 0.32, yaw: -0.35, pitch: 0.14 },
      { id: 'cylinder', name: 'Cylinder', at: [0.118, -0.012, 0], span: 0.15, yaw: -0.5, pitch: 0.26 },
      { id: 'grip', name: 'Grip', at: [0.045, -0.065, 0], span: 0.2, yaw: 0.35, pitch: 0.1 },
      { id: 'other', name: 'Left side', at: [0.124, -0.05, 0], span: 0.32, yaw: 2.85, pitch: 0.14 },
      { id: 'muzzle', name: 'Muzzle', at: [0.22, 0.002, 0], span: 0.1, yaw: -0.95, pitch: 0.24 },
    ],
    from: COLT, page: "Sportsman's Guide",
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
    slots: [{ id: 'scope', name: 'Scope', parts: [{ id: 'overwatch', name: 'Overwatch', about: 'The black 30 mm scope from the maker\'s package', from: 'https://excaliburcrossbow.com/product/bows/revx/', files: [{ file: 'overwatch' }], specs: [['Tube', '30 mm']] }] }],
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

// one side of the rack, sorted into its kinds
export function kindsOf(side: Item['side']): [kind: string, items: Item[]][] {
  const kinds = new Map<string, Item[]>();
  for (const i of ITEMS) if (i.side === side) kinds.set(i.kind, [...(kinds.get(i.kind) ?? []), i]);
  return [...kinds];
}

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
export const startBuild = (item: Item): Build => ({ item: item.id, size: item.shows, finish: item.finishes[0].id, extra: item.start ?? extraIds(item.slots.flatMap((s) => s.parts.slice(0, 1))) });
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
