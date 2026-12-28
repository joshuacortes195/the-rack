// packs carved models small for the web: node scripts/pack.mjs folder name name ...
import { execFileSync } from 'node:child_process';
import { statSync } from 'node:fs';

const [folder, ...names] = process.argv.slice(2);
for (const name of names) {
  // -km keeps the part names, -vp and -vn keep enough detail for smooth reflections up close
  execFileSync('npx', ['gltfpack', '-i', `${folder}/${name}.glb`, '-o', `public/models/${name}.glb`, '-cc', '-km', '-vp', '16', '-vn', '12', '-vc', '8'], { stdio: ['ignore', 'ignore', 'inherit'] });
  console.log(name, Math.round(statSync(`public/models/${name}.glb`).size / 1024), 'KB');
}
