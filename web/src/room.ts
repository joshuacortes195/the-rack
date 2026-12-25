import * as THREE from 'three';

// the light: a photo of a real photo studio with its soft boxes on, wrapped around whatever is on the stand
export async function openRoom(renderer: THREE.WebGLRenderer, turn = 0.2): Promise<THREE.Texture> {
  const photo = await new THREE.TextureLoader().loadAsync('./room.jpg');
  photo.wrapS = THREE.RepeatWrapping;
  const room = new THREE.Scene();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), new THREE.ShaderMaterial({
    side: THREE.BackSide, uniforms: { photo: { value: photo } },
    vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    // back from the squeezed jpg to real light, with lamps far brighter than white
    fragmentShader: `uniform sampler2D photo; varying vec3 p; void main() {
      vec3 d = normalize(p); vec2 u = vec2(atan(d.z, d.x) / 6.2831853 + ${turn.toFixed(3)}, asin(clamp(d.y, -1.0, 1.0)) / 3.1415927 + 0.5);
      vec3 c = pow(textureLod(photo, u, 0.0).rgb, vec3(2.2)); gl_FragColor = vec4(c / (1.004 - c), 1.0); }`,
  }));
  room.add(ball);
  const pmrem = new THREE.PMREMGenerator(renderer), light = pmrem.fromScene(room, 0, 0.1, 100, { size: 512 }).texture;
  pmrem.dispose(); photo.dispose(); ball.geometry.dispose(); ball.material.dispose();
  return light;
}
